"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from typing import Callable, Iterable, List, Literal, Optional, Union

from pychip.backend.base_node import BaseNode, BranchTree
from pychip.backend.node import (
    ContainerNode,
    MemoryNode,
    OperatorNode,
    RegNode,
    RstEdge,
    WireNode,
)
from pychip.backend.obj import Obj
from pychip.comm.comm import PRINT_TAG_NUM, get_file_info, remove_brackets
from pychip.comm.log import DEBUG, ERROR, WARNING
from pychip.comm.types import FileList

__all__ = []


get_node_type: Optional[Callable[[WireNode], str]] = None
always_comb_str: str = None
always_ff_str: str = None
get_assign_expr: Optional[Callable[[Obj, WireNode, BaseNode, str], str]] = None

block_assign = "="
non_block_assign = "<="

VlogGenerator = Literal["sv", "v"]


def get_sv_assign_expr(
    obj: Obj, node: WireNode, expr: BaseNode, assign_type: str
) -> str:
    loader_name = node.get_name_in_module(obj)
    driver_name = remove_brackets(expr.get_name_in_module(obj))
    return f"{loader_name} {assign_type} {driver_name}"


def get_vlog_assign_expr(
    obj: Obj, node: WireNode, expr: BaseNode, assign_type: str
) -> str:
    loader_name = node.get_name_in_module(obj)
    if expr.is_singleton():
        driver_name = f"{node.width}'b{expr.value}"
    else:
        driver_name = remove_brackets(expr.get_name_in_module(obj))

    return f"{loader_name} {assign_type} {driver_name}"


def config_node_type_func(vlog_type: VlogGenerator) -> None:
    global get_node_type
    global always_comb_str
    global always_ff_str
    global get_assign_expr

    if vlog_type == "sv":

        def get_node_type(node: WireNode):
            return "logic"

        get_assign_expr = get_sv_assign_expr
        always_ff_str = "always_ff"
        always_comb_str = "always_comb"
    else:

        def get_node_type(node: WireNode):
            return node.get_type_in_verilog()

        get_assign_expr = get_vlog_assign_expr
        always_ff_str = "always"
        always_comb_str = "always @(*)"


def obj_sv_entry(obj: Obj, file_list: FileList, bb_file_list: FileList) -> None:
    obj_vlog_proc(obj, file_list, bb_file_list, "sv")


def obj_v_entry(obj: Obj, file_list: FileList, bb_file_list: FileList) -> None:
    obj_vlog_proc(obj, file_list, bb_file_list, "v")


def obj_vlog_proc(
    obj: Obj,
    file_list: FileList,
    bb_file_list: FileList,
    rtl_type: Literal["sv", "v"],
) -> None:
    if obj.rtl_gen_enable:
        print_en, obj.module_no = obj.get_module_no()

        # 必须等子模块都获取完module_no后，父模块才能开始rtl_gen
        for sub_module in obj.son_obj_list:
            obj_vlog_proc(sub_module, file_list, bb_file_list, rtl_type)

        if print_en:
            rtl_dir, rtl_name = get_file_info(obj.file_path)
            rtl_file_name = f"{obj.module_name}.{rtl_type}"
            rtl_full_path = str(rtl_dir.joinpath(rtl_file_name))
            if obj.module_no == 0:
                file_list.append(rtl_full_path)
            file_mode = "w" if obj.module_no == 0 else "a"
            verilog_gen(obj, rtl_full_path, file_mode)
    else:
        # 黑盒不生产RTL代码，但是需要将模块加入bb_file_list
        if len(obj.module_no_list) == 0:
            bb_file_list.append(obj.file_path)
            obj.module_no_list.append(obj.args_no)


def verilog_gen(obj: Obj, rtl_full_path: str, file_mode: str) -> None:
    """
    生成一个模块的RTL代码(systemVerilog 或 Verilog)
    """

    obj_full_path = ".".join(obj.get_full_path)
    DEBUG(
        0,
        f"## RTL Gen, Module Name : {obj_full_path} ##",
    )
    with open(rtl_full_path, file_mode) as f:
        # 生成Module头和IO列表和内部信号列表
        f.writelines(module_begin(obj))
        # 生成cell的表达式
        f.writelines(internal_expression_gen(obj, obj.internal_node_list))
        for sub_module in obj.son_obj_list:
            if len(sub_module.input_list) == 0:
                WARNING(
                    9, f"{sub_module.get_module_name()} doesn't have input port"
                )
            f.writelines(input_expression_gen(obj, sub_module.input_list))
            f.writelines(input_expression_gen(obj, sub_module.inout_list))
            f.writelines(sub_module_gen(sub_module, obj))
        if len(obj.output_list) == 0 and len(obj.inout_list) == 0:
            WARNING(8, f"{obj.get_module_name()} doesn't have output port")
        f.writelines(output_expression_gen(obj, obj.output_list))
        f.write(
            f"\n\nendmodule\n// -- Module [{obj.get_module_name()}] End -- //\n"
        )


def node_list_expression_gen(obj: Obj, node_list: List[WireNode]):
    tmp_list = []
    for node in node_list:
        tmp_list.extend(node_expression_gen(obj, node))
    return tmp_list


def input_expression_gen(parent_obj: Obj, node_list: List[WireNode]):
    """生成子模块中input的表达式, obj为父模块"""
    tmp_list = []
    for node in node_list:
        if node.concise_input_declare(parent_obj):
            # 如果发现driver里只有直接赋值，且赋值的对象是一个普通的cell
            # 则不需要额外打印assign语句
            continue
        tmp_list.extend(node_expression_gen(parent_obj, node))
    return tmp_list


def output_expression_gen(obj: Obj, node_list: List[WireNode]):
    """生成本模块中output的表达式,obj为本模块"""
    tmp_list = []
    for node in node_list:
        if node.concise_output_expr(obj):
            continue

        tmp_list.extend(node_expression_gen(obj, node))
    return tmp_list


def internal_expression_gen(obj: Obj, node_list: List[WireNode]):
    """生成本模块中internal的表达式,obj为本模块"""
    tmp_list = []
    for node in node_list:
        if node.auto:
            # 对于自动连线产生的container
            # 不需要生成表达式
            # 可以直接连到output或input
            continue
        tmp_list.extend(node_expression_gen(obj, node))
    return tmp_list


def module_begin(module: Obj) -> List:
    """
    生成模块头、IO列表、内部信号列表
    """

    wr_list = [("module " + module.get_module_name())]
    wr_list.append("(\n")
    # 生成IO列表
    for node in module.io_list:
        wr_list.extend(io_declare(node))

    if len(module.io_list) > 0:
        wr_list[-1] = " " + wr_list[-1][1:]

    wr_list.append(");\n\n")

    # 内部信号声明
    for node in module.internal_node_list:
        wr_list.extend(internal_signal_declare(module, node))

    for sub_module in module.son_obj_list:
        for node in sub_module.io_list:
            wr_list.extend(io_declare_in_upper_module(module, node))

    wr_list.append("\n")
    return wr_list


def sub_module_gen(module: Obj, parent_module: Obj) -> List:
    """
    例化子模块
    """

    module_name = module.get_module_name()

    sub_module_list = [module_name, " "]

    # 生成参数列表，用于Black Box
    if module.parameter_list is not None:
        # 存在参数列表
        sub_module_list.append("#(\n")

        for para in module.parameter_list:
            sub_module_list.append(f"    .{para.name:20}({para.value:20})")
            sub_module_list.append(",\n")

        sub_module_list[-1] = "\n"

        sub_module_list.append(")\n")

    # 生成inst name
    inst_name = module.obj_name
    sub_module_list.append(inst_name)
    sub_module_list.append("(\n")

    for node in module.io_list:
        sub_module_list.extend(submodule_io_inst(parent_module, node))

    if len(module.io_list) > 0:
        sub_module_list[-1] = "\n"

    sub_module_list.append(");\n\n")

    return sub_module_list


def unpack_container_signal(func, node_list, Obj=None):
    tmp_list = []
    for sub_node in node_list:
        if Obj is None:
            tmp_list.extend(func(sub_node))
        else:
            tmp_list.extend(func(Obj, sub_node))
    return tmp_list


def io_declare(node: WireNode):
    """定义本模块的端口"""
    if node.is_container():
        return unpack_container_signal(io_declare, node.node_list)
    if node.is_input():
        io_str = "input"
    elif node.is_output():
        io_str = "output"
    else:
        io_str = "inout"
        # if node.get_parent_module().top_module == False:
        #     ERROR(
        #         19, f"Find inout signal[{node.get_full_name_in_module()}] in \
        #          [{'.'.join(node.get_parent_module().get_full_path)}], \
        #          but inout type can only be declared in TOP module.")

    width_str = f" [{node.width-1}:0]" if node.width > 1 else ""
    sign_str = "signed" if node.signed else "      "
    return (
        f"    {io_str:<7}{get_node_type(node)} {sign_str} {width_str:<12}",
        f"{node.get_full_name_in_module():<24}",
        f", //{node.get_type_str():<8} * {node.get_original_name()}\n",
    )


def signal_declare(obj: Obj, node: WireNode) -> Iterable[str]:
    width_str = f"[{node.width-1}:0]" if node.width > 1 else ""
    sign_str = "signed" if node.signed else "      "
    return (
        f"{get_node_type(node)} {sign_str} {width_str:<16}"
        f"{node.get_name_in_module(obj):<24}; "
        f"// {node.get_type_str():<8} * {node.get_original_name()}\n",
    )


def internal_signal_declare(obj: Obj, node: WireNode) -> Iterable[str]:
    """定义模块的内部信号"""
    if node.is_container():
        return unpack_container_signal(
            internal_signal_declare, node.node_list, obj
        )
    if node.is_memory():
        return memory_declare(node)

    return signal_declare(obj, node)


def io_declare_in_upper_module(obj: Obj, node: WireNode):
    """定义本模块中子模块的端口信号"""
    if node.is_container():
        return unpack_container_signal(
            io_declare_in_upper_module, node.node_list, obj
        )

    # 对于子模块的io来说，如果可以确认其driver和loader为单一cell
    # 则可以不在上层声明该信号
    if node.concise_input_declare(obj) or node.concise_output_declare(obj):
        return ""

    return signal_declare(obj, node)


def memory_declare(node: MemoryNode):
    """定义本模块中的memory信号，只能是内部信号"""
    cell_name = node.get_full_name_in_module()
    width_str = f"[{node.mem_width - 1}:0]" if node.mem_width > 1 else ""
    return (
        f"{get_node_type(node)} {width_str:<15}{cell_name} "
        f"[{node.mem_depth}]; // memory\n",
    )


def submodule_io_inst(obj: Obj, node: WireNode) -> Iterable[str]:
    """例化子模块的端口列表"""

    if node.is_container():
        return unpack_container_signal(submodule_io_inst, node.node_list, obj)

    if node.concise_input_declare(obj):
        return (
            f"    .{node.get_full_name_in_module():<24} ",
            f"({node.assign_list[0].get_full_name_in_module()})",
            ",\n",
        )
    elif node.concise_output_declare(obj):
        return (
            f"    .{node.get_full_name_in_module():<24} ",
            f"({node.loaders[0].get_full_name_in_module()})",
            ",\n",
        )
    else:
        return (
            f"    .{node.get_full_name_in_module():<24} ",
            f"({node.get_name_in_upper_module()})",
            ",\n",
        )


def branch_expression_gen(
    obj: Obj,
    load_node: WireNode,
    driver_node: WireNode,
    assign_type: str,
    indent_idx: int,
):
    if driver_node is None:
        ERROR(
            0,
            (
                f"{obj.get_full_path_str()}, Cannot find driver for "
                f"{load_node.get_full_name_in_module()}"
            ),
        )
        return ""
    return (
        f"{' ' * PRINT_TAG_NUM * indent_idx}"
        f"{get_assign_expr(obj,load_node,driver_node,assign_type)};\n"
    )


def condition_branch_gen(
    obj: Obj,
    node: Union[WireNode, ContainerNode],
    branch_node: BranchTree,
    assign_type: str,
    tree_level: int = 0,
) -> List[str]:
    """
    shared between wire, reg, container
    """
    branch_idx = 0
    branch_list = branch_node.get_right_expression(
        obj, node, tree_level, assign_type
    )
    tmp_list = []
    for expression in branch_list:
        if isinstance(expression, str):  # just the condition
            tmp_list.append(expression)
        elif isinstance(
            expression, int
        ):  # expression, return the branch tree level
            if node.branch_driver.leaf_node_list[branch_idx] is None:
                tap_space = " " * PRINT_TAG_NUM * expression
                tmp_list.append(tap_space)
                tmp_list.append(";\n")
            else:
                branch_expr = branch_expression_gen(
                    obj,
                    node,
                    node.branch_driver.leaf_node_list[branch_idx],
                    assign_type,
                    expression,
                )
                tmp_list.append(branch_expr)
            branch_idx += 1
        else:
            raise TypeError("Get a wrong Branch node")
    return tmp_list


def group_condition_branch_gen(
    obj: Obj,
    node: ContainerNode,
    node_list: List[WireNode],
    branch_node: BranchTree,
    assign_type: str,
    tree_level: int = 0,
) -> List[str]:
    """
    shared between wire, reg, container
    """
    branch_idx = 0
    branch_list = branch_node.get_right_expression(
        obj, node, tree_level, assign_type
    )
    tmp_list = []
    for expression in branch_list:
        if isinstance(expression, str):  # just the condition
            tmp_list.append(expression)
        elif isinstance(
            expression, int
        ):  # expression, return the branch tree level
            if node.branch_driver.leaf_node_list[branch_idx] is None:
                tap_space = " " * PRINT_TAG_NUM * expression
                tmp_list.append(tap_space)
                tmp_list.append(";\n")
            else:
                for i in range(len(node_list)):
                    member_idx = node_list[i].dependent_id
                    branch_expr = branch_expression_gen(
                        obj,
                        node_list[i],
                        node.branch_driver.leaf_node_list[branch_idx].node_list[
                            member_idx
                        ],
                        assign_type,
                        expression,
                    )
                    tmp_list.append(branch_expr)
            branch_idx += 1
        else:
            raise TypeError("Get a wrong Branch node")
    return tmp_list


def get_active_list(obj: Obj, node: WireNode) -> str:
    """
    用户指定的clk和rst优先机最高
    如果没有指定, 使用obj中默认的clk和rst
    """
    # 生成时钟信息
    if node.default_clk is None:
        # 如果用户没有指定时钟，则使用模块默认的clk
        node.default_clk = obj.default_clk
    # 再次检查
    if node.default_clk is not None:
        clk_name = node.default_clk.get_full_name_in_module()
    else:
        raise TypeError(
            f"Cannot find clock for Register: {node.get_full_name_in_module()}"
        )
    clk_edge = "posedge" if node.clk_posedge else "negedge"
    # 生成复位信息
    if node.reset_flag:  # 异步复位
        if node.default_rst is None:
            if obj.default_rst is None:
                raise TypeError(
                    "Cannot find reset for "
                    f"Register: {node.get_full_name_in_module()}"
                )
            else:
                rst_name = obj.default_rst.get_full_name_in_module()
        else:
            rst_name = node.default_rst.get_full_name_in_module()
        rst_edge = "or posedge " if node.reset_active_edge else "or negedge "
        rst_edge += rst_name
    else:  # 无复位或者同步复位寄存器
        rst_edge = ""
    return f"({clk_edge} {clk_name} {rst_edge})"


def get_reset_branch(obj: Obj, node: Union[WireNode, ContainerNode]):
    """
    为寄存器单元设置时钟和复位并且生成复位分支
    """
    if node.default_rst is None:
        # 如果用户没有指定复位，则使用模块默认的rst
        node.default_rst = obj.default_rst
    # 存在复位，需要额外添加复位分支
    if node.default_rst is None:
        raise ValueError(
            "Error, Cannot find reset for "
            f"Register: {node.get_full_name_in_module()}"
        )
    if not node.is_container():
        width = node.width
        if width < node.reset_value.min_width:
            raise ValueError(
                f"The minimal width required by reset value of \
[{node.get_full_name_in_module()}] is larger than cell width!"
            )
    else:
        node.reset_value = node.gen_virtual_container(None)
        for i, sub_node in enumerate(node.node_list):
            if sub_node.is_reg_init():
                node.reset_value._node_list[i] = sub_node.reset_value

    rst_branch = BranchTree()
    rst_branch.branch_name = "if"
    rst_branch.condition = OperatorNode("==")
    rst_branch.condition.assign_list = (
        node.default_rst,
        RstEdge(node.reset_active_edge),
    )
    rst_branch.condition.op_info = "=="
    # rst_branch.condition.assign_list[1]._width = node._width
    rst_branch.expression = node.reset_value
    return rst_branch


def no_driver_proc(obj: Obj, node: WireNode) -> tuple:
    if node.is_output():
        ERROR(
            88,
            (
                f"{obj.file_path} : {obj.obj_name}, "
                f"No driver for output: {node.get_name_in_module(obj)}"
            ),
        )
    else:
        WARNING(
            1,
            (
                f"{obj.file_path}: Cannot find any driver cell"
                f" for [{node.get_name_in_module(obj)}]"
            ),
        )
    return ()


def wire_expression_gen(obj: Obj, node: WireNode):
    """
    wire 类型信号的处理函数
    """
    node.width_check_start(obj)
    if node.assign_list is None and node.branch_driver is None:
        return no_driver_proc(obj, node)

    if node.branch_driver is None:
        return (
            f"assign {get_assign_expr(obj,
                                      node,
                                      node.assign_list[0],
                                      block_assign)};\n",
        )
    else:
        # 存在分支语句
        branch_expression = [f"{always_comb_str} begin\n"]
        if node.assign_list is not None:
            branch_expression.append(
                f"    {get_assign_expr(obj,
                                       node,
                                       node.assign_list[0],
                                       block_assign)};\n"
            )
        branch_expression.extend(
            condition_branch_gen(
                obj, node, node.branch_driver.first_child, block_assign, 1
            )
        )
        branch_expression.append("end\n")
        return branch_expression


def reg_expression_gen(obj: Obj, node: RegNode):
    """
    reg 类型信号的处理函数
    """
    node.width_check_start(obj)
    if node.assign_list is None and node.branch_driver is None:
        return no_driver_proc(obj, node)

    if node.assign_list is not None and node.branch_driver is not None:
        # 存在直接赋值和分支，需要将直接赋值作为分支的默认值
        if not node.branch_driver.have_default_branch:
            # 原Branch不存在Else分支，则可以追加
            node.branch_driver.add_default_branch(node.assign_list[0])
            node.branch_driver.leaf_node_list.append(node.assign_list[0])
        else:
            ERROR(
                78,
                (
                    f"Error! Module: {obj.full_path_in_design}, "
                    f"signal: {node.get_full_name_in_module()},"
                    "Cannot append new default value to a branch "
                    "which already has an Else branch"
                ),
            )
    if node.reset_flag:
        rst_branch = get_reset_branch(obj, node)
        if node.branch_driver is None:
            # 没有分支但有复位的寄存器，需要生成新的branch
            # 此时一定有赋值表达式，将该值作为else分支表达式
            node.branch_driver = BranchTree()
            node.branch_driver.add_child(rst_branch)
            node.branch_driver.leaf_node_list.insert(0, node.reset_value)
            assign_branch = BranchTree()
            assign_branch.branch_name = "else"
            assign_branch.expression = node.assign_list[0]
            node.branch_driver.add_child(assign_branch)
            node.branch_driver.leaf_node_list.append(node.assign_list[0])
        else:
            # 存在分支
            node.branch_driver.first_child.branch_name = "else if"
            node.branch_driver.insert_node_to_head(rst_branch)
            node.branch_driver.leaf_node_list.insert(0, node.reset_value)
        branch_expression = []
        node.branch_driver.branch_name = (
            f"{always_ff_str} @{get_active_list(obj,node)}"
        )
        branch_expression.extend(
            condition_branch_gen(
                obj, node, node.branch_driver, non_block_assign
            )
        )
        # branch_expression.append("\n")
        return branch_expression
    else:
        if node.branch_driver is None:
            # 无复位寄存器, 没有分支, 一定有直接赋值
            tmp_list = (
                f"{always_ff_str} @{get_active_list(obj,node)} begin\n",
                f"    {get_assign_expr(obj,
                                       node,node.assign_list[0],
                                       non_block_assign)};\n",
                "end\n",
            )
            return tmp_list
        else:
            # 存在分支, 直接赋值已经被处理
            branch_expression = []
            node.branch_driver.branch_name = (
                f"{always_ff_str} @{get_active_list(obj,node)}"
            )
            branch_expression.extend(
                condition_branch_gen(
                    obj, node, node.branch_driver, non_block_assign
                )
            )
            return branch_expression


def container_expression_gen(obj: Obj, node: ContainerNode):
    wire_list = []
    reg_list = []
    reg_init_list = []
    independent_list = []
    expression_list = []
    # if node.assign_list is None and node.branch_driver is None:
    #     # 没有对本层做操作
    #     independent_list = node._node_list
    # else:
    # 根据cell类型对每个node进行筛选
    independent_list = node.get_independent_nodes
    for sub_node in node.get_dependent_nodes:
        if sub_node.is_reg():
            # 如果是Reg节点
            # node节点的时钟和复位与本模块不同，也要独立生成rtl
            if sub_node.have_same_reg_param(node):
                if sub_node.reset_flag:
                    # 异步复位寄存器
                    reg_init_list.append(sub_node)
                else:
                    # 无复位寄存器
                    reg_list.append(sub_node)
            else:
                independent_list.append(sub_node)
        else:
            # wire节点
            wire_list.append(sub_node)

    if (
        len(independent_list) == 0
        and node.assign_list is None
        and node.branch_driver is None
    ):
        DEBUG(
            1,
            (
                f"{obj.file_path}: Cannot find any driver cell "
                f"for the container'{node.get_name_in_module(obj)}'"
            ),
        )

    # 如果存在单独复制的成员，则所有成员必须全部单独复制
    if len(wire_list) > 0:
        expression_list.extend(wire_group_gen(obj, node, wire_list))
    if len(reg_list) > 0:
        expression_list.extend(reg_group_gen(obj, node, reg_list))
    if len(reg_init_list) > 0:
        expression_list.extend(reg_init_group_gen(obj, node, reg_init_list))
    for ind_node in independent_list:
        expression_list.extend(node_expression_gen(obj, ind_node))
    return expression_list


def wire_group_gen(
    obj: Obj, container: ContainerNode, wire_list: List[WireNode]
):
    if container.branch_driver is None:
        branch_expression = []
        for node in wire_list:
            node.width_check_start(obj)
            if node.assign_list is not None:
                branch_expression.append(
                    f"assign {get_assign_expr(obj,
                                              node,
                                              node.assign_list[0],
                                              block_assign)};\n"
                )
            else:
                return no_driver_proc(obj, node)
        return branch_expression
    else:
        # 存在分支语句
        branch_expression = [f"{always_comb_str} begin\n"]
        if container.assign_list is not None:
            for node in wire_list:
                node.width_check_start(obj)
                branch_expression.append(
                    f"    {get_assign_expr(obj,
                                           node,
                                           node.assign_list[0],
                                           block_assign)};\n"
                )
        branch_expression.extend(
            group_condition_branch_gen(
                obj,
                container,
                wire_list,
                container.branch_driver.first_child,
                block_assign,
                1,
            )
        )
        branch_expression.append("end\n")
        return branch_expression


def reg_group_gen(obj: Obj, container: ContainerNode, reg_list: List[RegNode]):
    if container.branch_driver is None:
        branch_expression = []
        branch_expression.append(
            f"{always_ff_str} @{get_active_list(obj,container)} begin\n"
        )
        for node in reg_list:
            if node.assign_list is None:
                ERROR(
                    1,
                    (
                        f"{obj.full_path_in_design}: Cannot find any driver"
                        f"for container {container.get_full_name_in_module()}"
                    ),
                )
                return ()
            node.width_check_start(obj)
            branch_expression.append(
                f"    {get_assign_expr(obj,
                                       node,node.assign_list[0],
                                       non_block_assign)};\n"
            )
        branch_expression.append("end\n")
        return branch_expression
    else:
        # 存在分支语句
        branch_expression = [
            f"{always_ff_str} @{get_active_list(obj,container)} begin\n"
        ]
        if container.assign_list is not None:
            # 存在默认分支
            if not container.branch_driver.have_default_branch:
                assign_branch = BranchTree()
                assign_branch.branch_name = "else"
                assign_branch.expression = container.assign_list[0]
                container.branch_driver.add_child(assign_branch)
                container.branch_driver.leaf_node_list.append(
                    container.assign_list[0]
                )
            else:
                ERROR(
                    20,
                    f"cannot assign value to the register\
[{container.get_full_name_in_module()}] who already have default branch",
                )
        branch_expression.extend(
            group_condition_branch_gen(
                obj,
                container,
                reg_list,
                container.branch_driver.first_child,
                non_block_assign,
                1,
            )
        )
        branch_expression.append("end\n")
        return branch_expression


def reg_init_group_gen(
    obj: Obj, container: ContainerNode, reg_list: List[RegNode]
):
    for node in reg_list:
        node.width_check_start(obj)
    rst_branch = get_reset_branch(obj, container)
    if container.branch_driver is None:
        # 没有分支但有复位的寄存器，需要生成新的branch
        # 此时一定有赋值表达式，将该值作为else分支表达式
        if container.assign_list is None:
            vir_container = container.gen_virtual_container(None)
            container.assign_list = (vir_container,)
            for sub_node in reg_list:
                if (node_driver := sub_node.assign_list) is None:
                    ERROR(
                        0,
                        (
                            f"{obj.get_full_path_str()}, Cannot find driver"
                            f"for {sub_node.get_full_name_in_module()}"
                        ),
                    )
                    return ()
                else:
                    vir_container._node_list[sub_node.dependent_id] = (
                        node_driver[0]
                    )

        container.branch_driver = BranchTree()
        container.branch_driver.add_child(rst_branch)
        container.branch_driver.leaf_node_list.insert(0, container.reset_value)
        assign_branch = BranchTree()
        assign_branch.branch_name = "else"
        assign_branch.expression = container.assign_list[0]
        container.branch_driver.add_child(assign_branch)
        container.branch_driver.leaf_node_list.append(container.assign_list[0])
    else:
        # 存在分支
        if container.assign_list is not None:
            # 存在直接赋值和分支，需要将直接赋值作为分支的默认值
            if not container.branch_driver.have_default_branch:
                # 原Branch不存在Else分支，则可以追加
                container.branch_driver.add_default_branch(
                    container.assign_list[0]
                )
                container.branch_driver.leaf_node_list.append(
                    container.assign_list[0]
                )
            else:
                ERROR(
                    20,
                    "cannot assign value to the register "
                    "who already have default branch",
                )
        container.branch_driver.first_child.branch_name = "else if"
        container.branch_driver.insert_node_to_head(rst_branch)
        container.branch_driver.leaf_node_list.insert(0, container.reset_value)
    container.branch_driver.branch_name = (
        f"{always_ff_str} @{get_active_list(obj,container)}"
    )
    branch_expression = []
    branch_expression.extend(
        group_condition_branch_gen(
            obj, container, reg_list, container.branch_driver, non_block_assign
        )
    )
    # branch_expression.append("\n")
    return branch_expression


def memory_expression_gen(obj: Obj, node: MemoryNode):
    if node.wr_addr is None:
        WARNING(
            7,
            (
                f"Memory[{node.get_name_in_module(obj)}] in "
                f"'{obj.get_module_name()}' don't have driver"
            ),
        )
        return ()

    branch_expression = []
    node.branch_driver.branch_name = (
        f"{always_ff_str} @{get_active_list(obj,node)}"
    )
    # branch_expression.extend(
    #     condition_branch_gen(obj,node,node.branch_driver," <= ",1)
    # )
    branch_idx = 0
    branch_list = node.branch_driver.get_right_expression(
        obj, node, 0, non_block_assign
    )
    for expression in branch_list:
        if isinstance(expression, str):
            branch_expression.append(expression)
        elif isinstance(expression, int):
            if (
                driver_node := node.branch_driver.leaf_node_list[branch_idx]
            ) is None:
                right_val = ";"
            else:
                if driver_node.is_singleton():
                    right_val = f"{node.width}'b{driver_node.value}"
                else:
                    right_val = remove_brackets(
                        driver_node.get_name_in_module(obj)
                    )
            branch_expression.append(
                f"{' ' * PRINT_TAG_NUM * expression}"
                f"{node.mem_addr_name(obj)} <= {right_val};\n"
            )
            branch_idx += 1
        else:
            raise TypeError("Get a wrong Branch node")
    branch_expression.append("\n")
    return branch_expression


NODE_PROC_TABLE = (
    wire_expression_gen,
    reg_expression_gen,
    container_expression_gen,
    None,
    memory_expression_gen,
    None,
)


"""
对不同器件分别处理
"""


def node_expression_gen(obj: Obj, node: WireNode) -> List[str]:
    return NODE_PROC_TABLE[node.get_node_type_idx](obj, node)
