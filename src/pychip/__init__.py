"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from .comm.log import (
    PYCHIP_ERROR,
    PYCHIP_WARNING,
    PYCHIP_INFO,
    PYCHIP_DEBUG
)

from .frontend.base_cell import DefaultZero

# class
from .frontend.base_module import (
    BBParameter,
    BlackBox,
    Module,
    RawModule,
    m_group,
)
from .frontend.case import Default, Is

# basic syntax
from .frontend.cell import reg, reg_init, wire
from .frontend.container import Container, logic
from .frontend.interface import Interface
from .frontend.io_cell import InOut, Input, Output
from .frontend.memory import ram
from .frontend.syntax import (
    AND,
    NOT,
    OR,
    Bin,
    Case,
    Dec,
    Hex,
    If,
    concat,
    connect,
    repeat,
    signed,
    unsigned,
)
from .frontend.top import Top
from .frontend.wrapper import Wrapper
from .frontend.vector import mixed_vector, vector

__all__ = [
    "reg",
    "reg_init",
    "wire",
    "Bin",
    "Dec",
    "Hex",
    "If",
    "AND",
    "OR",
    "NOT",
    "concat",
    "connect",
    "Case",
    "Is",
    "Default",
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
    "DefaultZero",
    "PYCHIP_ERROR",
    "PYCHIP_WARNING",
    "PYCHIP_INFO",
    "PYCHIP_DEBUG",
    "ram",
    "repeat",
    "signed",
    "unsigned",
    "Wrapper",
]
