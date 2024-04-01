module ModuleA(
    input  logic                    clock,
    input  logic                    reset_n,
    input  logic                    a_b_a,
    input  logic                    a_b_b,
    output logic         [1:0]      a_b_c
);


assign a_b_c = {a_b_a , a_b_b};


endmodule
//End ModuleA
