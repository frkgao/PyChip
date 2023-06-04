'''
Copyright 2023 gaoxuchao

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
'''


from typing import Optional, NewType
from pychip.backend.node import WireNode
from pychip.frontend.cell import RealCell, Num, reg, reg_init
from pychip.frontend.base_cell import BaseCell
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

class InOutCell(BaseCell):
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
