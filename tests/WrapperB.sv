module WrapperB(
    output logic                    A_B_0_a,
    output logic                    A_B_0_b,
    input  logic         [1:0]      A_B_0_c
);


ModuleB u_b(
    .a_b_a                    (A_B_0_a),
    .a_b_b                    (A_B_0_b),
    .a_b_c                    (A_B_0_c)
);



endmodule
//End WrapperB
