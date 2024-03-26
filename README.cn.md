# PyChip
[![build](https://github.com/gaoxuchao/PyChip/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/gaoxuchao/PyChip/actions/workflows/build.yml)  [![ruff_lint](https://github.com/gaoxuchao/PyChip/actions/workflows/lint.yml/badge.svg?branch=main)](https://github.com/gaoxuchao/PyChip/actions/workflows/lint.yml)  [![PyPI - Version](https://img.shields.io/pypi/v/pychip?style=flat-square&color=blue)](https://pypi.org/project/pychip) [![py_version](https://badgen.net/static/python/3.8%20%7C%203.9%20%7C%203.10%20%7C%203.11%20%7C%203.12/blue)](https://www.python.org/downloads/)  [![license](https://badgen.net/badge/license/LGPL-3.0/purple)](https://github.com/gaoxuchao/PyChip/blob/main/LICENSE)

* 简体中文 | [English](README.md)

PyChip是基于Python开发的硬件描述语言(HDL)，目的是为ASIC/FPGA设计工程师们提供一个易上手、可移植并且参数化能力强的开发工具，从而减少设计迭代时间和代码维护的工作量。

## PyChip特点

1. 语法简单，易于学习
2. 完全基于Python标准库开发，不依赖第三方库
3. 支持跨平台运行
4. 支持自动位宽推断
5. 没有FIRRTL等中间件，所见即所得
6. 开箱即用，无需额外构建

## 安装

### 环境要求

* python version >= 3.8

### 通过PyPI安装最新版本

```
pip install pychip
```

### 通过wheel文件安装

在无互联网连接的环境中，可通过 [releases](https://github.com/gaoxuchao/PyChip/releases) 中的 `.whl` 文件进行本地安装

```
pip install pychip_version.xxx_py3-none-any.whl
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
    def __init__(self, coef_table:list, dw = 16):
        self.data_in     = Input(dw)
        self.data_out    = Output()

        n  = len(coef_table)

        self.z_vec = vector(n,logic()).as_reg_init()
        self.m_vec = vector(n,logic())

        self.z_vec[0] @= self.data_in
        for i in range(1,n):
            self.z_vec[i] @= self.z_vec[i-1]

        for i in range(n):
            self.m_vec[i] @= self.z_vec[i] * coef_table[i]

        self.data_out @= self.m_vec.reduce("+")

if __name__ == "__main__":
    top = Top().module_gen(FIR(coef_table= [3,5,6,8,1],dw = 12))
```

2. 执行代码

```
python /PATH_TO/fir.py
```

3. 生成的RTL代码

```verilog
module FIR(
    input  logic                clock,
    input  logic                reset_n,
    input  logic [11:0]         data_in,
    output logic [15:0]         data_out
);

logic [11:0]         z_vec_0;
logic [11:0]         z_vec_1;
logic [11:0]         z_vec_2;
logic [11:0]         z_vec_3;
logic [11:0]         z_vec_4;
logic [13:0]         m_vec_0;
logic [14:0]         m_vec_1;
logic [14:0]         m_vec_2;
logic [15:0]         m_vec_3;
logic [12:0]         m_vec_4;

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
assign m_vec_0 = z_vec_0 * 3;
assign m_vec_1 = z_vec_1 * 5;
assign m_vec_2 = z_vec_2 * 6;
assign m_vec_3 = z_vec_3 * 8;
assign m_vec_4 = z_vec_4 * 1;
assign data_out = (((m_vec_0 + m_vec_1) + m_vec_2) + m_vec_3) + m_vec_4;


endmodule
//End FIR
endmodule
//End FIR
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

特别地，对于PyChip来说，我们将保证：

* **同一次版本的PyChip生成的RTL代码是一致的**（由Bug导致的错误除外）

这可能对于ASIC项目管理有积极意义（特别是对于sign-off后的代码修改），从而允许我们鼓励用户在项目开发中尽可能使用最新的PyChip版本。

## 问题和建议

* 使用过程中如果遇到任何问题，请随时提Issue。目前PyChip处于前期开发阶段，我们欢迎任何建设性的建议。

## 许可证

Copyright 2024 gaoxuchao

本项目基于[LGPL-3.0](https://www.gnu.org/licenses/lgpl-3.0.html)中的条款进行分发
