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

from enum import Enum
from abc import abstractmethod
from typing import Any, Iterable, Optional

class NodeType(Enum):
    null = 10_000_000
    wire = 0
    reg = 1
    container = 2
    operator = 3
    memory = 4
    number = 5

class IOType(Enum):
    Null    = 0
    Input   = 1
    Output  = 2
    InOut   = 3

class BaseNode():

    __slots__ = (
        "_node_type",
        "assign_list",
        "signed",
        "_width",
        "cell_init_completed",
        "width_check_done",
        "width_gen_done"
    )

    def __init__(self) -> None:
        self._node_type: NodeType = NodeType.null
        self.assign_list: Optional[Iterable[BaseNode]] = None
        # node width 
        self.signed: bool = False
        self._width: Optional[int] = None
        # used by cell nodes and operator node to prevent cycling init
        self.cell_init_completed: bool = False
        self.width_check_done: bool = False
        self.width_gen_done: bool = False

    @property
    def is_tmp_cell(self) -> bool:
        return False

    @property
    def get_node_type_idx(self) -> int:
        return self._node_type.value

    @property
    def node_list(self) -> Iterable:
        return ()

    def get_parent_module(self) -> Any:
        return

    def have_same_parent_module(self, obj) -> bool:
        return True

    def is_container(self) -> bool:
        return self._node_type == NodeType.container
    
    def is_operator(self) -> bool:
        return self._node_type == NodeType.operator

    def is_number(self) -> bool:
        return self._node_type == NodeType.number
    
    def is_wire(self) -> bool:
        return self._node_type == NodeType.wire
    
    def is_reg(self) -> bool:
        return self._node_type == NodeType.reg
    
    def is_memory(self) -> bool:
        return self._node_type == NodeType.memory

    def is_input(self) -> bool:
        return False

    def is_output(self) -> bool:
        return False

    def is_inout(self) -> bool:
        return False

    def is_io(self) -> bool:
        return self.is_input() or self.is_output() or self.is_inout()

    @abstractmethod
    def init_all_user_tmp_var(self, obj, input_scan_flag: bool = False):
        pass

    def get_full_name_in_module(self) -> str:
        return "Error "

    def get_name_in_module(self, obj) -> str:
        return "Error "

    @abstractmethod
    def width_gen(self) -> int:
        pass

    @property
    def width(self) -> int:
        if self._width is not None:
            # 位宽已确定
            return self._width
        else:
            if self.width_gen_done == True:
                # 出现循环，复用usr_cell scan的遍历标志
                return 0
            self.width_gen_done = True
            self._width = self.width_gen()
            if self._width is None:
                raise TypeError("Width gen Error")
            return self._width

    def width_check_start(self, obj):
        pass