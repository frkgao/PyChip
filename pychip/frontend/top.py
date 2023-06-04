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




from copy import copy
from typing import Literal, List
from pychip.comm.comm import get_file_info, BB_FLIST_NAME, file_list_parse, get_curdir, get_tmp_dir_path, make_tmp_dir,FLIST_NAME
from inspect import getfile
from os import path, remove
from pychip.comm.log import INFO, LogLevel, PLogger, log_config, ERROR
from pychip.backend.obj import Obj
from pychip.frontend.base_module import BaseModule
from datetime import datetime
from pychip.generator.gen_config import rtl_engine

class Top(): 
    def __init__(self,log_file:str = None,log_level:LogLevel = LogLevel.Info,log_capacity:int = 2048):
        '''
        初始化Top环境
        '''
        # 1 step: Config logger
        log_config(log_file,(log_file is not None),log_level,log_capacity)
        
        now_time = datetime.now().strftime(r"%Y-%m-%d %H:%M:%S")
        INFO(0,f"Start Time: {now_time}")

        self.__top_parsed = False

        self.__file_init()
        
        INFO(0,"Init Top Env")


    def module_gen(self,top_module:BaseModule,rtl_type:Literal["sv","v"] = "sv"):
        self.__top_obj_init(top_module)
        PLogger.print_log()
        if PLogger.err_cnt > 0:
            INFO(0, "Parse process exit because of above Errors! \n")
            return self
        self.__file_gen(rtl_type)
        self.__top_parsed = True
        PLogger.print_log()
        PLogger.log_statistic()
        return self

    def __top_obj_init(self,top_module:BaseModule):

        self.__virtual_top = Obj("Top",getfile(top_module.__class__))

        #初始化顶层信息
        self.__top_obj = top_module.__obj__

        self.__top_obj.set_obj_name(top_module.__class__.__name__)

        self.__top_obj.top_module = True

        self.__virtual_top.son_obj_list.append(self.__top_obj)

        self.__top_file_dir,_ = get_file_info(self.__top_obj.file_path)
        # 初始化所有模块层次
        self.__virtual_top.init_hierarchy()


    def __file_init(self):
        self.__file_list      = []
        self.__bb_file_list   = []

        self.__curdir = get_curdir()
        self.__tmpdir = get_tmp_dir_path()

        INFO(0,"Current work dir: %s"%(self.__curdir))

        if(path.exists(self.__tmpdir)):
            self.__rtl_clr(self.__tmpdir)
        else:
            make_tmp_dir(self.__tmpdir)

    def __file_gen(self,rtl_type:Literal["sv","v"] ):
        # self.__top_obj.gen_obj_rtl(self.file_list,self.bb_file_list)
        rtl_engine[rtl_type](self.__top_obj,self.__file_list,self.__bb_file_list)

        file_list_path    = path.join(self.__tmpdir,FLIST_NAME())
        bb_file_list_path = path.join(self.__tmpdir,BB_FLIST_NAME())

        with open(file_list_path,"w") as f:
            f.writelines(map(lambda x:x.strip()+"\n",self.__file_list))
        
        if (len(self.__bb_file_list) == 0):
                return
        with open(bb_file_list_path,"w") as f:
            f.writelines(map(lambda x:x.strip()+"\n",self.__bb_file_list))

    def gen_file_list(self):
        '''
        默认在Top模块的旁边生成同名filelist
        '''
        if self.__top_parsed == False:
            ERROR(0,"Top module has not been parsed!")
            PLogger.log_statistic_clr()
            return
        
        flist_name = self.__top_obj.module_name + ".f"
        file_list_path = path.join(self.__top_file_dir,flist_name)

        with open(file_list_path,"w") as f:
            f.write("// Design file list\n")
            f.writelines(map(lambda x:x.strip()+"\n",self.__file_list))
            f.write("\n")
            if (len(self.__bb_file_list) == 0):
                pass
            else:
                f.write("// B-box file list\n")
                f.writelines(map(lambda x:x.strip()+"\n",self.__bb_file_list))

    @property
    def file_list(self) ->List[str]:
        return copy(self.__file_list)

    @property
    def bb_file_list(self) ->List[str]:
        return copy(self.__bb_file_list)

    def __rtl_clr(self,dir_path):
        '''
        根据file_list清理历史版本的RTL
        '''
        file_list_name = path.join(dir_path,FLIST_NAME())
        old_file_list = []

        if path.exists(file_list_name):
            old_file_list = file_list_parse(file_list_name)
        else:
            INFO(0,"History file_list not found!")
        
        for f in old_file_list:
            if path.exists(f):
                remove(f)
                INFO(0,"Remove History file : %s"%(f))
            else:
                INFO(0,"Warning! RTL_CLR(): Cannot not find file [%s]"%(f))
        

    def print_all_module_hierarchy(self):
        if self.__top_parsed == False:
            ERROR(0,"Warning, Top module have not parsed!")
            PLogger.log_statistic_clr()
        self.__virtual_top.son_obj_list[0].print_all_module_hierarchy()