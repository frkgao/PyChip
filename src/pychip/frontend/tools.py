"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from ..backend.obj import Obj
from ..comm.log import PLogger, log_config
from ..comm.open_io import StreamPool, io_handler_set, reset_open_io
from ..generator.design_check import check_design
from ..generator.gen_config import get_generator
from ..generator.verilog_gen import VerilogGenerator
from .base_module import BaseModule, _all_modules_types
from .bundle import _all_container_types


def _init_hierarchy(top: Obj):
    stack = [top]
    while len(stack) > 0:
        stack_top = stack.pop()
        for obj in stack_top.son_obj_list:
            obj.hierarchy_in_design.extend(stack_top.hierarchy_in_design)
            obj.hierarchy_in_design.append(stack_top.obj_name)
        stack.extend(stack_top.son_obj_list)


def _get_verilog(module: BaseModule, rtl_type: VerilogGenerator) -> str:
    StreamPool().restart()
    top_obj = module.__obj__
    top_obj.set_obj_name(module.__class__.__name__)
    top_obj.top_module = True
    _init_hierarchy(top_obj)
    log_config()
    PLogger.print_log()
    PLogger.log_statistic_clr()
    if PLogger.err_cnt > 0:
        return "Found Error! Please check the log"
    io_handler_set("stream")  # redirect IO
    file_list = []
    bb_file_list = []

    if check_design(top_obj):
        design_clear()
        return "Design Check Failed!"

    get_generator(rtl_type)(top_obj, file_list, bb_file_list)
    design_clear()
    return str(StreamPool())


def get_verilog(module: BaseModule):
    return _get_verilog(module, "v")


def get_sverilog(module: BaseModule):
    return _get_verilog(module, "sv")


def design_clear():
    _all_modules_types.clear()
    _all_container_types.clear()
    BaseModule._BaseModule__args_dic.clear()  # type: ignore
    BaseModule._BaseModule__module_no_dic.clear()  # type: ignore
    reset_open_io()
