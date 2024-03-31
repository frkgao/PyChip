module A(
    input  logic                    clock,
    input  logic                    reset_n,
    input  logic         [3:0]      io_i_a,
    input  logic         [3:0]      io_i_b,
    output logic         [3:0]      io_o_a,
    input  logic                    io_i_c_a,
    input  logic                    io_i_c_b
);


always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        io_o_a <= '0;
    end
    else begin
        io_o_a <= ((io_i_a + io_i_b) + io_i_c_a) + io_i_c_b;
    end
end


endmodule
//End A
