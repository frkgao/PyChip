module B(
    input  logic                    clock,
    input  logic                    reset_n,
    output logic         [3:0]      io_a_if_i_a,
    output logic         [3:0]      io_a_if_i_b,
    input  logic         [3:0]      io_a_if_o_a,
    output logic         [4:0]      io_a_if_i_c_a,
    output logic         [5:0]      io_a_if_i_c_b,
    input  logic                    io_enable,
    output logic         [3:0]      io_data_out
);

logic        [3:0]           r1;

always_ff @(posedge clock ) begin
    if (io_enable) begin
        r1 <= io_a_if_o_a;
    end
end
assign io_a_if_i_a = 4'b110;
assign io_a_if_i_b = 4'b111;
assign io_a_if_i_c_a = 5'b1000;
assign io_a_if_i_c_b = 6'b1001;
assign io_data_out = r1 << 2;


endmodule
//End B
