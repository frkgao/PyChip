"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

__all__ = []

from typing import Optional, Union

from pychip.backend.branch_node import BranchRoot, CaseTree, IsTree
from pychip.frontend.base_cell import BaseCell, Cell
from pychip.frontend.branch import Branch
from pychip.frontend.cell import ZERO, Num, RealCell


class Is(Branch):
    def __init__(self, cond: Union[Num, RealCell]) -> None:
        """used in Case expression

        Args:
           - cond (Num|RealCell): \
            the condition matching the signal in Case expression
        """
        super().__init__(IsTree(cond.__node__))

    def __eq__(self, other: BaseCell) -> "Is":
        tree_node = self.__tree_node__
        tree_node.expression = other.__node__
        tree_node.leaf_node_list.append(other.__node__)
        return self

    def __call__(self, expression: Union[Branch, BaseCell]):
        tree_node = self.__tree_node__
        if isinstance(expression, Branch):
            tree_node.copy(expression.__tree_node__)
            tree_node.leaf_node_list.extend(
                expression.__tree_node__.leaf_node_list
            )
        elif isinstance(expression, BaseCell):
            tree_node.expression = expression.__node__
            tree_node.leaf_node_list.append(expression.__node__)
        else:
            raise ValueError("Wrong type of expression in Case statement")
        return self


class Default(Is):
    def __init__(self, expression: Union[Branch, BaseCell]) -> None:
        super().__init__(ZERO)
        tree_node = self.__tree_node__
        tree_node.condition = None  # 强制换为default case
        if isinstance(expression, Branch):
            tree_node.copy(expression.__tree_node__)
            tree_node.leaf_node_list.extend(
                expression.__tree_node__.leaf_node_list
            )
        elif isinstance(expression, BaseCell):
            tree_node.expression = expression.__node__
            tree_node.leaf_node_list.append(expression.__node__)
        else:
            raise ValueError("Wrong type of expression in Default statement")


def Case(C: Cell):
    """Case expression in Pychip:

    Params -

    - C (Cell): the hardware signal you want match

    Example::

        sigXXX @= Case(sigMatch)(
                    Is(Bin(0)) == sigA,
                    Is(Bin(1)) == sigB,
                    Is(Dec(2))(
                        If(sigC >0)(
                            SigD
                        ).Else(
                            SigE
                        )
                    ),
                    default = Bin(0)
        )
    """
    top_branch = Branch(BranchRoot())
    case_branch = CaseTree()
    case_branch.condition = C.__node__
    top_branch.__tree_node__.add_child(case_branch)

    def get_expression(
        *case_items: Is, default: Optional[Union[Branch, BaseCell]] = None
    ) -> Branch:
        """Case item"""
        for case_node in case_items:
            tree_node = case_node.__tree_node__
            if tree_node.condition.is_number():
                tree_node.condition.assign_list = (case_branch.condition,)
            case_branch.add_child(tree_node)
            top_branch.__tree_node__.leaf_node_list.extend(
                tree_node.leaf_node_list
            )
        if default is not None:
            default_node = Default(default).__tree_node__
            case_branch.add_child(default_node)
            top_branch.__tree_node__.leaf_node_list.extend(
                default_node.leaf_node_list
            )

        return top_branch

    return get_expression
