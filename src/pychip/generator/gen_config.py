"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from pychip.generator.sv_gen import obj_sv_proc

# from pychip.generator.vlog_gen import obj_vlog_proc
__all__ = []

rtl_engine = {"sv": obj_sv_proc, "v": None}
