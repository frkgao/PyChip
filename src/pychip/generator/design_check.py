"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from ..backend.node import ContainerNode, RegNode, WireNode
from ..backend.obj import Obj
from ..comm.exception import PyChipSystemError
from ..comm.log import log_error, log_warning
from .design_errors import (
    ClkMiss,
    ContainerIOMismatch,
    DuplicatedDefaultBranch,
    DuplicatedSig,
    LargerRstValue,
    PyChipDesignError,
    RstMiss,
    UnDriven,
    ZeroWidthSignal,
)


def check_design(top: Obj) -> bool:
    # 遍历所有模块检查其中所有的节点是否合法
    # PASS: False
    # FAIL: True
    try:
        obj_list = top.get_all_obj()
        obj_list.reverse()
        for obj in obj_list:
            obj_check(obj)
    except PyChipDesignError as e:
        log_error(e.no, e.msg)
        return True
    return False


def name_width_checker(node: WireNode, obj: Obj):
    cell_name_set = Obj._module_pool[obj.module_name]
    node_name: str = node.get_name_in_module(obj)

    if node.width < 1:
        raise ZeroWidthSignal(
            f"{obj.file_path}: Found a signal [{node_name}] "
            f"(original name in design: {node.get_original_name()})"
            f"whose width is 0!"
        )

    node.width_sign_check_start(obj)

    if node_name in cell_name_set:
        raise DuplicatedSig(
            f"{obj.file_path}: Found a signal [{node_name}] "
            f"(original name in design: {node.get_original_name()})"
            f" declared many times in module: {obj.get_module_name()}!"
        )

    cell_name_set.add(node_name)


def reg_clk_rst_checker(node: RegNode, obj: Obj):
    """check the clk and reset for register
    1. must set a clk source for reg or module
    2. must set a rst source for reg or module
    3. the width of the reg >= the width of reset value
    """
    if node.default_clk is None and obj.default_clk is None:
        raise ClkMiss(
            f"{obj.file_path}: cannot found the clock "
            f"for Register [{node.get_original_name()}] "
            f"defined in [{obj.get_module_name()}]!"
        )
    elif node.default_clk is None:
        node.default_clk = obj.default_clk

    if not node.reset_flag:
        return

    if node.default_rst is None and obj.default_rst is None:
        raise RstMiss(
            f"{obj.file_path}: cannot found the clock "
            f"for Register [{node.get_original_name()}] "
            f"defined in [{obj.get_module_name()}]!"
        )
    elif node.default_rst is None:
        node.default_rst = obj.default_rst

    if node.reset_flag and node.width < node.reset_value.min_width:
        raise LargerRstValue(
            f"{obj.file_path}: The width of the Register:"
            f"[{node.get_original_name()}] is small than that of its "
            f"reset_value: [{node.reset_value.get_full_name_in_module()}],"
            f" in [{obj.get_module_name()}]!"
        )


def driver_checker(node: WireNode, obj: Obj):
    if not node.no_driver:
        return

    raise UnDriven(
        f"{obj.file_path}: cannot found the driver for :"
        f"the signal:[{node.get_original_name()}] "
        f" in [{obj.get_module_name()}]!"
    )


def reg_branch_checker(node: RegNode, obj: Obj):
    if (
        not node.assign_list_empty
        and (branch_drv := node.branch_driver) is not None
        and branch_drv.have_default_branch
    ):
        raise DuplicatedDefaultBranch(
            f"{obj.file_path}: for signal: [{node.get_full_name_in_module()}] "
            f"in module: [{obj.get_module_name()}], there is a assignment"
            "and branch expression with the else branch",
        )


def reg_checker(node: RegNode, obj: Obj):
    name_width_checker(node, obj)
    driver_checker(node, obj)
    reg_branch_checker(node, obj)
    reg_clk_rst_checker(node, obj)


def wire_checker(node: WireNode, obj: Obj):
    name_width_checker(node, obj)
    driver_checker(node, obj)


def group_checker(container: ContainerNode, obj: Obj):
    if container.branch_driver is None and container.assign_list_empty:
        raise UnDriven(
            f"{obj.file_path}: cannot found the driver for :"
            f"the container:[{container.get_original_name()}] "
            f" in [{obj.get_module_name()}]!"
        )


def container_checker(node: ContainerNode, obj: Obj):
    node.member_partition()

    reg_num = len(node.reg_list) + len(node.reg_init_list)

    if len(node.wire_list) + reg_num > 0:
        group_checker(node, obj)

    if reg_num > 0:
        reg_branch_checker(node, obj)

    group_list = node.wire_list + node.reg_list + node.reg_init_list

    for member in group_list:
        name_width_checker(member, obj)

    if node.parent_container is None:
        is_container_io = node.is_io()
        for member in node.node_list:
            if member.is_io() != is_container_io:
                # the input will be check at the parent module
                # so that we should use the information in node
                # for reporting
                raise ContainerIOMismatch(
                    99,
                    f"{node.get_parent_module().file_path}:"
                    "found io type mismatch in container "
                    f"{node.get_full_name_in_module()}",
                )

    for member in node.independent_list:
        NODE_CHECKER_TABLE[member.get_node_type_idx](member, obj)


NODE_CHECKER_TABLE = (wire_checker, reg_checker, container_checker)


def obj_check(obj: Obj):
    if obj.get_full_path == []:
        raise PyChipSystemError(
            f"{obj.file_path}: Cannot find the hierarchy "
            f"of the module[{obj.module_name}]"
        )

    if obj.obj_name == "":
        raise PyChipSystemError(
            f"{obj.file_path}: Cannot find the obj name "
            f"of the module[{obj.module_name}]"
        )

    obj.gen_module_no()
    cell_name_set = Obj._module_pool[obj.module_name]
    cell_name_set.clear()

    if len(obj.output_list) == 0 and len(obj.inout_list) == 0:
        log_warning(
            8,
            f"{obj.file_path}: "
            f"{obj.get_module_name()} doesn't have output port",
        )

    for member in obj.input_list:
        if isinstance(member, ContainerNode):
            for node in member.node_list:
                name_width_checker(node, obj)
        else:
            name_width_checker(member, obj)

    for member in obj.output_list:
        NODE_CHECKER_TABLE[member.get_node_type_idx](member, obj)

    for member in obj.inout_list:
        NODE_CHECKER_TABLE[member.get_node_type_idx](member, obj)

    for member in obj.internal_node_list:
        NODE_CHECKER_TABLE[member.get_node_type_idx](member, obj)

    for sub_module in obj.son_obj_list:
        if len(sub_module.input_list) == 0:
            log_warning(
                9,
                f"{sub_module.file_path}: "
                f"{sub_module.get_module_name()} doesn't have input port",
            )

        for member in sub_module.input_list:
            NODE_CHECKER_TABLE[member.get_node_type_idx](member, obj)
