
from copy import deepcopy
import pytest
from pychip import *
from ..utils.test_top_cmp import top_cmp, top_cmp_fixt,get_top

"""
    测试自动连线功能
    1. 基本的点对点interface连线
    2. 拓扑测试: crossbar和mesh
    3. 非对称层次的连线
    4. 连线报告
"""


verilog_string = r"""// target_file::AutoConnectModuleA.v
module AutoConnectModuleA(
    input  wire                    clock                   , //Wire     * clock
    input  wire                    reset_n                 , //Wire     * reset_n
    input  wire                    a_b_a                   , //Wire     * a_b.a
    input  wire                    a_b_b                   , //Wire     * a_b.b
    output wire         [1:0]      a_b_c                     //Wire     * a_b.c
);


assign a_b_c = {a_b_a , a_b_b};


endmodule
// -- Module [AutoConnectModuleA] End -- //
// target_file::AutoConnectModuleB.v
module AutoConnectModuleB(
    output wire                    a_b_a                   , //Wire     * a_b.a
    output wire                    a_b_b                   , //Wire     * a_b.b
    input  wire         [1:0]      a_b_c                     //Wire     * a_b.c
);


assign a_b_a = 1'b1;
assign a_b_b = 2'b10;


endmodule
// -- Module [AutoConnectModuleB] End -- //
// target_file::AutoConnectWrapperB.v
module AutoConnectWrapperB(
    output wire                    A_B_0_a                 , //Wire     * A_B_0.a
    output wire                    A_B_0_b                 , //Wire     * A_B_0.b
    input  wire         [1:0]      A_B_0_c                   //Wire     * A_B_0.c
);


AutoConnectModuleB u_b(
    .a_b_a                    (A_B_0_a),
    .a_b_b                    (A_B_0_b),
    .a_b_c                    (A_B_0_c)
);



endmodule
// -- Module [AutoConnectWrapperB] End -- //
// target_file::AutoConnectWrapper.v
module AutoConnectWrapper(
    input  wire                    a_cr_clk                , //Wire     * a_cr.clk
    input  wire                    a_cr_rst_n                //Wire     * a_cr.rst_n
);

wire                        _AUTO_CONNECT_A_B_0_a   ; // Wire     * _AUTO_CONNECT_A_B_0.a
wire                        _AUTO_CONNECT_A_B_0_b   ; // Wire     * _AUTO_CONNECT_A_B_0.b
wire        [1:0]           _AUTO_CONNECT_A_B_0_c   ; // Wire     * _AUTO_CONNECT_A_B_0.c

AutoConnectModuleA u_a(
    .clock                    (a_cr_clk),
    .reset_n                  (a_cr_rst_n),
    .a_b_a                    (_AUTO_CONNECT_A_B_0_a),
    .a_b_b                    (_AUTO_CONNECT_A_B_0_b),
    .a_b_c                    (_AUTO_CONNECT_A_B_0_c)
);

AutoConnectWrapperB w_b(
    .A_B_0_a                  (_AUTO_CONNECT_A_B_0_a),
    .A_B_0_b                  (_AUTO_CONNECT_A_B_0_b),
    .A_B_0_c                  (_AUTO_CONNECT_A_B_0_c)
);



endmodule
// -- Module [AutoConnectWrapper] End -- //
"""


sverilog_string = r"""// target_file::AutoConnectModuleA.sv
module AutoConnectModuleA(
    input  logic                    clock                   , //Wire     * clock
    input  logic                    reset_n                 , //Wire     * reset_n
    input  logic                    a_b_a                   , //Wire     * a_b.a
    input  logic                    a_b_b                   , //Wire     * a_b.b
    output logic         [1:0]      a_b_c                     //Wire     * a_b.c
);


assign a_b_c = {a_b_a , a_b_b};


endmodule
// -- Module [AutoConnectModuleA] End -- //
// target_file::AutoConnectModuleB.sv
module AutoConnectModuleB(
    output logic                    a_b_a                   , //Wire     * a_b.a
    output logic                    a_b_b                   , //Wire     * a_b.b
    input  logic         [1:0]      a_b_c                     //Wire     * a_b.c
);


assign a_b_a = 1'b1;
assign a_b_b = 2'b10;


endmodule
// -- Module [AutoConnectModuleB] End -- //
// target_file::AutoConnectWrapperB.sv
module AutoConnectWrapperB(
    output logic                    A_B_0_a                 , //Wire     * A_B_0.a
    output logic                    A_B_0_b                 , //Wire     * A_B_0.b
    input  logic         [1:0]      A_B_0_c                   //Wire     * A_B_0.c
);


AutoConnectModuleB u_b(
    .a_b_a                    (A_B_0_a),
    .a_b_b                    (A_B_0_b),
    .a_b_c                    (A_B_0_c)
);



endmodule
// -- Module [AutoConnectWrapperB] End -- //
// target_file::AutoConnectWrapper.sv
module AutoConnectWrapper(
    input  logic                    a_cr_clk                , //Wire     * a_cr.clk
    input  logic                    a_cr_rst_n                //Wire     * a_cr.rst_n
);

logic                        _AUTO_CONNECT_A_B_0_a   ; // Wire     * _AUTO_CONNECT_A_B_0.a
logic                        _AUTO_CONNECT_A_B_0_b   ; // Wire     * _AUTO_CONNECT_A_B_0.b
logic        [1:0]           _AUTO_CONNECT_A_B_0_c   ; // Wire     * _AUTO_CONNECT_A_B_0.c

AutoConnectModuleA u_a(
    .clock                    (a_cr_clk),
    .reset_n                  (a_cr_rst_n),
    .a_b_a                    (_AUTO_CONNECT_A_B_0_a),
    .a_b_b                    (_AUTO_CONNECT_A_B_0_b),
    .a_b_c                    (_AUTO_CONNECT_A_B_0_c)
);

AutoConnectWrapperB w_b(
    .A_B_0_a                  (_AUTO_CONNECT_A_B_0_a),
    .A_B_0_b                  (_AUTO_CONNECT_A_B_0_b),
    .A_B_0_c                  (_AUTO_CONNECT_A_B_0_c)
);



endmodule
// -- Module [AutoConnectWrapper] End -- //
"""

wrapper_a_v_str = r"""// target_file::AutoConnectModuleA.v
module AutoConnectModuleA(
    input  wire                    clock                   , //Wire     * clock
    input  wire                    reset_n                 , //Wire     * reset_n
    input  wire                    a_b_a                   , //Wire     * a_b.a
    input  wire                    a_b_b                   , //Wire     * a_b.b
    output wire         [1:0]      a_b_c                     //Wire     * a_b.c
);


assign a_b_c = {a_b_a , a_b_b};


endmodule
// -- Module [AutoConnectModuleA] End -- //
// target_file::AutoConnectModuleB.v
module AutoConnectModuleB(
    output wire                    a_b_a                   , //Wire     * a_b.a
    output wire                    a_b_b                   , //Wire     * a_b.b
    input  wire         [1:0]      a_b_c                     //Wire     * a_b.c
);


assign a_b_a = 1'b1;
assign a_b_b = 2'b10;


endmodule
// -- Module [AutoConnectModuleB] End -- //
// target_file::AutoConnectWrapperA.v
module AutoConnectWrapperA(
    input  wire                    a_cr_clk                , //Wire     * a_cr.clk
    input  wire                    a_cr_rst_n                //Wire     * a_cr.rst_n
);

wire                        _AUTO_CONNECT_A_B_0_a   ; // Wire     * _AUTO_CONNECT_A_B_0.a
wire                        _AUTO_CONNECT_A_B_0_b   ; // Wire     * _AUTO_CONNECT_A_B_0.b
wire        [1:0]           _AUTO_CONNECT_A_B_0_c   ; // Wire     * _AUTO_CONNECT_A_B_0.c

AutoConnectModuleA u_a(
    .clock                    (a_cr_clk),
    .reset_n                  (a_cr_rst_n),
    .a_b_a                    (_AUTO_CONNECT_A_B_0_a),
    .a_b_b                    (_AUTO_CONNECT_A_B_0_b),
    .a_b_c                    (_AUTO_CONNECT_A_B_0_c)
);

AutoConnectModuleB u_b(
    .a_b_a                    (_AUTO_CONNECT_A_B_0_a),
    .a_b_b                    (_AUTO_CONNECT_A_B_0_b),
    .a_b_c                    (_AUTO_CONNECT_A_B_0_c)
);



endmodule
// -- Module [AutoConnectWrapperA] End -- //
"""

wrapper_a_sv_str = r"""// target_file::AutoConnectModuleA.sv
module AutoConnectModuleA(
    input  logic                    clock                   , //Wire     * clock
    input  logic                    reset_n                 , //Wire     * reset_n
    input  logic                    a_b_a                   , //Wire     * a_b.a
    input  logic                    a_b_b                   , //Wire     * a_b.b
    output logic         [1:0]      a_b_c                     //Wire     * a_b.c
);


assign a_b_c = {a_b_a , a_b_b};


endmodule
// -- Module [AutoConnectModuleA] End -- //
// target_file::AutoConnectModuleB.sv
module AutoConnectModuleB(
    output logic                    a_b_a                   , //Wire     * a_b.a
    output logic                    a_b_b                   , //Wire     * a_b.b
    input  logic         [1:0]      a_b_c                     //Wire     * a_b.c
);


assign a_b_a = 1'b1;
assign a_b_b = 2'b10;


endmodule
// -- Module [AutoConnectModuleB] End -- //
// target_file::AutoConnectWrapperA.sv
module AutoConnectWrapperA(
    input  logic                    a_cr_clk                , //Wire     * a_cr.clk
    input  logic                    a_cr_rst_n                //Wire     * a_cr.rst_n
);

logic                        _AUTO_CONNECT_A_B_0_a   ; // Wire     * _AUTO_CONNECT_A_B_0.a
logic                        _AUTO_CONNECT_A_B_0_b   ; // Wire     * _AUTO_CONNECT_A_B_0.b
logic        [1:0]           _AUTO_CONNECT_A_B_0_c   ; // Wire     * _AUTO_CONNECT_A_B_0.c

AutoConnectModuleA u_a(
    .clock                    (a_cr_clk),
    .reset_n                  (a_cr_rst_n),
    .a_b_a                    (_AUTO_CONNECT_A_B_0_a),
    .a_b_b                    (_AUTO_CONNECT_A_B_0_b),
    .a_b_c                    (_AUTO_CONNECT_A_B_0_c)
);

AutoConnectModuleB u_b(
    .a_b_a                    (_AUTO_CONNECT_A_B_0_a),
    .a_b_b                    (_AUTO_CONNECT_A_B_0_b),
    .a_b_c                    (_AUTO_CONNECT_A_B_0_c)
);



endmodule
// -- Module [AutoConnectWrapperA] End -- //
"""



class A_B(Interface):
    def __init__(self):
        self.a = Input(1)
        self.b = Input(1)
        self.c = Output(2)

class AClk(Interface):
    def __init__(self):
        self.clk = Input(1)
        self.rst_n = Input(1)


# new_type = type("A_B",(Interface,),{}) # ERROR

class AutoConnectModuleA(Module):
    def __init__(self):
        self.a_b = A_B()

        self.a_b.c @= concat(self.a_b.a,self.a_b.b)

class AutoConnectModuleB(RawModule):
    def __init__(self):
        self.a_b = A_B().flipped()
        # self.a_D = A_B() # ERROR

        self.a_b.a @= Bin(1)
        self.a_b.b @= Bin(2)

class AutoConnectWrapperA(Wrapper):
    def __init__(self):
        self.a_cr = AClk()
        self.set_default_clk(self.a_cr.clk)
        self.set_default_rst(self.a_cr.rst_n)
        self.u_a = AutoConnectModuleA()
        self.u_b = AutoConnectModuleB()

class AutoConnectWrapperB(Wrapper):
    def __init__(self):
        self.add_interface_guard(A_B)
        # self.add_interface_guard(AClk)
        self.u_b = AutoConnectModuleB()

class AutoConnectWrapper(Wrapper):
    def __init__(self):
        self.a_cr = AClk()
        self.set_default_clk(self.a_cr.clk)
        self.set_default_rst(self.a_cr.rst_n)
        self.u_a = AutoConnectModuleA()
        self.w_b = AutoConnectWrapperB()

dut = AutoConnectWrapper()
dut2 = AutoConnectWrapperA()

data = [
    (deepcopy(dut),"sv",verilog_string,sverilog_string),
    (deepcopy(dut),"v",verilog_string,sverilog_string),
    (deepcopy(dut2),"sv",wrapper_a_v_str,wrapper_a_sv_str),
    (deepcopy(dut2),"v",wrapper_a_v_str,wrapper_a_sv_str),
]

@pytest.mark.parametrize("top_cmp_fixt", data, indirect=True)
def test_special_const(top_cmp_fixt):
    # 无法通过pytest的传参机制，将不同的ALU实例传到fixture中，可能涉及到某种cache的操作
    # 后续可以尝试通过某种机制解掉这些cache
    cmp_result = top_cmp_fixt
    assert cmp_result == True

def test_sverilog():
    assert get_sverilog(deepcopy(dut)) == sverilog_string

def test_verilog():
    assert get_verilog(deepcopy(dut)) == verilog_string


if __name__ == "__main__":
    top = Top().rtl_gen(dut:=AutoConnectWrapper())
