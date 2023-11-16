# PyChip

* [简体中文](README_cn.md) | English

PyChip is a Python-based Hardware Description Language developed to provide ASIC/FPGA designers with an easy-to-use, portable, and highly parameterizable development tool that could reduce design iteration time and code maintenance workload.

## Highlights

1. Easy syntax to learn and use
2. Entirely developed by Python Standard Library, without third part libs dependency
3. Works on Linux/MacOS/Windows
4. Supports automatically deduction for signal width
5. No IR, What You See Is What You Get
6. Ready to use out of the box, no additional build requirement

## Install

### Requiremnt

* python version > 3.8

### Install the lastest version through PyPI

```
pip install pychip
```

### Install through Wheel file

You may need the [released](https://github.com/gaoxuchao/PyChip/releases) `.whl` file to install in an environment without internet connection

```
pip install pychip_version.xxx_py3-none-any.whl
```

## Basic Usage

Take a simple FIR for example, you could generate a filter with the arbitary coefficients just by some simple and intuitive Python code.

1. PyChip code

```python

from pychip import*


class FIR(Module):

    def __init__(self,coef_table:list,dw= 16):

        self.data_in     = Input(dw)
        self.data_out    = Output()

        n  =len(coef_table)

        self.z_vec = vector(n,reg_init())
        self.m_vec = vector(n,wire())

        self.z_vec[0] @=self.data_in
        for i in range(1,n):
            self.z_vec[i] @=self.z_vec[i-1]

        for i in range(n):
            self.m_vec[i] @=self.z_vec[i] * coef_table[i]

        self.data_out @=self.m_vec.reduce("+")
```

2. Run generate function

```python

if__name__=="__main__":

    top = Top().module_gen(FIR(coef_table= [3,5,6,8,1],dw =12))

```

3. RTL you got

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

## Documentation

TODO

## Version Evolution Policy

PyChip will follow the [SemVer](https://semver.org/) versioning scheme：

> Given a version number **MAJOR.MINOR.PATCH**, increment the:
> 1. MAJOR version when you make incompatible API changes
> 2. MINOR version when you add functionality in a backward compatible manner
> 3. PATCH version when you make backward compatible bug fixes

### Long-term version

Long-term version evolution will focus on major language updates, either because we need to completely discard the outdated syntax or software architecture, or because of major updates to Python (Python 4?).

We will try our best to maintain the backword compatibility between different long-term versions, but there is **no guarantee** for it.

## Bugs and Requests

Please feel free to send bug reports and feature requests through Issue Tracker. This project is currently under development and it's open to any constructive suggestions.

## Similar Projects

[Chisel](https://chisel.eecs.berkeley.edu/) - Scala

[SpinalHDL](https://github.com/SpinalHDL/SpinalHDL) - Scala

[myhdl](https://github.com/myhdl/myhdl) - Python

[PyHCL](https://github.com/scutdig/PyChip-py-hcl) - Python

[PyMTL](https://github.com/pymtl/pymtl3) - Python
