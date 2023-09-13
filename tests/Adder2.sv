module Adder2(
    input  logic                clock,
    input  logic                reset_n,
    input  logic [15:0]         i_a,
    input  logic [15:0]         i_b,
    output logic [15:0]         o_d
);

logic [15:0]         d_reg;

always_ff @(posedge clock ) begin
    d_reg <= i_a + i_b;
end

assign o_d = AluWrapper_i_a + AluWrapper_i_b;
endmodule
//End Adder2
