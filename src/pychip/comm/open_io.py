"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from collections.abc import Iterable
from contextlib import contextmanager
from pathlib import Path
from typing import Literal, Optional

from pychip.comm.comm import singleton


def file_header(file: str) -> str:
    return f"// target_file::{Path(file).name}\n"


@singleton
class StreamPool:
    def __init__(self) -> None:
        self.pool: dict[str, list[str]] = {}
        self.curr_list: list[str] = []
        self.out: Optional[str] = None

    def restart(self):
        self.clear()
        self.curr_list = []
        self.out = None

    def writelines(self, lines: Iterable[str]):
        self.curr_list.extend(lines)

    def write(self, line: str):
        self.curr_list.append(line)

    def open_file(self, file: str):
        if file not in self.pool:
            self.pool[file] = [file_header(file)]
        self.curr_list = self.pool[file]

    def __str__(self) -> str:
        if self.out is not None:
            return self.out

        all_strings: list[str] = []

        for _, file_strings in self.pool.items():
            all_strings.extend(file_strings)

        self.out = "".join(all_strings)
        self.clear()

        return self.out

    def __repr__(self) -> str:
        return self.__str__()

    def close(self):
        pass

    def clear(self):
        for _, file_strings in self.pool.items():
            file_strings.clear()
        self.pool.clear()


@contextmanager
def open_stream(file: str, mode: str):
    stream = StreamPool()
    stream.open_file(file)
    yield stream
    stream.close()


class NullStream:
    def writelines(self, lines: Iterable[str]):
        pass

    def write(self, line: str):
        pass

    def open_file(self, file: str):
        pass


@contextmanager
def open_null(file: str, mode: str):
    yield NullStream()


open_io = open_null


def io_handler_set(target: Literal["file", "stream"]) -> None:
    global open_io
    if open_io is not open_null:
        raise Exception("Error! cannot re-generate the PyChip module")
    open_io = open if target == "file" else open_stream


def reset_open_io():
    global open_io
    open_io = open_null
