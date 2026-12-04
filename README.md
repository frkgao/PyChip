# PyChip

[![build](https://github.com/frkgao/PyChip/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/frkgao/PyChip/actions/workflows/build.yml)  [![ruff_lint](https://github.com/frkgao/PyChip/actions/workflows/lint.yml/badge.svg?branch=main)](https://github.com/frkgao/PyChip/actions/workflows/lint.yml)  [![PyPI - Version](https://img.shields.io/pypi/v/pychip?style=flat-square&color=blue)](https://pypi.org/project/pychip) [![py_version](https://badgen.net/static/python/3.9%20%7C%203.10%20%7C%203.11%20%7C%203.12/blue)](https://www.python.org/downloads/)  [![license](https://badgen.net/badge/license/LGPL-3.0/purple)](https://github.com/frkgao/PyChip/blob/main/LICENSE)

* [简体中文](README.cn.md) | English

PyChip is a Python-based HDL(Hardware Description Language) developed to provide ASIC/FPGA designers with an easy-to-use development tool that could reduce design iteration time and code maintenance workload.

## Highlights

1. Easy syntax to learn and use
2. Users install only PyChip to generate RTL with the Python standard library
3. Provide advanced functions like automatic deduction for signal width and automatic IO connection
4. No IR, What You See Is What You Get
5. Ready to use out of the box, no additional build requirement

## Install

### Requirement

* python version >= `3.9`

### Install the latest version through PyPI

```
pip install pychip
```

### Install through Wheel file

You may need the [released](https://github.com/frkgao/PyChip/releases) `.whl` file to install in an environment without internet connection

```
pip install pychip_version.xxx_py3-none-any.whl
```

## Developing PyChip

**The zero-dependency requirement applies to end-user installations.** With Python 3.9 or later, users need to install only PyChip to describe circuits and generate RTL. Keep `[project].dependencies` empty or omitted in `pyproject.toml`.

Development, testing, and packaging can use third-party tools. The project uses pytest to run tests, Ruff to check code, and uv_build to build distributions. Add development or test dependencies with `uv add --dev <package>` and commit both `pyproject.toml` and `uv.lock`.

### Run your first design

With uv installed, run the following from the repository root. `uv sync --locked` creates `.venv` from the lockfile and installs PyChip in editable mode. Your next `uv run` picks up source changes.

```sh
uv sync --locked
uv run pychip example/adder.py
```

Open the generated `example/Adder.sv`. The Python assignment `self.o @= self.i_a + self.i_b` produces `assign o = i_a + i_b;`.

### Change the implementation and check the RTL

Start in `src/pychip/frontend/` for HDL interfaces such as `Module`, `Input`, and `Wire`. Expressions and nodes live in `src/pychip/backend/`, and design checks and Verilog emission live in `src/pychip/generator/`. When changing generated RTL, follow [smoke_test.py](tests/fixed_test/smoke_test.py) for an example of comparing a small circuit's Verilog and SystemVerilog output against expected text.

Run the relevant test while iterating, then run Ruff and the full suite before committing.

```sh
uv run pytest -q tests/fixed_test/smoke_test.py
uv run ruff check
uv run pytest -q tests
```

To verify packaging, run `uv build`. It writes a source archive and a wheel to `dist/`. CI installs the built wheel and runs the tests on Python 3.9, 3.10, 3.11, and 3.12.

## Basic Usage

Take a simple FIR for example, you could generate a filter with the arbitrary coefficients just by some simple and intuitive Python code.

1. PyChip code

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

2. Run Code

```
pychip /path/to/fir.py
```

3. the RTL code you get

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

## Documentation

TODO

## Version Evolution Policy

PyChip will follow the [SemVer](https://semver.org/) versioning scheme：

> Given a version number **MAJOR.MINOR.PATCH**, increment the:
>
> 1. MAJOR version when you make incompatible API changes
> 2. MINOR version when you add functionality in a backward compatible manner
> 3. PATCH version when you make backward compatible bug fixes

## Bugs and Requests

Please feel free to send bug reports and feature requests through [Issue Tracker](https://github.com/frkgao/PyChip/issues). This project is currently under development and it's open to any constructive suggestions.

## License

Copyright 2024 Frank Gao.

PyChip is distributed under the terms of the [LGPL-3.0 license](https://github.com/frkgao/PyChip/blob/main/LICENSE)
