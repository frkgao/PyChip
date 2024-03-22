'''
Licensed under the GNU Lesser General Public License v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
'''


from typing import Optional, NewType
from pychip.backend.node import WireNode
from pychip.frontend.cell import  Num, reg, reg_init
from pychip.frontend.base_cell import Cell, RealCell
from pychip.comm.comm import width_type_check
from pychip.comm.log import ERROR


class OutputCell(RealCell):
    def __init__(self):
        '''
            Output 基类
        '''
        super().__init__(WireNode())
        self.__node__.set_output()

    def as_reg(self):
        tmp_cell = reg(self.__node__._width)
        tmp_cell.__node__.set_output()
        return tmp_cell

    def as_reg_init(self, init: Optional[Num] = None):
        tmp_cell = reg_init(self.__node__._width, init)
        tmp_cell.__node__.set_output()
        return tmp_cell

class InOutCell(Cell):
    def __init__(self):
        super().__init__(WireNode())
        self.__node__.set_inout()

    def __imatmul__(self,other):
        # 禁止赋值
        if isinstance(other,InOutCell):
            self.__node__.assign_list = (other.__node__,)
            self.__node__.as_independent_cell()
        else:
            ERROR(99,f"A inout cell can only connect with other inout signal")

        return None # cannot assign again


InputCell = NewType("InputCell", RealCell)
def Input(width: int = None) -> InputCell:
    tmp_cell = RealCell(WireNode())
    tmp_cell.__node__._width = width_type_check(width, tmp_cell)
    tmp_cell.__node__.set_input()
    return tmp_cell


def Output(width: Optional[int] = None) -> OutputCell:
    tmp_cell = OutputCell()
    tmp_cell.__node__._width = width_type_check(width, tmp_cell)
    return tmp_cell


def InOut(width: int = None) -> InOutCell:
    tmp_cell = InOutCell()
    tmp_cell.__node__._width = width_type_check(width, tmp_cell)
    return tmp_cell
