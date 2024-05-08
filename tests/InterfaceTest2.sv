module InterfaceTest2(
    input  logic                    clock                   , //Wire     * clock
    input  logic                    reset_n                 , //Wire     * reset_n
    output logic                    intf2_sel               , //Wire     * intf2.sel
    output logic         [9:0]      intf2_data_real         , //Wire     * intf2.data.real
    output logic         [9:0]      intf2_data_imag         , //Wire     * intf2.data.imag
    input  logic         [9:0]      intf2_outcome             //Wire     * intf2.outcome
);

logic                        u_mm_my_intf_To_u_am_my_intf_sel; // Wire     * u_mm_my_intf_To_u_am_my_intf.sel
logic        [7:0]           u_mm_my_intf_To_u_am_my_intf_data_real; // Wire     * u_mm_my_intf_To_u_am_my_intf.data.real
logic        [7:0]           u_mm_my_intf_To_u_am_my_intf_data_imag; // Wire     * u_mm_my_intf_To_u_am_my_intf.data.imag
logic        [7:0]           u_mm_my_intf_To_u_am_my_intf_outcome; // Wire     * u_mm_my_intf_To_u_am_my_intf.outcome

MyModule u_mm(
    .clock                    (clock),
    .reset_n                  (reset_n),
    .my_intf_sel              (u_mm_my_intf_To_u_am_my_intf_sel),
    .my_intf_data_real        (u_mm_my_intf_To_u_am_my_intf_data_real),
    .my_intf_data_imag        (u_mm_my_intf_To_u_am_my_intf_data_imag),
    .my_intf_outcome          (u_mm_my_intf_To_u_am_my_intf_outcome),
    .my_intf2_sel             (intf2_sel),
    .my_intf2_data_real       (intf2_data_real),
    .my_intf2_data_imag       (intf2_data_imag),
    .my_intf2_outcome         (intf2_outcome)
);

AnotherModule u_am(
    .clock                    (clock),
    .reset_n                  (reset_n),
    .my_intf_sel              (u_mm_my_intf_To_u_am_my_intf_sel),
    .my_intf_data_real        (u_mm_my_intf_To_u_am_my_intf_data_real),
    .my_intf_data_imag        (u_mm_my_intf_To_u_am_my_intf_data_imag),
    .my_intf_outcome          (u_mm_my_intf_To_u_am_my_intf_outcome)
);

assign intf2_data_real = u_mm_my_intf2_data_real;
assign intf2_data_imag = u_mm_my_intf2_data_imag;


endmodule
//================= End Module [InterfaceTest2] =================//
