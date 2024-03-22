'''
Licensed under the GNU Lesser General Public License v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
'''

from pychip.frontend.container import Container
from pychip.comm.log import ADD_ERROR
from pychip.comm.comm import EvalMember


class Interface(Container):
    def __pre__(self) -> None:
        super().__pre__()
        self.__node__._is_io = True

    def __post__(self):
        super().__post__()
        self.__flipped = False

    def _flip(self):
        self.__flipped = not self.__flipped

    # def __io_check(self):
    #
    #    pass