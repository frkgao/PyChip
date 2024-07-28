"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

import argparse
import sys
import types
from pathlib import Path
from typing import Optional

from . import __version__
from .comm.comm import DESIGN_FILE
from .comm.log import log_config


class CLI:
    def __init__(self) -> None:
        self.parser: argparse.ArgumentParser = self.create_parser()
        self.options: argparse.Namespace = argparse.Namespace()
        self.usr_cmd: list[str] = []
        self.top_file: Path = Path("")
        self.log_file: Optional[Path] = None

    def create_parser(self):
        parser = argparse.ArgumentParser(
            description=(
                "Attention! the positional argument [top] "
                "must appear behind all other options"
            ),
            prog="python -m pychip",
            allow_abbrev=False,
        )
        parser.add_argument(
            "-v",
            "--version",
            action="version",
            version=__version__,
            help="show version of PyChip",
        )

        parser.add_argument(
            "--log",
            help="enable and set the log file path for logger",
        )

        parser.add_argument(
            "--log_lvl",
            choices=["DEBUG", "INFO", "WARNING", "ERROR"],
            default="INFO",
            help="set the minimal error level for the logger",
        )

        parser.add_argument(
            "--log_cap",
            type=int,
            default=2048,
            help="set the capacity of the queue in logger",
        )

        parser.add_argument(
            "--history_clr",
            action="store_true",
            default=False,
            help="find and clean the history files ",
        )

        parser.add_argument(
            "top",
            help="specify the python file implementing the top design",
        )

        return parser

    def config_logger(self):
        log_config("level", self.options.log_lvl)
        log_config("capacity", self.options.log_cap)
        log_config("log_file", self.options.log)

    def history_clear(self):
        # TODO, 将.pychip 文件放到执行模块的目录下
        # 每次清理只清理执行模块对应的目录
        tmp_dir = self.top_file.parent.joinpath(".pychip")
        design_file = tmp_dir.joinpath(DESIGN_FILE)
        print(design_file)

    def parse(self) -> tuple[bool, Optional[str]]:
        options, _ = self.parser.parse_known_args(sys.argv[1:])
        top_file = options.top
        # the position where the top_file first appear
        # is the end of pychip options, the rest arguments
        # are used by user's code
        idx = sys.argv.index(top_file)
        self.options = self.parser.parse_args(sys.argv[1 : idx + 1])
        self.usr_cmd = sys.argv[idx + 1 :]

        if self.options.log is not None:
            self.log_file = Path(self.options.log).resolve()
            if self.log_file.is_dir():
                return (
                    False,
                    (
                        f"cannot use a directory: {self.log_file} "
                        "for the log file path"
                    ),
                )

        self.top_file = Path(self.options.top).resolve()
        if not self.top_file.exists():
            return False, f"cannot find the design file: {self.top_file}!"

        if not self.top_file.is_file():
            return (
                False,
                f"argument TOP received: {self.top_file} is not a file path!",
            )

        if self.options.log_cap < 100:
            return (
                False,
                "log capacity is too small(< 100), please Check!",
            )

        return True, None

    def design_compile(self):
        with self.top_file.open() as f:
            code_string = f.read()

        code = compile(code_string, str(self.top_file), "exec")

        return code

    def run(self):
        self.config_logger()
        if self.options.history_clr:
            self.history_clear()

        # set the env for user code
        sys.path.insert(0, str(self.top_file))
        usr_argv = [str(self.top_file)]
        usr_argv.extend(self.usr_cmd)
        sys.argv = usr_argv

        main_mod = types.ModuleType("__main__")
        setattr(main_mod, "__file__", str(self.top_file))  # noqa: B010
        setattr(main_mod, "__builtins__", globals()["__builtins__"])  # noqa: B010
        sys.modules["__main__"] = sys.modules["__mp_main__"] = main_mod

        code = self.design_compile()

        exec(code, main_mod.__dict__)


def main():
    cli = CLI()
    success, err_msg = cli.parse()
    if not success:
        print(err_msg)
        sys.exit(1)

    try:
        cli.run()

    # TODO, 捕捉PyChip Error

    finally:
        pass
