module AluWrapper(
    input  logic                clock,
    input  logic                reset_n,
    input  logic [15:0]         i_a,
    input  logic [15:0]         i_b,
    output logic [15:0]         o_d
);

logic                u_alu_clock;
logic                u_alu_reset_n;
logic [15:0]         u_alu_i_a;
logic [15:0]         u_alu_i_b;
logic [15:0]         u_alu_o_d;

assign u_alu_clock = clock;
assign u_alu_reset_n = reset_n;
assign u_alu_i_a = i_a;
assign u_alu_i_b = i_b;
Adder2 u_alu(
    .clock                    (u_alu_clock),
    .reset_n                  (u_alu_reset_n),
    .i_a                      (u_alu_i_a),
    .i_b                      (u_alu_i_b),
    .o_d                      (u_alu_o_d)
);

assign o_d = u_alu_o_d;
endmodule
//End AluWrapper
