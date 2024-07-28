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


class CLI:
    def __init__(self) -> None:
        self.parser: argparse.ArgumentParser = self.create_parser()
        self.options: argparse.Namespace = argparse.Namespace()
        self.usr_cmd: list[str] = []
        self.design_file: Path = Path("")
        self.log_file: Optional[Path] = None

    def create_parser(self):
        parser = argparse.ArgumentParser(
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
            "design_file",
            help="specify the python file implementing design",
        )

        return parser

    def config_logger(self):
        pass

    def history_clear(self):
        # TODO, 将.pychip 文件放到执行模块的目录下
        # 每次清理只清理执行模块对应的目录
        pass

    def parse(self) -> tuple[bool, Optional[str]]:
        self.options, self.usr_cmd = self.parser.parse_known_args(sys.argv[1:])

        if self.options.log is not None:
            self.log_file = Path(self.options.log).resolve()
            if self.log_file.is_dir():
                return False, "cannot use a directory for the log file path"

        self.design_file = Path(self.options.design_file).resolve()
        if not self.design_file.exists():
            return False, f"cannot find the design file: {self.design_file}!"

        if self.options.log_cap < 100:
            return (
                False,
                "log capacity is too small(< 100), please Check!",
            )

        return True, None

    def design_compile(self):
        with self.design_file.open() as f:
            code_string = f.read()

        code = compile(code_string, str(self.design_file), "exec")

        return code

    def run(self):
        # TODO set the logger
        self.config_logger()
        if self.options.history_clr:
            self.history_clear()

        sys.path.insert(0, str(self.design_file))
        usr_argv = [str(self.design_file)]
        usr_argv.extend(self.usr_cmd)
        sys.argv = usr_argv

        # set the env for user code
        main_mod = types.ModuleType("__main__")
        setattr(main_mod, "__file__", str(self.design_file))  # noqa: B010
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
