"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from typing import Union

from pychip.backend.branch import Branch, BranchTree
from pychip.comm.comm import PRINT_TAG_NUM
from pychip.frontend.base_cell import BaseCell, DefaultZero, RealCell
from pychip.frontend.cell import Num


class Is(BranchTree):
    def __init__(self, cond: Union[Num, RealCell]) -> None:
        """used in Case expression

        Args:
           - cond (Num|RealCell): the condition matching the signal in Case()

        """

        super().__init__()
        if cond is None:
            self.condition = None
        elif not (isinstance(cond, (RealCell, Num)) or cond is DefaultZero()):
            raise TypeError("Case list must be Num or RealCell")
        else:
            self.condition = cond.__node__

        self.expression = None

    def __eq__(self, __o: BaseCell) -> bool:
        self.expression = __o.__node__
        self.leaf_node_list.append(__o.__node__)
        return self

    def __call__(self, expression: Union[Branch, BaseCell]):
        if isinstance(expression, Branch):
            self.copy(expression._tree_node)
            self.leaf_node_list.extend(expression._tree_node.leaf_node_list)
        elif isinstance(expression, BaseCell):
            self.expression = expression.__node__
            self.leaf_node_list.append(expression.__node__)
        else:
            raise ValueError("Wrong type of expression in Case statement")

        return self

    @property
    def is_default(self)->bool:
        return self.condition is None

    def get_right_expression(self, obj, load, tree_level, assign_str):
        """
        case(xxx)
            condition : expression
            default   : xxxx
        """
        tap_str = " " * PRINT_TAG_NUM() * tree_level
        case_list = [tap_str]
        cond_str = "default : begin\n" if self.is_default else f"{self.condition.get_name_in_module(obj)}: begin\n"
        case_list.append(cond_str)

        if self.expression is None and self.first_child is not None:
            case_list.extend(
                self.first_child.get_right_expression(
                    obj, load, tree_level + 1, assign_str
                )
            )
        else:
            # 右值为表达式
            case_list.append(tree_level + 1)
        case_list.append(tap_str)
        case_list.append("end\n")
        return case_list


class DefaultMeta(type):
    def __eq__(self, cell: BaseCell):
        default = Is(None)
        default.expression = cell.__node__
        default.leaf_node_list.append(cell.__node__)
        return default


class Default(Is, metaclass=DefaultMeta):
    def __init__(self, expression: BaseCell) -> None:
        super().__init__(None)
        self.expression = expression.__node__
        self.leaf_node_list.append(expression.__node__)


class CaseTree(BranchTree):
    def get_right_expression(self, obj, load, tree_level, assign_str):
        """
        case()
            ...
        endcase
        """
        case_list = []
        tap_str = " " * PRINT_TAG_NUM() * tree_level
        case_head = f"{tap_str}case({self.condition.get_name_in_module(obj)})\n"
        case_list.append(case_head)
        tmp_case = self.first_child
        while tmp_case is not None:
            case_list.extend(
                tmp_case.get_right_expression(obj, load, tree_level + 1, assign_str)
            )
            tmp_case = tmp_case.next_sibling
        case_end = f"{tap_str}endcase\n"
        case_list.append(case_end)
        return case_list
