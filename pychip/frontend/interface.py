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

from pychip.frontend.container import Container
from pychip.comm.log import ADD_ERROR


class Interface(Container):
    def __pre__(self) -> None:
        super().__pre__()
        self.__node__._is_io = True

    # def __post__(self):
    #     super().__post__()
    #     # self.__io_check()

    # def __io_check(self):
    #     '''
    #     执行IO检查
    #     1. IO中不能存在非IO类型的Cell
    #     '''
    #     for node in self.__node__.node_list:
    #         if node.is_io() == False:
    #             ADD_ERROR(16,node,self.__node__)