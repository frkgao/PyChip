'''
Licensed under the GNU Lesser General Public License v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
'''


from typing import Optional, NewType

from pychip.frontend.cell import  Logic, Num, reg, reg_init
from pychip.comm.comm import width_type_check
from pychip.comm.log import ERROR


class OutputCell(Logic):
    def __init__(self):
        '''
            Output 基类
        '''
        super().__init__()
        self.__node__.set_output()

    def as_reg(self):
        tmp_cell = reg(self.__node__._width)
        tmp_cell.__node__.set_output()
        return tmp_cell

    def as_reg_init(self, init: Optional[Num] = None):
        tmp_cell = reg_init(self.__node__._width, init)
        tmp_cell.__node__.set_output()
        return tmp_cell

class InOutCell(Logic):
    def __init__(self):
        super().__init__()
        self.__node__.set_inout()

    def __imatmul__(self,other):
        # 禁止赋值
        if isinstance(other,InOutCell):
            self.__node__.assign_list = (other.__node__,)
            self.__node__.as_independent_cell()
        else:
            ERROR(99,f"A inout cell can only connect with other inout signal")

        return None # cannot assign again


InputCell = NewType("InputCell", Logic)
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
    tmp_cell = Logic()
    tmp_cell.__node__._width = width_type_check(width, tmp_cell)
    tmp_cell.__node__.set_input()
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
