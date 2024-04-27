"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from types import MethodType
from typing import Iterable, Literal, Union, final

from pychip.backend.node import NumNode, OperatorNode, RegNode, UnknownNode, WireNode, ZeroNode
from pychip.comm.comm import get_min_width, singleton, width_type_check
from pychip.comm.log import ADD_ERROR, ERROR
from pychip.frontend.base_cell import Cell, reduce_op
from pychip.frontend.branch import Branch

__all__ = []


class RealCell(Cell):
    """
    RTL级的器件类型
    """

    def __init__(self, node):
        super().__init__(node)

    def __imatmul__(self, other):
        """
        @= 操作符重载
        """

        if isinstance(other, Branch):
            if (self.__node__.parent_container is not None
                and not self.__node__.independent_flag):
                self.__node__.assign_list = None
                self.__node__.branch_driver = None
            other_tree = other.__tree_node__
            self.__node__.assign_branch_proc(other_tree.leaf_node_list,other_tree)
        elif isinstance(other, Cell):
            # 如果已存在直接赋值，则会覆盖之前的赋值
            self.__node__.assign_proc(other.__node__)
        else:
            ADD_ERROR(7, self.__node__, other)

        return self

    def reduce(self, operator: Literal["+", "&", "|", "^"]):
        """
        reduce operator, support operator [+, &, |, ^]
        """
        if operator not in ("+", "&", "|", "^"):
            ADD_ERROR(11, self.__node__, operator)
        else:
            return reduce_op(self, operator)

    def __match_cell(self, other: Cell):
        if other.__node__.is_number() or other.__node__.is_wire() or other.__node__.is_reg():
            if other.__node__.is_number():
                other.__node__.assign_list = (self.__node__,)
            return self == other
        else:
            raise TypeError("only can compare between cells of number/reg/wire")

    def __match_pattern(self, pattern: str):
        tmp_str = pattern.replace("_", "").lower()
        base_type = tmp_str[0]
        if base_type != "b" and base_type != "h":
            ERROR(
                99,
                f"Format error, the pattern must begin with the 'b' or 'h', But input Pattern is {pattern}",
            )
        base = 2 if base_type == "b" else 16
        tmp_str = tmp_str[1:]
        cmp_step = 1 if base_type == "b" else 4
        legal_char = "01" if base_type == "b" else ("0123456789abcdef")
        cmp_len = len(tmp_str) * cmp_step
        cmp_sections = []
        cmp_str_tmp = []
        start_loc = cmp_len - 1
        for char in tmp_str:
            cmp_len -= cmp_step
            if char == "x":
                if len(cmp_str_tmp) != 0:
                    cmp_sections.append((start_loc, cmp_len + cmp_step, "".join(cmp_str_tmp)))
                    cmp_str_tmp.clear()
                start_loc = cmp_len - 1
            elif char in legal_char:
                cmp_str_tmp.append(char)
            else:
                raise TypeError(f"Found illegal char: {char} in pattern '{pattern}'")

        if len(cmp_str_tmp) != 0:
            cmp_sections.append((start_loc, cmp_len, "".join(cmp_str_tmp)))
            cmp_str_tmp.clear()

        match_all_cell = Cell(OperatorNode("&&"))
        match_all_cell.__node__.assign_list = []
        match_all_cell.__node__.op_info = ("||",)
        for cmp_section in cmp_sections:
            if (start_pos := cmp_section[0]) != (end_pos := cmp_section[1]):
                tmp_cell = self[start_pos : end_pos]
            else:
                tmp_cell = self[start_pos]
            num_node = NumNode()
            num_node.value = int(cmp_section[2], base)
            num_node.base = base_type
            num_node._width = cmp_section[0] - cmp_section[1] + 1
            match_op = Cell(OperatorNode("=="))
            match_op.__node__.op_info = "=="
            match_op.__node__.assign_list = (tmp_cell.__node__, num_node)
            match_all_cell.__node__.assign_list.append(match_op.__node__)
        return match_all_cell

    def match(self, *args: Union[Cell, str, Iterable[Cell], Iterable[str]]):
        """Match the cell with number, pattern or other signals

        1. Match with Number
            a.match(Bin(1)) -> a == 'b1
        2. Match with signals
            a.match(b) -> a == b
        3. Match with pattern
            a.match('b011X_0010') -> a[7:5] == 3'b001 && a[3:0] == 4'b0010
            a.match('hx900_AbCd') -> a[27:16] == 12'h900 && a[15:0] == 16'hABCD
        4. Multiple matches
            a.match(Bin(4), 'b011x_0010') ->
            (a = 'b100) || (a[7:5] == 3'b001 && a[3:0] == 4'b0010)

        Raises:
            TypeError: If arguments are not Number/Signal or illegal pattern

        """

        tmp_op_cell = Cell(OperatorNode("||"))
        tmp_op_cell.__node__.assign_list = []
        tmp_op_cell.__node__.op_info = "||"
        for i in range(len(args)):
            if isinstance(args[i], Cell):
                tmp_cell = self.__match_cell(args[i])
            elif isinstance(args[i], str):
                tmp_cell = self.__match_pattern(args[i])
            else:
                raise TypeError("cannot match the cell or pattern{args[i]}")
            tmp_op_cell.__node__.assign_list.append(tmp_cell.__node__)
        return tmp_op_cell

    def as_signed(self):
        """declare a singed cell

        Returns:
            RealCell: the cell declared

        Example::

            a = wire(10).as_signed() -> logic signed [9:0] a # (in verilog)
        """
        self.__node__.signed = True
        return self


@final
class Wire(RealCell):
    def __init__(self, width: int = None):
        """Get a wire cell, the logic attached on it will be combinational

        Args:
          - width (int):

                the width of the wire, must be a POSITIVE integer if it is set;

                it will be inferred automatically if unset.

        Example::

            sigA = wire(1) -> logic sigA        ; # sigA is a wire in verilog
            sigB = wire(1) -> logic sigB        ; # sigB is a wire in verilog
            sigA @= sigB   -> assign sigA = SigB; # combinational logic
        """
        super().__init__(WireNode())
        self.__node__._width = width_type_check(width, self)


"""
Classes of Register
"""


def set_clock(self, clock: RealCell):
    if self.__node__.default_clk is not clock.__node__:
        self.__node__.default_clk = clock.__node__
        self.__node__.as_independent_cell()
    return self


def set_clock_edge(self, edge: bool):
    if self.__node__.clk_posedge != edge:
        self.__node__.as_independent_cell()
        self.__node__.clk_posedge = edge
    return self


@final
class Reg(RealCell):
    """
    The Class of Registers without Asynchronous Reset
    """

    def __init__(self, width: int = None):
        """Get a register without the Asynchronous Reset pin

        Args:
          - width (int):

                the width of the register, must be a POSITIVE integer if it is set;

                it will be inferred automatically if unset.

        Example::

            sigA = reg(1) -> logic sigA  ; # sigA is a reg in verilog
            sigB = reg(1) -> logic sigB  ; # sigB is a reg in verilog

            sigA @= sigB
                ->
              always(posedge clock) begin
                  sigA <= sigB;
              end
        """
        super().__init__(RegNode())
        self.set_clock = MethodType(set_clock, self)
        self.set_clock_edge = MethodType(set_clock_edge, self)
        self.__node__._width = width_type_check(width, self)


@final
class RegInit(RealCell):
    """
    The Class of Registers with Asynchronous Reset
    """

    def __init__(self, width: int = None, init: "Num" = None):
        """Get a register with the Asynchronous Reset pin

        Args:
          - width (int):

                the width of the register, must be a POSITIVE integer if it is set;

                it will be inferred automatically if unset.

          - init (Optional[Num], optional):

                the reset value of the register, if it is unset, the default value (0) will be used.

        Example::

            sigA = reg_init(1) -> logic sigA  ; # sigA is a reg with reset pin in verilog
            sigB = reg_init(1) -> logic sigB  ; # sigB is a reg with reset pin in verilog

            sigA @= sigB
                ->
              always(posedge clock or negedge reset_n) begin
                  if(reset_n == 1'b0) begin
                      sigA <= 1'b0;
                  end
                  else begin
                      sigA <= sigB;
                  end
              end
        """
        super().__init__(RegNode())
        self.__node__.reset_flag = True
        self.set_clock = MethodType(set_clock, self)
        self.set_clock_edge = MethodType(set_clock_edge, self)
        self.__node__._width = width_type_check(width, self)
        if init is None:
            # take的概率大很多，因此将其放到前面
            self.__node__.set_reset_value(init)
        else:
            self.__node__.set_reset_value(init.__node__)

    def set_reset(self, reset: RealCell):
        """
        Connect the reset pin with a signal

            reset: the reset pin defined by user
        """
        if self.__node__.default_rst is not reset.__node__:
            self.__node__.default_rst = reset.__node__
            self.__node__.as_independent_cell()
        return self

    def set_reset_edge(self, edge: bool):
        """
        Set the trigger edge for reset

            edge:

                True: positive edge

                False: negative edge
        """
        if self.__node__.reset_active_edge != edge:
            self.__node__.as_independent_cell()
            self.__node__.reset_active_edge = edge
        return self

    def set_reset_value(self, reset_value: "Num"):
        """
        Change the reset value

            reset: the reset value set by user
        """
        self.__node__.reset_value = reset_value.__node__
        self.__node__.reset_flag = True
        self.__node__.as_independent_cell()
        return self


@final
class Num(Cell):
    """
    Hardware representation of Numbers
    """

    def __init__(self, value: int, width: int = None, signed: bool = None, base: str = "d"):
        super().__init__(NumNode())
        self.__node__.base = base

        # sign Check
        if signed is None:
            self.__node__.signed = value < 0
        elif value < 0 and (not signed):
            raise ValueError("Declare a negative number[-7] but set as the unsigned type")
        else:
            self.__node__.signed = signed

        # Width Check
        min_with = get_min_width(value, self.__node__.signed)
        self.__node__.min_width = min_with

        tmp_width = width_type_check(width, self)

        if tmp_width is None or min_with <= tmp_width:
            self.__node__._width = tmp_width
        else:
            ADD_ERROR(5, self.__node__, tmp_width, value, min_with)
            self.__node__._width = min_with
        self.__node__.value = value

    def __imatmul__(self, other):
        # 禁止赋值
        raise TypeError("Error:assign(@=) something to a Num Cell")

    def __getitem__(self, key):
        # 禁止切片
        raise TypeError("Error:Cannot get slice of a Num")

    def __setitem__(self, key, value):
        raise TypeError("Error:Cannot setitem of a Num")

    def reduce(self, operator):
        """
        not support reduce operation
        """
        raise TypeError("Error: Num not support reduce operation")

    def andR(self):
        """
        not support reduce operation
        """
        raise TypeError("Error: Num not support reduce operation")

    def orR(self):
        """
        not support reduce operation
        """
        raise TypeError("Error: Num not support reduce operation")

    def xorR(self):
        """
        not support reduce operation
        """
        raise TypeError("Error: Num not support reduce operation")

    def _set_depend(self, cell: Cell):
        self.__node__.assign_list = (cell.__node__,)
        return self


@singleton
class DefaultZero(Cell):
    def __init__(self):
        """
        A cell represents zero that could adapt to loader(cells/containers) in any type and width

        Example::

            a = wire(1)
            b = reg(2)
            c = containerXXX() # with the 2 members of a and b in it

            a @= DefaultZero()
            b @= DefaultZero()
            c @= DefaultZero()

             ->

            logic       a;
            logic [1:0] b;
            logic       c_a;
            logic [2:0] c_b;
            ...
            assign a = '0;
            assign b = '0;
            assign c_a = '0;
            assign c_b = '0;
            ...
        """
        super().__init__(ZeroNode)

    def __getitem__(self, key):
        raise Exception("Cannot index a default zero '0")

    def __setitem__(self, key, value):
        raise Exception("Cannot index a default zero '0")


@singleton
class UnknownX(Cell):
    def __init__(self):
        """
        A cell represents unknown-state that could adapt to loader(cells/containers) in any type and width

        Example::

            a = wire(1)
            b = reg(2)
            c = containerXXX() # with the 2 members of a and b in it

            a @= UnknownX()
            b @= UnknownX()
            c @= UnknownX()

             ->

            logic       a;
            logic [1:0] b;
            logic       c_a;
            logic [2:0] c_b;
            ...
            assign a = 'x;
            assign b = 'x;
            assign c_a = 'x;
            assign c_b = 'x;
            ...
        """
        super().__init__(UnknownNode())

    def __getitem__(self, key):
        raise Exception("Cannot index a default zero '0")

    def __setitem__(self, key, value):
        raise Exception("Cannot index a default zero '0")
