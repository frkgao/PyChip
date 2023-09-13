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
from pychip.comm.comm import EvalMember


class Interface(Container):
    def __pre__(self) -> None:
        super().__pre__()
        self.__node__._is_io = True

    def __post__(self):
        super().__post__()
        self.__io_check()
        self.__flipped = False

    def _flip(self):
        self.__flipped = not self.__flipped

    def __io_check(self):
        '''
        执行IO检查
        Interface 不能相互嵌套，后续增加检查
        '''
        for item in vars(self):
            tmp_var      = EvalMember(self,item,Interface)
            if tmp_var is not None:
                raise Exception("Cannot nest the Interface")