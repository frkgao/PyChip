
from pathlib import Path
from typing import List, get_args

from pychip.generator.verilog_gen import VerilogGenerator
from pychip.comm.open_io import file_header

SIZE_1KB= 1024
SIZE_1MB= 1_048_576
FILE_LIMIT = SIZE_1MB

def rtl2str(filepath:str) -> str:
    path = Path(filepath).resolve()

    if not path.exists():
        raise Exception(f"Error! File: {path} doesn't exist!")

    if not path.is_file():
        raise Exception(f"Error! File: {path} is not a file!")

    if (size:=path.stat().st_size) > FILE_LIMIT:
        path.unlink()
        raise Exception(
                f"Error! File size of {path} is {size}, which "
                f"excesses the limitation of {FILE_LIMIT} bytes"
            )

    # check the suffix
    if path.suffix[1:] not in get_args(VerilogGenerator):
        return (f"Error! The suffix of {str(path)} is not "
                f"consistent with Generator{get_args(VerilogGenerator)}")
    else:
        content: List[str] = []
        with path.open() as f:
            content.append(file_header(str(path)))
            content.extend(f.readlines())

        path.unlink() # 处理完删除文件
        return "".join(content)

def rtl_files2str(file_list:List[str]) -> str:
    files_content = []
    for file in file_list:
        files_content.append(rtl2str(file))
    return "".join(files_content)
