"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from typing import Optional

from pychip.backend.node import NumNode, RegNode, WireNode
from pychip.comm.comm import ValueWidth, width_type_check
from pychip.comm.log import ADD_ERROR, ADD_WARNING
from pychip.frontend.base_cell import Cell, RealCell

__all__ = []


class WireCell(RealCell):
    """
    wire 信号
    """

    def __init__(self):
        super().__init__(WireNode())


class Logic(WireCell):
    def as_reg(self) -> "RegCell":
        reg_cell = reg(self.__node__._width)
        new_node = reg_cell.__node__
        old_node = self.__node__
        new_node.copy_from_wire(self.__node__)
        if old_node.parent_container is not None:
            old_node.parent_container._node_list[old_node.container_idx] = new_node
        super(WireCell, self).__init__(new_node)
        return reg_cell

    def as_reg_init(self, init: Optional["Num"] = None) -> "RegInitCell":
        reg_cell = reg_init(self.__node__._width, init)
        new_node = reg_cell.__node__
        old_node = self.__node__
        new_node.copy_from_wire(self.__node__)
        if old_node.parent_container is not None:
            old_node.parent_container._node_list[old_node.container_idx] = new_node
        super(WireCell, self).__init__(new_node)
        return reg_cell

    def as_input(self):
        """
        将Cell类型转换为Input类型
        """
        self.__node__.set_input()
        return self

    def as_output(self):
        """
        将Cell类型转换为Output类型
        """
        self.__node__.set_output()
        return self

class RegCell(WireCell):
    """
    无复位（同步复位）寄存器
    """

    def __init__(self):
        super(WireCell, self).__init__(RegNode())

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


class RegInitCell(RegCell):
    """
    异步复位寄存器
    tip: 同步复位请使用RegCell
    """

    def __init__(self):
        super().__init__()
        self.__node__.reset_flag = True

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


class Num(Cell):
    """
    硬件Number
    """

    def __init__(self, value: int, width: int = None, signed: bool = None, base: str = "d"):
        self.__node = NumNode()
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

    @property
    def __node__(self):
        """
        获取Cell中的Node
        """
        return self.__node


def wire(width: Optional[int] = None):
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

    tmp_cell = WireCell()
    tmp_cell.__node__._width = width_type_check(width, tmp_cell)

    return tmp_cell


def reg(width: Optional[int] = None):
    """Get a register WITHOUT the Reset pin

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

    tmp_cell = RegCell()
    tmp_cell.__node__._width = width_type_check(width, tmp_cell)

    return tmp_cell


def reg_init(width: Optional[int] = None, init: Num = None):
    """Get a register WITH the Reset pin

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

    tmp_cell = RegInitCell()
    tmp_cell.__node__._width = width_type_check(width, tmp_cell)
    if init is None:
        # take的概率大很多，因此将其放到前面
        tmp_cell.__node__.set_reset_value(init)
    else:
        tmp_cell.__node__.set_reset_value(init.__node__)
    return tmp_cell
