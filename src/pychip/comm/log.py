"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from logging import (
    DEBUG,
    ERROR,
    INFO,
    WARNING,
    FileHandler,
    Formatter,
    Handler,
    StreamHandler,
    getLogger,
)
from pathlib import Path
from typing import ClassVar, Literal, Optional, get_args

from ..comm.types import LogLevel

CHK_FAIL = True
CHK_PASS = False


LOG_LVL_TABLE = {
    "DEBUG": DEBUG,
    "INFO": INFO,
    "WARNING": WARNING,
    "ERROR": ERROR,
}


class Log:
    def __init__(self, level: int, no: int, *args) -> None:
        self.level = level  # Debug,Info,Warning,Error
        self.no = no
        self.args = args


class CountHandler(Handler):
    def __init__(self):
        super().__init__()
        self.debug_cnt = 0
        self.info_cnt = 0
        self.warn_cnt = 0
        self.err_cnt = 0

    def emit(self, record):
        if record.levelno >= ERROR:
            self.err_cnt += 1
        elif record.levelno >= WARNING:
            self.warn_cnt += 1
        elif record.levelno >= INFO:
            self.info_cnt += 1
        elif record.levelno >= DEBUG:
            self.debug_cnt += 1


class PLogger:
    logger_level = INFO
    log_phase = "Parse"
    log_list: ClassVar[list[Log]] = []
    log_list_capacity = 2048  # log 最大存储数量

    pyc_logger = getLogger("PyChip")
    pyc_logger.setLevel(INFO)

    formatter = Formatter("[%(name)s] %(levelname)s-%(message)s")

    cnt_handler = CountHandler()
    cnt_handler.setLevel(INFO)
    pyc_logger.addHandler(cnt_handler)

    st_handler = StreamHandler()
    st_handler.setLevel(INFO)
    st_handler.setFormatter(formatter)
    pyc_logger.addHandler(st_handler)

    file_handler: Optional[FileHandler] = None

    err_cnt = 0
    warn_cnt = 0
    info_cnt = 0
    debug_cnt = 0

    check_list: ClassVar[list[Log]] = []

    @classmethod
    def reset_logger(cls):
        # 初始化logger
        cls.pyc_logger.setLevel(INFO)
        cls.formatter = Formatter("[%(name)s] %(levelname)s-%(message)s")
        cls.st_handler.setLevel(INFO)
        cls.st_handler.setFormatter(cls.formatter)
        cls.cnt_handler.setLevel(INFO)
        cls.disable_filehandler()

    @classmethod
    def set_level(cls, level: int):
        cls.logger_level = level
        cls.pyc_logger.setLevel(level)
        cls.cnt_handler.setLevel(level)
        cls.st_handler.setLevel(level)
        if cls.file_handler is not None:
            cls.file_handler.setLevel(level)

    @classmethod
    def set_filehandler(cls, file_path: str):
        cls.file_handler = FileHandler(filename=file_path, mode="w")
        cls.file_handler.setLevel(cls.logger_level)
        cls.file_handler.setFormatter(cls.formatter)
        cls.pyc_logger.addHandler(cls.file_handler)

    @classmethod
    def disable_filehandler(cls):
        if cls.file_handler is not None:
            cls.pyc_logger.removeHandler(cls.file_handler)
            cls.file_handler = None

    @classmethod
    def set_formatter(cls, fmt):
        cls.formatter = Formatter(fmt)
        cls.st_handler.setFormatter(cls.formatter)
        if cls.file_handler is not None:
            cls.file_handler.setFormatter(cls.formatter)

    @classmethod
    def print_log(cls):
        """
        打印log
        """
        for log in cls.log_list:
            cls.log_proc(log)
        cls.log_list.clear()

        for log in cls.check_list:
            cls.chk_proc(log)
        cls.check_list.clear()

    @classmethod
    def log_proc(cls, log: Log):
        log_func_name = "".join([log.level.name.lower(), "_", f"{log.no:0>3d}"])
        func = cls.__dict__[log_func_name].__get__(None, cls)
        log_msg = f"{log.no:0>3}: {func(*log.args)}"
        if log_msg is not None:
            cls.pyc_logger.log(log.level.value, log_msg)

    @classmethod
    def chk_proc(cls, log: Log):
        log_func_name = "".join(["check_", f"{log.no:0>3d}"])
        func = cls.__dict__[log_func_name].__get__(None, cls)
        fail, msg = func(*log.args)
        if fail:
            cls.pyc_logger.error(f"Checker-{log.no:0>3} Fail: {msg}")
            cls.err_cnt += 1

    @classmethod
    def log(cls, level: int, no: int, msg):
        log_msg = f"{no:0>3}: {msg}"
        cls.pyc_logger.log(level, log_msg)
        return 1

    @classmethod
    def log_statistic(cls):
        result_str = (
            f"################# Log Statistic: #################\n"
            f"DEBUG  : {cls.cnt_handler.debug_cnt}\n"
            f"INFO   : {cls.cnt_handler.info_cnt}\n"
            f"WARNING: {cls.cnt_handler.warn_cnt}\n"
            f"ERROR  : {cls.cnt_handler.err_cnt}\n"
        )

        cls.pyc_logger.info(result_str)
        cls.log_statistic_clr()

    @classmethod
    def log_statistic_clr(cls):
        cls.err_cnt = 0
        cls.warn_cnt = 0
        cls.info_cnt = 0
        cls.debug_cnt = 0

    """
    Checker 处理
    """

    @staticmethod
    def check_001(vec, addr):
        vec_len = len(vec)
        vec_name = vec.__node__.get_full_name_in_module()
        obj = vec.__node__.get_parent_module()
        addr_name = addr.get_name_in_module(obj)
        driver_width = addr.width
        if vec_len > 2**driver_width:
            return (
                CHK_FAIL,
                f"{obj.file_path}: {addr_name}'s width is {driver_width} \
                    which cannot access all [{vec_len}] cells in [{vec_name}]",
            )
        return CHK_PASS, ""

    """
    Log Msg处理
    """

    # DEBUG
    @staticmethod
    def debug_000(msg):
        return msg

    @staticmethod
    def debug_001(loader, driver):
        """
        检查Bundle赋值过程中是否存在不同名称的赋值
        """

        module_name = ".".join(loader.get_parent_module().get_full_path)
        loader_name = loader.get_full_name_in_module()
        driver_name = driver.get_full_name_in_module()

        loader_list = "\n".join(
            map(lambda x: x.get_name_in_container(loader), loader.node_list)
        )
        driver_list = "\n".join(
            map(lambda x: x.get_name_in_container(driver), driver.node_list)
        )

        return (
            f"DEBUG Bundle [{loader_name}] in {module_name}:\n "
            f"cells in {loader_name}:\n"
            f"{loader_list}\ncells in {driver_name}:\n{driver_list}"
        )

    @staticmethod
    def debug_002(if1, if2, node, pos):
        if1_name = if1.get_full_name_in_module()
        if1_module_name = if1.get_parent_module().get_full_path

        if2_name = if2.get_full_name_in_module()
        if2_module_name = if2.get_parent_module().get_full_path

        if pos:
            return (
                f"Input:[{node.get_name_in_container(if1)}] "
                f"in {if1_name} already has driver"
                f"when {if1_module_name}:{if1_name} "
                f"connect with {if2_module_name}:{if2_name}"
            )
        else:
            return (
                f"Input:[{node.get_name_in_container(if2)}] "
                f"in {if2_name} already has driver"
                f"when {if1_module_name}:{if1_name} connect "
                f"with {if2_module_name}:{if2_name}"
            )

    # INFO
    @staticmethod
    def info_000(msg) -> str:
        # return  args[0]
        return msg

    # WARNING
    @staticmethod
    def warning_001(obj, node) -> str:
        return (
            f"{obj.file_path}: Cannot find any driver "
            f"for [{node.get_name_in_module(obj)}]"
        )

    @staticmethod
    def warning_002(node, value):
        """
        声明了负数,却指定了符号位为0
        """
        if len(node.assign_list) > 0:
            parent_module_name = (
                node.assign_list[0].get_parent_module().get_full_path_str()
            )
            return (
                f"Declare a negative number[{value}] but set the "
                f"unsigned flag in module:{parent_module_name}"
            )
        else:
            return None

    @staticmethod
    def warning_003(node):
        """
        语法错误, 将运算结果直接赋值给某个cell
        """
        module_name = ".".join(node.parent_module.get_full_path)
        return (
            f"[{node.get_full_name_in_module()}] in [{module_name}]"
            " is a result of operation, please check it!"
        )

    """
    Direct Warning List
        003~008
    """

    # ERROR

    @staticmethod
    def error_000(msg) -> str:
        return msg

    @staticmethod
    def error_001(loader, driver, obj) -> str:
        """
        非法使用了子模块的内部信号
        """

        loader_name = loader.get_right_expression(obj)
        return f"{loader_name} in {obj.get_full_path} cannot \
            connect the internal signal {driver.get_full_name_in_module()} in\
                  {driver.get_parent_module().get_full_path}"

    @staticmethod
    def error_002(op_name, node, obj) -> str:
        """
        OP Cell的driver个数发生错误
        """
        driver_len = len(node.driver_node_list)
        return (
            f"The operator({op_name}) has {driver_len} "
            f"driver in module {obj.get_full_path}"
        )

    @staticmethod
    def error_003(loader, driver, l_len, d_len):
        """
        执行Bundle的@=函数时, 两个Bundle中的Cell个数不一致
        """
        loader_name = loader.get_full_name_in_module()
        driver_name = driver.get_full_name_in_module()
        return f"The Num of Cell in container[{loader_name}] is {l_len}, \
            which is different with the num of cell in {driver_name}{d_len}"

    @staticmethod
    def error_004(loader, driver):
        """
        Bundle @=操作符中的右值类型错误
        """
        return (
            f"The type({type(driver)}) of the right value in operator '@=' "
            "is inconsistent with Bundle "
            f"{loader.__node__.get_full_name_in_module()}({type(loader)})"
        )

    @staticmethod
    def error_005(node, user_width, value, min_width):
        if node.parent_module is not None:
            parent_module_name = ".".join(node.parent_module.get_full_path)
            return (
                f"The user-set width[{user_width}] of value[{value}] "
                "is smaller than "
                f"needed[{min_width}] in module:{parent_module_name}"
            )
        else:
            return None

    @staticmethod
    def error_006(node, other, op_str):
        """
        操作数类型错误, other必须是int或是Cell
        """
        cell_name = node.get_full_name_in_module()

        return (
            f"The type({type(other)}) of operand[{other}] for "
            f"operator [{op_str}] to ({cell_name}) is illegal, "
            "which must be [int] or [Cell]"
        )

    @staticmethod
    def error_007(node, other):
        """
        向@= 操作数非法
        """
        if other is None:
            return f"Assign [None] to {node.get_full_name_in_module()}"
        else:
            other_node = other.__node__
            if other_node.is_container():
                return (
                    f"Illegal assignment: assigned a container(vector): "
                    f"'{other_node.get_full_name_in_module()}' "
                    f"to wire(reg)'{node.get_full_name_in_module()}'"
                )
            else:
                return (
                    f"Illegal type({type(other_node)}) of operand for '@='"
                    f" to {node.get_full_name_in_module()}"
                )

    @staticmethod
    def error_008():
        """
        cell先后赋值了branch和cell,因此无法继续赋值
        """
        pass

    @staticmethod
    def error_009():
        """
        如果已经存在driver,则需要根据driver和当前的类型判断
        """
        pass

    @staticmethod
    def error_010():
        """
        cell的branch中有else语句,无法追加新的branch
        """
        pass

    @staticmethod
    def error_011(node, op_str):
        """
        使用非法的归约操作符
        """
        return (
            "use illegal operator in reduce method "
            f"for [{node.get_full_name_in_module()}]"
        )

    @staticmethod
    def error_012(node):
        """
        语法错误, 将cell直接赋值给新的变量
        """
        module_name = ".".join(node.parent_module.get_full_path)
        return (
            f"[{node.get_full_name_in_module()}] "
            f"in [{module_name}] is be declared repeatedly!"
            "You may directly assign a cell to new variable"
        )

    @staticmethod
    def error_014(loader, driver):
        return (
            f"cells in container {driver.get_full_name_in_module()} "
            f"are different with {loader.get_full_name_in_module()}"
        )

    """
    Direct ERROR LIST:
        015,17~21
    """

    @staticmethod
    def error_016(node, if_node):
        return (
            f"{if_node.get_parent_module().file_path} :"
            f"cell [{node.get_full_name_in_module()}] is in Interface "
            f"[{if_node.get_full_name_in_module()}] is not IO"
        )


"""
# 配置Logger
"""

LogConfig = Literal[
    "level",
    "log_file",
    "capacity",
]


def log_config(config: LogConfig, value):
    """initialize the PyChip Top execution environment

        Args:
        - config (Literal["level", "log_file", "capacity"]):

            "level": The minimal error level of the \
                information that need to be logged. Defaults to `INFO`.

                legal value:
                    "ERROR"

                    "WARNING"

                    "INFO"

                    "DEBUG"

            - log_file (str, optional): \
                set the file path of the log. \
                    Defaults to `None(disabling file log)`.

            - capacity (int, optional): \
                the capacity of the queue for logging. Defaults to `2048`
    """

    if config == "level":
        if value not in get_args(LogLevel):
            raise ValueError(
                f"the log level must be set as {get_args(LogLevel)}"
            )
        else:
            PLogger.set_level(LOG_LVL_TABLE[value])
    elif config == "log_file":
        if value is None:
            PLogger.disable_filehandler()
        elif type(value) is not str:
            raise TypeError("the log file must be a string of file path")
        elif PLogger.file_handler is None:
            file_path = Path(value).resolve()
            if not file_path.is_dir():
                raise ValueError(
                    f"cannot use the directory path: {file_path} for log file"
                )
            PLogger.set_filehandler(str(file_path))
        else:
            PLogger.disable_filehandler()
            PLogger.set_filehandler(str(file_path))
    elif config == "capacity":
        if type(value) is not int:
            raise TypeError("the log capacity must be a int")
        if value < 100:
            raise ValueError("the log capacity is too small (< 100)")
        PLogger.log_list_capacity = value
    else:
        raise ValueError(f"the config must in {get_args(LogConfig)}")


"""
间接 Log
"""


def append_log(log: Log):
    """
    向logger表中添加log
    """
    if PLogger.log_list_capacity > 0:
        PLogger.log_list.append(log)
    elif PLogger.log_list_capacity == 0:
        log_error(
            0,
            (
                "Remaining space of log buffer are zero,"
                "please check the log num or inc "
                "the parameter [log_cap]"
            ),
        )

    PLogger.log_list_capacity -= 1

    return 1


def add_debug(no: int, *args):
    PLogger.debug_cnt += append_log(Log(DEBUG, no, *args))


def add_info(no: int, *args):
    PLogger.info_cnt += append_log(Log(INFO, no, *args))


def add_warning(no: int, *args):
    PLogger.warn_cnt += append_log(Log(WARNING, no, *args))


def add_error(no: int, *args):
    PLogger.err_cnt += append_log(Log(ERROR, no, *args))


def add_check(no: int, *args):
    PLogger.check_list.append(Log(ERROR, no, *args))


"""
直接log
"""


def log_error(no: int, msg):
    PLogger.err_cnt += PLogger.log(ERROR, no, msg)


def log_warning(no: int, msg):
    PLogger.warn_cnt += PLogger.log(WARNING, no, msg)


def log_info(no: int, msg):
    PLogger.info_cnt += PLogger.log(INFO, no, msg)


def log_debug(no: int, msg):
    PLogger.debug_cnt += PLogger.log(DEBUG, no, msg)
