module ContainerModule(
    input  logic                    clock                   , //Wire       * clock
    input  logic                    reset_n                 , //Wire       * reset_n
    input  logic                    en                      , //Wire       * en
    input  logic                    clk_sys                 , //Wire       * clk_sys
    input  logic                    sel                     , //Wire       * sel
    input  logic         [1:0]      addr                    , //Wire       * addr
    input  logic         [3:0]      i_0_container1_Cell1    , //Wire       * i_0.container1.Cell1
    input  logic         [3:0]      i_0_container1_Cell2    , //Wire       * i_0.container1.Cell2
    input  logic         [1:0]      i_0_cell1               , //Wire       * i_0.cell1
    input  logic         [1:0]      i_0_cell2               , //Wire       * i_0.cell2
    input  logic         [3:0]      i_1_container1_Cell1    , //Wire       * i_1.container1.Cell1
    input  logic         [3:0]      i_1_container1_Cell2    , //Wire       * i_1.container1.Cell2
    input  logic         [1:0]      i_1_cell1               , //Wire       * i_1.cell1
    input  logic         [1:0]      i_1_cell2               , //Wire       * i_1.cell2
    output logic         [3:0]      O_1_container1_Cell1    , //Reg        * O_1.container1.Cell1
    output logic         [3:0]      O_1_container1_Cell2    , //Reg        * O_1.container1.Cell2
    output logic         [1:0]      O_1_cell1               , //Reg        * O_1.cell1
    output logic         [1:0]      O_1_cell2                 //Reg        * O_1.cell2
);

logic        [3:0]           c_0_container1_Cell1    ; // Reg        * c_0.container1.Cell1
logic        [3:0]           c_0_container1_Cell2    ; // Reg        * c_0.container1.Cell2
logic        [1:0]           c_0_cell1               ; // Reg        * c_0.cell1
logic        [1:0]           c_0_cell2               ; // Reg        * c_0.cell2
logic        [3:0]           c_1_container1_Cell1    ; // Wire       * c_1.container1.Cell1
logic        [3:0]           c_1_container1_Cell2    ; // Wire       * c_1.container1.Cell2
logic        [1:0]           c_1_cell1               ; // Wire       * c_1.cell1
logic        [1:0]           c_1_cell2               ; // Wire       * c_1.cell2
logic                        c_2_container1_Cell1    ; // RegInit    * c_2.container1.Cell1
logic                        c_2_container1_Cell2    ; // RegInit    * c_2.container1.Cell2
logic                        c_2_cell1               ; // RegInit    * c_2.cell1
logic                        c_2_cell2               ; // RegInit    * c_2.cell2
logic                        c_3_container1_Cell1    ; // Wire       * c_3.container1.Cell1
logic                        c_3_container1_Cell2    ; // Wire       * c_3.container1.Cell2
logic                        c_3_cell1               ; // Wire       * c_3.cell1
logic                        c_3_cell2               ; // Wire       * c_3.cell2
logic        [7:0]           my_complex_real         ; // Reg        * my_complex.real
logic        [7:0]           my_complex_imag         ; // RegInit    * my_complex.imag

always_ff @(posedge clock ) begin
    if (sel) begin
        c_0_container1_Cell1 <= i_1_container1_Cell1;
        c_0_container1_Cell2 <= i_1_container1_Cell2;
        c_0_cell1 <= i_1_cell1;
        c_0_cell2 <= i_1_cell2;
    end
    else begin
        c_0_container1_Cell1 <= i_0_container1_Cell1;
        c_0_container1_Cell2 <= i_0_container1_Cell2;
        c_0_cell1 <= i_0_cell1;
        c_0_cell2 <= i_0_cell2;
    end
end
always_comb begin
    if (en) begin
        c_1_container1_Cell1 = c_0_container1_Cell1;
        c_1_container1_Cell2 = c_0_container1_Cell2;
        c_1_cell1 = c_0_cell1;
        c_1_cell2 = c_0_cell2;
    end
    else if (sel) begin
        c_1_container1_Cell1 = i_0_container1_Cell1;
        c_1_container1_Cell2 = i_0_container1_Cell2;
        c_1_cell1 = i_0_cell1;
        c_1_cell2 = i_0_cell2;
    end
    else if (en) begin
        c_1_container1_Cell1 = i_1_container1_Cell1;
        c_1_container1_Cell2 = i_1_container1_Cell2;
        c_1_cell1 = i_1_cell1;
        c_1_cell2 = i_1_cell2;
    end
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        c_2_container1_Cell1 <= '0;
        c_2_container1_Cell2 <= '0;
        c_2_cell1 <= '0;
        c_2_cell2 <= '0;
    end
    else if (en) begin
        c_2_container1_Cell1 <= c_3_container1_Cell1;
        c_2_container1_Cell2 <= c_3_container1_Cell2;
        c_2_cell1 <= c_3_cell1;
        c_2_cell2 <= c_3_cell2;
    end
end
always_comb begin
    if (en) begin
        c_3_container1_Cell1 = i_0_container1_Cell1;
        c_3_container1_Cell2 = i_0_container1_Cell2;
        c_3_cell1 = i_0_cell1;
        c_3_cell2 = i_0_cell2;
    end
end
always_ff @(posedge clk_sys ) begin
    my_complex_real <= 8'b1;
end
always_ff @(posedge clk_sys or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        my_complex_imag <= 8'd10;
    end
    else begin
        my_complex_imag <= 8'b10;
    end
end
always_ff @(posedge clock ) begin
    case(addr)
        2'b0: begin
            O_1_container1_Cell1 <= i_0_container1_Cell1;
            O_1_container1_Cell2 <= i_0_container1_Cell2;
            O_1_cell1 <= i_0_cell1;
            O_1_cell2 <= i_0_cell2;
        end
        2'b1: begin
            O_1_container1_Cell1 <= i_1_container1_Cell1;
            O_1_container1_Cell2 <= i_1_container1_Cell2;
            O_1_cell1 <= i_1_cell1;
            O_1_cell2 <= i_1_cell2;
        end
        2'b10: begin
            O_1_container1_Cell1 <= c_0_container1_Cell1;
            O_1_container1_Cell2 <= c_0_container1_Cell2;
            O_1_cell1 <= c_0_cell1;
            O_1_cell2 <= c_0_cell2;
        end
        2'b11: begin
            O_1_container1_Cell1 <= c_1_container1_Cell1;
            O_1_container1_Cell2 <= c_1_container1_Cell2;
            O_1_cell1 <= c_1_cell1;
            O_1_cell2 <= c_1_cell2;
        end
        default : begin
            O_1_container1_Cell1 <= c_1_container1_Cell1;
            O_1_container1_Cell2 <= c_1_container1_Cell2;
            O_1_cell1 <= c_1_cell1;
            O_1_cell2 <= c_1_cell2;
        end
    endcase
end


endmodule
//================= End Module [ContainerModule] =================//
