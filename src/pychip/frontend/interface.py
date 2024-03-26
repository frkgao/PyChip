"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from pychip.frontend.container import Container


class Interface(Container):
    def __pre__(self) -> None:
        super().__pre__()
        self.__node__._is_io = True

    def __post__(self):
        super().__post__()
        self.__flipped = False


    def flipped(self):
        """return a interface that the direction of all members are flipped

        Returns:
            Interface: the new interface
        """

        if self.__flipped:
            raise Exception("a interface cannot be flipped twice!")

        self.__flipped = not self.__flipped
        for cell in self:
            if cell.is_input:
                cell.as_output()
            elif cell.is_output:
                cell.as_input()
            else:
                # TODO
                raise Exception("cannot flip a internal signal")

        return self

    # def __io_check(self):
    #
    #    pass
