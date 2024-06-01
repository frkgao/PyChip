
from copy import deepcopy
import pytest
from pychip import *
from ..utils.test_top_cmp import top_cmp, top_cmp_fixt,get_top

verilog_string = r"""// target_file::MatchTModule.v
module MatchTModule(
    input  wire                    clock                   , //Wire     * clock
    input  wire                    reset_n                 , //Wire     * reset_n
    input  wire         [15:0]     i_ins                   , //Wire     * i_ins
    input  wire         [31:0]     i_ins2                  , //Wire     * i_ins2
    input  wire         [1:0]      i_curr_st               , //Wire     * i_curr_st
    output wire                    o_is_add                , //Wire     * o_is_add
    output wire                    o_is_sub                , //Wire     * o_is_sub
    output wire                    o_is_r_op               , //Wire     * o_is_r_op
    output wire                    o_is_i_op               , //Wire     * o_is_i_op
    output wire                    o_is_test               , //Wire     * o_is_test
    output wire                    o_is_m_st               , //Wire     * o_is_m_st
    output wire                    o_priv_en                 //Wire     * o_priv_en
);


assign o_is_add = ((i_ins[7:0] == 8'hB1));
assign o_is_sub = ((i_ins[15:12] == 4'hF) && (i_ins[7:0] == 8'hA0));
assign o_is_r_op = ((i_ins[2:0] == 3'b10));
assign o_is_i_op = ((i_ins[2:0] == 3'b100));
assign o_is_test = ((i_ins2[31:28] == 4'hA) && (i_ins2[19:12] == 8'h1E) && (i_ins2[7:0] == 8'hD1));
assign o_is_m_st = (i_curr_st == 2'd3);
assign o_priv_en = (i_curr_st == 2'd3) || ((i_curr_st[0] == 1'b1)) || (i_curr_st == 2'h1);


endmodule
// -- Module [MatchTModule] End -- //
"""


sverilog_string = r"""// target_file::MatchTModule.sv
module MatchTModule(
    input  logic                    clock                   , //Wire     * clock
    input  logic                    reset_n                 , //Wire     * reset_n
    input  logic         [15:0]     i_ins                   , //Wire     * i_ins
    input  logic         [31:0]     i_ins2                  , //Wire     * i_ins2
    input  logic         [1:0]      i_curr_st               , //Wire     * i_curr_st
    output logic                    o_is_add                , //Wire     * o_is_add
    output logic                    o_is_sub                , //Wire     * o_is_sub
    output logic                    o_is_r_op               , //Wire     * o_is_r_op
    output logic                    o_is_i_op               , //Wire     * o_is_i_op
    output logic                    o_is_test               , //Wire     * o_is_test
    output logic                    o_is_m_st               , //Wire     * o_is_m_st
    output logic                    o_priv_en                 //Wire     * o_priv_en
);


assign o_is_add = ((i_ins[7:0] == 8'hB1));
assign o_is_sub = ((i_ins[15:12] == 4'hF) && (i_ins[7:0] == 8'hA0));
assign o_is_r_op = ((i_ins[2:0] == 3'b10));
assign o_is_i_op = ((i_ins[2:0] == 3'b100));
assign o_is_test = ((i_ins2[31:28] == 4'hA) && (i_ins2[19:12] == 8'h1E) && (i_ins2[7:0] == 8'hD1));
assign o_is_m_st = (i_curr_st == 2'd3);
assign o_priv_en = (i_curr_st == 2'd3) || ((i_curr_st[0] == 1'b1)) || (i_curr_st == 2'h1);


endmodule
// -- Module [MatchTModule] End -- //
"""

class MatchTModule(Module):
    def __init__(self,width = 16):
        self.i_ins    = Input(width)
        self.i_ins2   = Input(width*2)
        self.i_curr_st= Input(2)
        self.o_is_add = Output()
        self.o_is_sub = Output()
        self.o_is_r_op = Output()
        self.o_is_i_op = Output()
        self.o_is_test = Output()
        self.o_is_m_st = Output()
        self.o_priv_en = Output()

        self.o_is_add @= self.i_ins.match('HxX_b1')
        self.o_is_sub @= self.i_ins.match('hFx_A0')
        self.o_is_r_op@= self.i_ins.match('Bx010')
        self.o_is_i_op@= self.i_ins.match('b_x100')
        self.o_is_test @= self.i_ins2.match('hAxx1_Exd1')

        self.o_is_m_st@= self.i_curr_st.match(Dec(3))
        self.o_priv_en@= self.i_curr_st.match(Dec(3),"bx1",Hex(1))


dut = MatchTModule()

data = [
    (deepcopy(dut),"sv",sverilog_string,sverilog_string),
    (deepcopy(dut),"v",verilog_string,sverilog_string),
]


@pytest.mark.parametrize("top_cmp_fixt", data, indirect=True)
def test_match(top_cmp_fixt):
    cmp_result = top_cmp_fixt
    assert cmp_result == True


def test_sverilog():
    assert get_sverilog(deepcopy(dut)) == sverilog_string

def test_verilog():
    assert get_verilog(deepcopy(dut)) == verilog_string

if __name__ == "__main__":
    top = Top().rtl_gen(MatchTModule())