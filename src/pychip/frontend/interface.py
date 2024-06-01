"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from typing import NoReturn, final

from pychip.backend.node import InterfaceNode
from pychip.comm.exception import PyChipTypeError
from pychip.frontend.container import Container

__all__ = []


class Interface(Container):
    """the base class for user to create their own interface type"""

    def __pre__(self) -> None:
        super().__pre__()
        super(Container, self).__init__(InterfaceNode())
        self.__node__.interface_id = id(self.__class__)
        self.__node__.interface_name = self.__class__.__name__

    def __post__(self):
        super().__post__()

    @final
    def flipped(self):
        """return a interface that the direction of all members are flipped

        Returns:
            Interface: the new interface
        """

        if self.__node__.flipped:
            raise Exception("a interface cannot be flipped twice!")

        self.__node__.flipped = not self.__node__.flipped
        for cell in self:
            if cell.is_input:
                cell.as_output()
            elif cell.is_output:
                cell.as_input()
            else:
                # TODO
                raise Exception("cannot flip a internal signal")

        return self

    @final
    def set_sub_id(self, id: int):
        self.__node__.sub_id = id

    @final
    def as_input(self) -> NoReturn:
        raise PyChipTypeError("Cannot convert a Interface into the input ports")

    @final
    def as_output(self) -> NoReturn:
        raise PyChipTypeError(
            "Cannot convert a Interface into the output ports"
        )

    # def set_interface_id(self,interface_id:int):
    # 不实现该方法，可以用type方式达成一样的效果
    # interface_id只能在module_vector中使用，
