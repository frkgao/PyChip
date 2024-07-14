"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from collections.abc import Iterable, Sequence
from copy import deepcopy
from typing import Any, Callable, Literal, Optional, Union, cast

from ..comm.comm import (
    USER_TEMP_CELL_NAME,
    USER_TEMP_MOD_NAME,
    clog2,
    negative_singed_formatter,
    singleton,
)
from ..comm.exception import PyChipTypeError
from ..comm.log import ADD_ERROR, WARNING
from ..generator.design_errors import IllegalIdxError
from .base_node import BaseNode, IOType, NodeType
from .branch_node import BranchRoot
from .obj import Obj


class WireNode(BaseNode):
    __slots__ = (
        "branch_driver",
        "io_type",
        "cell_name",
        "parent_container",
        "parent_module",
        "full_path_in_module",
        "dependent_id",
        "container_idx",
        "branch_exist",
        "auto",
    )

    def __init__(self) -> None:
        super().__init__()
        self.node_type: NodeType = NodeType.wire
        # attributes
        self.branch_driver: Optional[BranchRoot] = None  # 可能存在分支driver
        self.io_type: IOType = IOType.Null  # 默认不是IO
        self.cell_name: str = ""  # 用户指定或者通过遍历得到
        self.parent_container: Optional[ContainerNode] = (
            None  # Cell有可能在Container中
        )
        self.parent_module: Optional[Obj] = None  # 父模块中的obj
        # 在模块中的全路径(包含自身名称)
        self.full_path_in_module: Optional[str] = None
        # flag or value used during the process
        self.dependent_id: Optional[int] = 0  # 默认是非独立cell
        self.container_idx = None
        self.branch_exist: bool = False
        self.auto: bool = False

    @property
    def independent_flag(self) -> bool:
        return self.dependent_id is None

    def as_independent_cell(self):
        self.dependent_id = None

    @property
    def no_driver(self) -> bool:
        return self.assign_list_empty and self.branch_driver is None

    """
    设置IO属性
    """

    def set_input(self):
        if self.node_type == NodeType.reg:
            raise PyChipTypeError(
                "Cannot declare the Input port as the register cell!"
            )
        self.io_type = IOType.Input
        self.node_type = NodeType.wire
        self.cell_init_completed = True

    def set_output(self):
        self.io_type = IOType.Output

    def set_inout(self):
        self.io_type = IOType.InOut

    def is_inout(self):
        return self.io_type == IOType.InOut

    def is_input(self) -> bool:
        return self.io_type == IOType.Input

    def is_output(self) -> bool:
        return self.io_type == IOType.Output

    def is_io(self) -> bool:
        return self.is_input() or self.is_output() or self.is_inout()

    @property
    def cell_name_empty(self) -> bool:
        return self.cell_name == ""

    @property
    def is_tmp_cell(self) -> bool:
        if self.parent_container is None:
            return self.cell_name_empty
        else:
            return self.parent_container.is_tmp_cell

    def get_parent_module(self) -> Optional[Obj]:
        """
        获取父模块的引用
        """
        if self.parent_container is None:
            return self.parent_module
        else:
            return self.parent_container.get_parent_module()

    def have_same_parent_module(self, other_module: Obj) -> bool:
        """
        判断node所在的module是否和其它module一致
        """
        return self.get_parent_module() is other_module

    def get_name_in_container(self, container: "ContainerNode") -> str:
        if self.parent_container is None:
            return ""
        elif self.parent_container is container:
            return self.cell_name
        else:
            return "_".join(
                (
                    self.parent_container.get_name_in_container(container),
                    self.cell_name,
                )
            )

    def get_full_name_in_module(self) -> str:
        """
        获取Cell在模块中的名称, 包含容器的路径
        """
        if self.full_path_in_module is None:
            if self.parent_container is None:
                self.full_path_in_module = self.cell_name
            else:
                self.full_path_in_module = "_".join(
                    [
                        self.parent_container.get_full_name_in_module(),
                        self.cell_name,
                    ]
                )
            return self.full_path_in_module
        else:
            return self.full_path_in_module

    def get_original_name(self) -> str:
        if self.parent_container is None:
            return self.cell_name
        elif self.parent_container.is_vector():
            return (
                f"{self.parent_container.get_original_name()}[{self.cell_name}]"
            )
        else:
            return (
                f"{self.parent_container.get_original_name()}.{self.cell_name}"
            )

    def get_name_in_upper_module(self) -> str:
        if (parent := self.get_parent_module()) is None:
            raise PyChipTypeError("Found cell that was not initialized!")
        else:
            parent_name = parent.obj_name
        return "_".join((parent_name, self.get_full_name_in_module()))

    def get_name_in_module(self, obj) -> str:
        if obj is self.get_parent_module():
            return self.get_full_name_in_module()
        else:
            return self.get_name_in_upper_module()

    def concise_input_declare(self, obj) -> bool:
        """
        对于子模块的input和inout来说
        只要确认该输入满足一定条件
        可以直接连接到内部某个信号
        """

        return (
            (self.is_input() or self.is_inout())
            and self.branch_driver is None
            and not self.assign_list_empty
            and not self.branch_exist
            and not self.assign_list[0].is_operator()
            and (
                self.assign_list[0].get_parent_module() is obj
                or self.assign_list[0].is_number()
            )
        )

    def concise_output_declare(self, obj) -> bool:
        """
        对于子模块的output来说
        只要确认该输入满足一定条件
        可以直接连接到内部某个信号上
        """

        return (
            self.is_output()
            and len(self.loaders) == 1
            and isinstance((loader := self.loaders[0]), WireNode)
            and (loader.is_output() or loader.auto)
            and loader.is_wire()
            and loader.get_parent_module() is obj
            and loader.auto
        )

    def concise_output_expr(self, obj) -> bool:
        """
        对于本模块的输出来说
        如果其直接对应了子模块的输出
        则可以不用生成赋值语句
        1. 本模块的输出没有branch driver
        2. 本模块的输出的driver是子模块的output
        3. 该输出的driver有且只有一个loader
        """

        return (
            self.is_wire()
            and self.auto
            and not self.assign_list_empty
            and (driver := self.assign_list[0]).is_output()
            and driver.get_parent_module() is not self.get_parent_module()
            and len(driver.loaders) == 1
            and driver.loaders[0] is self
        )

    def get_type_in_verilog(self) -> str:
        """搜寻是否有可能定义成wire"""

        # 时序逻辑,肯定是reg
        if self.is_reg():
            return "reg "

        # 组合逻辑,需要遍历自身状态和容器状态
        if self.branch_exist:
            return "reg "
        else:
            return "wire"

    def set_user_tmp_node(self, obj: Obj):
        """
        在cell遍历过程中初始化tmp_cell
        如果是container中的cell
        则需要递归到root_container中设置
        """
        if self.parent_container is None:
            tmp_cnt = obj.get_tmp_node_cnt()
            self.cell_name = USER_TEMP_CELL_NAME + str(tmp_cnt)
            obj.cell_node_list_append(self)
            self.parent_module = obj
        else:
            self.parent_container.set_user_tmp_node(obj)

    def init_all_user_tmp_var(self, obj: Obj, input_scan_flag: bool = False):
        if not self.cell_init_completed:
            # 可能存在循环,根据Flag终止递归
            self.cell_init_completed = True
            if self.is_tmp_cell:
                # 用户定义的临时变量,设置该临时变量
                self.set_user_tmp_node(obj)
            for node in self.assign_list:
                # 递归的遍历所有Driver元素
                if node is self:
                    continue
                # 寻找可能的子模块
                if (
                    node.get_parent_module() is not None
                    and not node.have_same_parent_module(obj)
                ):
                    # diver_node的父模块非本模块且不为空,则一定是子模块
                    if node.is_output():
                        # 此时driver_node的类型必须为Output
                        if not node.get_parent_module().obj_found_flag:
                            # obj还没有被发现,说明是临时变量
                            node.get_parent_module().obj_found_flag = True
                            # 将该模块加入子模块列表中
                            tmp_cnt = obj.get_tmp_obj_cnt()
                            node.get_parent_module().set_obj_name(
                                USER_TEMP_MOD_NAME
                                + str(tmp_cnt)
                                + "_"
                                + node.get_parent_module().module_name
                            )
                            obj.son_obj_list.append(node.get_parent_module())
                            if input_scan_flag:
                                # 子模块input检查
                                for (
                                    input_node
                                ) in node.get_parent_module().input_list:
                                    input_node.cell_init_completed = False
                                    input_node.init_all_user_tmp_var(
                                        obj, input_scan_flag
                                    )
                    else:
                        ADD_ERROR(1, self, node, obj)
                    # 子模块的Output一定完成了临时变量的遍历,无需重复
                    # 子模块的Input遍历同样可以走这个分支
                    continue
                # 遍历driver链,递归执行本函数
                node.init_all_user_tmp_var(obj, input_scan_flag)
            if self.branch_driver is not None:
                self.branch_driver.init_all_user_tmp_var(obj, input_scan_flag)

    """
    位宽推断和检查
    """

    def width_gen(self) -> int:
        if self.branch_driver is not None:
            branch_width = max(
                map(lambda x: x.width, self.branch_driver.leaf_node_list)
            )
        else:
            branch_width = 0
        # 只能有一个driver
        assign_width = (
            self.assign_list[0].width if not self.assign_list_empty else 0
        )
        return max(branch_width, assign_width)

    def width_sign_check(self, obj):
        if not self.assign_list_empty:
            if self.width < self.assign_list[0].width:
                WARNING(
                    4,
                    f"{obj.file_path}: Width of "
                    f"'{self.get_name_in_module(obj)}' is {self.width}, "
                    f"which is less than width: {self.assign_list[0].width} of "
                    "right expression: "
                    f"{self.assign_list[0].get_name_in_module(obj)}",
                )

            if self.signed != self.assign_list[0].signed:
                WARNING(
                    5,
                    f"{obj.file_path}: the sign of "
                    f"'{self.get_name_in_module(obj)}' is {self.signed}, "
                    "which is different with the sign of its driver: "
                    f"{self.assign_list[0].get_name_in_module(obj)}",
                )

            for node in self.assign_list:
                node.width_sign_check_start(obj)
        if self.branch_driver is None:
            return
        for node in self.branch_driver.leaf_node_list:
            if self.width < node.width:
                WARNING(
                    4,
                    f"{obj.file_path}: Width of"
                    f"'{self.get_name_in_module(obj)}' is {self.width}, "
                    f"which is less than width: {node.width} of "
                    f"right expression: {node.get_name_in_module(obj)}",
                )

            if self.signed != node.signed:
                WARNING(
                    5,
                    f"{obj.file_path}: the sign of "
                    f"'{self.get_name_in_module(obj)}' is {self.signed}, "
                    "which is different with the sign of its driver: "
                    f"{node.get_name_in_module(obj)}",
                )

        for node in self.branch_driver.leaf_node_list:
            # Branch condition 中的位宽单独检查
            node.width_sign_check_start(obj)

    def width_sign_check_start(self, obj):
        if self.width_check_done:
            return
        if self.assign_list_empty and self.branch_driver is None:
            return
        self.width_check_done = True
        self.width_sign_check(obj)

    def assign_proc(self, other_node: BaseNode):
        self.assign_list = (other_node,)
        other_node.loaders.append(self)
        if other_node.is_number():
            other_node.assign_list = (self,)
        self.as_independent_cell()

    def assign_branch_proc(
        self,
        leaf_list: list[BaseNode],
        branch_tree: Optional[BranchRoot] = None,
    ):
        if (curr_branch := self.branch_driver) is None:
            self.branch_driver = branch_tree
        elif branch_tree is not None:
            # 已经存在branch,需要判断是否有Else,并在分支后追加
            if not curr_branch.have_default_branch:
                curr_branch.add_new_branch(branch_tree.first_child)
                curr_branch.leaf_node_list.extend(leaf_list)
            else:
                raise Exception(
                    "AssignError! Cannot assign new branch "
                    "to a cell with old full branch"
                )

        if not self.independent_flag:
            self.assign_list = ()

        self.branch_exist = True
        for driver in leaf_list:
            if driver.is_container():
                raise Exception(
                    "Cannot assign a cell of Bundle to a cell of RealCell"
                )
            elif driver.is_number():
                driver.assign_list = (self,)
            elif branch_tree is not None:
                driver.loaders.append(branch_tree)
        self.as_independent_cell()

    def assign_clear(self):
        self.dependent_id = 0
        self.assign_list = ()
        self.branch_driver = None

    def assign_branch_clear(self):
        self.dependent_id = 0
        self.branch_driver = None
        self.branch_exist = True


class RegNode(WireNode):
    __slots__ = (
        "default_clk",
        "default_rst",
        "clk_posedge",
        "reset_flag",
        "reset_active_edge",
        "reset_value",
    )

    def __init__(self) -> None:
        super().__init__()
        self.node_type = NodeType.reg
        # 时钟相关
        self.default_clk = None  # 用户指定的时钟,Cell类型
        self.default_rst = None  # 用户指定的复位
        self.clk_posedge = True  # 默认上升沿触发
        # 复位相关
        self.reset_flag = False  # 异步复位标志
        self.reset_active_edge = False  # 默认复位低有效
        self.reset_value: Optional[NumNode] = None  # 复位值,NumCell类型

    def have_same_reg_param(self, other: "RegNode") -> bool:
        # 判断是否有共同的时钟复位
        if self.reset_flag:
            return (
                other.clk_posedge == self.clk_posedge
                and other.default_clk is self.default_clk
                and other.reset_active_edge == self.reset_active_edge
                and other.default_rst is self.default_rst
            )
        else:
            return (
                other.clk_posedge == self.clk_posedge
                or other.default_clk is self.default_clk
            )

    def copy_from_wire(self, other: WireNode) -> "RegNode":
        self.io_type = other.io_type
        self.cell_name = other.cell_name
        self.parent_container = other.parent_container
        self.parent_module = other.parent_module
        self.signed = other.signed
        self._width = other._width
        self.container_idx = other.container_idx
        self.cell_init_completed = other.cell_init_completed
        return self

    def set_reset_value(self, reset_node: "NumNode"):
        self.reset_flag = True
        self.reset_value = reset_node
        self.reset_value.assign_list = (self,)

    def is_reg_init(self) -> bool:
        return self.reset_flag


class ContainerNode(RegNode):
    __slots__ = (
        "_node_list",
        "__flatten_list",
        "wire_list",
        "reg_list",
        "reg_init_list",
        "independent_list",
    )

    def __init__(self) -> None:
        super().__init__()
        self.node_type = NodeType.container
        self._node_list: list[Union[WireNode, ContainerNode]] = []
        self.__flatten_list: Optional[list[WireNode]] = None
        self.wire_list: list[WireNode] = []
        self.reg_list: list[RegNode] = []
        self.reg_init_list: list[RegNode] = []
        self.independent_list: list[WireNode | ContainerNode] = []

    def get_independent_nodes(self):
        """返回每个独立节点"""
        stack: list[Union[WireNode, ContainerNode]] = self._node_list.copy()
        stack.reverse()
        while len(stack) != 0:
            stack_top = stack.pop()
            if isinstance(stack_top, ContainerNode):
                if not stack_top.independent_flag:
                    reverse_nodes = stack_top._node_list.copy()
                    reverse_nodes.reverse()
                    stack.extend(reverse_nodes)
                else:
                    self.independent_list.append(stack_top)
            else:
                if stack_top.independent_flag:
                    self.independent_list.append(stack_top)

    def member_partition(self):
        self.get_independent_nodes()
        for sub_node in self.get_dependent_nodes:
            if isinstance(sub_node, RegNode):
                # 如果是Reg节点
                # node节点的时钟和复位与本模块不同,也要独立生成rtl
                if sub_node.have_same_reg_param(self):
                    if sub_node.reset_flag:
                        # 异步复位寄存器
                        self.reg_init_list.append(sub_node)
                    else:
                        # 无复位寄存器
                        self.reg_list.append(sub_node)
                else:
                    self.independent_list.append(sub_node)
            else:
                # wire节点
                self.wire_list.append(sub_node)

    def node_list_clear(self):
        if self.__flatten_list is None:
            return
        self.__flatten_list.clear()
        self.__flatten_list = None

    def set_input(self):
        super().set_input()
        self.node_type = NodeType.container
        for node in self._node_list:
            node.set_input()

    def set_output(self):
        super().set_output()
        for node in self._node_list:
            node.set_output()

    def is_io(self) -> bool:
        return super().is_io() or self.is_interface()

    def get_type_in_verilog(self):
        raise Exception("Shouldn't reach here!")

    def get_io_unit(self, io_type: IOType) -> Iterable[WireNode]:
        if self.io_type == io_type:
            return (self,)
        elif not self.is_interface():
            # 说明必定是interface
            return ()

        io_list = []
        for member in self._node_list:
            if member.io_type == io_type:
                io_list.append(member)
            elif (
                isinstance(member, ContainerNode)
                and member.is_interface()
                and member.io_type == IOType.Null
            ):
                io_list.extend(member.get_io_unit(io_type))
        return io_list

    @property
    def node_list(self) -> list[WireNode]:
        if self.__flatten_list is None:
            self.__flatten_list = []
            for node in self._node_list:
                if isinstance(node, ContainerNode):
                    self.__flatten_list.extend(node.node_list)
                else:
                    self.__flatten_list.append(node)
            return self.__flatten_list
        else:
            return self.__flatten_list

    def init_all_user_tmp_var(self, obj, input_scan_flag: bool = False):
        super().init_all_user_tmp_var(obj, input_scan_flag)

        for node in self.node_list:
            node.init_all_user_tmp_var(obj, input_scan_flag)

    @property
    def get_dependent_nodes(self) -> list[WireNode]:
        """返回每个依赖节点, 并设置该节点的idx"""
        dependent_list = []
        stack: list[Union[WireNode, ContainerNode]] = self._node_list.copy()
        stack.reverse()
        member_idx = 0
        while len(stack) != 0:
            stack_top = stack.pop()
            if isinstance(stack_top, ContainerNode):
                if not stack_top.independent_flag:
                    reverse_nodes = stack_top._node_list.copy()
                    reverse_nodes.reverse()
                    stack.extend(reverse_nodes)
                else:
                    member_idx += len(stack_top.node_list)
            else:
                if not stack_top.independent_flag:
                    stack_top.dependent_id = member_idx
                    dependent_list.append(stack_top)
                member_idx += 1

        return dependent_list

    @property
    def width(self) -> int:
        tmp_width = sum([node.width for node in self.node_list])
        WARNING(
            99,
            (
                "The width of a container:"
                f"{self.get_full_name_in_module()} is calculated: {tmp_width}"
            ),
        )
        return tmp_width

    def convert_to_wire(self):
        new_container = ContainerNode()
        for member in self._node_list:
            new_member = (
                WireNode()
                if not isinstance(member, ContainerNode)
                else member.convert_to_wire()
            )
            new_member.cell_init_completed = True
            new_member.cell_name = member.cell_name
            new_member._width = member._width
            new_member.parent_container = new_container

            new_container._node_list.append(new_member)

        return new_container

    def assign_check(self, other_node: "ContainerNode") -> bool:
        """
        check whether the members name in other is consistent with self
        """
        self_node_name_list = tuple(
            map(
                lambda x: x.get_name_in_container(self),
                self.node_list,
            )
        )

        other_node_name_list = tuple(
            map(
                lambda x: x.get_name_in_container(other_node),
                other_node.node_list,
            )
        )

        return self_node_name_list == other_node_name_list

    def branch_assign_check(self, branch_tree: BranchRoot) -> bool:
        self_node_name_list = tuple(
            map(
                lambda x: x.get_name_in_container(self),
                self.node_list,
            )
        )

        driver_list = branch_tree.leaf_node_list
        for i in range(len(driver_list)):
            driver_node = driver_list[i]
            if driver_node.is_singleton():
                driver_list[i] = self.gen_virtual_container(driver_node)
                return True
            if not driver_node.is_container:
                # 检查是否是container
                ADD_ERROR(4, self, driver_node)
                return False
            else:
                other_node_name_list = tuple(
                    map(
                        lambda x: x.get_name_in_container(driver_node),
                        driver_node.node_list,
                    )
                )
                if self_node_name_list != other_node_name_list:
                    ADD_ERROR(14, self, driver_node)
                    return False
        return True

    def assign_proc(self, other_node: BaseNode):
        self.assign_clear()
        if isinstance(other_node, ContainerNode):
            if not self.assign_check(other_node):
                raise Exception(
                    "Bundle Assignment Error, "
                    "found mismatch in members of two containers"
                )
            for i, node in enumerate(self.node_list):
                node.assign_list = (other_node.node_list[i],)
            if not self.independent_flag:
                for node in self.node_list:
                    node.branch_driver = None
            super().assign_proc(other_node)
        elif other_node.is_singleton():
            for node in self.node_list:
                node.assign_list = (other_node,)
            self.assign_list = (self.gen_virtual_container(other_node),)
        # 和叶子节点不同,container的直接赋值必须声明独立标志
        self.as_independent_cell()

        if self.branch_driver is None:
            for node in self.node_list:
                node.branch_exist = False

    def assign_branch_proc(self, branch_tree: BranchRoot):
        self.assign_branch_clear()
        if self.branch_assign_check(branch_tree):
            if not self.independent_flag:
                # 非独立节点赋值branch需要清空所有叶子节点的driver
                self.assign_clear()

            if (curr_branch := self.branch_driver) is None:
                self.branch_driver = branch_tree
            elif branch_tree is not None:
                # 已经存在branch,需要判断是否有Else,并在分支后追加
                if not curr_branch.have_default_branch:
                    curr_branch.add_new_branch(branch_tree.first_child)
                    curr_branch.leaf_node_list.extend(
                        branch_tree.leaf_node_list
                    )
                else:
                    raise Exception(
                        "AssignError! Cannot assign new branch "
                        "to a cell with old full branch"
                    )
            self.as_independent_cell()

    def assign_clear(self):
        for node in self._node_list:
            if node.is_container():
                node.dependent_id = 0
                node.assign_list = ()
                node.branch_driver = None
            node.assign_clear()

    def assign_branch_clear(self):
        for node in self._node_list:
            if node.is_container():
                node.dependent_id = 0
                node.branch_driver = None
            node.assign_branch_clear()

    def gen_virtual_container(self, node):
        new_container = ContainerNode()
        new_container._node_list = [
            node,
        ] * len(self.node_list)
        new_container.cell_name = "Virtual Bundle"
        new_container.cell_init_completed = True
        return new_container

    def set_auto(self):
        """设置自动连接flag
        1. 自动连线中创建的container
        2. module.connect()函数中的internal_node
        3. module.connect()函数中top node
        """
        self.auto = True
        for node in self.node_list:
            node.auto = True


IntfNodeKey = tuple[int, int]


class InterfaceNode(ContainerNode):
    __slots__ = (
        "interface_id",
        "flipped",
        "origin",
        "pair",
        "interface_name",
        "sub_id",
    )

    def __init__(self) -> None:
        super().__init__()
        self.interface_id: int = 0
        self.flipped = False
        self.origin: Optional[InterfaceNode] = None
        self.pair: Optional[InterfaceNode] = None
        self.interface_name = None
        self.sub_id: Optional[int] = None
        self._node_list: list[InterfaceNode] = []

    def get_interface_key(self) -> IntfNodeKey:
        return (self.interface_id, self.sub_id)

    def is_interface(self) -> bool:
        return True

    @property
    def get_synthetic_name(self) -> str:
        if self.sub_id is None:
            return cast(str, self.interface_name)
        else:
            return f"{self.interface_name}_{self.sub_id}"

    def interface_connect_check(self, other: "InterfaceNode") -> bool:
        # TODO, 需要将异常改为log,因此需要返回bool类型
        if not (self.flipped ^ other.flipped):
            raise Exception(
                "Found two interfaces with same direction, which is not illegal"
            )

        if len(self.node_list) != len(other.node_list):
            raise Exception(
                "The number of members in interface is different with its pair"
            )

        local_name_list = map(
            lambda x: x.get_name_in_container(self), self.node_list
        )
        other_name_list = map(
            lambda x: x.get_name_in_container(other), other.node_list
        )

        if tuple(local_name_list) != tuple(other_name_list):
            raise Exception(
                "found 2 interfaces with same type but different members"
            )

        return True

    @staticmethod
    def interface_connect(node1: ContainerNode, node2: ContainerNode):
        for i, node in enumerate(node1._node_list):
            other_node = node2._node_list[i]
            if isinstance(node, ContainerNode):
                node.assign_list = (other_node,)
                node.branch_driver = None
                if not isinstance(other_node, ContainerNode):
                    raise PyChipTypeError(
                        "Found mismatch when connecting two interface nodes"
                    )
                InterfaceNode.interface_connect(node, other_node)
                continue
            if node.is_input():
                node.assign_list = (other_node,)
                node.as_independent_cell()
                node.branch_driver = None
                other_node.loaders.append(node)
            else:
                other_node.assign_list = (node,)
                other_node.as_independent_cell()
                other_node.branch_driver = None
                node.loaders.append(other_node)

    def connect_to_parent_interface(self, other: "InterfaceNode"):
        """两个相同方向的interface连接, 子模块和顶层之间"""
        for i, node in enumerate(self.node_list):
            other_node = other.node_list[i]
            if node.is_input():
                node.assign_list = (other_node,)
                node.as_independent_cell()
                node.branch_driver = None
                other_node.loaders.append(node)
            else:
                other_node.assign_list = (node,)
                other_node.as_independent_cell()
                other_node.branch_driver = None
                node.loaders.append(other_node)

    def get_origin(self):
        if self.origin is None:
            return self
        else:
            return self.origin


class VectorNode(ContainerNode):
    __slots__ = "interface_nodes"

    def __init__(self) -> None:
        super().__init__()
        self.interface_nodes: Optional[Iterable[InterfaceNode]] = None

    def is_vector(self) -> bool:
        return True

    def assign_check(self, other_node: "ContainerNode") -> bool:
        """
        Vector assignment check
        """
        if not isinstance(other_node, VectorNode):
            return False

        return vector_equal_check(self, other_node)

    def branch_assign_check(self, branch_tree: BranchRoot) -> bool:
        """
        Vector branch assignment check
        """
        other_list = branch_tree.leaf_node_list
        for i, node in enumerate(other_list):
            if node.is_singleton():
                other_list[i] = self.gen_virtual_container(node)
            elif not vector_equal_check(self, node):
                return False
        return True


"""
    Def class and functions for Operators
"""


def bin_op_gen(self: "OperatorNode", obj) -> str:
    tmp_list = []
    for i in range(len(self.assign_list)):
        tmp_list.append(self.assign_list[i].get_name_in_module(obj))
        if i < len(self.assign_list) - 1:
            tmp_list.append(" ")
            tmp_list.append(self.op_type)
            tmp_list.append(" ")
    tmp_str = "".join(tmp_list)
    return f"({tmp_str})"


def slice_op_gen(self: "OperatorNode", obj) -> str:
    """
    op_info[0] 字符串, start:end
    op_info[1] max(start,end)
    op_info[2] min(start,end)
    """
    return self.assign_list[0].get_name_in_module(obj) + self.op_info[0]


def slice_step_gen(self: "OperatorNode", obj):
    tmp_list = ["{"]
    cell_name = self.assign_list[0].get_name_in_module(obj)
    range_list = self.op_info[0]
    range_list.reverse()
    for i in range_list:
        tmp_list.append(f"\n                {cell_name}[{i}]")
        tmp_list.append(",")
    assert len(range_list) > 0
    tmp_list[-1] = "}"
    return "".join(tmp_list)


def bus_mux_gen(self: "OperatorNode", obj):
    start_expr = self.assign_list[1].get_name_in_module(obj)
    cell_name = self.assign_list[0].get_name_in_module(obj)
    slice_str = f"[{start_expr} {self.op_info[0]}:{self.width}]"
    return cell_name + slice_str


def bit_mux_gen(self: "OperatorNode", obj):
    sel_name = self.assign_list[1].get_name_in_module(obj)
    cell_name = self.assign_list[0].get_name_in_module(obj)
    return f"{cell_name}[{sel_name}]"


def concatenate(self: "OperatorNode", obj):
    tmp_str = bin_op_gen(self, obj)
    return f"{{{tmp_str[1:-1]}}}"


def repeat(self: "OperatorNode", obj):
    n = self.op_info[0]
    cell_name = self.assign_list[0].get_name_in_module(obj)
    return f"{{{n}{{{cell_name}}}}}"


def sign_op(self: "OperatorNode", obj):
    if self.op_info[0]:
        return f"$signed({self.assign_list[0].get_name_in_module(obj)})"
    else:
        return f"$unsigned({self.assign_list[0].get_name_in_module(obj)})"


def mon_op_gen(self: "OperatorNode", obj):
    return f"({self.op_info}{self.assign_list[0].get_name_in_module(obj)})"


def cell_reduce(self: "OperatorNode", obj):
    assert self.width > 0
    assert self.op_info in ("+", "-")
    if self.width == 1:
        return self.assign_list[0].get_name_in_module(obj)

    padding_width = self.width - 1
    cell_name = self.assign_list[0].get_name_in_module(obj)
    padding_str = f"{padding_width!s}'b0"
    new_line_padding = (
        ""
        if (self.width * (len(cell_name) + 10) < 60)
        else "                    "
    )
    tmp_list = [
        "(",
        f"{{{padding_str}," f"{cell_name}[{0}]}}",
        f" {self.op_info}\n",
    ]
    for i in range(1, self.assign_list[0].width):
        tmp_list.append(
            f"{new_line_padding}{{{padding_str}," f"{cell_name}[{i}]}}"
        )
        tmp_list.append(f" {self.op_info}\n")
    tmp_list[-1] = ")"
    return "".join(tmp_list)


def vector_reduce(self: "OperatorNode", obj):
    """
    ("+", "-", "*", "&", "|", "^")
    """
    driver_len = len(self.assign_list)
    if driver_len * len(self.assign_list[0].get_name_in_module(obj)) < 80:
        padding_str = " "
    else:
        padding_str = "\n                    "
    tmp_list = ["("]
    for node in self.assign_list:
        tmp_list.append(f"{padding_str}{node.get_name_in_module(obj)}")
        tmp_list.append(f" {self.op_info}")
    tmp_list[-1] = ")"
    return "".join(tmp_list)


OP_TABLE = {
    "+": 0,
    "-": 1,
    "*": 2,
    "/": 3,
    "%": 4,
    "&": 5,
    "|": 6,
    "^": 7,
    "==": 8,
    "!=": 9,
    "<": 10,
    "<=": 11,
    ">": 12,
    ">=": 13,
    "&&": 14,
    "||": 15,
    "<<": 16,
    ">>": 17,
    ">>>": 18,
    "mon_op": 19,
    "reduce": 20,
    ",": 21,
    "repeat": 22,
    "sign_op": 23,
    "vector_reduce": 24,
    "slice": 25,
    "slice_step": 26,
    "bus_mux": 27,
    "bit_mux": 28,
}

OP_STR_TUPLE: tuple[str] = (
    "+",  #             0,
    "-",  #             1,
    "*",  #             2,
    "/",  #             3,
    "%",  #             4,
    "&",  #             5,
    "|",  #             6,
    "^",  #             7,
    "==",  #            8,
    "!=",  #            9,
    "<",  #             10,
    "<=",  #            11,
    ">",  #             12,
    ">=",  #            13,
    "&&",  #            14,
    "||",  #            15,
    "<<",  #            16,
    ">>",  #            17,
    ">>>",  #           18,
    "mon_op",  #        19,
    "reduce",  #        20,
    ",",  #             21,
    "repeat",  #        22,
    "sign_op",  #       23,
    "vector_reduce",  # 24,
    "slice",  #         25,
    "slice_step",  #    26,
    "bus_mux",  #       27,
    "bit_mux",  #       28,
)

OP_FUNC_TABLE: tuple[Callable[["OperatorNode", Any], str]] = (
    bin_op_gen,  # "+",                 # 0,
    bin_op_gen,  # "-",                 # 1,
    bin_op_gen,  # "*",                 # 2,
    bin_op_gen,  # "/",                 # 3,
    bin_op_gen,  # "%",                 # 4,
    bin_op_gen,  # "&",                 # 5,
    bin_op_gen,  # "|",                 # 6,
    bin_op_gen,  # "^",                 # 7,
    bin_op_gen,  # "==",                # 8,
    bin_op_gen,  # "!=",                # 9,
    bin_op_gen,  # "<",                 # 10,
    bin_op_gen,  # "<=",                # 11,
    bin_op_gen,  # ">",                 # 12,
    bin_op_gen,  # ">=",                # 13,
    bin_op_gen,  # "&&",                # 14,
    bin_op_gen,  # "||",                # 15,
    bin_op_gen,  # "<<",                # 16,
    bin_op_gen,  # ">>",                # 17,
    bin_op_gen,  # ">>>",               # 18,
    mon_op_gen,  # "mon_op",            # 19,
    cell_reduce,  # "reduce",           # 20,
    concatenate,  # ",",                # 21,
    repeat,  # "repeat",                # 22,
    sign_op,  # "sign_op",              # 23,
    vector_reduce,  # "vector_reduce",  # 24,
    slice_op_gen,  # "slice",           # 25,
    slice_step_gen,  # "slice_step",    # 26,
    bus_mux_gen,  # "bus_mux",          # 27,
    bit_mux_gen,  # "bit_mux",          # 28,
)


def get_max_width(node: "OperatorNode"):
    return max([operand.width for operand in node.assign_list])


def get_first_op_width(node: "OperatorNode"):
    return node.assign_list[0].width


def get_last_op_width(node: "OperatorNode"):
    return node.assign_list[1].width


def get_sum_width(node: "OperatorNode"):
    return sum([operand.width for operand in node.assign_list])


def get_1bit_width(node: "OperatorNode"):
    return 1


def get_mon_width(node: "OperatorNode"):
    if node.op_info == "~":
        return node.assign_list[0].width
    else:
        return 1


def get_reduce_cell_width(node: "OperatorNode"):
    tmp_width = node.assign_list[0].width
    if tmp_width > 0:
        return clog2(tmp_width)
    else:
        return 0


def get_repeat_width(node: "OperatorNode"):
    return node.op_info[0] * node.assign_list[0].width


def get_slice_width(node: "OperatorNode"):
    return abs(node.op_info[1] - node.op_info[2]) + 1


def get_slice_step_width(node: "OperatorNode"):
    return len(node.op_info[0])


def get_mux_width(node: "OperatorNode"):
    return node.op_info[1]


OP_WIDTH_TABLE: tuple[Callable[["OperatorNode"], int]] = (
    get_max_width,  # "+",              # 0,
    get_max_width,  # "-",              # 1,
    get_sum_width,  # "*",              # 2,
    get_first_op_width,  # "/",         # 3,
    get_last_op_width,  # "%",          # 4,
    get_max_width,  # "&",              # 5,
    get_max_width,  # "|",              # 6,
    get_max_width,  # "^",              # 7,
    get_1bit_width,  # "==",            # 8,
    get_1bit_width,  # "!=",            # 9,
    get_1bit_width,  # "<",             # 10,
    get_1bit_width,  # "<=",            # 11,
    get_1bit_width,  # ">",             # 12,
    get_1bit_width,  # ">=",            # 13,
    get_1bit_width,  # "&&",            # 14,
    get_1bit_width,  # "||",            # 15,
    get_first_op_width,  # "<<",        # 16,
    get_first_op_width,  # ">>",        # 17,
    get_first_op_width,  # ">>>",       # 18,
    get_mon_width,  # "mon_op",         # 19,
    get_reduce_cell_width,  # "reduce", # 20,
    get_sum_width,  # ",",              # 21,
    get_repeat_width,  # "repeat",      # 22,
    get_first_op_width,  # "sign_op",   # 23,
    get_max_width,  # "vector_reduce",  # 24,
    get_slice_width,  # "slice",        # 25,
    get_slice_step_width,  # "slice_step",# 26,
    get_mux_width,  # "bus_mux",          # 27,
    get_mux_width,  # "bit_mux",          # 28,
)


def no_op_check(self: "OperatorNode", obj):
    pass


def bin_op_check(self: "OperatorNode", obj):
    for node in self.assign_list:
        if self.signed != node.signed:
            WARNING(
                9,
                "found the mismatch of sign in operation: \n"
                f"{self.get_name_in_module(obj)}\n "
                f"operand: \n{node.get_name_in_module(obj)} \n "
                "is signed, which is different with other operands",
            )


def bit_wise_check(self: "OperatorNode", obj):
    if self.assign_list[0].width != self.assign_list[1].width:
        WARNING(
            5,
            "The widths of operands in bit wise operation:\n "
            f"{self.get_name_in_module(obj)}\n don't equal to "
            "each other, Please Check!",
        )
    for node in self.assign_list:
        if self.signed != node.signed:
            WARNING(
                9,
                "found the mismatch of sign in operation: \n"
                f"{self.get_name_in_module(obj)}\n "
                f"operand: \n{node.get_name_in_module(obj)} \n "
                "is signed, which is different with other operands",
            )


def slice_check(self: "OperatorNode", obj):
    max_idx = max(self.op_info[1], self.op_info[2])
    min_idx = min(self.op_info[1], self.op_info[2])
    if max_idx >= self.assign_list[0].width:
        raise IllegalIdxError(
            f"{obj.file_path}:"
            f"indexing the illegal bit [{max_idx}] in expression:\n"
            f"{self.get_name_in_module(obj)},\nwhich is out of range "
            f"of signal:[{self.assign_list[0].get_name_in_module(obj)}]"
            f" which only have {self.assign_list[0].width} bits.",
        )
    if min_idx < 0:
        raise IllegalIdxError(
            f"{obj.file_path}:"
            f"Slice bit position [{min_idx}] in expression:"
            f"[{self.get_name_in_module(obj)}] is negative"
        )


def bit_mux_check(self: "OperatorNode", obj):
    if 2 ** self.assign_list[1].width < self.assign_list[0].width:
        WARNING(
            6,
            "the width of the select signal:\n "
            f"{self.assign_list[1].get_name_in_module(obj)}\n"
            f"is {self.assign_list[1].width}, which may be"
            f"out of the range of the source signal: "
            f"[{self.assign_list[0].get_name_in_module(obj)}]",
        )


def shift_check(self: "OperatorNode", obj):
    if self.assign_list[1].signed:
        WARNING(
            99,
            "found a signed shift amount:\n"
            f"{self.assign_list[1].get_name_in_module(obj)}"
            "in operation:\n"
            f"{self.get_name_in_module(obj)}, "
            "which will be treated as a unsigned signal",
        )


OP_CHECK_TABLE: tuple[Callable[["OperatorNode", Any], None]] = (
    bin_op_check,  # "+",               # 0,
    bin_op_check,  # "-",               # 1,
    bin_op_check,  # "*",               # 2,
    bin_op_check,  # "/",               # 3,
    bin_op_check,  # "%",               # 4,
    bit_wise_check,  # "&",             # 5,
    bit_wise_check,  # "|",             # 6,
    bit_wise_check,  # "^",             # 7,
    bin_op_check,  # "==",              # 8,
    bin_op_check,  # "!=",              # 9,
    bin_op_check,  # "<",               # 10,
    bin_op_check,  # "<=",              # 11,
    bin_op_check,  # ">",               # 12,
    bin_op_check,  # ">=",              # 13,
    bin_op_check,  # "&&",              # 14,
    bin_op_check,  # "||",              # 15,
    shift_check,  # "<<",               # 16,
    shift_check,  # ">>",               # 17,
    shift_check,  # ">>>",              # 18,
    no_op_check,  # "mon_op",           # 19,
    no_op_check,  # "reduce",           # 20,
    no_op_check,  # ",",                # 21,
    no_op_check,  # "repeat",           # 22,
    no_op_check,  # "sign_op",          # 23,
    bin_op_check,  # "vector_reduce",   # 24,
    slice_check,  # "slice",            # 25,
    slice_check,  # "slice_step",       # 26,
    slice_check,  # "bus_mux",          # 27,
    bit_mux_check,  # "bit_mux",        # 28,
)


class OperatorNode(BaseNode):
    __slots__ = ("op_id", "op_info", "_name_cache")

    def __init__(self, op_type: str) -> None:
        super().__init__()
        self.node_type = NodeType.operator
        self.op_id: int = OP_TABLE[op_type]
        self.op_info: Sequence = ()
        self._name_cache: str = ""

    @property
    def op_type(self) -> str:
        return OP_STR_TUPLE[self.op_id]

    def width_gen(self) -> int:
        """
        位宽推断
        """

        return OP_WIDTH_TABLE[self.op_id](self)

    def width_sign_check(self, obj):
        OP_CHECK_TABLE[self.op_id](self, obj)

    def get_name_in_module(self, obj):
        """
        作为表达式中的右值,直接返回在模块中的名字;
        生成RTL时使用
        """

        if self._name_cache != "":
            return self._name_cache

        self._name_cache = OP_FUNC_TABLE[self.op_id](self, obj)
        return self._name_cache

    def width_sign_check_start(self, obj):
        if self.width_check_done:
            return
        self.width_check_done = True
        self.width_sign_check(obj)

        for node in self.assign_list:
            if type(node) is OperatorNode:
                node.width_sign_check_start(obj)

    def init_all_user_tmp_var(self, obj, input_scan_flag: bool = False):
        if not self.cell_init_completed:
            # 可能存在循环,根据Flag终止递归
            self.cell_init_completed = True
            for node in self.assign_list:
                node.init_all_user_tmp_var(obj, input_scan_flag)


class NumNode(BaseNode):
    __slots__ = ("value", "base", "name_cache", "min_width")

    def __init__(self) -> None:
        super().__init__()
        self.node_type = NodeType.number
        self.value: int = 0
        self.name_cache: Optional[str] = None
        self.min_width: int = 0
        """
            进制,打印时使用的默认进制, 对应Verilog中的进制符号
            'b' : Binary
            'd' : Decimal
            'h' : Hex
        """
        self.base: Literal["b", "h", "d"] = "d"  # 默认十进制

    def have_same_parent_module(self, other_module) -> bool:
        """
        判断node所在的module是否和其它module一致
        """
        return True

    def width_gen(self) -> int:
        if self.assign_list_empty:
            return self.min_width
        elif (
            tmp_width := self.assign_list[0].width
        ) > 0 and tmp_width >= self.min_width:
            return tmp_width
        else:
            return self.min_width

    def get_full_name_in_module(self) -> str:
        if self.name_cache is not None:
            return self.name_cache
        tmp_base = "X" if self.base == "h" else self.base
        if not self.signed or self.value >= 0:
            tmp_str = format(self.value, tmp_base)
        else:
            tmp_str = negative_singed_formatter(
                self.value, self.width, self.base
            )
        sign = ""
        sign_flag = ""
        if self.signed:
            sign_flag = "s"
            if self.value < 0:
                sign = "-"
        self.name_cache = (
            f"{sign}{self.width!s}'{sign_flag}{self.base}{tmp_str}"
        )
        return self.name_cache

    def get_name_in_module(self, obj):
        return self.get_full_name_in_module()

    def init_all_user_tmp_var(self, obj, input_scan_flag: bool = False):
        pass


@singleton
class ResetZero(NumNode):
    def __init__(self) -> None:
        super().__init__()
        self.base: str = ""
        self._width = 1
        self.value: str = "0"

    def get_full_name_in_module(self) -> str:
        return "'0"

    def is_singleton(self) -> bool:
        return True


_ResetZeroNode = ResetZero()

ZeroNode = deepcopy(ResetZero())


@singleton
class _UnknownNode(NumNode):
    def __init__(self) -> None:
        super().__init__()
        self.base: str = ""
        self._width = 1
        self.value: str = "x"

    def get_full_name_in_module(self) -> str:
        return "'x"

    def is_singleton(self) -> bool:
        return True


UnknownNode = _UnknownNode()


@singleton
class PosRst(NumNode):
    def __init__(self) -> None:
        super().__init__()
        self.base = "b"
        self._width = 1
        self.value = 1


@singleton
class NegRst(NumNode):
    def __init__(self) -> None:
        super().__init__()
        self.base = "b"
        self._width = 1
        self.value = 0


def RstEdge(pos: bool):
    return PosRst() if pos else NegRst()


def vector_equal_check(v1: ContainerNode, v2: ContainerNode) -> bool:
    """
    vector 只需要保证每个层级中的cell数量和类型相同
    """
    if len(v1._node_list) != len(v2._node_list):
        return False

    for i in range(len(v1._node_list)):
        member1 = v1._node_list[i]
        member2 = v2._node_list[i]
        if isinstance(member1, ContainerNode):
            if isinstance(member2, ContainerNode):
                if not vector_equal_check(member1, member2):
                    return False
            else:
                return False

    return True
