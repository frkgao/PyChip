from pychip import *
from .cmp_str import cmp_str
from .rtl2str import rtl_files2str
import pytest

def top_cmp(top_module,rtl_type="sv",verilog_string="",sverilog_string=""):
    top = Top(PYCHIP_ERROR)
    top = top.rtl_gen(top_module,rtl_type=rtl_type)
    final_content = rtl_files2str(top.file_list)
    golden_string = verilog_string if rtl_type == "v" else sverilog_string
    return cmp_str(golden_string,final_content,"golden","rtl_gen")


@pytest.fixture(scope="function")
def get_top():
    """generate top module for every task
    """
    def _make_top(top,rtl_type):
        print("\n==============\nStart generate top\n=================\n")
        return Top(PYCHIP_INFO).rtl_gen(top,rtl_type)

    return _make_top


@pytest.fixture(scope="function")
def top_cmp_fixt(get_top,request):
    """get parameters and compare rtl file with golden string

    Returns:
        _type_: bool
    """
    top_module = request.param[0]
    rtl_type = request.param[1]
    verilog_string = request.param[2]
    sverilog_string = request.param[3]

    top = get_top(top_module,rtl_type)
    final_content = rtl_files2str(top.file_list)
    golden_string = verilog_string if rtl_type == "v" else sverilog_string
    return cmp_str(golden_string,final_content,"golden","rtl_gen")