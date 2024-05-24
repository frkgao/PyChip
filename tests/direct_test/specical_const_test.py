from copy import deepcopy
import pytest
from pychip import *
from ..utils.test_top_cmp import top_cmp, top_cmp_fixt,get_top

verilog_string = r"""// target_file::SpecialConstModule.v
module SpecialConstModule(
    input  wire                    clock                   , //Wire     * clock
    input  wire                    reset_n                 , //Wire     * reset_n
    input  wire                    i_1                     , //Wire     * i_1
    input  wire         [1:0]      i_2                     , //Wire     * i_2
    input  wire         [2:0]      i_3                     , //Wire     * i_3
    input  wire         [3:0]      i_4                     , //Wire     * i_4
    input  wire         [4:0]      i_5                     , //Wire     * i_5
    input  wire         [2:0]      sel                     , //Wire     * sel
    output reg                     o1                      , //Wire     * o1
    output reg          [1:0]      o2                      , //Wire     * o2
    output reg          [2:0]      o3                      , //Wire     * o3
    output reg          [3:0]      o4                        //Wire     * o4
);

wire                        t_w1                    ; // Wire     * t_w1
wire        [1:0]           t_w2                    ; // Wire     * t_w2
wire        [2:0]           t_w3                    ; // Wire     * t_w3
wire                        t_w_any                 ; // Wire     * t_w_any
wire                        t_c1_a                  ; // Wire     * t_c1.a
wire        [1:0]           t_c1_b                  ; // Wire     * t_c1.b
wire        [2:0]           t_c1_c                  ; // Wire     * t_c1.c
wire        [3:0]           t_c1_d                  ; // Wire     * t_c1.d
wire                        t_c2_a                  ; // Wire     * t_c2.a
wire        [1:0]           t_c2_b                  ; // Wire     * t_c2.b
wire        [2:0]           t_c2_c                  ; // Wire     * t_c2.c
wire        [3:0]           t_c2_d                  ; // Wire     * t_c2.d
reg                         t_c3_a                  ; // Wire     * t_c3.a
reg         [1:0]           t_c3_b                  ; // Wire     * t_c3.b
reg         [2:0]           t_c3_c                  ; // Wire     * t_c3.c
reg         [4:0]           t_c3_d                  ; // Wire     * t_c3.d
wire        [2:0]           t_v0_0                  ; // Wire     * t_v0[0]
wire        [2:0]           t_v0_1                  ; // Wire     * t_v0[1]
reg         [2:0]           t_v1_0                  ; // Reg      * t_v1[0]
reg         [2:0]           t_v1_1                  ; // Reg      * t_v1[1]
reg         [4:0]           t_v2_0                  ; // RegInit  * t_v2[0]
reg         [4:0]           t_v2_1                  ; // RegInit  * t_v2[1]
reg         [4:0]           t_v2_2                  ; // RegInit  * t_v2[2]
reg         [2:0]           t_v3_0                  ; // Wire     * t_v3[0]
reg         [2:0]           t_v3_1                  ; // Wire     * t_v3[1]
reg         [2:0]           t_v4_0                  ; // Reg      * t_v4[0]
reg         [2:0]           t_v4_1                  ; // Reg      * t_v4[1]
reg         [2:0]           t_v4_2                  ; // Reg      * t_v4[2]
reg         [2:0]           t_v4_3                  ; // Reg      * t_v4[3]
reg         [4:0]           t_v5_0                  ; // RegInit  * t_v5[0]
reg         [4:0]           t_v5_1                  ; // RegInit  * t_v5[1]
reg         [4:0]           t_v5_2                  ; // RegInit  * t_v5[2]
wire                        t_vc1_0_a               ; // Wire     * t_vc1[0].a
wire        [1:0]           t_vc1_0_b               ; // Wire     * t_vc1[0].b
wire        [2:0]           t_vc1_0_c               ; // Wire     * t_vc1[0].c
wire        [3:0]           t_vc1_0_d               ; // Wire     * t_vc1[0].d
wire                        t_vc1_1_a               ; // Wire     * t_vc1[1].a
wire        [1:0]           t_vc1_1_b               ; // Wire     * t_vc1[1].b
wire        [2:0]           t_vc1_1_c               ; // Wire     * t_vc1[1].c
wire        [3:0]           t_vc1_1_d               ; // Wire     * t_vc1[1].d
wire                        t_vc1_2_a               ; // Wire     * t_vc1[2].a
wire        [1:0]           t_vc1_2_b               ; // Wire     * t_vc1[2].b
wire        [2:0]           t_vc1_2_c               ; // Wire     * t_vc1[2].c
wire        [3:0]           t_vc1_2_d               ; // Wire     * t_vc1[2].d
reg                         t_vc2_0_a               ; // Wire     * t_vc2[0].a
reg         [1:0]           t_vc2_0_b               ; // Wire     * t_vc2[0].b
reg         [2:0]           t_vc2_0_c               ; // Wire     * t_vc2[0].c
reg         [3:0]           t_vc2_0_d               ; // Wire     * t_vc2[0].d
reg                         t_vc2_1_a               ; // Wire     * t_vc2[1].a
reg         [1:0]           t_vc2_1_b               ; // Wire     * t_vc2[1].b
reg         [2:0]           t_vc2_1_c               ; // Wire     * t_vc2[1].c
reg         [3:0]           t_vc2_1_d               ; // Wire     * t_vc2[1].d
reg                         t_vc2_2_a               ; // Wire     * t_vc2[2].a
reg         [1:0]           t_vc2_2_b               ; // Wire     * t_vc2[2].b
reg         [2:0]           t_vc2_2_c               ; // Wire     * t_vc2[2].c
reg         [3:0]           t_vc2_2_d               ; // Wire     * t_vc2[2].d
wire                        t_vv1_0_0               ; // Wire     * t_vv1[0][0]
wire                        t_vv1_0_1               ; // Wire     * t_vv1[0][1]
wire                        t_vv1_0_2               ; // Wire     * t_vv1[0][2]
wire                        t_vv1_0_3               ; // Wire     * t_vv1[0][3]
wire                        t_vv1_1_0               ; // Wire     * t_vv1[1][0]
wire                        t_vv1_1_1               ; // Wire     * t_vv1[1][1]
wire                        t_vv1_1_2               ; // Wire     * t_vv1[1][2]
wire                        t_vv1_1_3               ; // Wire     * t_vv1[1][3]
reg                         t_vv2_0_0               ; // Wire     * t_vv2[0][0]
reg                         t_vv2_0_1               ; // Wire     * t_vv2[0][1]
reg                         t_vv2_0_2               ; // Wire     * t_vv2[0][2]
reg                         t_vv2_0_3               ; // Wire     * t_vv2[0][3]
reg                         t_vv2_1_0               ; // Wire     * t_vv2[1][0]
reg                         t_vv2_1_1               ; // Wire     * t_vv2[1][1]
reg                         t_vv2_1_2               ; // Wire     * t_vv2[1][2]
reg                         t_vv2_1_3               ; // Wire     * t_vv2[1][3]
reg         [2:0]           t_vs1_0                 ; // Reg      * t_vs1[0]
reg         [2:0]           t_vs1_1                 ; // Reg      * t_vs1[1]
reg         [2:0]           t_vs1_2                 ; // Reg      * t_vs1[2]
reg         [2:0]           t_vs1_3                 ; // Reg      * t_vs1[3]
reg         [2:0]           tvs3_0                  ; // RegInit  * tvs3[0]
reg         [2:0]           tvs3_1                  ; // RegInit  * tvs3[1]
reg         [2:0]           tvs3_2                  ; // RegInit  * tvs3[2]
reg         [2:0]           tvs3_3                  ; // RegInit  * tvs3[3]
reg         [2:0]           tvs4_0_0                ; // Wire     * tvs4[0][0]
reg         [2:0]           tvs4_0_1                ; // Wire     * tvs4[0][1]
reg         [2:0]           tvs4_1_0                ; // Wire     * tvs4[1][0]
reg         [2:0]           tvs4_1_1                ; // Wire     * tvs4[1][1]

assign t_w1 = 1'b0;
assign t_w2 = 2'b0;
assign t_w3 = 3'b0;
assign t_w_any = 1'b0;
assign t_c1_a = 1'b0;
assign t_c1_b = 2'b0;
assign t_c1_c = 3'b0;
assign t_c1_d = 4'b0;
assign t_c2_a = 1'bx;
assign t_c2_b = 2'bx;
assign t_c2_c = 3'bx;
assign t_c2_d = 4'bx;
always @(*) begin
    if (i_1) begin
        t_c3_a = t_c1_a;
        t_c3_b = t_c1_b;
        t_c3_c = t_c1_c;
        t_c3_d = t_c1_d;
    end
    else if (i_2 < 2'b0) begin
        t_c3_a = t_c2_a;
        t_c3_b = t_c2_b;
        t_c3_c = t_c2_c;
        t_c3_d = t_c2_d;
    end
    else begin
        t_c3_a = 1'b0;
        t_c3_b = 2'b0;
        t_c3_c = 3'b0;
        t_c3_d = 5'b0;
    end
end
assign t_v0_0 = 3'b0;
assign t_v0_1 = 3'b0;
always @(posedge clock ) begin
    t_v1_0 <= 3'b0;
    t_v1_1 <= 3'b0;
end
always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        t_v2_0 <= 5'b0;
        t_v2_1 <= 5'b0;
        t_v2_2 <= 5'b0;
    end
    else begin
        t_v2_0 <= 5'b0;
        t_v2_1 <= 5'b0;
        t_v2_2 <= 5'b0;
    end
end
always @(*) begin
    if (i_1) begin
        t_v3_0 = t_v0_0;
        t_v3_1 = t_v0_1;
    end
    else begin
        t_v3_0 = 3'b0;
        t_v3_1 = 3'b0;
    end
end
always @(posedge clock ) begin
    if (i_2 < 2'b0) begin
        t_v4_0 <= t_v1_0;
    end
    else begin
        t_v4_0 <= 3'b0;
    end
end
always @(posedge clock ) begin
    if (i_2 < 2'b0) begin
        t_v4_1 <= t_v1_1;
    end
    else begin
        t_v4_1 <= 3'b0;
    end
end
always @(posedge clock ) begin
    if (i_2 > 2'b0) begin
        t_v4_2 <= t_v3_0;
    end
    else begin
        t_v4_2 <= 3'b0;
    end
end
always @(posedge clock ) begin
    if (i_2 > 2'b0) begin
        t_v4_3 <= t_v3_1;
    end
    else begin
        t_v4_3 <= 3'b0;
    end
end
always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        t_v5_0 <= 5'b0;
        t_v5_1 <= 5'b0;
        t_v5_2 <= 5'b0;
    end
    else if (i_3 > 3'b0) begin
        t_v5_0 <= t_v2_0;
        t_v5_1 <= t_v2_1;
        t_v5_2 <= t_v2_2;
    end
    else begin
        t_v5_0 <= 5'b0;
        t_v5_1 <= 5'b0;
        t_v5_2 <= 5'b0;
    end
end
assign t_vc1_0_a = 1'b0;
assign t_vc1_0_b = 2'b0;
assign t_vc1_0_c = 3'b0;
assign t_vc1_0_d = 4'b0;
assign t_vc1_1_a = 1'b0;
assign t_vc1_1_b = 2'b0;
assign t_vc1_1_c = 3'b0;
assign t_vc1_1_d = 4'b0;
assign t_vc1_2_a = 1'b0;
assign t_vc1_2_b = 2'b0;
assign t_vc1_2_c = 3'b0;
assign t_vc1_2_d = 4'b0;
always @(*) begin
    if (i_3) begin
        t_vc2_0_a = t_vc1_0_a;
        t_vc2_0_b = t_vc1_0_b;
        t_vc2_0_c = t_vc1_0_c;
        t_vc2_0_d = t_vc1_0_d;
        t_vc2_1_a = t_vc1_1_a;
        t_vc2_1_b = t_vc1_1_b;
        t_vc2_1_c = t_vc1_1_c;
        t_vc2_1_d = t_vc1_1_d;
        t_vc2_2_a = t_vc1_2_a;
        t_vc2_2_b = t_vc1_2_b;
        t_vc2_2_c = t_vc1_2_c;
        t_vc2_2_d = t_vc1_2_d;
    end
    else begin
        t_vc2_0_a = 1'b0;
        t_vc2_0_b = 2'b0;
        t_vc2_0_c = 3'b0;
        t_vc2_0_d = 4'b0;
        t_vc2_1_a = 1'b0;
        t_vc2_1_b = 2'b0;
        t_vc2_1_c = 3'b0;
        t_vc2_1_d = 4'b0;
        t_vc2_2_a = 1'b0;
        t_vc2_2_b = 2'b0;
        t_vc2_2_c = 3'b0;
        t_vc2_2_d = 4'b0;
    end
end
assign t_vv1_0_0 = 1'b0;
assign t_vv1_0_1 = 1'b0;
assign t_vv1_0_2 = 1'b0;
assign t_vv1_0_3 = 1'b0;
assign t_vv1_1_0 = 1'b0;
assign t_vv1_1_1 = 1'b0;
assign t_vv1_1_2 = 1'b0;
assign t_vv1_1_3 = 1'b0;
always @(*) begin
    if ((i_4 + i_1) > 4'd0) begin
        t_vv2_0_0 = t_vv1_0_0;
        t_vv2_0_1 = t_vv1_0_1;
        t_vv2_0_2 = t_vv1_0_2;
        t_vv2_0_3 = t_vv1_0_3;
        t_vv2_1_0 = t_vv1_1_0;
        t_vv2_1_1 = t_vv1_1_1;
        t_vv2_1_2 = t_vv1_1_2;
        t_vv2_1_3 = t_vv1_1_3;
    end
    else begin
        t_vv2_0_0 = 1'b0;
        t_vv2_0_1 = 1'b0;
        t_vv2_0_2 = 1'b0;
        t_vv2_0_3 = 1'b0;
        t_vv2_1_0 = 1'b0;
        t_vv2_1_1 = 1'b0;
        t_vv2_1_2 = 1'b0;
        t_vv2_1_3 = 1'b0;
    end
end
always @(posedge clock ) begin
    t_vs1_0 <= t_v0_0;
end
always @(posedge clock ) begin
    t_vs1_1 <= t_v1_0;
end
always @(posedge clock ) begin
    t_vs1_2 <= t_v1_1;
end
always @(posedge clock ) begin
    t_vs1_3 <= 3'b0;
end
always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        tvs3_0 <= 3'b0;
    end
    else if (i_1) begin
        tvs3_0 <= t_v0_0;
    end
    else if (i_2) begin
        tvs3_0 <= t_v1_0;
    end
    else begin
        tvs3_0 <= 3'b0;
    end
end
always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        tvs3_1 <= 3'b0;
    end
    else if (i_1) begin
        tvs3_1 <= t_v0_1;
    end
    else if (i_2) begin
        tvs3_1 <= t_v1_1;
    end
    else begin
        tvs3_1 <= 3'b0;
    end
end
always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        tvs3_2 <= 3'b0;
    end
    else if (i_3) begin
        tvs3_2 <= t_v3_0;
    end
    else begin
        tvs3_2 <= t_v2_1;
    end
end
always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        tvs3_3 <= 3'b0;
    end
    else if (i_3) begin
        tvs3_3 <= t_v3_1;
    end
    else begin
        tvs3_3 <= t_v2_2;
    end
end
always @(*) begin
    if (i_5) begin
        tvs4_0_0 = tvs3_2;
        tvs4_0_1 = tvs3_3;
    end
    else if (i_4) begin
        tvs4_0_0 = tvs3_0;
        tvs4_0_1 = tvs3_1;
    end
    else begin
        tvs4_0_0 = 3'b0;
        tvs4_0_1 = 3'b0;
    end
end
always @(*) begin
    if (i_5) begin
        tvs4_1_0 = tvs3_0;
        tvs4_1_1 = tvs3_1;
    end
    else if (i_4) begin
        tvs4_1_0 = tvs3_2;
        tvs4_1_1 = tvs3_3;
    end
    else begin
        tvs4_1_0 = 3'b0;
        tvs4_1_1 = 3'b0;
    end
end
always @(*) begin
    if (i_1) begin
        o1 = t_w1;
    end
    else if (i_2 > 2'd0) begin
        o1 = 1'b0;
    end
    else begin
        o1 = 1'b0;
    end
end
always @(*) begin
    if (i_1 < 1'd0) begin
        o2 = t_w2;
    end
    else if (i_2 > 2'd0) begin
        o2 = t_w3;
    end
    else begin
        o2 = 2'b0;
    end
end
always @(*) begin
    case(i_3)
        '0: begin
            o3 = t_w3;
        end
        3'b1: begin
            o3 = i_1 + i_3;
        end
        default : begin
            o3 = 3'bx;
        end
    endcase
end
always @(*) begin
    case(i_3)
        '0: begin
            o4 = {t_w1 , t_w3};
        end
        3'b1: begin
            if (i_1 == '0) begin
                o4 = t_w2;
            end
        end
        3'd2: begin
            if (i_2 < 2'd1) begin
                o4 = i_3;
            end
        end
        default : begin
            o4 = 4'b0;
        end
    endcase
end


endmodule
// -- Module [SpecialConstModule] End -- //
"""

"""
SystemVerilog output
"""

sverilog_string = r"""// target_file::SpecialConstModule.sv
module SpecialConstModule(
    input  logic                    clock                   , //Wire     * clock
    input  logic                    reset_n                 , //Wire     * reset_n
    input  logic                    i_1                     , //Wire     * i_1
    input  logic         [1:0]      i_2                     , //Wire     * i_2
    input  logic         [2:0]      i_3                     , //Wire     * i_3
    input  logic         [3:0]      i_4                     , //Wire     * i_4
    input  logic         [4:0]      i_5                     , //Wire     * i_5
    input  logic         [2:0]      sel                     , //Wire     * sel
    output logic                    o1                      , //Wire     * o1
    output logic         [1:0]      o2                      , //Wire     * o2
    output logic         [2:0]      o3                      , //Wire     * o3
    output logic         [3:0]      o4                        //Wire     * o4
);

logic                        t_w1                    ; // Wire     * t_w1
logic        [1:0]           t_w2                    ; // Wire     * t_w2
logic        [2:0]           t_w3                    ; // Wire     * t_w3
logic                        t_w_any                 ; // Wire     * t_w_any
logic                        t_c1_a                  ; // Wire     * t_c1.a
logic        [1:0]           t_c1_b                  ; // Wire     * t_c1.b
logic        [2:0]           t_c1_c                  ; // Wire     * t_c1.c
logic        [3:0]           t_c1_d                  ; // Wire     * t_c1.d
logic                        t_c2_a                  ; // Wire     * t_c2.a
logic        [1:0]           t_c2_b                  ; // Wire     * t_c2.b
logic        [2:0]           t_c2_c                  ; // Wire     * t_c2.c
logic        [3:0]           t_c2_d                  ; // Wire     * t_c2.d
logic                        t_c3_a                  ; // Wire     * t_c3.a
logic        [1:0]           t_c3_b                  ; // Wire     * t_c3.b
logic        [2:0]           t_c3_c                  ; // Wire     * t_c3.c
logic        [4:0]           t_c3_d                  ; // Wire     * t_c3.d
logic        [2:0]           t_v0_0                  ; // Wire     * t_v0[0]
logic        [2:0]           t_v0_1                  ; // Wire     * t_v0[1]
logic        [2:0]           t_v1_0                  ; // Reg      * t_v1[0]
logic        [2:0]           t_v1_1                  ; // Reg      * t_v1[1]
logic        [4:0]           t_v2_0                  ; // RegInit  * t_v2[0]
logic        [4:0]           t_v2_1                  ; // RegInit  * t_v2[1]
logic        [4:0]           t_v2_2                  ; // RegInit  * t_v2[2]
logic        [2:0]           t_v3_0                  ; // Wire     * t_v3[0]
logic        [2:0]           t_v3_1                  ; // Wire     * t_v3[1]
logic        [2:0]           t_v4_0                  ; // Reg      * t_v4[0]
logic        [2:0]           t_v4_1                  ; // Reg      * t_v4[1]
logic        [2:0]           t_v4_2                  ; // Reg      * t_v4[2]
logic        [2:0]           t_v4_3                  ; // Reg      * t_v4[3]
logic        [4:0]           t_v5_0                  ; // RegInit  * t_v5[0]
logic        [4:0]           t_v5_1                  ; // RegInit  * t_v5[1]
logic        [4:0]           t_v5_2                  ; // RegInit  * t_v5[2]
logic                        t_vc1_0_a               ; // Wire     * t_vc1[0].a
logic        [1:0]           t_vc1_0_b               ; // Wire     * t_vc1[0].b
logic        [2:0]           t_vc1_0_c               ; // Wire     * t_vc1[0].c
logic        [3:0]           t_vc1_0_d               ; // Wire     * t_vc1[0].d
logic                        t_vc1_1_a               ; // Wire     * t_vc1[1].a
logic        [1:0]           t_vc1_1_b               ; // Wire     * t_vc1[1].b
logic        [2:0]           t_vc1_1_c               ; // Wire     * t_vc1[1].c
logic        [3:0]           t_vc1_1_d               ; // Wire     * t_vc1[1].d
logic                        t_vc1_2_a               ; // Wire     * t_vc1[2].a
logic        [1:0]           t_vc1_2_b               ; // Wire     * t_vc1[2].b
logic        [2:0]           t_vc1_2_c               ; // Wire     * t_vc1[2].c
logic        [3:0]           t_vc1_2_d               ; // Wire     * t_vc1[2].d
logic                        t_vc2_0_a               ; // Wire     * t_vc2[0].a
logic        [1:0]           t_vc2_0_b               ; // Wire     * t_vc2[0].b
logic        [2:0]           t_vc2_0_c               ; // Wire     * t_vc2[0].c
logic        [3:0]           t_vc2_0_d               ; // Wire     * t_vc2[0].d
logic                        t_vc2_1_a               ; // Wire     * t_vc2[1].a
logic        [1:0]           t_vc2_1_b               ; // Wire     * t_vc2[1].b
logic        [2:0]           t_vc2_1_c               ; // Wire     * t_vc2[1].c
logic        [3:0]           t_vc2_1_d               ; // Wire     * t_vc2[1].d
logic                        t_vc2_2_a               ; // Wire     * t_vc2[2].a
logic        [1:0]           t_vc2_2_b               ; // Wire     * t_vc2[2].b
logic        [2:0]           t_vc2_2_c               ; // Wire     * t_vc2[2].c
logic        [3:0]           t_vc2_2_d               ; // Wire     * t_vc2[2].d
logic                        t_vv1_0_0               ; // Wire     * t_vv1[0][0]
logic                        t_vv1_0_1               ; // Wire     * t_vv1[0][1]
logic                        t_vv1_0_2               ; // Wire     * t_vv1[0][2]
logic                        t_vv1_0_3               ; // Wire     * t_vv1[0][3]
logic                        t_vv1_1_0               ; // Wire     * t_vv1[1][0]
logic                        t_vv1_1_1               ; // Wire     * t_vv1[1][1]
logic                        t_vv1_1_2               ; // Wire     * t_vv1[1][2]
logic                        t_vv1_1_3               ; // Wire     * t_vv1[1][3]
logic                        t_vv2_0_0               ; // Wire     * t_vv2[0][0]
logic                        t_vv2_0_1               ; // Wire     * t_vv2[0][1]
logic                        t_vv2_0_2               ; // Wire     * t_vv2[0][2]
logic                        t_vv2_0_3               ; // Wire     * t_vv2[0][3]
logic                        t_vv2_1_0               ; // Wire     * t_vv2[1][0]
logic                        t_vv2_1_1               ; // Wire     * t_vv2[1][1]
logic                        t_vv2_1_2               ; // Wire     * t_vv2[1][2]
logic                        t_vv2_1_3               ; // Wire     * t_vv2[1][3]
logic        [2:0]           t_vs1_0                 ; // Reg      * t_vs1[0]
logic        [2:0]           t_vs1_1                 ; // Reg      * t_vs1[1]
logic        [2:0]           t_vs1_2                 ; // Reg      * t_vs1[2]
logic        [2:0]           t_vs1_3                 ; // Reg      * t_vs1[3]
logic        [2:0]           tvs3_0                  ; // RegInit  * tvs3[0]
logic        [2:0]           tvs3_1                  ; // RegInit  * tvs3[1]
logic        [2:0]           tvs3_2                  ; // RegInit  * tvs3[2]
logic        [2:0]           tvs3_3                  ; // RegInit  * tvs3[3]
logic        [2:0]           tvs4_0_0                ; // Wire     * tvs4[0][0]
logic        [2:0]           tvs4_0_1                ; // Wire     * tvs4[0][1]
logic        [2:0]           tvs4_1_0                ; // Wire     * tvs4[1][0]
logic        [2:0]           tvs4_1_1                ; // Wire     * tvs4[1][1]

assign t_w1 = '0;
assign t_w2 = '0;
assign t_w3 = '0;
assign t_w_any = '0;
assign t_c1_a = '0;
assign t_c1_b = '0;
assign t_c1_c = '0;
assign t_c1_d = '0;
assign t_c2_a = 'x;
assign t_c2_b = 'x;
assign t_c2_c = 'x;
assign t_c2_d = 'x;
always_comb begin
    if (i_1) begin
        t_c3_a = t_c1_a;
        t_c3_b = t_c1_b;
        t_c3_c = t_c1_c;
        t_c3_d = t_c1_d;
    end
    else if (i_2 < 2'b0) begin
        t_c3_a = t_c2_a;
        t_c3_b = t_c2_b;
        t_c3_c = t_c2_c;
        t_c3_d = t_c2_d;
    end
    else begin
        t_c3_a = '0;
        t_c3_b = '0;
        t_c3_c = '0;
        t_c3_d = '0;
    end
end
assign t_v0_0 = '0;
assign t_v0_1 = '0;
always_ff @(posedge clock ) begin
    t_v1_0 <= '0;
    t_v1_1 <= '0;
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        t_v2_0 <= '0;
        t_v2_1 <= '0;
        t_v2_2 <= '0;
    end
    else begin
        t_v2_0 <= '0;
        t_v2_1 <= '0;
        t_v2_2 <= '0;
    end
end
always_comb begin
    if (i_1) begin
        t_v3_0 = t_v0_0;
        t_v3_1 = t_v0_1;
    end
    else begin
        t_v3_0 = '0;
        t_v3_1 = '0;
    end
end
always_ff @(posedge clock ) begin
    if (i_2 < 2'b0) begin
        t_v4_0 <= t_v1_0;
    end
    else begin
        t_v4_0 <= '0;
    end
end
always_ff @(posedge clock ) begin
    if (i_2 < 2'b0) begin
        t_v4_1 <= t_v1_1;
    end
    else begin
        t_v4_1 <= '0;
    end
end
always_ff @(posedge clock ) begin
    if (i_2 > 2'b0) begin
        t_v4_2 <= t_v3_0;
    end
    else begin
        t_v4_2 <= '0;
    end
end
always_ff @(posedge clock ) begin
    if (i_2 > 2'b0) begin
        t_v4_3 <= t_v3_1;
    end
    else begin
        t_v4_3 <= '0;
    end
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        t_v5_0 <= '0;
        t_v5_1 <= '0;
        t_v5_2 <= '0;
    end
    else if (i_3 > 3'b0) begin
        t_v5_0 <= t_v2_0;
        t_v5_1 <= t_v2_1;
        t_v5_2 <= t_v2_2;
    end
    else begin
        t_v5_0 <= '0;
        t_v5_1 <= '0;
        t_v5_2 <= '0;
    end
end
assign t_vc1_0_a = '0;
assign t_vc1_0_b = '0;
assign t_vc1_0_c = '0;
assign t_vc1_0_d = '0;
assign t_vc1_1_a = '0;
assign t_vc1_1_b = '0;
assign t_vc1_1_c = '0;
assign t_vc1_1_d = '0;
assign t_vc1_2_a = '0;
assign t_vc1_2_b = '0;
assign t_vc1_2_c = '0;
assign t_vc1_2_d = '0;
always_comb begin
    if (i_3) begin
        t_vc2_0_a = t_vc1_0_a;
        t_vc2_0_b = t_vc1_0_b;
        t_vc2_0_c = t_vc1_0_c;
        t_vc2_0_d = t_vc1_0_d;
        t_vc2_1_a = t_vc1_1_a;
        t_vc2_1_b = t_vc1_1_b;
        t_vc2_1_c = t_vc1_1_c;
        t_vc2_1_d = t_vc1_1_d;
        t_vc2_2_a = t_vc1_2_a;
        t_vc2_2_b = t_vc1_2_b;
        t_vc2_2_c = t_vc1_2_c;
        t_vc2_2_d = t_vc1_2_d;
    end
    else begin
        t_vc2_0_a = '0;
        t_vc2_0_b = '0;
        t_vc2_0_c = '0;
        t_vc2_0_d = '0;
        t_vc2_1_a = '0;
        t_vc2_1_b = '0;
        t_vc2_1_c = '0;
        t_vc2_1_d = '0;
        t_vc2_2_a = '0;
        t_vc2_2_b = '0;
        t_vc2_2_c = '0;
        t_vc2_2_d = '0;
    end
end
assign t_vv1_0_0 = '0;
assign t_vv1_0_1 = '0;
assign t_vv1_0_2 = '0;
assign t_vv1_0_3 = '0;
assign t_vv1_1_0 = '0;
assign t_vv1_1_1 = '0;
assign t_vv1_1_2 = '0;
assign t_vv1_1_3 = '0;
always_comb begin
    if ((i_4 + i_1) > 4'd0) begin
        t_vv2_0_0 = t_vv1_0_0;
        t_vv2_0_1 = t_vv1_0_1;
        t_vv2_0_2 = t_vv1_0_2;
        t_vv2_0_3 = t_vv1_0_3;
        t_vv2_1_0 = t_vv1_1_0;
        t_vv2_1_1 = t_vv1_1_1;
        t_vv2_1_2 = t_vv1_1_2;
        t_vv2_1_3 = t_vv1_1_3;
    end
    else begin
        t_vv2_0_0 = '0;
        t_vv2_0_1 = '0;
        t_vv2_0_2 = '0;
        t_vv2_0_3 = '0;
        t_vv2_1_0 = '0;
        t_vv2_1_1 = '0;
        t_vv2_1_2 = '0;
        t_vv2_1_3 = '0;
    end
end
always_ff @(posedge clock ) begin
    t_vs1_0 <= t_v0_0;
end
always_ff @(posedge clock ) begin
    t_vs1_1 <= t_v1_0;
end
always_ff @(posedge clock ) begin
    t_vs1_2 <= t_v1_1;
end
always_ff @(posedge clock ) begin
    t_vs1_3 <= '0;
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        tvs3_0 <= '0;
    end
    else if (i_1) begin
        tvs3_0 <= t_v0_0;
    end
    else if (i_2) begin
        tvs3_0 <= t_v1_0;
    end
    else begin
        tvs3_0 <= '0;
    end
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        tvs3_1 <= '0;
    end
    else if (i_1) begin
        tvs3_1 <= t_v0_1;
    end
    else if (i_2) begin
        tvs3_1 <= t_v1_1;
    end
    else begin
        tvs3_1 <= '0;
    end
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        tvs3_2 <= '0;
    end
    else if (i_3) begin
        tvs3_2 <= t_v3_0;
    end
    else begin
        tvs3_2 <= t_v2_1;
    end
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        tvs3_3 <= '0;
    end
    else if (i_3) begin
        tvs3_3 <= t_v3_1;
    end
    else begin
        tvs3_3 <= t_v2_2;
    end
end
always_comb begin
    if (i_5) begin
        tvs4_0_0 = tvs3_2;
        tvs4_0_1 = tvs3_3;
    end
    else if (i_4) begin
        tvs4_0_0 = tvs3_0;
        tvs4_0_1 = tvs3_1;
    end
    else begin
        tvs4_0_0 = '0;
        tvs4_0_1 = '0;
    end
end
always_comb begin
    if (i_5) begin
        tvs4_1_0 = tvs3_0;
        tvs4_1_1 = tvs3_1;
    end
    else if (i_4) begin
        tvs4_1_0 = tvs3_2;
        tvs4_1_1 = tvs3_3;
    end
    else begin
        tvs4_1_0 = '0;
        tvs4_1_1 = '0;
    end
end
always_comb begin
    if (i_1) begin
        o1 = t_w1;
    end
    else if (i_2 > 2'd0) begin
        o1 = '0;
    end
    else begin
        o1 = '0;
    end
end
always_comb begin
    if (i_1 < 1'd0) begin
        o2 = t_w2;
    end
    else if (i_2 > 2'd0) begin
        o2 = t_w3;
    end
    else begin
        o2 = '0;
    end
end
always_comb begin
    case(i_3)
        '0: begin
            o3 = t_w3;
        end
        3'b1: begin
            o3 = i_1 + i_3;
        end
        default : begin
            o3 = 'x;
        end
    endcase
end
always_comb begin
    case(i_3)
        '0: begin
            o4 = {t_w1 , t_w3};
        end
        3'b1: begin
            if (i_1 == '0) begin
                o4 = t_w2;
            end
        end
        3'd2: begin
            if (i_2 < 2'd1) begin
                o4 = i_3;
            end
        end
        default : begin
            o4 = '0;
        end
    endcase
end


endmodule
// -- Module [SpecialConstModule] End -- //
"""


class MyContainer(Container):
    def __init__(self,width:int = 4):
        self.a = logic(1)
        self.b = logic(2)
        self.c = logic(3)
        self.d = logic(width)


class SpecialConstModule(Module):
    def __init__(self):
        self.i_1 = Input(1)
        self.i_2 = Input(2)
        self.i_3 = Input(3)
        self.i_4 = Input(4)
        self.i_5 = Input(5)
        self.sel = Input(3)
        self.o1 = Output(1)
        self.o2 = Output(2)
        self.o3 = Output(3)
        self.o4 = Output()

        # default test
        # 测试具有位宽的cell的0赋值
        self.t_w1 = Wire(1)
        self.t_w2 = Wire(2)
        self.t_w3 = Wire(3)
        self.t_w1 @= ZERO
        self.t_w2 @= ZERO
        self.t_w3 @= ZERO

        #测试自动推断位宽时的0赋值
        self.t_w_any = Wire()
        self.t_w_any @= ZERO

        # 测试分支里的0赋值
        # loader带位宽
        self.o1 @= If(self.i_1)(
                        self.t_w1
                   ).Elif(self.i_2 > 0)(
                        ZERO
                   ).Else(
                       ZERO
                   )
        self.o2 @= If(self.i_1 <0 )(
                        self.t_w2
                   ).Elif(self.i_2 > 0)(
                        self.t_w3
                   ).Else(
                       ZERO
                   )

        self.o3 @= Case(self.i_3)(
                    Is(ZERO) == self.t_w3,
                    Is(Bin(1)) == (self.i_1 + self.i_3),
                    default = UNKNOWN
        )

        self.o4 @= Case(self.i_3)(
                    Is(ZERO) == concat(self.t_w1,self.t_w3),
                    Is(Bin(1))(
                        If(self.i_1 == ZERO)(
                            self.t_w2
                        )
                    ),
                    Is(Dec(2))(
                        If(self.i_2 < Dec(1))(
                            self.i_3
                        )
                    ),
                    default=ZERO
                   )

        self.container_test()
        self.vector_test()
        self.vector_slice_test()

    def container_test(self):
        self.t_c1 = MyContainer()
        self.t_c2 = MyContainer(4)
        self.t_c3 = MyContainer(5)

        self.t_c1 @= ZERO
        self.t_c2 @= UNKNOWN
        self.t_c3 @= If(self.i_1)(
                        self.t_c1
                     ).Elif(self.i_2 < Bin(0))(
                         self.t_c2
                     ).Else(
                         ZERO
                     )

    def vector_test(self):
        self.t_v0 = vector(2,logic(3))
        self.t_v1 = vector(2,logic(3)).as_reg()
        self.t_v2 = vector(3,logic(5)).as_reg_init()

        self.t_v3 = vector(2,logic(3))
        self.t_v4 = vector(4,logic(3)).as_reg()
        self.t_v5 = vector(3,logic(5)).as_reg_init()

        #测试直接整体赋值
        self.t_v0 @= ZERO
        self.t_v1 @= ZERO
        self.t_v2 @= ZERO

        # #测试分支里整体赋值
        self.t_v3 @= If(self.i_1)(
                        self.t_v0
                    ).Else(
                        ZERO
                    )

        self.t_v4[1:0] @= If(self.i_2 < Bin(0))(
                              self.t_v1
                          ).Else(
                              ZERO
                          )

        self.t_v4[3:2] @= If(self.i_2 > Bin(0))(
                              self.t_v3
                          ).Else(
                              ZERO
                          )

        self.t_v5 @= If(self.i_3 > Bin(0))(
                        self.t_v2
                    ).Else(
                        ZERO
                    )

        self.t_vc1 = vector(3,MyContainer())
        self.t_vc2 = vector(3,MyContainer())

        self.t_vc1 @= ZERO
        self.t_vc2 @= If(self.i_3)(
                        self.t_vc1
                    ).Else(
                        ZERO
                    )

        self.t_vv1 = vector(2,vector(4,logic(1)))
        self.t_vv2 = vector(2,vector(4,logic(1)))

        self.t_vv1 @= ZERO
        self.t_vv2 @= If(self.i_4 + self.i_1 > 0)(
                        self.t_vv1
                    ).Else(
                        ZERO
                    )

    def vector_slice_test(self):
        self.t_vs1 = vector(4,logic(3)).as_reg()
        # self.t_vs2 = vector(4,logic(3)).as_reg()

        self.t_vs1[0] @= self.t_v0[0]
        self.t_vs1[2:1] @= self.t_v1
        self.t_vs1[3] @= ZERO

        self.tvs3 = vector(4,logic(3)).as_reg_init()
        self.tvs4 = vector(2,vector(2,logic(3)))

        self.tvs3[1:0] @= If(self.i_1)(
                            self.t_v0
                        ).Elif(self.i_2)(
                            self.t_v1
                        ).Else(
                            ZERO
                        )

        self.tvs3[3:2] @= If(self.i_3)(
                            self.t_v3
                        ).Else(
                            self.t_v2[2:1]
                        )

        self.tvs4[0] @= If(self.i_5)(
                            self.tvs3[3:2]
                        ).Elif(self.i_4)(
                             self.tvs3[1:0]
                        ).Else(
                            ZERO
                        )

        self.tvs4[1] @= If(self.i_5)(
                            self.tvs3[1:0]
                        ).Elif(self.i_4)(
                             self.tvs3[3:2]
                        ).Else(
                            ZERO
                        )

dut = SpecialConstModule()

data = [
    (deepcopy(dut),"sv",verilog_string,sverilog_string),
    (deepcopy(dut),"v",verilog_string,sverilog_string),
]

@pytest.mark.parametrize("top_cmp_fixt", data, indirect=True)
def test_special_const(top_cmp_fixt):
    # 无法通过pytest的传参机制，将不同的ALU实例传到fixture中，可能涉及到某种cache的操作
    # 后续可以尝试通过某种机制解掉这些cache
    cmp_result = top_cmp_fixt
    assert cmp_result == True

def test_sverilog():
    assert get_sverilog(SpecialConstModule()) == sverilog_string

def test_verilog():
    assert get_verilog(SpecialConstModule()) == verilog_string


if __name__ == "__main__":
    cmp_result = top_cmp(SpecialConstModule(),"sv",verilog_string,sverilog_string)
    assert cmp_result == True
