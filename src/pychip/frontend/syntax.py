"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from collections.abc import Iterable
from typing import Optional, Union

from ..backend.branch_node import BranchRoot
from ..backend.node import OperatorNode
from .base_cell import BaseCell, Cell, comm_op_wrapper, mon_op
from .branch import Branch, ElifBranch, branch_expression
from .bundle import Bundle
from .cell import Num, RealCell


def If(condition: Cell):
    """Branch control Expression corresponding to expression of if/else in HDL

    Args::

        - condition (Cell): The condition in Control

    Returns::

        Callable: The function receive the expression in this branch condition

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

        Args::

            - expression (BaseCell|Branch): A signal assigned to target \
                cell in the condition of If() or Another Branch expression
        """

        new_node = branch_expression(condition.__node__, expression)
        new_node.branch_name = "if"

        new_root = BranchRoot()
        new_root.add_child(new_node)
        new_root.leaf_node_list.extend(new_node.leaf_node_list)

        return ElifBranch(new_root)

    return if_expression


def concat(*args: Cell) -> Cell:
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


def repeat(n: int, cell: Cell) -> Cell:
    """repeat a cell for n times

    Args::

        - n(int): times of repeating the cell

        - cell(Cell): the cell that need to be repeated

    Example::

        a = wire(2) -> logic[1:0] a  # in verilog
        repeat(2,a) -> {2{a}}        # in verilog

        repeat(2,Bin(2,4)) -> {2{4'b10}} # in verilog

    """

    tmp_op_cell = Cell(OperatorNode("repeat"))
    tmp_op_cell.__node__.assign_list = (cell.__node__,)
    tmp_op_cell.__node__.op_info = (int(n),)
    return tmp_op_cell


def signed(cell: RealCell) -> Cell:
    """transform the cell into the singed format, \
        equal to the `$signed()` in verilog

    Args::

        cell (RealCell): the signal should be transformed
    """

    tmp_op_cell = Cell(OperatorNode("sign_op"))
    tmp_op_cell.__node__.assign_list = (cell.__node__,)
    tmp_op_cell.__node__.op_info = (True,)
    tmp_op_cell.__node__.signed = True
    return tmp_op_cell


def unsigned(cell: RealCell) -> Cell:
    """transform the cell into the unsigned format, \
        equal to the `$unsigned()` in verilog

    Args::

        cell (RealCell): the signal should be transformed
    """
    tmp_op_cell = Cell(OperatorNode("sign_op"))
    tmp_op_cell.__node__.assign_list = (cell.__node__,)
    tmp_op_cell.__node__.op_info = (False,)
    tmp_op_cell.__node__.signed = False
    return tmp_op_cell


def Dec(
    num: int, width: Optional[int] = None, signed: Optional[bool] = None
) -> Num:
    """Get the hardware representation of a number in Decimal format

    Args::

        - num (int): The num you want expression in hardware
        - width (Optional[int], optional):

            The width of the number.

            Default: None, it will be inferred automatically

        - signed (Optional[bool], optional):

            True: use the signed number representation;
            False: use the unsigned number representation;
            Default: None, it will be inferred automatically \
according to whether the num is less than 0

    Returns:

        (Num): The Hardware Number Representation in PyChip

    Example:::

        Dec(1)  -> 1'd1  # in verilog
        Dec(10) -> 4'd10 # in verilog
    """

    return Num(num, width, signed, "d")


def Bin(
    num: int, width: Optional[int] = None, signed: Optional[bool] = None
) -> Num:
    """Get the hardware representation of a number in Binary format

    Args::

        - num (int): The num you want expression in hardware
        - width (Optional[int], optional):

            The width of the number.

            Default: None, it will be inferred automatically

        - signed (Optional[bool], optional):

            True: use the signed number representation;
            False: use the unsigned number representation;
            Default: None, it will be inferred automatically \
according to whether the num is less than 0

    Returns:

        (Num): The Hardware Number Representation in PyChip

    Example:::

        Bin(0)  -> 1'b0    # in verilog
        Bin(10) -> 4'b1010 # in verilog
    """

    return Num(num, width, signed, "b")


def Hex(
    num: int, width: Optional[int] = None, signed: Optional[bool] = None
) -> Num:
    """Get the hardware representation of a number in Hexadecimal format

    Args::

        - num (int): The num you want expression in hardware
        - width (Optional[int], optional):

            The width of the number.

            Default: None, it will be inferred automatically

        - signed (Optional[bool], optional):

            True: use the signed number representation;
            False: use the unsigned number representation;
            Default: None, it will be inferred automatically \
according to whether the num is less than 0

    Returns:

        (Num): The Hardware Number Representation in PyChip

    Example:::

        Hex(0)  -> 1'h0     # in verilog
        Hex(16) -> 5'h10000 # in verilog
    """

    return Num(num, width, signed, "h")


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
    return mon_op(a, "!")


def Any(*exprs: Iterable[Cell]) -> Cell:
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


def All(*exprs: Iterable[Cell]) -> Cell:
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


def pack(cell: Union[RealCell, Bundle]) -> Cell:
    """pack a Bundle or RealCell into one single cell

    Args::

        cell (Union[RealCell, Bundle]): the cell need to be packed

    Returns::

        Cell: the packed cell
    """

    if isinstance(cell, RealCell):
        return cell
    else:
        tmp_op_cell = Cell(OperatorNode(","))
        tmp_op_cell.__node__.op_info = "concat"
        tmp_op_cell.__node__.assign_list = cell.__node__.node_list.copy
        return tmp_op_cell
