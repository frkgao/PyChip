"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from typing import ClassVar, Literal, Optional

from ..comm.types import Hierarchy
from .base_node import BaseNode, IOType


class Obj:
    __slots__ = (
        "obj_name",
        "module_name",
        "file_path",
        "hierarchy_in_design",
        "full_path_in_design",
        "son_obj_list",
        "internal_node_list",
        "io_list",
        "tmp_node_cnt",
        "tmp_obj_cnt",
        "obj_found_flag",
        "args_no",
        "module_no_list",
        "module_no",
        "default_clk",
        "default_rst",
        "_input_list",
        "_output_list",
        "_inout_list",
        "is_bbox",
        "parameter_list",
        "top_module",
        "is_wrapper",
        "print_enable",
    )

    _module_pool: ClassVar[dict[str, set[str]]] = {}

    def __init__(
        self,
        module_name: str,
        file_path: str,
        default_clk=None,
        default_rst=None,
    ):
        """
        输入:
            module_name: 模块名称,表示模块的类型
        """
        self.obj_name: str = ""
        self.module_name = module_name  # 模块类型
        self.file_path = file_path
        self.hierarchy_in_design: list = []  # 使用列表来储存层次
        self.full_path_in_design = []
        self.son_obj_list: list[Obj] = []  # 子模块列表
        self.internal_node_list: list[BaseNode] = []
        self.io_list: list[BaseNode] = []
        self.tmp_node_cnt = 0  # 记录本模块有多少个临时cell变量
        self.tmp_obj_cnt = 0  # 记录本模块有多少个临时module变量
        self.obj_found_flag = False  # 本模块是否被索引到

        self.args_no = 0  # 在args_list中的索引
        self.module_no_list: list[int] = []
        self.module_no: Optional[int] = None  # 生成module的编号

        self.default_clk = default_clk
        self.default_rst = default_rst
        self._input_list: Optional[list[BaseNode]] = None
        self._output_list: Optional[list[BaseNode]] = None
        self._inout_list: Optional[list[BaseNode]] = None

        self.is_bbox = False
        self.parameter_list: Optional[list] = None

        self.top_module: bool = False
        self.is_wrapper: bool = False

        self.print_enable: bool = False

    def set_obj_name(self, obj_name: str):
        """
        设置本模块的名字
        """
        self.obj_name = obj_name

    @property
    def get_full_path(self) -> list:
        """
        合成并返回本对象在设计中的层次
        """
        if self.full_path_in_design == []:
            self.full_path_in_design.extend(self.hierarchy_in_design)
            self.full_path_in_design.append(self.obj_name)

        return self.full_path_in_design

    def cell_node_list_append(self, node: BaseNode):
        """
        将node添加到obj中
        """

        if node.is_io():
            self.io_list.append(node)
        else:
            self.internal_node_list.append(node)

    @property
    def input_list(self):
        if self._input_list is None:
            self._input_list = []
            for node in self.io_list:
                if node.is_container():
                    self._input_list.extend(node.get_io_unit(IOType.Input))
                elif node.is_input():
                    self._input_list.append(node)
        return self._input_list

    @property
    def output_list(self):
        if self._output_list is None:
            self._output_list = []
            for node in self.io_list:
                if node.is_container():
                    self._output_list.extend(node.get_io_unit(IOType.Output))
                elif node.is_output():
                    self._output_list.append(node)
        return self._output_list

    @property
    def inout_list(self):
        if self._inout_list is None:
            self._inout_list = []
            for node in self.io_list:
                if node.is_container():
                    self._inout_list.extend(node.get_io_unit(IOType.InOut))
                elif node.is_inout():
                    self._inout_list.append(node)
        return self._inout_list

    def get_tmp_node_cnt(self) -> int:
        self.tmp_node_cnt += 1
        return self.tmp_node_cnt

    def get_tmp_obj_cnt(self):
        self.tmp_obj_cnt += 1
        return self.tmp_obj_cnt

    def _input_check(self, parent_module):
        """
        检查模块中所有Input是否符合要求
        """
        for node in self.input_list:
            node.cell_init_completed = False
            node.init_all_user_tmp_var(parent_module, True)

    def output_check(self):
        """
        检查模块中所有输出是否符合要求
         1. 必须有driver
        """
        pass

    def _scan_all_tmp_cell(self):
        """
        扫描本模块中所有临时变量,并将其加入obj中
        不扫描input
        """
        for node in self.output_list:
            node.init_all_user_tmp_var(self)

        for node in self.internal_node_list:
            node.init_all_user_tmp_var(self)

    def get_full_path_str(self, separator: str = ".") -> str:
        """
        以字符串形式打印对象在设计中的层次
        """
        return separator.join(self.get_full_path)

    def get_module_hierarchy(self) -> Hierarchy:
        """
        打印自身的以及所有子成员的层次
        """

        return Hierarchy(
            self.obj_name,
            self.get_module_name(),
            [son_obj.get_module_hierarchy() for son_obj in self.son_obj_list],
        )

    def gen_module_no(self) -> None:
        """
        获取同类模块生成顺序
        """
        if self.args_no in self.module_no_list:
            self.print_enable = False
            self.module_no = self.module_no_list.index(self.args_no)
        else:
            self.module_no_list.append(self.args_no)
            self.print_enable = True
            self.module_no = len(self.module_no_list) - 1

    def get_module_name(self) -> str:
        if self.module_no == 0:
            return self.module_name
        else:
            return self.module_name + str(self.module_no)

    def report_interface_connections(self) -> list[str]:
        # TODO, 重构! 返回dict结构并序列化到json中
        rpt_list = []
        place = self.get_full_path_str("/")
        if self.is_wrapper:
            # 遍历internal
            for node in self.internal_node_list:
                # 内部连接
                pair_node1 = node.assign_list[0]
                pair_node2 = node.assign_list[1]
                interface_name = "_".join(
                    (pair_node1.interface_name, str(pair_node1.sub_id))
                )
                rpt_list.append(
                    f"{place}: connect interfaces: {interface_name}\n"
                )
                rpt_list.append(
                    f"    source1:{pair_node1.get_full_name_in_module()} "
                    "from "
                    f"{pair_node1.get_parent_module().get_full_path_str('/')}\n"
                )
                rpt_list.append(
                    f"    source2:{pair_node2.get_full_name_in_module()} "
                    "from "
                    f"{pair_node2.get_parent_module().get_full_path_str('/')}\n"
                )

        for node in self.io_list:
            # 对所有module遍历interface
            if (
                node.is_container()
                and node.is_interface()
                and node.origin is not None
            ):
                origin_node = node.get_origin()
                interface_name = "_".join(
                    (origin_node.interface_name, str(origin_node.sub_id))
                )
                rpt_list.append(
                    f"{place}: unconnected interfaces: {interface_name}\n"
                )
                rpt_list.append(
                    f"    source:{origin_node.get_full_name_in_module()}\n"
                )

        for submodule in self.son_obj_list:
            rpt_list.extend(submodule.report_interface_connections())

        return rpt_list

    def get_io(
        self, io_type: Literal["i", "o", "io"]
    ) -> tuple[tuple[str, int]]:
        """get the list of io cell in a wrapper

        Args:
            io_type (Literal[&quot;i&quot;,&quot;o&quot;,&quot;io&quot;]):\
                  the io type

        Returns:
            Tuple[Tuple[port_name,width]]: \
                the tuple made up of the elements containing \
                    the names and width of each io port
        """
        io_list = []
        if io_type == "i":
            node_list = self.input_list
        elif io_type == "o":
            node_list = self.output_list
        elif io_type == "io":
            node_list = self.inout_list
        else:
            raise Exception(f"Illegal io_type {io_type}, must be [i, o, io]")

        for node in node_list:
            if node.is_container():
                io_list.extend(node.node_list)
            else:
                io_list.append(node)
        return tuple(
            map(lambda x: (x.get_full_name_in_module(), x.width), io_list)
        )

    def get_all_obj(self) -> list["Obj"]:
        all_obj = []
        stack = [self]
        while len(stack) > 0:
            stack_top = stack.pop()
            all_obj.append(stack_top)
            stack.extend(stack_top.son_obj_list)
        return all_obj
