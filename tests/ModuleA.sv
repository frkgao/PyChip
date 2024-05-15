module ModuleA(
    input  logic                    clock                   , //Wire     * clock
    input  logic                    reset_n                 , //Wire     * reset_n
    input  logic                    a_b_a                   , //Wire     * a_b.a
    input  logic                    a_b_b                   , //Wire     * a_b.b
    output logic         [1:0]      a_b_c                     //Wire     * a_b.c
);


assign a_b_c = {a_b_a , a_b_b};


endmodule
//================= End Module [ModuleA] =================//
