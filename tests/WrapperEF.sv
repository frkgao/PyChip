module WrapperEF(
    input  logic                    cr_comm_clk,
    input  logic                    cr_comm_rst_n
);

logic                        _AUTO_CONNECT_EF_0_a;
logic                        _AUTO_CONNECT_EF_0_b;
logic                        _AUTO_CONNECT_EF_1_a;
logic                        _AUTO_CONNECT_EF_1_b;

E u_e_0(
    .clock                    (cr_comm_clk),
    .reset_n                  (cr_comm_rst_n),
    .EF_INTF_a                (_AUTO_CONNECT_EF_0_a),
    .EF_INTF_b                (_AUTO_CONNECT_EF_0_b)
);

E1 u_e_1(
    .clock                    (cr_comm_clk),
    .reset_n                  (cr_comm_rst_n),
    .EF_INTF_a                (_AUTO_CONNECT_EF_1_a),
    .EF_INTF_b                (_AUTO_CONNECT_EF_1_b)
);

F u_f(
    .clock                    (cr_comm_clk),
    .reset_n                  (cr_comm_rst_n),
    .EF_INTF_VEC_0_a          (_AUTO_CONNECT_EF_0_a),
    .EF_INTF_VEC_0_b          (_AUTO_CONNECT_EF_0_b),
    .EF_INTF_VEC_1_a          (_AUTO_CONNECT_EF_1_a),
    .EF_INTF_VEC_1_b          (_AUTO_CONNECT_EF_1_b)
);



endmodule
//End WrapperEF
