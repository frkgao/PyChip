"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

"""处理log的函数

    格式:
    def log_name(node,obj,...):
        # 函数注释必须遵循以下格式
        '''
            no = 0              # int, log编号
            description = ""    # str, 描述log含义
        '''

        # 处理log的代码
        code
"""


class PyChipLogError:
    @staticmethod
    def error(msg: str):
        """
        no = 0
        description = "the default error log for reporting errors, \
            should only be used for system error massage"
        """
        return msg

    @staticmethod
    def access_internal_signal(loader, driver, obj):
        """
        no = 1
        description = "access the internal signal in a sub-module"
        """
        loader_name = loader.get_right_expression(obj)
        return (
            f"{loader_name} in {obj.get_full_path} cannot connect with "
            f"the internal signal {driver.get_full_name_in_module()}"
            f"in {driver.get_parent_module().get_full_path}"
        )

    @staticmethod
    def error_002(op_name, node, obj) -> str:
        """
        no = 2
        description = "access the internal signal of a sub-module"
        """
        driver_len = len(node.driver_node_list)
        return (
            f"The operator({op_name}) has {driver_len} "
            f"driver in module {obj.get_full_path}"
        )


class PyChipLogWarning:
    pass


class PyChipLogInfo:
    @staticmethod
    def default_info(msg: str):
        """
        no = 0
        description = "the default info log for reporting information"
        """
        return msg


class PyChipLogDebug:
    pass


class PyChipLogChecker:
    pass
