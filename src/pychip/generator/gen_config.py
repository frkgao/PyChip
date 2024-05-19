"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from typing import Callable, Dict, Literal, get_args

from pychip.backend.obj import Obj
from pychip.comm.types import FileList
from pychip.generator.verilog_gen import (
    VlogGenerator,
    config_node_type_func,
    obj_sv_entry,
    obj_v_entry,
)

__all__ = []

"""For people who want to add other generators to pychip
    1. add the file format in `Generator`
    2. add the generator entry into the `generator_engines`
    3. configure your generator in `get_generator`
"""

Generator = Literal[VlogGenerator]

generator_engines: Dict[
    Generator, Callable[[Obj, FileList, FileList], None]
] = {
    "sv": obj_sv_entry,
    "v": obj_v_entry,
}


def get_generator(
    rtl_type: Generator,
) -> Callable[[Obj, FileList, FileList], None]:
    """Dispatch the generator

    Args:
        rtl_type (Generator): the target generator in str format

    Returns:
        Callable[[Obj,FileList,FileList],None]: the generator selected
    """
    # configure the vlog generator
    if rtl_type in get_args(VlogGenerator):
        config_node_type_func(rtl_type)
    else:
        raise Exception("illegal RTL type!")

    return generator_engines[rtl_type]
