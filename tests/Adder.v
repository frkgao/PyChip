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
//================= End Module [Adder] =================//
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
//================= End Module [Adder1] =================//
