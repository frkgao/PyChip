"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from copy import copy
from datetime import datetime
from difflib import Differ, SequenceMatcher
from os import remove
from pathlib import Path
from pprint import pprint
from typing import List, Literal

from pychip.comm.comm import (
    BB_FLIST_NAME,
    FLIST_NAME,
    file_list_parse,
    get_curdir,
    get_file_info,
    get_tmp_dir_path,
    make_tmp_dir,
)
from pychip.comm.log import ERROR, INFO, PYCHIP_INFO, PLogger, log_config
from pychip.frontend.base_module import BaseModule
from pychip.generator.gen_config import rtl_engine

__all__ = []


class Top:
    def __init__(
        self,
        log_file: str = None,
        log_level=PYCHIP_INFO,
        log_capacity: int = 2048,
        history_clear = True,
    ):
        """initialize the PyChip Top execution environment

        Args:
            - log_file (str, optional): set the file path of the log. Defaults to None(no log file).

            - log_level (LogLevel, optional): The minimal error level of the information that need to be logged.
                Defaults to PYCHIP_INFO.

                    PYCHIP_ERROR

                    PYCHIP_WARNING

                    PYCHIP_INFO

                    PYCHIP_DEBUG

            - log_capacity (int, optional): the maximal number of the information that will be logged. Defaults to 2048.

            - history_clear (bool, optional): clear the history RTL generated before
        """

        # step 0: print logo
        # this Logo is from https://patorjk.com/
        logo = r"""
                        |  |  |  |  |  |
                    ----------------------
                  __|    ______           |__
                  __|    | ___ \          |__
                  __|    | |_/ /_   _     |__
                  __|    |  __/| | | |    |__
                  __|    | |   | |_| |    |__
                  __|    \_|    \__, |    |__
                  __|            __/ |    |__
                    |           |___/     |
                    -----------------------
                        |  |  |  |  |  |
"""
        print(logo)

        # step 1: init env param

        self.__curdir = get_curdir()
        now_time = datetime.now().strftime(r"%Y-%m-%d %H:%M:%S")

        ## step 2: Config logger
        log_config(log_file, (log_file is not None), log_level, log_capacity)

        # step 3: init file path and log env information
        PLogger.pyc_logger.info(f"Start Time: {now_time}")
        PLogger.pyc_logger.info(f"Current work dir: {self.__curdir}")
        self.__top_parsed = False
        self.__old_file_list = None
        self.__file_init()

    def module_gen(self, top_module: BaseModule, rtl_type: Literal["sv", "v"] = "sv"):
        self.__top_obj_init(top_module)
        PLogger.print_log()
        if PLogger.err_cnt > 0:
            INFO(0, "Parse process exit because of above Errors! \n")
            return self
        self.__file_gen(rtl_type)
        self.__top_parsed = True
        PLogger.print_log()
        PLogger.log_statistic()
        if self.__old_file_list is not None:
            old_flist = "".join(self.__old_file_list)
            new_flist = "".join(self.__file_list)
            flist_differ = SequenceMatcher(a=old_flist,b=new_flist)
            if flist_differ.quick_ratio() != 1.0:
                print("Found file changes in your design:")
                pprint(list(Differ().compare(self.__old_file_list,self.__file_list)),indent=4)

        return self

    def __top_obj_init(self, top_module: BaseModule):
        # 初始化顶层信息
        self.__top_obj = top_module.__obj__

        self.__top_obj.set_obj_name(top_module.__class__.__name__)

        self.__top_obj.top_module = True
        self.__top_obj.hierarchy_in_design = []
        self.__top_obj.init_hierarchy()

        self.__top_file_dir, _ = get_file_info(self.__top_obj.file_path)
        # 初始化所有模块层次

    def __file_init(self):
        self.__file_list = []
        self.__bb_file_list = []

        self.__tmpdir = get_tmp_dir_path()
        self.__tmpdir_path = Path(self.__tmpdir)
        if self.__tmpdir_path.exists():
            self.__old_flist_parse(self.__tmpdir)
        else:
            make_tmp_dir(self.__tmpdir)

    def __file_gen(self, rtl_type: Literal["sv", "v"]):
        # self.__top_obj.gen_obj_rtl(self.file_list,self.bb_file_list)
        rtl_engine[rtl_type](self.__top_obj, self.__file_list, self.__bb_file_list)

        file_list_path = self.__tmpdir_path.joinpath(FLIST_NAME)
        bb_file_list_path = self.__tmpdir_path.joinpath(BB_FLIST_NAME)

        with file_list_path.open("w") as f:
            f.writelines(map(lambda x: x.strip() + "\n", self.__file_list))

        if len(self.__bb_file_list) == 0:
            return
        with bb_file_list_path.open("w") as f:
            f.writelines(map(lambda x: x.strip() + "\n", self.__bb_file_list))

    def gen_file_list(self):
        """
        generate a file list next to the top module

        Example::

            # user define the TopModule in ${cwd}/top_module.py
            # file list generated: ${cwd}/MyModule.f
        """
        if not self.__top_parsed:
            ERROR(0, "Top module has not been parsed!")
            PLogger.log_statistic_clr()
            return

        flist_name = f"{self.__top_obj.module_name}.f"
        file_list_path = Path(self.__top_file_dir).joinpath(flist_name)

        with file_list_path.open("w") as f:
            f.write("// Design file list\n")
            f.writelines(map(lambda x: x.strip() + "\n", self.__file_list))
            f.write("\n")
            if len(self.__bb_file_list) == 0:
                pass
            else:
                f.write("// B-box file list\n")
                f.writelines(map(lambda x: x.strip() + "\n", self.__bb_file_list))

    @property
    def file_list(self) -> List[str]:
        return copy(self.__file_list)

    @property
    def bb_file_list(self) -> List[str]:
        return copy(self.__bb_file_list)

    def __old_flist_parse(self, dir_path) -> None:
        """
        根据file_list清理历史版本的RTL
        """

        file_list_path = Path(dir_path).joinpath(FLIST_NAME).resolve()

        if file_list_path.exists():
            self.__old_file_list = file_list_parse(str(file_list_path))
        else:
            INFO(0, "History file_list not found!")
            return

        for f in self.__old_file_list:
            if Path(f).exists():
                remove(str(f))
                INFO(0, "Remove old RTL file : %s" % (f))
            else:
                INFO(0, "Warning! RTL_CLR(): Cannot not find file [%s]" % (f))


    def print_all_module_hierarchy(self):
        if not self.__top_parsed:
            ERROR(0, "Cannot print hierarchy because Top module have not been parsed!")
            PLogger.log_statistic_clr()
        self.__top_obj.print_all_module_hierarchy()

    def print_top_io(self):
        if not self.__top_parsed:
            raise Exception("Cannot print the top module which has not been parsed!")

        for name, width in self.__top_obj.get_io("i"):
            print(f"input:  {name:<40} width: {width}")

        for name, width in self.__top_obj.get_io("o"):
            print(f"output: {name:<40} width: {width}")

        for name, width in self.__top_obj.get_io("io"):
            print(f"output: {name:<40} width: {width}")

    def auto_connect_report(self):
        """output the auto-connection results into a report file allocated at current work dir
        with the name of 'auto_connect.rpt'
        """
        rpt_path = Path().cwd().resolve().joinpath("auto_connect.rpt")
        with rpt_path.open("w") as f:
            f.writelines(self.__top_obj.report_interface_connections())
