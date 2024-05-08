module MyModule(
    input  logic                    clock                   , //Wire     * clock
    input  logic                    reset_n                 , //Wire     * reset_n
    input  logic                    my_intf_sel             , //Wire     * my_intf.sel
    input  logic         [7:0]      my_intf_data_real       , //Wire     * my_intf.data.real
    input  logic         [7:0]      my_intf_data_imag       , //Wire     * my_intf.data.imag
    output logic         [7:0]      my_intf_outcome         , //Wire     * my_intf.outcome
    output logic                    my_intf2_sel            , //Wire     * my_intf2.sel
    output logic         [9:0]      my_intf2_data_real      , //Wire     * my_intf2.data.real
    output logic         [9:0]      my_intf2_data_imag      , //Wire     * my_intf2.data.imag
    input  logic         [9:0]      my_intf2_outcome          //RegInit  * my_intf2.outcome
);


always_comb begin
    if (my_intf_sel) begin
        my_intf_outcome = my_intf_data_real;
    end
    else begin
        my_intf_outcome = my_intf_data_imag;
    end
end


endmodule
//================= End Module [MyModule] =================//
