"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

__version__ = "0.1.0"

from .comm.log import PYCHIP_DEBUG, PYCHIP_ERROR, PYCHIP_INFO, PYCHIP_WARNING

# class
from .frontend.base_module import (
    BBParameter,
    BlackBox,
    Module,
    RawModule,
    m_group,
)
from .frontend.case import Case, Is

# basic syntax
from .frontend.cell import UNKNOWN, ZERO, Reg, RegInit, Wire
from .frontend.container import Container
from .frontend.interface import Interface
from .frontend.io_cell import InOut, Input, Output, logic
from .frontend.memory import ram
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

__all__ = [
    "Reg",
    "RegInit",
    "Wire",
    "Bin",
    "Dec",
    "Hex",
    "If",
    "AND",
    "OR",
    "NOT",
    "concat",
    "Case",
    "Is",
    "Input",
    "Output",
    "InOut",
    "vector",
    "mixed_vector",
    "RawModule",
    "Module",
    "BlackBox",
    "BBParameter",
    "Top",
    "m_group",
    "Interface",
    "Container",
    "logic",
    "ZERO",
    "UNKNOWN",
    "PYCHIP_ERROR",
    "PYCHIP_WARNING",
    "PYCHIP_INFO",
    "PYCHIP_DEBUG",
    "ram",
    "repeat",
    "signed",
    "unsigned",
    "Wrapper",
    "Any",
    "All",
    "get_sverilog",
    "get_verilog",
]
