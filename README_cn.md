# PyChip

* 简体中文 | [English](README.md)

PyChip是基于Python开发的硬件描述语言(HDL)，目的是为ASIC/FPGA设计工程师们提供一个易上手、可移植并且参数化能力强的开发工具，从而减少设计迭代时间和代码维护的工作量。

## PyChip特点

1. 语法简单，易于学习；
2. 完全基于Python标准库开发，不依赖第三方库；
3. 支持跨平台运行；
4. 支持自动位宽推断；
5. 没有FIRRTL等中间件，所见即所得；
6. 开箱即用，无需额外构建；

## 安装

### 环境要求

* python version > 3.8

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
from pychip import *

class FIR(Module):
    def __init__(self, coef_table:list, dw = 16):
        self.data_in     = Input(dw)
        self.data_out    = Output()

        n  = len(coef_table)

        self.z_vec = vector(n,reg_init())
        self.m_vec = vector(n,wire())

        self.z_vec[0] @= self.data_in
        for i in range(1,n):
            self.z_vec[i] @= self.z_vec[i-1]

        for i in range(n):
            self.m_vec[i] @= self.z_vec[i] * coef_table[i]

        self.data_out @= self.m_vec.reduce("+")
```

2. 运行模块生成函数

```python
if __name__ == "__main__":
    top = Top().module_gen(FIR(coef_table= [3,5,6,8,1],dw = 12))
```

3. 最终生成的RTL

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
        z_vec_0 <= 12'b0;
    end
    else begin
        z_vec_0 <= data_in;
    end
end

always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        z_vec_1 <= 12'b0;
    end
    else begin
        z_vec_1 <= z_vec_0;
    end
end

always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        z_vec_2 <= 12'b0;
    end
    else begin
        z_vec_2 <= z_vec_1;
    end
end

always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        z_vec_3 <= 12'b0;
    end
    else begin
        z_vec_3 <= z_vec_2;
    end
end

always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        z_vec_4 <= 12'b0;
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
endmodule //End FIR
```

## 文档

TODO

## 版本演进原则

在 **`v1.0.0`** 发布后，PyChip将会遵循 **短期版本 ——> 中期版本 ——> 长期版本** 的发布原则。

例如：

* v1.x.x 指的是长期版本为1
* v1.0.x 指中期版本为1.0
* v.10.0 指短期版本为1.0.0

### 短期版本

**短期版本**的演进将会聚焦于bug修复。

我们承诺：

* 在**中期版本**一致的前提下，**不同的短期版本**生成的RTL代码是一致的（Bug导致的错误代码除外）；
* 在**中期版本**一致的前提下，**不同的短期版本**要求的最低的的Python版本是一致的

这些保证可能对于ASIC项目管理有积极意义（特别对于在sign-off后的代码修改）。因此我们鼓励用户在项目开发中尽可能更新**短期版本**。

### 中期版本

**中期版本**的演进将聚焦于feature更新，feature的更新有可能是因为我们支想持新的功能，也可能来自Python语言本身的演进。

我们承诺：

* 在长期版本一致的前提下，新的**中期版本**是**向下兼容**的，例如 `v1.4.0` 可以正确编译基于 `v1.0.0`开发的代码

**但是我们不保证：**

* 不同中期版本产生的RTL代码一致
* 不同中期版本要求最低的Python版本一致

### 长期版本

长期版本的演进将聚焦于重大的语言更新，这可能是因为我们需要彻底废弃过时的语法或者软件架构，也有可能来自于Python的重大更新（Python 4？）

不同长期版本之间将不保证任何兼容性，但是用户可以预期长期版本的演进过程将会是非常漫长的。

## 问题和建议

* 使用过程中如果遇到任何问题，请随时提Issue。目前PyChip处于前期开发阶段，我们欢迎任何建设性的建议。

## 类似项目

[Chisel](https://chisel.eecs.berkeley.edu/) - Scala

[SpinalHDL](https://github.com/SpinalHDL/SpinalHDL) - Scala

[myhdl](https://github.com/myhdl/myhdl) - Python

[PyHCL](https://github.com/scutdig/PyChip-py-hcl) - Python

[PyMTL](https://github.com/pymtl/pymtl3) - Python

...
