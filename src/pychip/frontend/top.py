"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

import json
from datetime import datetime
from difflib import SequenceMatcher, unified_diff
from pathlib import Path
from typing import Optional

from .. import __version__
from ..comm.comm import (
    DESIGN_FILE,
    get_curdir,
    get_file_info,
    get_tmp_dir_path,
    make_tmp_dir,
)
from ..comm.log import INFO, PYCHIP_INFO, PLogger, log_config
from ..comm.open_io import io_handler_set
from ..comm.types import DesignInfo, FileList, HierarchyDict
from ..generator.design_check import check_design
from ..generator.gen_config import Generator, get_generator
from .base_module import BaseModule
from .tools import _init_hierarchy, design_clear


class Top:
    def __init__(
        self,
        log_level=PYCHIP_INFO,
        log_file: Optional[str] = None,
        log_capacity: int = 2048,
        history_clean=False,
    ):
        """initialize the PyChip Top execution environment

        Args:
            - log_level (LogLevel, optional):
                The minimal error level of the information \
                    that need to be logged.
                Defaults to `PYCHIP_INFO`.

                    `PYCHIP_ERROR`

                    `PYCHIP_WARNING`

                    `PYCHIP_INFO`

                    `PYCHIP_DEBUG`

            - log_file (str, optional): \
                set the file path of the log. \
                    Defaults to `None(no log file)`.

            - log_capacity (int, optional): \
                the capacity of the queue for logging. Defaults to `2048`

            - history_clean (bool, optional): clean the RTL generated before
        """

        # step 0: print logo
        # this Logo is from https://patorjk.com/
        curr_time = datetime.now().strftime(r"%Y-%m-%d %H:%M:%S")
        self.__curdir = get_curdir()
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

        # step 1: init env param
        self.__design: DesignInfo = {
            "pychip_version": __version__,
            "start_time": curr_time,
            "work_dir": str(self.__curdir),
            "design_name": "",
            "hierarchy": None,
            "file_list": [],
            "bbox_list": [],
        }

        ## step 2: Config logger
        log_config(log_file, (log_file is not None), log_level, log_capacity)
        PLogger.log_statistic_clr()
        PLogger.pyc_logger.info(logo)
        PLogger.pyc_logger.info(f"Start Time: {curr_time}")
        PLogger.pyc_logger.info(f"Current work dir: {self.__curdir!s}")

        # step 3: init file path and log env information
        self.__top_parsed = False
        self.__old_file_list: Optional[FileList] = None
        self.__history_clean = history_clean
        self.__found_change: Optional[bool] = None
        self.__rtl_type: Optional[Generator] = None
        self.__file_init()

    """
    Private methods
    """

    def __old_filelist_parse(self) -> None:
        """
        根据file_list清理历史版本的RTL
        """

        if self.__design_file.exists():
            with self.__design_file.open() as f:
                old_design: DesignInfo = json.load(f)
                if "file_list" in old_design:
                    self.__old_file_list = old_design["file_list"]
                    if not isinstance(self.__old_file_list, list):
                        raise TypeError(
                            "Found type mismatch at 'file_list' in "
                            f"{self.__design_file!s}"
                        )
                    if not all(
                        map(lambda x: isinstance(x, str), self.__old_file_list)
                    ):
                        raise TypeError(
                            "Found illegal data in 'file_list' in "
                            f"{self.__design_file!s}"
                        )
                else:
                    raise Exception("Cannot find file list of old design")
        else:
            INFO(0, "Design file not found!")
            return

        if not self.__history_clean:
            return
        for f in self.__old_file_list:
            if (fpath := Path(f)).exists():
                if (file_suffix := fpath.suffix) in (".sv", ".v"):
                    fpath.unlink()
                    INFO(0, f"Remove old RTL file : {f}")
                else:
                    raise Exception(
                        f"Found file: {f} with illegal format[{file_suffix}]"
                        "in file_list of the old "
                        f"design file: {self.__design_file}"
                    )
            else:
                INFO(0, f"Warning! RTL_CLR(): Cannot not find file [{f}]")

    def __file_init(self):
        self.__file_list: FileList = []
        self.__bb_file_list: FileList = []

        self.__tmpdir_path = get_tmp_dir_path()
        self.__design_file = self.__tmpdir_path.joinpath(DESIGN_FILE)

        if self.__tmpdir_path.exists():
            self.__old_filelist_parse()
        else:
            make_tmp_dir(self.__tmpdir_path)

    def __top_obj_init(self, top_module: BaseModule):
        # 初始化顶层信息
        self.__top_obj = top_module.__obj__
        self.__top_obj.set_obj_name(top_name := top_module.__class__.__name__)
        self.__top_obj.top_module = True
        _init_hierarchy(self.__top_obj)
        self.__top_file_dir, _ = get_file_info(self.__top_obj.file_path)
        # 初始化所有模块层次
        self.__design["design_name"] = top_name

    def __file_gen(self, rtl_type: Generator):
        """生成RTL代码文件

        Args:
            * rtl_type (Generator): 文件类型
                - "sv": 生成`SystemVerilog` 文件
                - "v" : 生成`Verilog` 文件
        """

        if check_design(self.__top_obj):
            design_clear()
            return

        get_generator(rtl_type)(
            self.__top_obj, self.__file_list, self.__bb_file_list
        )

        self.__design["hierarchy"] = (
            self.__top_obj.get_module_hierarchy().dump()
        )
        self.__design["file_list"] = self.__file_list
        self.__design["bbox_list"] = self.__bb_file_list
        with self.__design_file.open("w") as f:
            json.dump(self.__design, f, indent=4)

    """
    Public methods
    """

    def rtl_gen(
        self, top_module: BaseModule, rtl_type: Generator = "sv"
    ) -> "Top":
        """Generate the file of Modules in Design

        Args:
            * top_module (BaseModule):\
                The top module of the Design needed to be generated

            * rtl_type (Generator, optional): the format of output file.
                - `"sv"`: generate file in format of `SystemVerilog`
                - `"v"` : generate file in format of `Verilog`
                - Defaults to `"sv"`.
        """

        self.__top_obj_init(top_module)
        PLogger.print_log()
        if PLogger.err_cnt > 0:
            PLogger.log_statistic_clr()
            INFO(0, "Parse process exit because of above Errors! \n")
            return self
        io_handler_set("file")  # redirect IO
        self.__file_gen(rtl_type)
        self.__top_parsed = True
        self.__rtl_type = rtl_type
        PLogger.print_log()
        PLogger.log_statistic()
        PLogger.log_statistic_clr()
        if self.__old_file_list is not None:
            old_filelist = "".join(self.__old_file_list)
            new_filelist = "".join(self.__file_list)
            filelist_differ = SequenceMatcher(a=old_filelist, b=new_filelist)
            self.__found_change = False
            if filelist_differ.quick_ratio() != 1.0:
                self.__found_change = True
                old_list_str = tuple(
                    map(lambda x: x + "\n", self.__old_file_list)
                )
                new_list_str = tuple(map(lambda x: x + "\n", self.__file_list))
                cmp_result = "".join(
                    unified_diff(
                        old_list_str,
                        new_list_str,
                        "old_design_files",
                        "new_design_files",
                    )
                )
                PLogger.pyc_logger.info(
                    f"Found file changes in your design:\n{cmp_result}"
                )
        design_clear()
        return self

    def gen_file_list(self) -> None:
        """
        generate a file list next to the top module, \
            which including all `Modules` and `Black Boxes`

        Example::

            # user define the TopModule in ${cwd}/top_module.py
            # file list generated: ${cwd}/MyModule.f
        """
        if not self.__top_parsed:
            raise Exception(
                "Cannot get the filelist of the design before evaluating"
            )
            return

        filelist_name = f"{self.__top_obj.module_name}.f"
        file_list_path = self.__top_file_dir.joinpath(filelist_name)

        with file_list_path.open("w") as f:
            f.write("// Design file list\n")
            f.writelines(map(lambda x: x.strip() + "\n", self.__file_list))
            f.write("\n")
            if len(self.__bb_file_list) == 0:
                pass
            else:
                f.write("// B-box file list\n")
                f.writelines(
                    map(lambda x: x.strip() + "\n", self.__bb_file_list)
                )

    @property
    def file_list(self) -> list[str]:
        """get the filelist of the modules in design

        Returns:
            List[str]: The list of modules in the design
        """
        if not self.__top_parsed:
            raise Exception(
                "Cannot get the filelist of the design before evaluating"
            )
        return self.__file_list.copy()

    @property
    def bb_file_list(self) -> list[str]:
        """get the filelist of the black-box modules in design

        Returns:
            List[str]: The list of black-box modules in the design
        """
        if not self.__top_parsed:
            raise Exception(
                "Cannot get the filelist of BBox before design evaluating"
            )
        return self.__bb_file_list.copy()

    def get_module_hierarchy(self) -> dict[str, HierarchyDict]:
        if not self.__top_parsed:
            raise Exception("Cannot get the hierarchy before design evaluating")
        # 重新生成, 因为内容可能被修改
        return self.__top_obj.get_module_hierarchy().dump()

    def print_top_io(self):
        if not self.__top_parsed:
            raise Exception(
                "Cannot print the io in top module before design evaluating!"
            )

        for name, width in self.__top_obj.get_io("i"):
            print(f"input:  {name:<40} width: {width}")

        for name, width in self.__top_obj.get_io("o"):
            print(f"output: {name:<40} width: {width}")

        for name, width in self.__top_obj.get_io("io"):
            print(f"output: {name:<40} width: {width}")

    def auto_connect_report(self):
        """output the auto-connection results into\
              a report file allocated at current work dir\
                with the name of 'auto_connect.rpt'
        """
        rpt_path = Path().cwd().resolve().joinpath("auto_connect.rpt")
        with rpt_path.open("w") as f:
            f.writelines(self.__top_obj.report_interface_connections())

    @property
    def found_file_changed(self) -> Optional[bool]:
        """return a flag that indicates the RTL files was changed.\

        If any RTL was found changed(add/delete/rename), \
            this flag will be set to `True`

        If the information of the old design was not found, \
                this flag will be set to `None`

        check the log for details when this flag is True

        Returns:
            Optional[bool]: the flag indicating whether the files was changed
        """
        return self.__found_change

    @property
    def get_rtl_type(self) -> Optional[Generator]:
        return self.__rtl_type
