from copy import deepcopy
from pychip import *
from utils.test_top_cmp import top_cmp_fixt,get_top

import pytest


verilog_string = r"""// target_file::Adder.v
module Adder(
    input  wire                    clock                   , //Wire     * clock
    input  wire                    reset_n                 , //Wire     * reset_n
    input  wire         [31:0]     i_a                     , //Wire     * i_a
    input  wire         [31:0]     i_b                     , //Wire     * i_b
    input  wire         [31:0]     i_c                     , //Wire     * i_c
    output reg          [31:0]     o_sum                     //Wire     * o_sum
);


always @(*) begin
    o_sum = i_a - i_b;
    if (i_c) begin
        o_sum = i_a + i_b;
    end
end


endmodule
// -- Module [Adder] End -- //
module Adder1(
    input  wire                    clock                   , //Wire     * clock
    input  wire                    reset_n                 , //Wire     * reset_n
    input  wire         [15:0]     i_a                     , //Wire     * i_a
    input  wire         [15:0]     i_b                     , //Wire     * i_b
    input  wire         [15:0]     i_c                     , //Wire     * i_c
    output reg          [15:0]     o_sum                     //Wire     * o_sum
);


always @(*) begin
    o_sum = i_a - i_b;
    if (i_c) begin
        o_sum = i_a + i_b;
    end
end


endmodule
// -- Module [Adder1] End -- //
// target_file::ALU.v
module ALU(
    input  wire                    clock                   , //Wire     * clock
    input  wire                    reset_n                 , //Wire     * reset_n
    input  wire         [31:0]     i_a                     , //Wire     * i_a
    input  wire         [31:0]     i_b                     , //Wire     * i_b
    input  wire         [9:0]      i_op                    , //Wire     * i_op
    output reg  signed  [31:0]     o_data                  , //RegInit  * o_data
    input  wire         [15:0]     iq_a_i_data_i           , //Wire     * iq_a_i.data_i
    input  wire         [15:0]     iq_a_i_data_q           , //Wire     * iq_a_i.data_q
    input  wire         [15:0]     iq_b_i_data_i           , //Wire     * iq_b_i.data_i
    input  wire         [15:0]     iq_b_i_data_q           , //Wire     * iq_b_i.data_q
    output reg          [15:0]     iq_comb0_o_data_i       , //Wire     * iq_comb0_o.data_i
    output reg          [15:0]     iq_comb0_o_data_q       , //Wire     * iq_comb0_o.data_q
    output reg          [15:0]     iq_comb1_o_data_data_i  , //Reg      * iq_comb1_o.data.data_i
    output reg          [15:0]     iq_comb1_o_data_data_q  , //Reg      * iq_comb1_o.data.data_q
    output wire                    iq_comb1_o_data_vld     , //Wire     * iq_comb1_o.data_vld
    output reg          [15:0]     iq_comb2_o_data_data_i  , //RegInit  * iq_comb2_o.data.data_i
    output reg          [15:0]     iq_comb2_o_data_data_q  , //RegInit  * iq_comb2_o.data.data_q
    output reg                     iq_comb2_o_data_vld       //RegInit  * iq_comb2_o.data_vld
);

reg         [15:0]          iq_a_i_data_i/*FIXME, found name conflicts between two cells*/; // RegInit  * iq_a_i_data_i
reg         [3:0]           num1                    ; // RegInit  * num1
reg         [1:0]           num2                    ; // Reg      * num2
wire                        any1                    ; // Wire     * any1
wire        [31:0]          adder_i_c               ; // Wire     * i_c
reg         [31:0]          adder_o_sum             ; // Wire     * o_sum
wire        [15:0]          adder_2_i_a             ; // Wire     * i_a
wire        [15:0]          adder_2_i_b             ; // Wire     * i_b
wire        [15:0]          adder_2_i_c             ; // Wire     * i_c
reg         [15:0]          adder_2_o_sum           ; // Wire     * o_sum

always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        iq_a_i_data_i <= 16'b0;
    end
    else begin
        iq_a_i_data_i <= iq_b_i_data_q;
    end
end
always @(posedge clock or posedge reset_n) begin
    if (reset_n == 1'b1) begin
        num1 <= 4'b0;
    end
    else begin
        num1 <= 4'd10;
    end
end
always @(negedge clock ) begin
    num2 <= 2'sd1;
end
assign any1 = (i_a == i_b) || (i_op == 10'b1) || iq_a_i_data_i;
assign adder_i_c = i_op == 10'b1;
Adder adder(
    .clock                    (clock),
    .reset_n                  (reset_n),
    .i_a                      ('x),
    .i_b                      (i_b),
    .i_c                      (adder_i_c),
    .o_sum                    (adder_o_sum)
);

assign adder_2_i_a = i_a[15:0];
assign adder_2_i_b = i_b[15:0];
assign adder_2_i_c = i_op == 10'b1;
Adder1 adder_2(
    .clock                    (clock),
    .reset_n                  (reset_n),
    .i_a                      (adder_2_i_a),
    .i_b                      (adder_2_i_b),
    .i_c                      (adder_2_i_c),
    .o_sum                    (adder_2_o_sum)
);

always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        o_data <= 32'b0;
    end
    else if (i_op <= 10'b1) begin
        o_data <= $signed(adder_o_sum);
    end
    else if (i_op == 10'b10) begin
        o_data <= i_a * i_b;
    end
    else if (i_op == -10'sh200) begin
        o_data <= |i_a;
    end
    else if (i_op == 10'h4) begin
        o_data <= {5'b0,i_a[0]} +
                    {5'b0,i_a[1]} +
                    {5'b0,i_a[2]} +
                    {5'b0,i_a[3]} +
                    {5'b0,i_a[4]} +
                    {5'b0,i_a[5]} +
                    {5'b0,i_a[6]} +
                    {5'b0,i_a[7]} +
                    {5'b0,i_a[8]} +
                    {5'b0,i_a[9]} +
                    {5'b0,i_a[10]} +
                    {5'b0,i_a[11]} +
                    {5'b0,i_a[12]} +
                    {5'b0,i_a[13]} +
                    {5'b0,i_a[14]} +
                    {5'b0,i_a[15]} +
                    {5'b0,i_a[16]} +
                    {5'b0,i_a[17]} +
                    {5'b0,i_a[18]} +
                    {5'b0,i_a[19]} +
                    {5'b0,i_a[20]} +
                    {5'b0,i_a[21]} +
                    {5'b0,i_a[22]} +
                    {5'b0,i_a[23]} +
                    {5'b0,i_a[24]} +
                    {5'b0,i_a[25]} +
                    {5'b0,i_a[26]} +
                    {5'b0,i_a[27]} +
                    {5'b0,i_a[28]} +
                    {5'b0,i_a[29]} +
                    {5'b0,i_a[30]} +
                    {5'b0,i_a[31]};
    end
    else if (i_op == 10'sb101) begin
        o_data <= i_a[0:7];
    end
    else if (i_op == -10'sd6) begin
        o_data <= i_a[i_b];
    end
    else if (i_op == -10'sb1111111001) begin
        o_data <= i_a[(i_b * 32'd2) +:2];
    end
    else if (i_op == 10'b1000) begin
        o_data <= adder_2_o_sum;
    end
    else if (i_op == 10'd9) begin
        o_data <= {4{adder_o_sum}};
    end
    else if (i_op == 10'd10) begin
        o_data <= {
                i_a[0],
                i_a[2],
                i_a[4],
                i_a[6]};
    end
    else if (i_op == 10'b1011) begin
        o_data <= i_a[6:0];
    end
    else if (i_op == 10'b1100) begin
        o_data <= {
                i_a[6],
                i_a[3],
                i_a[0]};
    end
    else begin
        o_data <= 32'b0;
    end
end
always @(*) begin
    iq_comb0_o_data_i = iq_a_i_data_i;
    iq_comb0_o_data_q = iq_a_i_data_q;
    if (i_op <= 10'b1) begin
        iq_comb0_o_data_i = iq_a_i_data_i;
        iq_comb0_o_data_q = iq_a_i_data_q;
    end
    else if (i_op == 10'b10) begin
        iq_comb0_o_data_i = iq_b_i_data_i;
        iq_comb0_o_data_q = iq_b_i_data_q;
    end
    else if (i_op == -10'sd3) begin
        iq_comb0_o_data_i = iq_a_i_data_i;
        iq_comb0_o_data_q = iq_a_i_data_q;
    end
    else if (i_op == -4'sh8) begin
        iq_comb0_o_data_i = iq_b_i_data_i;
        iq_comb0_o_data_q = iq_b_i_data_q;
    end
    else if (i_op == 10'b101) begin
        iq_comb0_o_data_i = iq_a_i_data_i;
        iq_comb0_o_data_q = iq_a_i_data_q;
    end
    else if (i_op == 10'd6) begin
        iq_comb0_o_data_i = iq_b_i_data_i;
        iq_comb0_o_data_q = iq_b_i_data_q;
    end
    else if (i_op == 16'hFFFF) begin
        iq_comb0_o_data_i = iq_a_i_data_i;
        iq_comb0_o_data_q = iq_a_i_data_q;
    end
    else begin
        iq_comb0_o_data_i = 16'b0;
        iq_comb0_o_data_q = 16'b0;
    end
end
always @(posedge clock ) begin
    if (i_op <= 10'b1) begin
        iq_comb1_o_data_data_i <= iq_a_i_data_i;
        iq_comb1_o_data_data_q <= iq_a_i_data_q;
    end
    else if (i_op == 10'sb10) begin
        iq_comb1_o_data_data_i <= iq_b_i_data_i;
        iq_comb1_o_data_data_q <= iq_b_i_data_q;
    end
    else if (i_op == 10'b11) begin
        iq_comb1_o_data_data_i <= iq_a_i_data_i;
        iq_comb1_o_data_data_q <= iq_a_i_data_q;
    end
    else if (i_op == 10'h4) begin
        iq_comb1_o_data_data_i <= iq_b_i_data_i;
        iq_comb1_o_data_data_q <= iq_b_i_data_q;
    end
    else if (i_op == 10'b101) begin
        iq_comb1_o_data_data_i <= iq_a_i_data_i;
        iq_comb1_o_data_data_q <= iq_a_i_data_q;
    end
    else if (i_op == 10'd6) begin
        iq_comb1_o_data_data_i <= iq_b_i_data_i;
        iq_comb1_o_data_data_q <= iq_b_i_data_q;
    end
    else if (i_op == 10'b111) begin
        iq_comb1_o_data_data_i <= iq_a_i_data_i;
        iq_comb1_o_data_data_q <= iq_a_i_data_q;
    end
    else begin
        iq_comb1_o_data_data_i <= iq_a_i_data_i;
        iq_comb1_o_data_data_q <= iq_a_i_data_q;
    end
end
assign iq_comb1_o_data_vld = i_op == 10'b1;
always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        iq_comb2_o_data_data_i <= 16'd3;
        iq_comb2_o_data_data_q <= 16'b0;
    end
    else if (i_op <= 10'b1) begin
        iq_comb2_o_data_data_i <= iq_a_i_data_i;
        iq_comb2_o_data_data_q <= iq_a_i_data_q;
    end
    else if (i_op == 10'sb10) begin
        iq_comb2_o_data_data_i <= iq_b_i_data_i;
        iq_comb2_o_data_data_q <= iq_b_i_data_q;
    end
    else if (i_op == 10'b11) begin
        iq_comb2_o_data_data_i <= iq_a_i_data_i;
        iq_comb2_o_data_data_q <= iq_a_i_data_q;
    end
    else if (i_op == 10'h4) begin
        iq_comb2_o_data_data_i <= iq_b_i_data_i;
        iq_comb2_o_data_data_q <= iq_b_i_data_q;
    end
    else if (i_op == 10'b101) begin
        iq_comb2_o_data_data_i <= iq_a_i_data_i;
        iq_comb2_o_data_data_q <= iq_a_i_data_q;
    end
    else if (i_op == 10'd6) begin
        iq_comb2_o_data_data_i <= iq_b_i_data_i;
        iq_comb2_o_data_data_q <= iq_b_i_data_q;
    end
    else if (i_op == 10'b111) begin
        iq_comb2_o_data_data_i <= iq_a_i_data_i;
        iq_comb2_o_data_data_q <= iq_a_i_data_q;
    end
    else begin
        iq_comb2_o_data_data_i <= 16'bx;
        iq_comb2_o_data_data_q <= 16'bx;
    end
end
always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        iq_comb2_o_data_vld <= 1'b0;
    end
    else begin
        iq_comb2_o_data_vld <= i_op == 10'b11;
    end
end


endmodule
// -- Module [ALU] End -- //
"""

"""
SystemVerilog output
"""


sverilog_string = r"""// target_file::Adder.sv
module Adder(
    input  logic                    clock                   , //Wire     * clock
    input  logic                    reset_n                 , //Wire     * reset_n
    input  logic         [31:0]     i_a                     , //Wire     * i_a
    input  logic         [31:0]     i_b                     , //Wire     * i_b
    input  logic         [31:0]     i_c                     , //Wire     * i_c
    output logic         [31:0]     o_sum                     //Wire     * o_sum
);


always_comb begin
    o_sum = i_a - i_b;
    if (i_c) begin
        o_sum = i_a + i_b;
    end
end


endmodule
// -- Module [Adder] End -- //
module Adder1(
    input  logic                    clock                   , //Wire     * clock
    input  logic                    reset_n                 , //Wire     * reset_n
    input  logic         [15:0]     i_a                     , //Wire     * i_a
    input  logic         [15:0]     i_b                     , //Wire     * i_b
    input  logic         [15:0]     i_c                     , //Wire     * i_c
    output logic         [15:0]     o_sum                     //Wire     * o_sum
);


always_comb begin
    o_sum = i_a - i_b;
    if (i_c) begin
        o_sum = i_a + i_b;
    end
end


endmodule
// -- Module [Adder1] End -- //
// target_file::ALU.sv
module ALU(
    input  logic                    clock                   , //Wire     * clock
    input  logic                    reset_n                 , //Wire     * reset_n
    input  logic         [31:0]     i_a                     , //Wire     * i_a
    input  logic         [31:0]     i_b                     , //Wire     * i_b
    input  logic         [9:0]      i_op                    , //Wire     * i_op
    output logic signed  [31:0]     o_data                  , //RegInit  * o_data
    input  logic         [15:0]     iq_a_i_data_i           , //Wire     * iq_a_i.data_i
    input  logic         [15:0]     iq_a_i_data_q           , //Wire     * iq_a_i.data_q
    input  logic         [15:0]     iq_b_i_data_i           , //Wire     * iq_b_i.data_i
    input  logic         [15:0]     iq_b_i_data_q           , //Wire     * iq_b_i.data_q
    output logic         [15:0]     iq_comb0_o_data_i       , //Wire     * iq_comb0_o.data_i
    output logic         [15:0]     iq_comb0_o_data_q       , //Wire     * iq_comb0_o.data_q
    output logic         [15:0]     iq_comb1_o_data_data_i  , //Reg      * iq_comb1_o.data.data_i
    output logic         [15:0]     iq_comb1_o_data_data_q  , //Reg      * iq_comb1_o.data.data_q
    output logic                    iq_comb1_o_data_vld     , //Wire     * iq_comb1_o.data_vld
    output logic         [15:0]     iq_comb2_o_data_data_i  , //RegInit  * iq_comb2_o.data.data_i
    output logic         [15:0]     iq_comb2_o_data_data_q  , //RegInit  * iq_comb2_o.data.data_q
    output logic                    iq_comb2_o_data_vld       //RegInit  * iq_comb2_o.data_vld
);

logic        [15:0]          iq_a_i_data_i/*FIXME, found name conflicts between two cells*/; // RegInit  * iq_a_i_data_i
logic        [3:0]           num1                    ; // RegInit  * num1
logic        [1:0]           num2                    ; // Reg      * num2
logic                        any1                    ; // Wire     * any1
logic        [31:0]          adder_i_c               ; // Wire     * i_c
logic        [31:0]          adder_o_sum             ; // Wire     * o_sum
logic        [15:0]          adder_2_i_a             ; // Wire     * i_a
logic        [15:0]          adder_2_i_b             ; // Wire     * i_b
logic        [15:0]          adder_2_i_c             ; // Wire     * i_c
logic        [15:0]          adder_2_o_sum           ; // Wire     * o_sum

always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        iq_a_i_data_i <= '0;
    end
    else begin
        iq_a_i_data_i <= iq_b_i_data_q;
    end
end
always_ff @(posedge clock or posedge reset_n) begin
    if (reset_n == 1'b1) begin
        num1 <= '0;
    end
    else begin
        num1 <= 4'd10;
    end
end
always_ff @(negedge clock ) begin
    num2 <= 2'sd1;
end
assign any1 = (i_a == i_b) || (i_op == 10'b1) || iq_a_i_data_i;
assign adder_i_c = i_op == 10'b1;
Adder adder(
    .clock                    (clock),
    .reset_n                  (reset_n),
    .i_a                      ('x),
    .i_b                      (i_b),
    .i_c                      (adder_i_c),
    .o_sum                    (adder_o_sum)
);

assign adder_2_i_a = i_a[15:0];
assign adder_2_i_b = i_b[15:0];
assign adder_2_i_c = i_op == 10'b1;
Adder1 adder_2(
    .clock                    (clock),
    .reset_n                  (reset_n),
    .i_a                      (adder_2_i_a),
    .i_b                      (adder_2_i_b),
    .i_c                      (adder_2_i_c),
    .o_sum                    (adder_2_o_sum)
);

always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        o_data <= '0;
    end
    else if (i_op <= 10'b1) begin
        o_data <= $signed(adder_o_sum);
    end
    else if (i_op == 10'b10) begin
        o_data <= i_a * i_b;
    end
    else if (i_op == -10'sh200) begin
        o_data <= |i_a;
    end
    else if (i_op == 10'h4) begin
        o_data <= {5'b0,i_a[0]} +
                    {5'b0,i_a[1]} +
                    {5'b0,i_a[2]} +
                    {5'b0,i_a[3]} +
                    {5'b0,i_a[4]} +
                    {5'b0,i_a[5]} +
                    {5'b0,i_a[6]} +
                    {5'b0,i_a[7]} +
                    {5'b0,i_a[8]} +
                    {5'b0,i_a[9]} +
                    {5'b0,i_a[10]} +
                    {5'b0,i_a[11]} +
                    {5'b0,i_a[12]} +
                    {5'b0,i_a[13]} +
                    {5'b0,i_a[14]} +
                    {5'b0,i_a[15]} +
                    {5'b0,i_a[16]} +
                    {5'b0,i_a[17]} +
                    {5'b0,i_a[18]} +
                    {5'b0,i_a[19]} +
                    {5'b0,i_a[20]} +
                    {5'b0,i_a[21]} +
                    {5'b0,i_a[22]} +
                    {5'b0,i_a[23]} +
                    {5'b0,i_a[24]} +
                    {5'b0,i_a[25]} +
                    {5'b0,i_a[26]} +
                    {5'b0,i_a[27]} +
                    {5'b0,i_a[28]} +
                    {5'b0,i_a[29]} +
                    {5'b0,i_a[30]} +
                    {5'b0,i_a[31]};
    end
    else if (i_op == 10'sb101) begin
        o_data <= i_a[0:7];
    end
    else if (i_op == -10'sd6) begin
        o_data <= i_a[i_b];
    end
    else if (i_op == -10'sb1111111001) begin
        o_data <= i_a[(i_b * 32'd2) +:2];
    end
    else if (i_op == 10'b1000) begin
        o_data <= adder_2_o_sum;
    end
    else if (i_op == 10'd9) begin
        o_data <= {4{adder_o_sum}};
    end
    else if (i_op == 10'd10) begin
        o_data <= {
                i_a[0],
                i_a[2],
                i_a[4],
                i_a[6]};
    end
    else if (i_op == 10'b1011) begin
        o_data <= i_a[6:0];
    end
    else if (i_op == 10'b1100) begin
        o_data <= {
                i_a[6],
                i_a[3],
                i_a[0]};
    end
    else begin
        o_data <= 32'b0;
    end
end
always_comb begin
    iq_comb0_o_data_i = iq_a_i_data_i;
    iq_comb0_o_data_q = iq_a_i_data_q;
    if (i_op <= 10'b1) begin
        iq_comb0_o_data_i = iq_a_i_data_i;
        iq_comb0_o_data_q = iq_a_i_data_q;
    end
    else if (i_op == 10'b10) begin
        iq_comb0_o_data_i = iq_b_i_data_i;
        iq_comb0_o_data_q = iq_b_i_data_q;
    end
    else if (i_op == -10'sd3) begin
        iq_comb0_o_data_i = iq_a_i_data_i;
        iq_comb0_o_data_q = iq_a_i_data_q;
    end
    else if (i_op == -4'sh8) begin
        iq_comb0_o_data_i = iq_b_i_data_i;
        iq_comb0_o_data_q = iq_b_i_data_q;
    end
    else if (i_op == 10'b101) begin
        iq_comb0_o_data_i = iq_a_i_data_i;
        iq_comb0_o_data_q = iq_a_i_data_q;
    end
    else if (i_op == 10'd6) begin
        iq_comb0_o_data_i = iq_b_i_data_i;
        iq_comb0_o_data_q = iq_b_i_data_q;
    end
    else if (i_op == 16'hFFFF) begin
        iq_comb0_o_data_i = iq_a_i_data_i;
        iq_comb0_o_data_q = iq_a_i_data_q;
    end
    else begin
        iq_comb0_o_data_i = '0;
        iq_comb0_o_data_q = '0;
    end
end
always_ff @(posedge clock ) begin
    if (i_op <= 10'b1) begin
        iq_comb1_o_data_data_i <= iq_a_i_data_i;
        iq_comb1_o_data_data_q <= iq_a_i_data_q;
    end
    else if (i_op == 10'sb10) begin
        iq_comb1_o_data_data_i <= iq_b_i_data_i;
        iq_comb1_o_data_data_q <= iq_b_i_data_q;
    end
    else if (i_op == 10'b11) begin
        iq_comb1_o_data_data_i <= iq_a_i_data_i;
        iq_comb1_o_data_data_q <= iq_a_i_data_q;
    end
    else if (i_op == 10'h4) begin
        iq_comb1_o_data_data_i <= iq_b_i_data_i;
        iq_comb1_o_data_data_q <= iq_b_i_data_q;
    end
    else if (i_op == 10'b101) begin
        iq_comb1_o_data_data_i <= iq_a_i_data_i;
        iq_comb1_o_data_data_q <= iq_a_i_data_q;
    end
    else if (i_op == 10'd6) begin
        iq_comb1_o_data_data_i <= iq_b_i_data_i;
        iq_comb1_o_data_data_q <= iq_b_i_data_q;
    end
    else if (i_op == 10'b111) begin
        iq_comb1_o_data_data_i <= iq_a_i_data_i;
        iq_comb1_o_data_data_q <= iq_a_i_data_q;
    end
    else begin
        iq_comb1_o_data_data_i <= iq_a_i_data_i;
        iq_comb1_o_data_data_q <= iq_a_i_data_q;
    end
end
assign iq_comb1_o_data_vld = i_op == 10'b1;
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        iq_comb2_o_data_data_i <= 16'd3;
        iq_comb2_o_data_data_q <= '0;
    end
    else if (i_op <= 10'b1) begin
        iq_comb2_o_data_data_i <= iq_a_i_data_i;
        iq_comb2_o_data_data_q <= iq_a_i_data_q;
    end
    else if (i_op == 10'sb10) begin
        iq_comb2_o_data_data_i <= iq_b_i_data_i;
        iq_comb2_o_data_data_q <= iq_b_i_data_q;
    end
    else if (i_op == 10'b11) begin
        iq_comb2_o_data_data_i <= iq_a_i_data_i;
        iq_comb2_o_data_data_q <= iq_a_i_data_q;
    end
    else if (i_op == 10'h4) begin
        iq_comb2_o_data_data_i <= iq_b_i_data_i;
        iq_comb2_o_data_data_q <= iq_b_i_data_q;
    end
    else if (i_op == 10'b101) begin
        iq_comb2_o_data_data_i <= iq_a_i_data_i;
        iq_comb2_o_data_data_q <= iq_a_i_data_q;
    end
    else if (i_op == 10'd6) begin
        iq_comb2_o_data_data_i <= iq_b_i_data_i;
        iq_comb2_o_data_data_q <= iq_b_i_data_q;
    end
    else if (i_op == 10'b111) begin
        iq_comb2_o_data_data_i <= iq_a_i_data_i;
        iq_comb2_o_data_data_q <= iq_a_i_data_q;
    end
    else begin
        iq_comb2_o_data_data_i <= 'x;
        iq_comb2_o_data_data_q <= 'x;
    end
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        iq_comb2_o_data_vld <= '0;
    end
    else begin
        iq_comb2_o_data_vld <= i_op == 10'b11;
    end
end


endmodule
// -- Module [ALU] End -- //
"""


class Adder(Module):
    def __init__(self,width = 16):
        self.i_a = Input(width)
        self.i_b = Input(width)
        self.i_c = Input(width)
        self.o_sum = Output()
        self.o_sum @= self.i_a - self.i_b
        self.o_sum @= If(self.i_c)(
            self.i_a + self.i_b
        )

class IQ(Bundle):
    def __init__(self,width:int = 8):
        self.data_i = logic(width)
        self.data_q = logic(width)

class IQPath(Bundle):
    def __init__(self, width: int = 8):
        self.data = IQ(width)
        self.data_vld = logic(1)

class ALU(Module):
    def __init__(self,width = 32):
        self.i_a      = Input(width)
        self.i_b      = Input(width)
        self.i_op     = Input(10)
        self.o_data   = Output(width).as_reg_init().as_signed()
        self.iq_a_i   = IQ(16).as_input()
        self.iq_b_i   = IQ(16).as_input()
        self.iq_comb0_o= IQ(16).as_output()
        self.iq_comb1_o= IQPath(16).as_output()
        '''
        单独对某个成员进行类型转换
        '''
        self.iq_comb1_o.data.as_reg()
        self.iq_comb2_o= IQPath(16).as_output().as_reg_init()
        self.iq_comb2_o.data.data_i.set_reset_value(Dec(3))

        self.iq_a_i_data_i = RegInit()
        self.iq_a_i_data_i @= self.iq_b_i.data_q

        self.adder      = Adder(width)
        self.adder.i_a  @= UNKNOWN
        self.adder.i_b  @= self.i_b
        self.adder.i_c  @= (self.i_op == Bin(1))

        self.adder_2    = Adder(width/2)
        self.adder_2.i_a  @= self.i_a[width/2-1:0]
        self.adder_2.i_b  @= self.i_b[width/2-1:0]
        self.adder_2.i_c  @= (self.i_op == Bin(1))

        self.o_data @=  If(self.i_op <= Bin(1))(
                            signed(self.adder.o_sum)
                        ).Elif(self.i_op == Bin(2))(
                            self.i_a * self.i_b
                        ).Elif(self.i_op == Hex(-512))(
                            self.i_a.reduce("|")
                        ).Elif(self.i_op == Hex(4))(
                            self.i_a.reduce("+")
                        ).Elif(self.i_op == Bin(5,signed=True))(
                            self.i_a[0:7:1]
                        ).Elif(self.i_op == Dec(-6))(
                            self.i_a[self.i_b]
                        ).Elif(self.i_op == Bin(-7))(
                            self.i_a[self.i_b*2:2]
                        ).Elif(self.i_op == Bin(8))(
                            self.adder_2.o_sum
                        ).Elif(self.i_op == Dec(9))(
                            repeat(4,self.adder.o_sum)
                        ).Elif(self.i_op == Dec(10))(
                            self.i_a[0:6:2]
                        ).Elif(self.i_op == Bin(11))(
                            self.i_a[6:0:-1]
                        ).Elif(self.i_op == Bin(12))(
                            self.i_a[6:0:-3]
                        ).Else(
                            Bin(0)
                        )

        self.iq_comb0_o @= self.iq_a_i
        self.iq_comb0_o @= If(self.i_op <= Bin(1))(
                            self.iq_a_i
                        ).Elif(self.i_op == Bin(2))(
                            self.iq_b_i
                        ).Elif(self.i_op == Dec(-3))(
                            self.iq_a_i
                        ).Elif(self.i_op == Hex(-8,4))(
                            self.iq_b_i
                        ).Elif(self.i_op == Bin(5))(
                            self.iq_a_i
                        ).Elif(self.i_op == Dec(6))(
                            self.iq_b_i
                        ).Elif(self.i_op == Hex(0xffff))(
                            self.iq_a_i
                        ).Else(
                            ZERO
                        )

        self.iq_comb1_o.data_vld @= self.i_op == Bin(1)
        self.iq_comb1_o.data @= self.iq_a_i
        self.iq_comb1_o.data @= If(self.i_op <= Bin(1))(
                            self.iq_a_i
                        ).Elif(self.i_op == Bin(2,signed=True))(
                            self.iq_b_i
                        ).Elif(self.i_op == Bin(3))(
                            self.iq_a_i
                        ).Elif(self.i_op == Hex(4))(
                            self.iq_b_i
                        ).Elif(self.i_op == Bin(5))(
                            self.iq_a_i
                        ).Elif(self.i_op == Dec(6))(
                            self.iq_b_i
                        ).Elif(self.i_op == Bin(7))(
                            self.iq_a_i
                        )
        self.iq_comb2_o.data_vld @= self.i_op == Bin(3)
        # self.iq_comb2_o.data @= self.iq_a_i
        self.iq_comb2_o.data @= If(self.i_op <= Bin(1))(
                            self.iq_a_i
                        ).Elif(self.i_op == Bin(2,signed=True))(
                            self.iq_b_i
                        ).Elif(self.i_op == Bin(3))(
                            self.iq_a_i
                        ).Elif(self.i_op == Hex(4))(
                            self.iq_b_i
                        ).Elif(self.i_op == Bin(5))(
                            self.iq_a_i
                        ).Elif(self.i_op == Dec(6))(
                            self.iq_b_i
                        ).Elif(self.i_op == Bin(7))(
                            self.iq_a_i
                        ).Else(
                            UNKNOWN
                        )

        self.num1 = RegInit().set_reset_edge(True)
        self.num2 = Reg().set_clock_edge(False)
        self.num1 @= Dec(10)
        self.num2 @= Dec(1,signed=True)

        self.any1 = Wire()
        self.any1 @= Any(self.i_a == self.i_b,self.i_op == Bin(1),self.iq_a_i.data_i)

dut = ALU()

data = [
    (deepcopy(dut),"sv",verilog_string,sverilog_string),
    (deepcopy(dut),"v",verilog_string,sverilog_string),
]

@pytest.mark.parametrize("top_cmp_fixt", data, indirect=True)
def test_smoke(top_cmp_fixt):
    cmp_result = top_cmp_fixt
    assert cmp_result == True


def test_sverilog():
    assert get_sverilog(deepcopy(dut)) == sverilog_string

def test_verilog():
    assert get_verilog(deepcopy(dut)) == verilog_string

if __name__ == "__main__":
    top = Top(PYCHIP_ERROR,history_clean=True).rtl_gen(ALU(),rtl_type="v")
#     # print(get_verilog(ALU()))
#     print(get_sverilog(ALU()))