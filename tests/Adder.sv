module Adder(
    input  logic                    clock,
    input  logic                    reset_n,
    input  logic         [31:0]     i_a,
    input  logic         [31:0]     i_b,
    input  logic         [31:0]     i_c,
    output logic         [31:0]     o_sum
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
    input  logic                    clock,
    input  logic                    reset_n,
    input  logic         [15:0]     i_a,
    input  logic         [15:0]     i_b,
    input  logic         [15:0]     i_c,
    output logic         [15:0]     o_sum
);


always_comb begin
    o_sum = i_a - i_b;
    if (i_c) begin
        o_sum = i_a + i_b;
    end
end


endmodule
//================= End Module [Adder1] =================//
