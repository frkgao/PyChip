module B(
    input  logic                    clock                   , //Wire       * clock
    input  logic                    reset_n                 , //Wire       * reset_n
    output logic         [3:0]      io_a_if_i_a             , //Wire       * io.a_if.i_a
    output logic         [3:0]      io_a_if_i_b             , //Wire       * io.a_if.i_b
    input  logic         [3:0]      io_a_if_o_a             , //Wire       * io.a_if.o_a
    output logic         [4:0]      io_a_if_i_c_a           , //Wire       * io.a_if.i_c.a
    output logic         [5:0]      io_a_if_i_c_b           , //Wire       * io.a_if.i_c.b
    input  logic                    io_enable               , //Wire       * io.enable
    output logic         [3:0]      io_data_out               //Wire       * io.data_out
);

logic        [3:0]           r1                      ; // Reg        * r1

always_ff @(posedge clock ) begin
    if (io_enable) begin
        r1 <= io_a_if_o_a;
    end
end
assign io_a_if_i_a = 4'b110;
assign io_a_if_i_b = 4'b111;
assign io_a_if_i_c_a = 5'b1000;
assign io_a_if_i_c_b = 6'b1001;
assign io_data_out = r1 << 4'd2;


endmodule
//================= End Module [B] =================//
