# PyChip

[![build](https://github.com/gaoxuchao/PyChip/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/gaoxuchao/PyChip/actions/workflows/build.yml)  [![ruff_lint](https://github.com/gaoxuchao/PyChip/actions/workflows/lint.yml/badge.svg?branch=main)](https://github.com/gaoxuchao/PyChip/actions/workflows/lint.yml)  [![PyPI - Version](https://img.shields.io/pypi/v/pychip?style=flat-square&color=blue)](https://pypi.org/project/pychip) [![py_version](https://badgen.net/static/python/3.9%20%7C%203.10%20%7C%203.11%20%7C%203.12/blue)](https://www.python.org/downloads/)  [![license](https://badgen.net/badge/license/LGPL-3.0/purple)](https://github.com/gaoxuchao/PyChip/blob/main/LICENSE)

* 简体中文 | [English](README.md)

PyChip是基于Python开发的硬件描述语言(HDL)，目的是为ASIC/FPGA设计工程师们提供一个易上手、可移植并且参数化能力强的开发工具，从而减少设计迭代时间和代码维护的工作量。

## PyChip特点

1. 语法简单，易于学习
2. 完全基于Python标准库开发，不依赖第三方库，支持跨平台运行
3. 提供自动位宽推断和自动连线等功能
4. 没有FIRRTL等中间件，所见即所得
5. 开箱即用，无需额外构建

## 安装

### 环境要求

* python version >= `3.9`

### 通过PyPI安装最新版本

```
pip install pychip
```

### 通过wheel文件安装

在无互联网连接的环境中，可通过 [releases](https://github.com/gaoxuchao/PyChip/releases) 中的 `.whl` 文件进行本地安装

```
pip install pychip_version.xxx_py3-none-any.whl
```

### 从源码开发

安装 uv 后，在仓库根目录运行以下命令。构建生成的源码包和 wheel 位于 `dist/`。

```sh
uv sync --locked
uv run ruff check
uv run pytest -q tests
uv build
```

## 开始设计电路

以一个简单的n阶FIR滤波器为例，用简单直观的Python代码生成任意系数的滤波器

1. PyChip代码

```python
#######################
# file name: fir.py
#######################

from pychip import *


class FIR(Module):
    def __init__(self, coef_table: list, dw=16):
        self.data_in = Input(dw).as_signed()
        self.data_out = Output().as_signed()

        n = len(coef_table)

        self.z_vec = vector(n, logic()).as_reg_init().as_signed()
        self.m_vec = vector(n, logic()).as_signed().as_signed()

        self.z_vec[0] @= self.data_in
        for i in range(1, n):
            self.z_vec[i] @= self.z_vec[i - 1]

        for i in range(n):
            self.m_vec[i] @= self.z_vec[i] * coef_table[i]

        self.data_out @= self.m_vec.reduce("+")


if __name__ == "__main__":
    top = Top(FIR(coef_table=[3, 5, -6, 8, 1], dw=12)).rtl_gen()
```

2. 执行代码

```
pychip /path/to/fir.py
```

3. 生成的RTL代码

```verilog
module FIR(
    input  logic                    clock                   , //Wire     * clock
    input  logic                    reset_n                 , //Wire     * reset_n
    input  logic         [11:0]     data_in                 , //Wire     * data_in
    output logic         [23:0]     data_out                  //Wire     * data_out
);

logic        [11:0]          z_vec_0                 ; // RegInit  * z_vec[0]
logic        [11:0]          z_vec_1                 ; // RegInit  * z_vec[1]
logic        [11:0]          z_vec_2                 ; // RegInit  * z_vec[2]
logic        [11:0]          z_vec_3                 ; // RegInit  * z_vec[3]
logic        [11:0]          z_vec_4                 ; // RegInit  * z_vec[4]
logic        [23:0]          m_vec_0                 ; // Wire     * m_vec[0]
logic        [23:0]          m_vec_1                 ; // Wire     * m_vec[1]
logic        [23:0]          m_vec_2                 ; // Wire     * m_vec[2]
logic        [23:0]          m_vec_3                 ; // Wire     * m_vec[3]
logic        [23:0]          m_vec_4                 ; // Wire     * m_vec[4]

always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        z_vec_0 <= '0;
    end
    else begin
        z_vec_0 <= data_in;
    end
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        z_vec_1 <= '0;
    end
    else begin
        z_vec_1 <= z_vec_0;
    end
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        z_vec_2 <= '0;
    end
    else begin
        z_vec_2 <= z_vec_1;
    end
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        z_vec_3 <= '0;
    end
    else begin
        z_vec_3 <= z_vec_2;
    end
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        z_vec_4 <= '0;
    end
    else begin
        z_vec_4 <= z_vec_3;
    end
end
assign m_vec_0 = z_vec_0 * 12'd3;
assign m_vec_1 = z_vec_1 * 12'd5;
assign m_vec_2 = z_vec_2 * 12'd6;
assign m_vec_3 = z_vec_3 * 12'd8;
assign m_vec_4 = z_vec_4 * 12'd1;
assign data_out =  m_vec_0 + m_vec_1 + m_vec_2 + m_vec_3 + m_vec_4;


endmodule
```

## 文档

TODO

## 版本演进原则

PyChip将会遵循[SemVer](https://semver.org/lang/zh-CN/)版本控制方案，即：

    主版本号.次版本号.修订号

> 版本号递增规则如下：
>
> 1. 主版本号：出现了不兼容的 API 修改
> 2. 次版本号：新增向下兼容的功能
> 3. 修订号：新增向下兼容的bug修复

## 问题和建议

* 如果你在使用的过程中遇到的问题或者有新的功能建议，请通过[Issue](https://github.com/gaoxuchao/PyChip/issues)和我们沟通。PyChip目前正处于前期开发阶段，欢迎大家来查漏补缺。

## 许可证

Copyright 2024 Xuchao Gao.

本项目基于[LGPL-3.0](https://github.com/gaoxuchao/PyChip/blob/main/LICENSE)中的条款进行分发
