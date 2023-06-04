module Decoder(
    input  logic                clock,
    input  logic                reset_n,
    input  logic [15:0]         i_ins,
    input  logic [1:0]          i_curr_st,
    output logic                o_is_add,
    output logic                o_is_sub,
    output logic                o_is_r_op,
    output logic                o_is_i_op,
    output logic                o_is_m_st,
    output logic                o_priv_en
);


assign o_is_add = ((i_ins[7:0] == 8'hB1));
assign o_is_sub = ((i_ins[7:0] == 8'hA0));
assign o_is_r_op = ((i_ins[2:0] == 3'b10));
assign o_is_i_op = ((i_ins[2:0] == 3'b100));
assign o_is_m_st = (i_curr_st == 2'd3);
assign o_priv_en = (i_curr_st == 2'd3) || (i_curr_st == 2'b10) || (i_curr_st == 2'h1);
endmodule //End Decoder
