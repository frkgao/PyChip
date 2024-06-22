"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

import argparse
from typing import TypedDict

import tomli

# from log_funcs import (
#     PyChipLogDebug,
#     PyChipLogError,
#     PyChipLogInfo,
#     PyChipLogWarning,
# )


class Log(TypedDict):
    no: str  # log 编号
    name: str  # log名
    logic: str  # log需要的逻辑, 是一段python函数名
    description: str  # log描述
    location: str  # log所在的源代码位置


class LogConfig(TypedDict):
    title: str
    version: str
    error: list[Log]
    warning: list[Log]
    info: list[Log]
    debug: list[Log]


def config_parse(file: str) -> LogConfig:
    with open(file, mode="rb") as f:
        config: LogConfig = tomli.load(f)  # type: ignore

    return config


if __name__ == "__main__":
    arg_parser = argparse.ArgumentParser(
        description="The script for processing the logging configurations"
    )

    arg_parser.add_argument(
        "file", type=str, help="the path of the configuration TOML file"
    )

    args = arg_parser.parse_args()

    if args.file != "":
        print(f"Parse Log Configuration file: {args.file}")
        log_config = config_parse(args.file)
        print(f"{log_config['title']}")
        print(f"version: {log_config['version']}")
