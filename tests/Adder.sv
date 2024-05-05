module Adder(
    input  logic                    clock           , //wire
    input  logic                    reset_n         , //wire
    input  logic         [31:0]     i_a             , //wire
    input  logic         [31:0]     i_b             , //wire
    input  logic         [31:0]     i_c             , //wire
    output logic         [31:0]     o_sum             //wire
);


always_comb begin
    o_sum = i_a - i_b;
    if (i_c) begin
        o_sum = i_a + i_b;
    end
end


endmodule
//================= End Module [Adder] =================//
module Adder1(
    input  logic                    clock           , //wire
    input  logic                    reset_n         , //wire
    input  logic         [15:0]     i_a             , //wire
    input  logic         [15:0]     i_b             , //wire
    input  logic         [15:0]     i_c             , //wire
    output logic         [15:0]     o_sum             //wire
);


always_comb begin
    o_sum = i_a - i_b;
    if (i_c) begin
        o_sum = i_a + i_b;
    end
end


endmodule
//================= End Module [Adder1] =================//
