from pychip import *
from .cmp_str import cmp_str
from .rtl2str import rtl_files2str

def top_cmp(top_module,rtl_type="sv",verilog_string="",sverilog_string=""):
    top = Top(PYCHIP_ERROR).rtl_gen(top_module,rtl_type=rtl_type)
    final_content = rtl_files2str(top.file_list)
    golden_string = verilog_string if rtl_type == "v" else sverilog_string
    return cmp_str(golden_string,final_content,"golden","rtl_gen")