module A(
    input  logic                    clock                   , //Wire       * clock
    input  logic                    reset_n                 , //Wire       * reset_n
    input  logic         [3:0]      io_i_a                  , //Wire       * io.i_a
    input  logic         [3:0]      io_i_b                  , //Wire       * io.i_b
    output logic         [3:0]      io_o_a                  , //RegInit    * io.o_a
    input  logic         [4:0]      io_i_c_a                , //Wire       * io.i_c.a
    input  logic         [5:0]      io_i_c_b                , //Wire       * io.i_c.b
    input  logic         [3:0]      intf_c_a_if_i_a         , //Wire       * intf_c.a_if.i_a
    input  logic         [3:0]      intf_c_a_if_i_b         , //Wire       * intf_c.a_if.i_b
    output logic         [3:0]      intf_c_a_if_o_a         , //Wire       * intf_c.a_if.o_a
    input  logic         [4:0]      intf_c_a_if_i_c_a       , //Wire       * intf_c.a_if.i_c.a
    input  logic         [5:0]      intf_c_a_if_i_c_b       , //Wire       * intf_c.a_if.i_c.b
    input  logic                    intf_c_enable           , //Wire       * intf_c.enable
    output logic         [9:0]      intf_c_data_out           //Wire       * intf_c.data_out
);


always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        io_o_a <= '0;
    end
    else begin
        io_o_a <= ((io_i_a + io_i_b) + io_i_c_a) + io_i_c_b;
    end
end
assign intf_c_a_if_o_a = (intf_c_a_if_i_a + intf_c_a_if_i_b) + 4'b1;
always_comb begin
    if (intf_c_enable) begin
        intf_c_data_out = (intf_c_a_if_o_a + intf_c_a_if_i_c_a) + intf_c_a_if_i_c_b;
    end
end


endmodule
//================= End Module [A] =================//
