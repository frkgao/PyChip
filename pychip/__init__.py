'''
Copyright 2024 gaoxuchao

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
# basic syntax
from .frontend.cell import reg
from .frontend.cell import reg_init
from .frontend.cell import wire
from .frontend.syntax import Bin, Dec, Hex
from .frontend.syntax import If
from .frontend.syntax import AND, OR, NOT
from .frontend.syntax import concat
from .frontend.syntax import Flipped
from .frontend.syntax import connect
from .frontend.syntax import Case
from .frontend.case   import Is, Default
from .frontend.base_cell import DefaultZero


from .frontend.io_cell import Input,Output,InOut

# comm
from .comm.log import LogLevel

# class
from .frontend.base_module import RawModule, Module, BlackBox, BBParameter
from .frontend.base_module import m_replicate, m_group
from .frontend.top import Top
from .frontend.interface import Interface
from .frontend.container import Container
from .frontend.vector import vector, mixed_vector
from .frontend.memory import ram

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
"Flipped",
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
"m_replicate",
"m_group",
"Interface",
"Container",
"DefaultZero",
"LogLevel",
"ram"
]