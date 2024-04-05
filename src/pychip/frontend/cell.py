"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from types import MethodType
from typing import Optional, final

from pychip.backend.node import NumNode, RegNode, WireNode
from pychip.comm.comm import ValueWidth, width_type_check
from pychip.comm.log import ADD_ERROR, ADD_WARNING
from pychip.frontend.base_cell import Cell, RealCell

__all__ = []


@final
class Wire(RealCell):
    def __init__(self, width: Optional[int] = None):
        """Get a wire cell, the logic attached on it will be combinational

        Args:
          - width (Optional[int], optional):

                the width of the wire, must be a POSITIVE integer if it is set;

                it will be inferred automatically if unset.

        Example::

            sigA = wire(1) -> logic sigA        ; # sigA is a wire in verilog
            sigB = wire(1) -> logic sigB        ; # sigB is a wire in verilog
            sigA @= sigB   -> assign sigA = SigB; # combinational logic
        """
        super().__init__(WireNode())
        self.__node__._width = width_type_check(width, self)


'''
Classes of Register
'''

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
    def __init__(self,width: Optional[int] = None):
        """Get a register without the Asynchronous Reset pin

        Args:
          - width (Optional[int], optional):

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


class RegInit(RealCell):
    """
    The Class of Registers with Asynchronous Reset
    """
    def __init__(self, width: Optional[int] = None, init: "Num" = None):
        """Get a register with the Asynchronous Reset pin

        Args:
          - width (Optional[int], optional):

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
        self.__node__.signed = signed

        # sign Check
        if signed is None:
            self.__node__.signed = value < 0
        elif value < 0 and (not signed):
            ADD_WARNING(2, self.__node__, value)
            self.__node__.signed = True
        else:
            self.__node__.signed = signed

        # Width Check
        min_with = ValueWidth(value, signed)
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
