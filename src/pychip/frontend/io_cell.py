"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from typing import Optional, final

from pychip.backend.node import WireNode
from pychip.comm.comm import width_type_check
from pychip.comm.exception import PyChipTypeError
from pychip.comm.log import ERROR
from pychip.frontend.cell import Num, RealCell, Reg, RegInit

__all__ = []


class Logic(RealCell):
    def __init__(self):
        super().__init__(WireNode())

    def as_reg(self) -> Reg:
        if self.__node__.is_input():
            raise PyChipTypeError(
                "Cannot convert the input port into a reg cell"
            )
        reg_cell = Reg(self.__node__._width)
        new_node = reg_cell.__node__
        old_node = self.__node__
        new_node.copy_from_wire(self.__node__)
        new_node.as_independent_cell()
        if old_node.parent_container is not None:
            old_node.parent_container._node_list[old_node.container_idx] = (
                new_node
            )
        super().__init__(new_node)
        return reg_cell

    def as_reg_init(self, init: Optional[Num] = None) -> RegInit:
        if self.__node__.is_input():
            raise PyChipTypeError(
                "Cannot convert the input port into a reg cell"
            )
        reg_cell = RegInit(self.__node__._width, init)
        new_node = reg_cell.__node__
        old_node = self.__node__
        new_node.copy_from_wire(self.__node__)
        new_node.as_independent_cell()
        if old_node.parent_container is not None:
            old_node.parent_container._node_list[old_node.container_idx] = (
                new_node
            )
        super().__init__(new_node)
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


@final
class Input(Logic):
    def __init__(self, width: int):
        """Get a Input port for a module

        Args:
          - width (int): `width` of the input port. \
                    Must be a POSITIVE integer if it is set

                `NOTE`: the width of a input port \
                     CANNOT be inferred automatically.

        Example::

            inA = Input(1) -> input logic       inA; \
# inA is a input wire in verilog
            inB = Input(2) -> input logic [1:0] inB; \
# inB is a input wire in verilog
        """
        super().__init__()
        self.__node__.set_input()
        self.__node__._width = width_type_check(width, self)

    def as_reg(self):
        raise PyChipTypeError("Cannot transform the input port into a reg")

    def as_reg_init(self, init=None):
        raise PyChipTypeError("Cannot transform the input port into a reg")


@final
class Output(Logic):
    def __init__(self, width: Optional[int] = None):
        """Get a Output port for a module

        Args:
          - width (Optional[int], optional):`width` of the output port. \
                    Must be a POSITIVE integer if it is set

        Example::

            # outA is a output wire in verilog
            outA = Output(1)              -> output logic       outA;

            # outB is a output wire in verilog
            outB = Output(2)              -> output logic [1:0] outB;

            # outC is a output reg in verilog
            # its width will be automatically inferred
            outC = Output().as_reg()      -> output logic       outC;

            # outD is a output reg with Reset in verilog
            # its width will be automatically inferred
            outD = Output().as_reg_init() -> output logic       outD;
        """
        super().__init__()
        self.__node__.set_output()
        self.__node__._width = width_type_check(width, self)


@final
class InOut(Logic):
    def __init__(self, width: int):
        """Get a Inout port for a module

        Args:
          - width (int):`width` of the output port. \
                    Must be a POSITIVE integer if it is set

                NOTE: the width of a Inout port \
                    CANNOT be inferred automatically.

        Example::

            inA = InOut(1) -> inout logic       inA; \
# inA is a inout wire in verilog
            inB = InOut(2) -> inout logic [1:0] inB; \
# inB is a inout wire in verilog
        """
        super().__init__()
        self.__node__.set_inout()
        self.__node__._width = width_type_check(width, self)

    def __imatmul__(self, other):
        # 禁止赋值
        if isinstance(other, InOut):
            self.__node__.assign_list = (other.__node__,)
            self.__node__.as_independent_cell()
        else:
            ERROR(99, "A inout cell can only connect with other inout signal")

        return None  # cannot assign again


def logic(width: Optional[int] = None):
    """Get a logic cell which is the alias of the wire and is used in Containers

    Args:
      - width (int):

            the width of the wire, must be a POSITIVE integer if it is set;

            it will be inferred automatically if unset.

    Example::

        class ABC(Container):
            def __init__(self):
                self.a = logic(1)
                self.b = logic(2)
                self.c = logic(3)

        #OR

        vec_a = vector(8,logic(16))

    """

    tmp_cell = Logic()
    tmp_cell.__node__._width = width_type_check(width, tmp_cell)

    return tmp_cell
