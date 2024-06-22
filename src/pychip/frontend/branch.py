from copy import copy
from typing import Union

from pychip.backend.base_node import BranchTree
from pychip.backend.branch_node import BranchRoot
from pychip.frontend.base_cell import BaseCell, Cell


class Branch:
    def __init__(self, node: Union[BranchTree, BranchRoot]) -> None:
        self.__tree_node = node
        self._getitem_flag = False
        self._setitem_driver = None

    @property
    def __tree_node__(self):
        return self.__tree_node

    def __imatmul__(self, other):
        if self._getitem_flag:
            return self._setitem_driver, other
        else:
            raise TypeError("Illegal Operation")

    def copy(self):
        tmp_self = copy(self)
        tmp_self.__tree_node = copy(self.__tree_node__)
        return tmp_self


class ElseBranch(Branch):
    pass


def branch_expression(condition, expression: Union[BaseCell, Branch]):
    """
    1.接受Assign语句返回的值, assign返回一个元组,包含右值和左值
    2.也可能接受一个Branch实例, 其中包含嵌套条件的结果
    """
    if isinstance(expression, Branch):
        # 嵌套的分支树,没有表达式
        if expression.__tree_node__.is_fake_node():
            # 底层为包含Else/Elif的分支树
            # 直接将fake_node作为if节点
            new_node = expression.__tree_node__
            new_node.condition = condition
        else:
            raise ValueError(
                "Error! Branch_Ctrl() "
                "- the root of branch tree is not a fake node"
            )
    elif isinstance(expression, BaseCell):
        # 分支表达式产生的叶子节点
        new_node = BranchTree()
        new_node.condition = condition
        new_node.expression = expression.__node__
        new_node.leaf_node_list.append(expression.__node__)
    else:
        raise TypeError("Error! Illegal expression in a Branch")

    return new_node


class ElifBranch(Branch):
    def Else(self, expression: Union[BaseCell, Branch]):
        """
        Example ::

            C @=If(A == B)(
                    D + E
                ).Else(
                    F
                )
        """

        new_node = branch_expression(None, expression)
        new_node.branch_name = "else"

        self.__tree_node__.leaf_node_list.extend(new_node.leaf_node_list)

        self.__tree_node__.add_child(new_node)

        return ElseBranch(self.__tree_node__)  # Else 返回的实例中没有其它方法

    def Elif(self, condition: Cell):
        """
        Example::

            C @= If(A == B)(
                    D+E
                ).Elif(A < B)(
                    F
                )
        """

        def elif_expression(expression: Union[BaseCell, Branch]):
            """
            1.接受Assign语句返回的值, assign返回一个元组,包含右值和左值
            2.也可能接受一个Branch实例, 其中包含嵌套条件的结果。
            """

            new_node = branch_expression(condition.__node__, expression)
            new_node.branch_name = "else if"

            self.__tree_node__.leaf_node_list.extend(new_node.leaf_node_list)
            self.__tree_node__.add_child(new_node)
            return self

        return elif_expression
