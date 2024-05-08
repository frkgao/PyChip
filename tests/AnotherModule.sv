module AnotherModule(
    input  logic                    clock                   , //Wire     * clock
    input  logic                    reset_n                 , //Wire     * reset_n
    output logic                    my_intf_sel             , //Wire     * my_intf.sel
    output logic         [7:0]      my_intf_data_real       , //Wire     * my_intf.data.real
    output logic         [7:0]      my_intf_data_imag       , //Wire     * my_intf.data.imag
    input  logic         [7:0]      my_intf_outcome           //Wire     * my_intf.outcome
);


assign my_intf_sel = 1'b1;
assign my_intf_data_real = '0;
assign my_intf_data_imag = '0;


endmodule
//================= End Module [AnotherModule] =================//
