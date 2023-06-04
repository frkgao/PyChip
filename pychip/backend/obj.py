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


from pychip.comm.log import INFO
from pychip.backend.base_node import BaseNode, IOType
from typing import Optional, List

class Obj(object):
    def __init__(self,module_name:str,file_path:str,default_clk = None,default_rst = None):
        '''
        输入：
            module_name : 模块名称，表示模块的类型 
        '''
        self.obj_name            :str           = ""
        self.module_name                        = module_name   # 模块类型
        self.file_path                          = file_path
        self.hierarchy_in_design                = None          # 使用列表来储存层次
        self.full_path_in_design                = []
        self.son_obj_list       :List[Obj]      = []            # 子模块列表
        self.internal_node_list :List[BaseNode] = []
        self.io_list            :List[BaseNode] = []
        self.tmp_node_cnt                       = 0             # 记录本模块有多少个临时cell变量
        self.tmp_obj_cnt                        = 0             # 记录本模块有多少个临时module变量
        self.obj_found_flag                     = False         # 本模块是否被索引到

        self.args_no                            = 0             # 在args_list中的索引
        self.module_no_list     :List[int]      = []          
        self.module_no                          = None          # 生成module的编号

        self.default_clk                        = default_clk
        self.default_rst                        = default_rst
        self._input_list :Optional[List[BaseNode]] = None
        self._output_list :Optional[List[BaseNode]] = None
        self._inout_list :Optional[List[BaseNode]] = None

        self.rtl_gen_enable                     = True 
        self.parameter_list :Optional[list]     = None

        self.top_module         :bool           = False

    def set_obj_name(self,obj_name:str):
        '''
        设置本模块的名字
        '''
        self.obj_name = obj_name

    def set_hierarchy(self,hierarchy:str):
        '''
        设置本对象在设计中的层次\n
        模块层次以List形式储存
        '''
        
        self.hierarchy_in_design = hierarchy

    @property
    def get_full_path(self)->list:
        '''
        合成并返回本对象在设计中的层次
        '''
        if (self.full_path_in_design == []):
            if self.hierarchy_in_design is not None:
                self.full_path_in_design.append(self.hierarchy_in_design)
            if self.obj_name != "":
                self.full_path_in_design.append(self.obj_name)
        
        return self.full_path_in_design

    def cell_node_list_append(self,node:BaseNode):
        '''
        将node添加到obj中
        '''

        if node.is_io():
            self.io_list.append(node)
        else:
            self.internal_node_list.append(node)

    @property
    def input_list(self):
        if self._input_list is None:
            self._input_list = []
            for node in self.io_list:
                if node.is_container():
                    self._input_list.extend(node.get_io_unit(IOType.Input))
                elif node.is_input():
                    self._input_list.append(node)
        return self._input_list

    @property
    def output_list(self):
        if self._output_list is None:
            self._output_list = []
            for node in self.io_list:
                if node.is_container():
                    self._output_list.extend(node.get_io_unit(IOType.Output))
                elif node.is_output():
                    self._output_list.append(node)
        return self._output_list

    @property
    def inout_list(self):
        if self._inout_list is None:
            self._inout_list = []
            for node in self.io_list:
                if node.is_container():
                    self._inout_list.extend(node.get_io_unit(IOType.InOut))
                elif node.is_inout():
                    self._inout_list.append(node)
        return self._inout_list

    def get_tmp_node_cnt(self):
        self.tmp_node_cnt +=1
        return self.tmp_node_cnt

    def get_tmp_obj_cnt(self):
        self.tmp_obj_cnt +=1
        return self.tmp_obj_cnt

    def _input_check(self,parent_module):
        '''
        检查模块中所有Input是否符合要求
        '''
        for node in self.input_list:
            node.cell_init_completed = False
            node.init_all_user_tmp_var(parent_module,True)

    def _scan_all_tmp_cell(self):
        '''
        扫描本模块中所有临时变量，并将其加入obj中
        不扫描input
        '''
        for node in self.output_list:       
            node.init_all_user_tmp_var(self)

        for node in self.internal_node_list:       
            node.init_all_user_tmp_var(self)


    def init_hierarchy(self):
        for obj in self.son_obj_list:
            if len(self.get_full_path) != 0:
                obj.set_hierarchy(".".join(self.get_full_path))
            obj.init_hierarchy()


    def print_full_path(self):
        '''
        以字符串形式打印对象在设计中的层次
        '''
        
        tmpStr = "."
        INFO(0,tmpStr.join(self.get_full_path))


    def print_all_module_hierarchy(self):
        '''
        打印自身的以及所有子成员的层次
        '''
        self.print_full_path()
        for son_obj in self.son_obj_list:
            son_obj.print_all_module_hierarchy()

    def get_module_no(self):
        '''
        获取同类模块生成顺序
        '''
        if self.args_no in self.module_no_list:
            return False,self.module_no_list.index(self.args_no)
        else:
            self.module_no_list.append(self.args_no)
            return True,len(self.module_no_list) - 1

    def get_module_name(self) -> str:
        if self.module_no == 0:
            return self.module_name
        else:
            return self.module_name  + str(self.module_no)