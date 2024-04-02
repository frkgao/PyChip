module F(
    input  logic                    clock,
    input  logic                    reset_n,
    output logic                    EF_INTF_VEC_0_a,
    input  logic                    EF_INTF_VEC_0_b,
    output logic                    EF_INTF_VEC_1_a,
    input  logic                    EF_INTF_VEC_1_b
);

logic                        dff_vec_0;
logic                        dff_vec_1;

always_ff @(posedge clock ) begin
    dff_vec_0 <= EF_INTF_VEC_0_b;
end
always_ff @(posedge clock ) begin
    dff_vec_1 <= EF_INTF_VEC_1_b;
end
assign EF_INTF_VEC_0_a = 1'b1;
assign EF_INTF_VEC_1_a = 1'b1;


endmodule
//End F
