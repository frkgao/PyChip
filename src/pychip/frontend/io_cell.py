"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from typing import Optional

from pychip.comm.comm import width_type_check
from pychip.comm.log import ERROR
from pychip.frontend.cell import Logic

__all__ = []


class InputCell(Logic):
    def __init__(self):
        super().__init__()
        self.__node__.set_input()

    def as_reg(self):
        raise Exception("Cannot transform the input port into a reg")

    def as_reg_init(self, init):
        raise Exception("Cannot transform the input port into a reg")


class OutputCell(Logic):
    def __init__(self):
        """
        Output 基类
        """
        super().__init__()
        self.__node__.set_output()


class InOutCell(InputCell):
    def __init__(self):
        super().__init__()
        self.__node__.set_inout()

    def __imatmul__(self, other):
        # 禁止赋值
        if isinstance(other, InOutCell):
            self.__node__.assign_list = (other.__node__,)
            self.__node__.as_independent_cell()
        else:
            ERROR(99, "A inout cell can only connect with other inout signal")

        return None  # cannot assign again


def Input(width: int) -> InputCell:
    """Get a Input port for a module

    Args:
      - width (int):

            The width of the input signal, must be a POSITIVE integer if it is set;

            NOTE: the width of a input cell cannot be inferred automatically.

    Example::

        inA = Input(1) -> input logic       inA; # inA is a input wire in verilog
        inB = Input(2) -> input logic [1:0] inB; # inB is a input wire in verilog
    """
    tmp_cell = InputCell()
    tmp_cell.__node__._width = width_type_check(width, tmp_cell)
    return tmp_cell


def Output(width: Optional[int] = None) -> OutputCell:
    """Get a Output port for a module

    Args:
      - width (Optional[int], optional):

            the width of the output signal, must be a POSITIVE integer if it is set;

            it will be inferred automatically if unset.

    Example::

        # outA is a output wire in verilog
        outA = Output(1)              -> output logic       outA;

        # outB is a output wire in verilog
        outB = Output(2)              -> output logic [1:0] outB;

        # outC is a output reg in verilog, and its width will be automatically inferred
        outC = Output().as_reg()      -> output logic       outC;

        # outD is a output reg with Reset in verilog, and its width will be automatically inferred
        outD = Output().as_reg_init() -> output logic       outD;
    """
    tmp_cell = OutputCell()
    tmp_cell.__node__._width = width_type_check(width, tmp_cell)
    return tmp_cell


def InOut(width: int = None) -> InOutCell:
    """Get a Inout port for a module

    Args:
      - width (int):

            The width of the Inout port, must be a POSITIVE integer if it is set;

            NOTE: the width of a Inout cell cannot be inferred automatically.

    Example::

        inA = InOut(1) -> inout logic       inA; # inA is a inout wire in verilog
        inB = InOut(2) -> inout logic [1:0] inB; # inB is a inout wire in verilog
    """

    tmp_cell = InOutCell()
    tmp_cell.__node__._width = width_type_check(width, tmp_cell)
    return tmp_cell
