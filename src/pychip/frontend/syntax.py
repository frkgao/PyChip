"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from typing import Iterable, Optional, Tuple, Union

from pychip.backend.branch import Branch, BranchTree
from pychip.backend.node import OperatorNode
from pychip.comm.log import ADD_DEBUG
from pychip.frontend.base_cell import BaseCell, Cell, RealCell, comm_op_wrapper, reduce_op
from pychip.frontend.case import CaseTree, Is
from pychip.frontend.cell import Num
from pychip.frontend.interface import Interface

__all__ = []


class ElseBranch(Branch):
    pass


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

        self._tree_node.leaf_node_list.extend(new_node.leaf_node_list)

        self._tree_node.add_child(new_node)

        return ElseBranch(self._tree_node)  # Else 返回的实例中没有其它方法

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

            self._tree_node.leaf_node_list.extend(new_node.leaf_node_list)
            self._tree_node.add_child(new_node)
            return self

        return elif_expression


class BranchRoot(BranchTree):
    @property
    def have_default_branch(self):
        if type(self.last_child) is CaseTree:
            return self.last_child.last_child.is_default
        elif isinstance(self.last_child, BranchTree):
            return self.last_child.branch_name == "else"

    def add_default_branch(self, default):
        self.add_new_branch(default)

    def add_new_branch(self, new_branch):
        if type(self.last_child) is CaseTree:
            new_default = Is(None)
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
        if type(self.first_child) is CaseTree:
            new_branch = BranchTree()
            new_branch.branch_name = "else"
            new_branch.add_child(self.first_child)
            self.first_child = new_branch
            super(BranchTree, self).insert_node_to_head(node)
        else:
            super().insert_node_to_head(node)


def branch_expression(condition, expression: Union[BaseCell, Branch]):
    """
    1.接受Assign语句返回的值, assign返回一个元组,包含右值和左值
    2.也可能接受一个Branch实例, 其中包含嵌套条件的结果
    """
    if isinstance(expression, Branch):
        # 嵌套的分支树，没有表达式
        if expression._tree_node.is_fake_node():
            # 底层为包含Else/Elif的分支树
            # 直接将fake_node作为if节点
            new_node = expression._tree_node
            new_node.condition = condition
        else:
            raise ValueError("Error! Branch_Ctrl() - the root of branch tree is not a fake node")
    elif isinstance(expression, BaseCell):
        # 分支表达式产生的叶子节点
        new_node = BranchTree()
        new_node.condition = condition
        new_node.expression = expression.__node__
        new_node.leaf_node_list.append(expression.__node__)
    else:
        raise TypeError("Error! Illegal expression in a Branch")

    return new_node


def If(condition: Cell):
    """Branch control Expression corresponding to expression of if/else in HDL

    Args:
       - condition (Cell): The condition in Control

    Returns:
        callable: The function receive the expression in this branch condition

    Example::

        C @= If(A == B)(
                If(C > D)(
                    D+E
                ).Elif(C == D)(
                    E*2
                ).Else(
                    F
                )
            ).Else(
                G
            )
    """

    def if_expression(expression: Union[BaseCell, Branch]):
        """the expression value in Branch control expression

        Args:
            - expression (BaseCell|Branch):
            A signal assigned to target cell in the condition of If() or
            Another Branch expression
        """

        new_node = branch_expression(condition.__node__, expression)
        new_node.branch_name = "if"

        new_root = BranchRoot()
        new_root.add_child(new_node)
        new_root.leaf_node_list.extend(new_node.leaf_node_list)

        return ElifBranch(new_root)

    return if_expression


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

    def get_expression(*T: Iterable[Is]):
        default_case = None
        for case_node in T:
            if case_node.is_default:
                default_case = case_node
            else:
                if case_node.condition.is_number():
                    case_node.condition.assign_list = (case_branch.condition,)
                case_branch.add_child(case_node)
            top_branch._tree_node.leaf_node_list.extend(case_node.leaf_node_list)
        if default_case is not None:
            case_branch.add_child(default_case)

        return top_branch

    return get_expression


def concat(*args: Tuple[Cell]) -> Cell:
    """concatenate one or more cells into a bus

    Args::

        args: cells need to be concatenated

    Example::

        concat(a,b,c) -> {a,b,c}  # in verilog
    """

    tmp_op_cell = Cell(OperatorNode(","))
    tmp_op_cell.__node__.assign_list = []
    tmp_op_cell.__node__.op_info = "concat"

    for cell in args:
        if isinstance(cell, Cell):
            tmp_op_cell.__node__.assign_list.append(cell.__node__)
        else:
            raise TypeError("Function concat(): args must be Cell")

    return tmp_op_cell


def repeat(cell: Cell, n: int) -> Cell:
    """repeat a cell for n times

    Args:

       - cell: the cell that need to be repeated
       - n(int): times of repeating the cell

    Example::

        a = wire(2) -> logic[1:0] a  # in verilog
        repeat(a,2) -> {2{a}}        # in verilog

        repeat(Bin(2,4),2) -> {2{4'b10}} # in verilog

    """

    tmp_op_cell = Cell(OperatorNode("repeat"))
    tmp_op_cell.__node__.assign_list = (cell.__node__,)
    tmp_op_cell.__node__.op_info = (int(n),)
    return tmp_op_cell


def signed(cell: RealCell):
    """transform the cell into the singed format, equal to the $signed() in verilog

    Args:
        cell (RealCell): the signal transformed
    """

    tmp_op_cell = Cell(OperatorNode("sign_op"))
    tmp_op_cell.__node__.assign_list = (cell.__node__,)
    tmp_op_cell.__node__.op_info = (True,)
    tmp_op_cell.__node__.signed = True
    return tmp_op_cell


def unsigned(cell: RealCell):
    """transform the cell into the unsigned format, equal to the $unsigned() in verilog

    Args:
        cell (RealCell): the signal transformed
    """
    tmp_op_cell = Cell(OperatorNode("sign_op"))
    tmp_op_cell.__node__.assign_list = (cell.__node__,)
    tmp_op_cell.__node__.op_info = (False,)
    tmp_op_cell.__node__.signed = False
    return tmp_op_cell


def Dec(num: int, width: Optional[int] = None, signed: Optional[bool] = None) -> Num:
    """Get the hardware representation of a number in Decimal format

    Args:
        - num (int): The num you want expression in hardware
        - width (Optional[int], optional):

            The width of the number.

            Default: None, it will be inferred automatically

        - signed (Optional[bool], optional):

            True: use the signed number representation;
            False: use the unsigned number representation;
            Default: None, it will be inferred automatically according to whether the num is less than 0

    Returns:
        (Num): The Hardware Number Representation in PyChip

    Example:::

        Dec(1)  -> 1'd1  # in verilog
        Dec(10) -> 4'd10 # in verilog
    """

    return Num(num, width, signed, "d")


def Bin(num: int, width: Optional[int] = None, signed: Optional[bool] = None):
    """Get the hardware representation of a number in Binary format

    Args:
        - num (int): The num you want expression in hardware
        - width (Optional[int], optional):

            The width of the number.

            Default: None, it will be inferred automatically

        - signed (Optional[bool], optional):

            True: use the signed number representation;
            False: use the unsigned number representation;
            Default: None, it will be inferred automatically according to whether the num is less than 0

    Returns:
        (Num): The Hardware Number Representation in PyChip

    Example:::

        Bin(0)  -> 1'b0    # in verilog
        Bin(10) -> 4'b1010 # in verilog
    """

    return Num(num, width, signed, "b")


def Hex(num: int, width: Optional[int] = None, signed: Optional[bool] = None):
    """Get the hardware representation of a number in Hexadecimal format

    Args:
        - num (int): The num you want expression in hardware
        - width (Optional[int], optional):

            The width of the number.

            Default: None, it will be inferred automatically

        - signed (Optional[bool], optional):

            True: use the signed number representation;
            False: use the unsigned number representation;
            Default: None, it will be inferred automatically according to whether the num is less than 0

    Returns:
        (Num): The Hardware Number Representation in PyChip

    Example:::

        Hex(0)  -> 1'h0     # in verilog
        Hex(16) -> 5'h10000 # in verilog
    """

    return Num(num, width, signed, "h")


def connect(if_1: Interface, if_2: Interface):
    """
    连接两个模块的接口，自动判断方向, 并连接。
    只有在两个Interface中名称完全相同的信号才能自动连接
    """
    l1 = if_1.__node__.node_list.copy()
    l2 = if_2.__node__.node_list.copy()

    for i in range(len(l1)):
        if l1[i].is_input() and (l1[i].assign_list is not None or l1[i].branch_driver is not None):
            # l1是input并且已经存在driver了，直接跳过
            ADD_DEBUG(2, if_1, if_2, l1[i], True)
            continue

        n1_name = l1[i].get_name_in_container(if_1.__node__)

        for j in range(len(l2)):
            if n1_name == l2[j].get_name_in_container(if_2.__node__):
                n2 = l2.pop(j)
                if l1[i].is_input() and n2.is_output():
                    l1[i].assign_list = (n2,)
                elif l1[i].is_output and n2.is_input():
                    if n2.assign_list is not None:
                        ADD_DEBUG(2, if_1, if_2, n2, False)
                    else:
                        n2.assign_list = (l1[i],)

                break


def AND(a: Cell, b: Cell) -> Cell:
    """Logical AND operation

    Args:
        a (Cell): the first operand for logical AND
        b (Cell): the second operand for logical AND
    """
    return comm_op_wrapper(a, b, "&&")


def OR(a: Cell, b: Cell) -> Cell:
    """Logical OR operation

    Args:
        a (Cell): the first operand for logical OR
        b (Cell): the second operand for logical OR
    """
    return comm_op_wrapper(a, b, "||")


def NOT(a: Cell) -> Cell:
    """Logical NOT operation

    Args:
        a (Cell): the operand for inverter
    """
    return reduce_op(a, "!")


def Any(*exprs:Iterable[Cell]):
    """Logical OR for expressions

    Args:
        exprs (Iterable[Cell]): expressions
    """
    tmp_op_cell = Cell(OperatorNode("||"))
    tmp_op_cell.__node__.op_info = "||"
    tmp_op_cell.__node__.assign_list = []
    for cell in exprs:
        tmp_op_cell.__node__.assign_list.append(cell.__node__)
    return tmp_op_cell

def All(*exprs:Iterable[Cell]):
    """Logical AND for expressions

    Args:
        exprs (Iterable[Cell]): expressions
    """
    tmp_op_cell = Cell(OperatorNode("&&"))
    tmp_op_cell.__node__.op_info = "&&"
    tmp_op_cell.__node__.assign_list = []
    for cell in exprs:
        tmp_op_cell.__node__.assign_list.append(cell.__node__)
    return tmp_op_cell
