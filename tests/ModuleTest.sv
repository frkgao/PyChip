module ModuleTest(
    input  logic                clock,
    input  logic                reset_n,
    input  logic [7:0]          a_0,
    input  logic [7:0]          a_1,
    input  logic [7:0]          a_2,
    input  logic [7:0]          a_3,
    input  logic [7:0]          b_0,
    input  logic [7:0]          b_1,
    input  logic [7:0]          b_2,
    input  logic [7:0]          b_3,
    input  logic                c_0,
    input  logic                c_1,
    input  logic                c_2,
    input  logic                c_3,
    output logic [7:0]          o_0,
    output logic [7:0]          o_1,
    output logic [7:0]          o_2,
    output logic [7:0]          o_3
);

logic                u_addr_vec_0_clock;
logic                u_addr_vec_0_reset_n;
logic [7:0]          u_addr_vec_0_i_a;
logic [7:0]          u_addr_vec_0_i_b;
logic [7:0]          u_addr_vec_0_i_c;
logic [7:0]          u_addr_vec_0_o_sum;
logic                u_addr_vec_1_clock;
logic                u_addr_vec_1_reset_n;
logic [7:0]          u_addr_vec_1_i_a;
logic [7:0]          u_addr_vec_1_i_b;
logic [7:0]          u_addr_vec_1_i_c;
logic [7:0]          u_addr_vec_1_o_sum;
logic                u_addr_vec_2_clock;
logic                u_addr_vec_2_reset_n;
logic [7:0]          u_addr_vec_2_i_a;
logic [7:0]          u_addr_vec_2_i_b;
logic [7:0]          u_addr_vec_2_i_c;
logic [7:0]          u_addr_vec_2_o_sum;
logic                u_addr_vec_3_clock;
logic                u_addr_vec_3_reset_n;
logic [7:0]          u_addr_vec_3_i_a;
logic [7:0]          u_addr_vec_3_i_b;
logic [7:0]          u_addr_vec_3_i_c;
logic [7:0]          u_addr_vec_3_o_sum;

assign u_addr_vec_0_clock = clock;
assign u_addr_vec_0_reset_n = reset_n;
assign u_addr_vec_0_i_a = a_0;
assign u_addr_vec_0_i_b = b_0;
assign u_addr_vec_0_i_c = c_0;
Adder u_addr_vec_0(
    .clock                    (u_addr_vec_0_clock),
    .reset_n                  (u_addr_vec_0_reset_n),
    .i_a                      (u_addr_vec_0_i_a),
    .i_b                      (u_addr_vec_0_i_b),
    .i_c                      (u_addr_vec_0_i_c),
    .o_sum                    (u_addr_vec_0_o_sum)
);

assign u_addr_vec_1_clock = clock;
assign u_addr_vec_1_reset_n = reset_n;
assign u_addr_vec_1_i_a = a_1;
assign u_addr_vec_1_i_b = b_1;
assign u_addr_vec_1_i_c = c_1;
Adder u_addr_vec_1(
    .clock                    (u_addr_vec_1_clock),
    .reset_n                  (u_addr_vec_1_reset_n),
    .i_a                      (u_addr_vec_1_i_a),
    .i_b                      (u_addr_vec_1_i_b),
    .i_c                      (u_addr_vec_1_i_c),
    .o_sum                    (u_addr_vec_1_o_sum)
);

assign u_addr_vec_2_clock = clock;
assign u_addr_vec_2_reset_n = reset_n;
assign u_addr_vec_2_i_a = a_2;
assign u_addr_vec_2_i_b = b_2;
assign u_addr_vec_2_i_c = c_2;
Adder u_addr_vec_2(
    .clock                    (u_addr_vec_2_clock),
    .reset_n                  (u_addr_vec_2_reset_n),
    .i_a                      (u_addr_vec_2_i_a),
    .i_b                      (u_addr_vec_2_i_b),
    .i_c                      (u_addr_vec_2_i_c),
    .o_sum                    (u_addr_vec_2_o_sum)
);

assign u_addr_vec_3_clock = clock;
assign u_addr_vec_3_reset_n = reset_n;
assign u_addr_vec_3_i_a = a_3;
assign u_addr_vec_3_i_b = b_3;
assign u_addr_vec_3_i_c = c_3;
Adder u_addr_vec_3(
    .clock                    (u_addr_vec_3_clock),
    .reset_n                  (u_addr_vec_3_reset_n),
    .i_a                      (u_addr_vec_3_i_a),
    .i_b                      (u_addr_vec_3_i_b),
    .i_c                      (u_addr_vec_3_i_c),
    .o_sum                    (u_addr_vec_3_o_sum)
);

assign o_0 = u_addr_vec_0_o_sum;
assign o_1 = u_addr_vec_1_o_sum;
assign o_2 = u_addr_vec_2_o_sum;
assign o_3 = u_addr_vec_3_o_sum;
endmodule
//End ModuleTest
