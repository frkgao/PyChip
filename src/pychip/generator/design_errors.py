"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from typing import ClassVar

from ..comm.exception import PyChipError


class PyChipDesignError(PyChipError):
    """
    Error found in design checking
    """

    no: int = 0
    name: ClassVar[str] = "default"

    def __init__(self, *args: object) -> None:
        self.msg = args
        super().__init__(*args)


class DuplicatedSig(PyChipDesignError):
    """found repetitively signal declared in a module"""

    no = 1
    name = "signal_repetitively_declared"


class ClkMiss(PyChipDesignError):
    """cannot found the clock pin for a register cell"""

    no = 2
    name = "reg_clk_miss"


class RstMiss(PyChipDesignError):
    """cannot found the reset pin for a register cell"""

    no = 3
    name = "reg_rst_miss"


class LargerRstValue(PyChipDesignError):
    """the width of the register is smaller than that of the reset value"""

    no = 4
    name = "larger_reset_value"


class UnDriven(PyChipDesignError):
    """cannot found the driver for a output port"""

    no = 5
    name = "undriven_output"


class DuplicatedDefaultBranch(PyChipDesignError):
    """found the duplicated default branch for a signal"""

    no = 7
    name = "duplicated_branch"


class ZeroWidthSignal(PyChipDesignError):
    """found the signal with the 0 width"""

    no = 8
    name = "zero_width"


class IllegalIdxError(PyChipDesignError):
    """found illegal index out of signal's width range"""

    no = 9
    name = "illegal_idx"


class ContainerIOMismatch(PyChipDesignError):
    """found mismatch for io type between container and its member"""

    no = 10
    name = "container_io_mismatch"
