"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from typing import Optional

from pychip.backend.base_node import BaseNode, BranchTree
from pychip.comm.comm import PRINT_TAG_NUM


class CaseTree(BranchTree):
    def get_right_expression(self, obj, load, tree_level, assign_str):
        """
        case()
            ...
        endcase
        """
        case_list = []
        tap_str = " " * PRINT_TAG_NUM * tree_level
        case_head = f"{tap_str}case({self.condition.get_name_in_module(obj)})\n"
        case_list.append(case_head)
        tmp_case = self.first_child
        while tmp_case is not None:
            case_list.extend(
                tmp_case.get_right_expression(
                    obj, load, tree_level + 1, assign_str
                )
            )
            tmp_case = tmp_case.next_sibling
        case_end = f"{tap_str}endcase\n"
        case_list.append(case_end)
        return case_list


class IsTree(BranchTree):
    def __init__(self, cond_node: Optional[BaseNode]) -> None:
        super().__init__()
        if cond_node is None:
            self.condition = None
        elif cond_node.is_number() or not cond_node.is_operator():
            self.condition = cond_node
        else:
            raise TypeError("Case list must be Num or RealCell")

        self.expression = None

    @property
    def is_default(self) -> bool:
        return self.condition is None

    def get_right_expression(self, obj, load, tree_level, assign_str):
        """
        case(xxx)
            condition : expression
            default   : xxxx
        """
        tap_str = " " * PRINT_TAG_NUM * tree_level
        case_list = [tap_str]
        cond_str = (
            "default : begin\n"
            if self.is_default
            else f"{self.condition.get_name_in_module(obj)}: begin\n"
        )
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


class BranchRoot(BranchTree):
    @property
    def have_default_branch(self):
        if isinstance(self.first_child, CaseTree):
            return self.last_child.last_child.is_default
        elif isinstance(self.last_child, BranchTree):
            return self.last_child.branch_name == "else"

    def add_default_branch(self, default):
        self.add_new_branch(default)

    def add_new_branch(self, new_branch):
        if isinstance(self.first_child, CaseTree):
            new_default = IsTree(None)
            if isinstance(new_branch, BranchTree):
                new_default.add_child(new_branch)
            else:
                new_default.expression = new_branch
            self.last_child.add_child(new_default)
        elif isinstance(self.last_child, BranchTree):
            if isinstance(new_branch, BranchTree):
                new_branch.branch_name = "else if"
                self.add_child(new_branch)
            else:
                new_node = BranchTree()
                new_node.expression = new_branch
                new_node.branch_name = "else"
                self.add_child(new_node)

    def insert_node_to_head(self, node):
        if isinstance(self.first_child, CaseTree):
            new_branch = BranchTree()
            new_branch.branch_name = "else"
            new_branch.add_child(self.first_child)
            self.first_child = new_branch
            super(BranchTree, self).insert_node_to_head(node)
        else:
            super().insert_node_to_head(node)
