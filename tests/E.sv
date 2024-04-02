module E(
    input  logic                    clock,
    input  logic                    reset_n,
    input  logic                    EF_INTF_a,
    output logic                    EF_INTF_b
);

logic                        dff;

always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        dff <= '0;
    end
    else begin
        dff <= EF_INTF_a;
    end
end
assign EF_INTF_b = dff;


endmodule
//End E
module E1(
    input  logic                    clock,
    input  logic                    reset_n,
    input  logic                    EF_INTF_a,
    output logic                    EF_INTF_b
);

logic                        dff;

always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        dff <= '0;
    end
    else begin
        dff <= EF_INTF_a;
    end
end
assign EF_INTF_b = dff;


endmodule
//End E1
