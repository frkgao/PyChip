module Decoder(
    input  logic                    clock                   , //wire       * clock
    input  logic                    reset_n                 , //wire       * reset_n
    input  logic         [15:0]     i_ins                   , //wire       * i_ins
    input  logic         [31:0]     i_ins2                  , //wire       * i_ins2
    input  logic         [1:0]      i_curr_st               , //wire       * i_curr_st
    output logic                    o_is_add                , //wire       * o_is_add
    output logic                    o_is_sub                , //wire       * o_is_sub
    output logic                    o_is_r_op               , //wire       * o_is_r_op
    output logic                    o_is_i_op               , //wire       * o_is_i_op
    output logic                    o_is_test               , //wire       * o_is_test
    output logic                    o_is_m_st               , //wire       * o_is_m_st
    output logic                    o_priv_en                 //wire       * o_priv_en
);


assign o_is_add = ((i_ins[7:0] == 8'hB1));
assign o_is_sub = ((i_ins[15:12] == 4'hF) && (i_ins[7:0] == 8'hA0));
assign o_is_r_op = ((i_ins[2:0] == 3'b10));
assign o_is_i_op = ((i_ins[2:0] == 3'b100));
assign o_is_test = ((i_ins2[31:28] == 4'hA) && (i_ins2[19:12] == 8'h1E) && (i_ins2[7:0] == 8'hD1));
assign o_is_m_st = (i_curr_st == 2'd3);
assign o_priv_en = (i_curr_st == 2'd3) || ((i_curr_st[0] == 1'b1)) || (i_curr_st == 2'h1);


endmodule
//================= End Module [Decoder] =================//
