"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from typing import Literal

from ._version import __version__ as __version__
from .comm.log import log_config
from .frontend.base_module import (
    BBParameter,
    BlackBox,
    Module,
    RawModule,
    m_group,
)
from .frontend.bundle import Bundle
from .frontend.case import Case, Is
from .frontend.cell import UNKNOWN, ZERO, Reg, RegInit, Wire
from .frontend.interface import Interface
from .frontend.io_cell import InOut, Input, Output, logic
from .frontend.syntax import (
    AND,
    NOT,
    OR,
    All,
    Any,
    Bin,
    Dec,
    Hex,
    If,
    concat,
    repeat,
    signed,
    unsigned,
)
from .frontend.tools import get_sverilog, get_verilog
from .frontend.top import Top
from .frontend.vector import mixed_vector, vector
from .frontend.wrapper import Wrapper


def config(
    config: Literal["level", "log_file", "capacity", "design_file"], value
):
    """Configure the parameters of PyChip

        Args:


        - config (Literal["level", "log_file", "capacity", "design_file"]):

        - "level":

            * value (Literal["ERROR", "WARNING", "INFO", "DEBUG"]):\
                The minimal error level of the logger. \
                    Defaults to "INFO". legal value:\

        - "log_file": set the file path of the log.

            * value (str|None): Defaults to `None(disabling file log)`.

        - "capacity": set the capacity of the queue for logging.

            * value (int): Defaults to `2048`

        - "design_file": enable design file (.json) parsing and generating

            * value (bool): Defaults to False
    """
    if config == "design_file":
        if type(value) is not bool:
            raise TypeError("the design_file must be a bool")
        else:
            Top._json_enable = value
    else:
        log_config(config, value)


__all__ = (
    "AND",
    "NOT",
    "OR",
    "UNKNOWN",
    "ZERO",
    "All",
    "Any",
    "BBParameter",
    "Bin",
    "BlackBox",
    "Bundle",
    "Case",
    "Dec",
    "Hex",
    "If",
    "InOut",
    "Input",
    "Interface",
    "Is",
    "Module",
    "Output",
    "RawModule",
    "Reg",
    "RegInit",
    "Top",
    "Wire",
    "Wrapper",
    "concat",
    "get_sverilog",
    "get_verilog",
    "logic",
    "m_group",
    "mixed_vector",
    "repeat",
    "signed",
    "unsigned",
    "vector",
)
