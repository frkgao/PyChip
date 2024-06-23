"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from abc import abstractmethod
from collections.abc import Iterable, Sequence
from copy import copy
from enum import Enum
from typing import Any, Optional, Union

from pychip.backend.tree import Tree
from pychip.comm.comm import PRINT_TAG_NUM, remove_brackets

__all__ = []


class NodeType(Enum):
    null = 10_000_000
    wire = 0
    reg = 1
    container = 2
    operator = 3
    memory = 4
    number = 5


class IOType(Enum):
    Null = 0
    Input = 1
    Output = 2
    InOut = 3


class BaseNode:
    __slots__ = (
        "node_type",
        "assign_list",
        "signed",
        "_width",
        "cell_init_completed",
        "width_check_done",
        "width_gen_done",
        "loaders",
    )

    def __init__(self) -> None:
        self.node_type: NodeType = NodeType.null
        self.assign_list: Sequence[BaseNode] = ()
        # node width
        self.signed: bool = False
        self._width: Optional[int] = None
        # used by cell nodes and operator node to prevent cycling init
        self.cell_init_completed: bool = False
        self.width_check_done: bool = False
        self.width_gen_done: bool = False
        self.loaders: list[Union[BaseNode, BranchTree]] = []

    @property
    def is_tmp_cell(self) -> bool:
        return False

    @property
    def get_node_type_idx(self) -> int:
        return self.node_type.value

    @property
    def node_list(self) -> Iterable:
        return ()

    def get_parent_module(self) -> Any:
        return

    def have_same_parent_module(self, obj) -> bool:
        return True

    def is_container(self) -> bool:
        return self.node_type == NodeType.container

    def is_operator(self) -> bool:
        return self.node_type == NodeType.operator

    def is_number(self) -> bool:
        return self.node_type == NodeType.number

    def is_wire(self) -> bool:
        return self.node_type == NodeType.wire

    def is_reg(self) -> bool:
        return self.node_type == NodeType.reg

    def is_reg_init(self) -> bool:
        return False

    def is_memory(self) -> bool:
        return self.node_type == NodeType.memory

    def is_vector(self) -> bool:
        return False

    def is_input(self) -> bool:
        return False

    def is_output(self) -> bool:
        return False

    def is_inout(self) -> bool:
        return False

    def is_io(self) -> bool:
        return self.is_input() or self.is_output() or self.is_inout()

    def is_singleton(self) -> bool:
        return False

    def is_interface(self) -> bool:
        return False

    @abstractmethod
    def init_all_user_tmp_var(self, obj, input_scan_flag: bool = False):
        pass

    def get_full_name_in_module(self) -> str:
        return "Error "

    def get_name_in_module(self, obj) -> str:
        return "Error "

    @abstractmethod
    def width_gen(self) -> int:
        pass

    @property
    def width(self) -> int:
        if self._width is not None:
            # 位宽已确定
            return self._width
        else:
            if self.width_gen_done:
                # 出现循环,复用usr_cell scan的遍历标志
                return 0
            self.width_gen_done = True
            self._width = self.width_gen()
            if self._width is None:
                raise TypeError("Width gen Error")
            return self._width

    def width_check_start(self, obj):
        pass

    def get_type_str(self) -> str:
        if self.is_wire():
            return "Wire"
        elif self.is_reg_init():
            return "RegInit"
        else:
            return "Reg"

    @property
    def assign_list_empty(self) -> bool:
        return len(self.assign_list) == 0


class BranchTree(Tree):
    def __init__(self) -> None:
        super().__init__()

        self.condition: Optional[BaseNode] = None
        self.expression: Optional[BaseNode] = (
            None  # 只有在叶子节点上为表达式,其它节点上为空值
        )
        self.branch_name: Optional[str] = None
        self._width = None  # 表达式的位宽,由所有expression中的最大值确定
        # self.cycle_scan_flag= False    # 位宽遍历时,可能出现循环引用
        self.op_tmp_node_flag = True
        self.cell_init_completed = False
        self.leaf_node_list = []  # 获取树底部节点的cell节点,最终做类型判断

    def is_fake_node(self):
        """
        由Elif或Else创建的fake节点, 特点是不存在表达式
        """
        return self.condition is None

    def init_all_user_tmp_var(self, obj, input_scan_flag: bool = False):
        if self.cell_init_completed:
            return

        self.cell_init_completed = True

        if self.condition is not None:
            self.condition.init_all_user_tmp_var(obj, input_scan_flag)

        if self.expression is not None:
            self.expression.init_all_user_tmp_var(obj, input_scan_flag)

        if self.first_child is not None:
            self.first_child.init_all_user_tmp_var(obj, input_scan_flag)

        if self.next_sibling is not None:
            self.next_sibling.init_all_user_tmp_var(obj, input_scan_flag)

    def get_parent_module(self):
        return None

    def insert_node_to_head(self, node):
        self.branch_name = "else if"
        super().insert_node_to_head(node)

    def add_default_branch(self, expression):
        # TODO
        pass

    def get_right_expression(
        self, obj, load, tree_level: int, assign_str: str
    ) -> list[Union[str, int]]:
        # 深度优先遍历

        # 先遍历自身及子节点的树节点
        tap_str = " " * PRINT_TAG_NUM

        # 合成分支条件语句
        if self.branch_name is None:
            raise Exception("The BranchTree object must set a branch_name!")

        if self.condition is not None:
            self.condition.width_check_start(obj)
            cond = remove_brackets(self.condition.get_name_in_module(obj))
            cond_str = self.branch_name + " (" + cond + ") begin\n"
        else:
            # else branch or root node
            cond_str = self.branch_name + " begin\n"

        branch_str_list = [tap_str * tree_level, cond_str]

        if self.is_leaf():
            # 叶子节点,打印表达式
            branch_str_list.append(tree_level + 1)
        elif self.expression is None:
            # 不是叶子节点,递归的遍历所有子节点
            branch_str_list.extend(
                self.first_child.get_right_expression(
                    obj, load, tree_level + 1, assign_str
                )
            )
        branch_str_list.append(tap_str * tree_level)
        branch_str_list.append("end\n")
        # 启动兄弟节点的遍历
        if self.next_sibling is not None:
            branch_str_list.extend(
                self.next_sibling.get_right_expression(
                    obj, load, tree_level, assign_str
                )
            )

        return branch_str_list

    def replicate(self):
        tmp_copy = copy(self)
        tmp_copy.leaf_node_list = copy(self.leaf_node_list)
        return tmp_copy
