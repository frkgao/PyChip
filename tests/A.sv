module A(
    input  logic                clock,
    input  logic                reset_n,
    input  logic [3:0]          io_i_a,
    input  logic [3:0]          io_i_b,
    output logic [3:0]          io_o_a
);


assign io_o_a = io_i_a + io_i_b;
endmodule
//End A
