"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""



__all__ = []

from typing import Union

from pychip.backend.branch_node import BranchRoot, CaseTree, IsTree
from pychip.frontend.base_cell import BaseCell, Cell
from pychip.frontend.branch import Branch
from pychip.frontend.cell import DefaultZero, Num, RealCell


class Is(Branch):
    def __init__(self,cond: Union[Num, RealCell]) -> None:
        """used in Case expression

        Args:
           - cond (Num|RealCell): the condition matching the signal in Case expression
        """
        super().__init__(IsTree(cond.__node__))

    def __eq__(self, other: BaseCell) -> bool:
        tree_node = self._tree_node
        tree_node.expression = other.__node__
        tree_node.leaf_node_list.append(other.__node__)
        return self

    def __call__(self, expression: Union[Branch, BaseCell]):
        tree_node = self._tree_node
        if isinstance(expression, Branch):
            tree_node.copy(expression._tree_node)
            tree_node.leaf_node_list.extend(expression._tree_node.leaf_node_list)
        elif isinstance(expression, BaseCell):
            tree_node.expression = expression.__node__
            tree_node.leaf_node_list.append(expression.__node__)
        else:
            raise ValueError("Wrong type of expression in Case statement")
        return self


class DefaultMeta(type):
    def __eq__(self, expression: BaseCell):
        default = Default(expression)
        return default


class Default(Is, metaclass=DefaultMeta):
    def __init__(self, expression: Union[Branch, BaseCell]) -> None:
        super().__init__(DefaultZero())
        tree_node = self._tree_node
        tree_node.condition = None  # 强制换为default case
        if isinstance(expression,Branch):
            tree_node.copy(expression._tree_node)
            tree_node.leaf_node_list.extend(expression._tree_node.leaf_node_list)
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
                    Default(Bin(0))
        )
    """
    top_branch = Branch(BranchRoot())
    case_branch = CaseTree()
    case_branch.condition = C.__node__
    top_branch._tree_node.add_child(case_branch)

    def get_expression(*T: Is) -> Branch:
        """Case item
        """
        default_case = None
        for case_node in T:
            tree_node = case_node._tree_node
            if tree_node.is_default:
                default_case = tree_node
            else:
                if tree_node.condition.is_number():
                    tree_node.condition.assign_list = (case_branch.condition,)
                case_branch.add_child(tree_node)
            top_branch._tree_node.leaf_node_list.extend(tree_node.leaf_node_list)
        if default_case is not None:
            case_branch.add_child(default_case)

        return top_branch

    return get_expression




