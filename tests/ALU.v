module ALU(
    input  wire                    clock                   , //Wire     * clock
    input  wire                    reset_n                 , //Wire     * reset_n
    input  wire         [31:0]     i_a                     , //Wire     * i_a
    input  wire         [31:0]     i_b                     , //Wire     * i_b
    input  wire         [9:0]      i_op                    , //Wire     * i_op
    output reg  signed  [31:0]     o_data                  , //RegInit  * o_data
    input  wire         [15:0]     iq_a_i_data_i           , //Wire     * iq_a_i.data_i
    input  wire         [15:0]     iq_a_i_data_q           , //Wire     * iq_a_i.data_q
    input  wire         [15:0]     iq_b_i_data_i           , //Wire     * iq_b_i.data_i
    input  wire         [15:0]     iq_b_i_data_q           , //Wire     * iq_b_i.data_q
    output reg          [15:0]     iq_comb0_o_data_i       , //Wire     * iq_comb0_o.data_i
    output reg          [15:0]     iq_comb0_o_data_q       , //Wire     * iq_comb0_o.data_q
    output reg          [15:0]     iq_comb1_o_data_data_i  , //Reg      * iq_comb1_o.data.data_i
    output reg          [15:0]     iq_comb1_o_data_data_q  , //Reg      * iq_comb1_o.data.data_q
    output wire                    iq_comb1_o_data_vld     , //Wire     * iq_comb1_o.data_vld
    output reg          [15:0]     iq_comb2_o_data_data_i  , //RegInit  * iq_comb2_o.data.data_i
    output reg          [15:0]     iq_comb2_o_data_data_q  , //RegInit  * iq_comb2_o.data.data_q
    output reg                     iq_comb2_o_data_vld       //RegInit  * iq_comb2_o.data_vld
);

reg         [15:0]          iq_a_i_data_i/*FIXME, found name conflicts between two cells*/; // RegInit  * iq_a_i_data_i
reg         [3:0]           num1                    ; // RegInit  * num1
reg         [1:0]           num2                    ; // Reg      * num2
wire                        any1                    ; // Wire     * any1
wire        [31:0]          adder_i_c               ; // Wire     * i_c
reg         [31:0]          adder_o_sum             ; // Wire     * o_sum
wire        [15:0]          adder_2_i_a             ; // Wire     * i_a
wire        [15:0]          adder_2_i_b             ; // Wire     * i_b
wire        [15:0]          adder_2_i_c             ; // Wire     * i_c
reg         [15:0]          adder_2_o_sum           ; // Wire     * o_sum

always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        iq_a_i_data_i <= 16'b0;
    end
    else begin
        iq_a_i_data_i <= iq_b_i_data_q;
    end
end
always @(posedge clock or posedge reset_n) begin
    if (reset_n == 1'b1) begin
        num1 <= 4'b0;
    end
    else begin
        num1 <= 4'd10;
    end
end
always @(negedge clock ) begin
    num2 <= 2'sd1;
end
assign any1 = (i_a == i_b) || (i_op == 10'b1) || iq_a_i_data_i;
assign adder_i_c = i_op == 10'b1;
Adder adder(
    .clock                    (clock),
    .reset_n                  (reset_n),
    .i_a                      ('x),
    .i_b                      (i_b),
    .i_c                      (adder_i_c),
    .o_sum                    (adder_o_sum)
);

assign adder_2_i_a = i_a[15:0];
assign adder_2_i_b = i_b[15:0];
assign adder_2_i_c = i_op == 10'b1;
Adder1 adder_2(
    .clock                    (clock),
    .reset_n                  (reset_n),
    .i_a                      (adder_2_i_a),
    .i_b                      (adder_2_i_b),
    .i_c                      (adder_2_i_c),
    .o_sum                    (adder_2_o_sum)
);

always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        o_data <= 32'b0;
    end
    else if (i_op <= 10'b1) begin
        o_data <= $signed(adder_o_sum);
    end
    else if (i_op == 10'b10) begin
        o_data <= i_a * i_b;
    end
    else if (i_op == -10'sh200) begin
        o_data <= |i_a;
    end
    else if (i_op == 10'h4) begin
        o_data <= 
                    {5'b0,i_a[0]} +
                    {5'b0,i_a[1]} +
                    {5'b0,i_a[2]} +
                    {5'b0,i_a[3]} +
                    {5'b0,i_a[4]} +
                    {5'b0,i_a[5]} +
                    {5'b0,i_a[6]} +
                    {5'b0,i_a[7]} +
                    {5'b0,i_a[8]} +
                    {5'b0,i_a[9]} +
                    {5'b0,i_a[10]} +
                    {5'b0,i_a[11]} +
                    {5'b0,i_a[12]} +
                    {5'b0,i_a[13]} +
                    {5'b0,i_a[14]} +
                    {5'b0,i_a[15]} +
                    {5'b0,i_a[16]} +
                    {5'b0,i_a[17]} +
                    {5'b0,i_a[18]} +
                    {5'b0,i_a[19]} +
                    {5'b0,i_a[20]} +
                    {5'b0,i_a[21]} +
                    {5'b0,i_a[22]} +
                    {5'b0,i_a[23]} +
                    {5'b0,i_a[24]} +
                    {5'b0,i_a[25]} +
                    {5'b0,i_a[26]} +
                    {5'b0,i_a[27]} +
                    {5'b0,i_a[28]} +
                    {5'b0,i_a[29]} +
                    {5'b0,i_a[30]} +
                    {5'b0,i_a[31]};
    end
    else if (i_op == 10'sb101) begin
        o_data <= {
                i_a[0],
                i_a[2],
                i_a[4],
                i_a[6]};
    end
    else if (i_op == -10'sd6) begin
        o_data <= i_a[i_b];
    end
    else if (i_op == -10'sb1111111001) begin
        o_data <= i_a[(i_b * 32'd2) +:2];
    end
    else if (i_op == 10'b1000) begin
        o_data <= adder_2_o_sum;
    end
    else if (i_op == 10'd9) begin
        o_data <= {4{adder_o_sum}};
    end
    else begin
        o_data <= 32'b0;
    end
end
always @(*) begin
    iq_comb0_o_data_i = iq_a_i_data_i;
    iq_comb0_o_data_q = iq_a_i_data_q;
    if (i_op <= 10'b1) begin
        iq_comb0_o_data_i = iq_a_i_data_i;
        iq_comb0_o_data_q = iq_a_i_data_q;
    end
    else if (i_op == 10'b10) begin
        iq_comb0_o_data_i = iq_b_i_data_i;
        iq_comb0_o_data_q = iq_b_i_data_q;
    end
    else if (i_op == -10'sd3) begin
        iq_comb0_o_data_i = iq_a_i_data_i;
        iq_comb0_o_data_q = iq_a_i_data_q;
    end
    else if (i_op == -4'sh8) begin
        iq_comb0_o_data_i = iq_b_i_data_i;
        iq_comb0_o_data_q = iq_b_i_data_q;
    end
    else if (i_op == 10'b101) begin
        iq_comb0_o_data_i = iq_a_i_data_i;
        iq_comb0_o_data_q = iq_a_i_data_q;
    end
    else if (i_op == 10'd6) begin
        iq_comb0_o_data_i = iq_b_i_data_i;
        iq_comb0_o_data_q = iq_b_i_data_q;
    end
    else if (i_op == 16'hFFFF) begin
        iq_comb0_o_data_i = iq_a_i_data_i;
        iq_comb0_o_data_q = iq_a_i_data_q;
    end
    else begin
        iq_comb0_o_data_i = 16'b0;
        iq_comb0_o_data_q = 16'b0;
    end
end
always @(posedge clock ) begin
    if (i_op <= 10'b1) begin
        iq_comb1_o_data_data_i <= iq_a_i_data_i;
        iq_comb1_o_data_data_q <= iq_a_i_data_q;
    end
    else if (i_op == 10'sb10) begin
        iq_comb1_o_data_data_i <= iq_b_i_data_i;
        iq_comb1_o_data_data_q <= iq_b_i_data_q;
    end
    else if (i_op == 10'b11) begin
        iq_comb1_o_data_data_i <= iq_a_i_data_i;
        iq_comb1_o_data_data_q <= iq_a_i_data_q;
    end
    else if (i_op == 10'h4) begin
        iq_comb1_o_data_data_i <= iq_b_i_data_i;
        iq_comb1_o_data_data_q <= iq_b_i_data_q;
    end
    else if (i_op == 10'b101) begin
        iq_comb1_o_data_data_i <= iq_a_i_data_i;
        iq_comb1_o_data_data_q <= iq_a_i_data_q;
    end
    else if (i_op == 10'd6) begin
        iq_comb1_o_data_data_i <= iq_b_i_data_i;
        iq_comb1_o_data_data_q <= iq_b_i_data_q;
    end
    else if (i_op == 10'b111) begin
        iq_comb1_o_data_data_i <= iq_a_i_data_i;
        iq_comb1_o_data_data_q <= iq_a_i_data_q;
    end
    else begin
        iq_comb1_o_data_data_i <= iq_a_i_data_i;
        iq_comb1_o_data_data_q <= iq_a_i_data_q;
    end
end
assign iq_comb1_o_data_vld = i_op == 10'b1;
always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        iq_comb2_o_data_data_i <= 16'd3;
        iq_comb2_o_data_data_q <= 16'b0;
    end
    else if (i_op <= 10'b1) begin
        iq_comb2_o_data_data_i <= iq_a_i_data_i;
        iq_comb2_o_data_data_q <= iq_a_i_data_q;
    end
    else if (i_op == 10'sb10) begin
        iq_comb2_o_data_data_i <= iq_b_i_data_i;
        iq_comb2_o_data_data_q <= iq_b_i_data_q;
    end
    else if (i_op == 10'b11) begin
        iq_comb2_o_data_data_i <= iq_a_i_data_i;
        iq_comb2_o_data_data_q <= iq_a_i_data_q;
    end
    else if (i_op == 10'h4) begin
        iq_comb2_o_data_data_i <= iq_b_i_data_i;
        iq_comb2_o_data_data_q <= iq_b_i_data_q;
    end
    else if (i_op == 10'b101) begin
        iq_comb2_o_data_data_i <= iq_a_i_data_i;
        iq_comb2_o_data_data_q <= iq_a_i_data_q;
    end
    else if (i_op == 10'd6) begin
        iq_comb2_o_data_data_i <= iq_b_i_data_i;
        iq_comb2_o_data_data_q <= iq_b_i_data_q;
    end
    else if (i_op == 10'b111) begin
        iq_comb2_o_data_data_i <= iq_a_i_data_i;
        iq_comb2_o_data_data_q <= iq_a_i_data_q;
    end
    else begin
        iq_comb2_o_data_data_i <= 16'bx;
        iq_comb2_o_data_data_q <= 16'bx;
    end
end
always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        iq_comb2_o_data_vld <= 1'b0;
    end
    else begin
        iq_comb2_o_data_vld <= i_op == 10'b11;
    end
end


endmodule
// -- Module [ALU] End -- //
