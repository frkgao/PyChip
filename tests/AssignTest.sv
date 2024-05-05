module AssignTest(
    input  logic                    clock           , //wire
    input  logic                    reset_n         , //wire
    input  logic                    sel             , //wire
    input  logic                    sel2            , //wire
    input  logic         [7:0]      data1_i         , //wire
    input  logic         [7:0]      data2_i         , //wire
    input  logic         [7:0]      data3_i         , //wire
    input  logic         [7:0]      my_data_i_i     , //wire
    input  logic         [7:0]      my_data_i_q     , //wire
    input  logic                    my_data_bd1_i_vld, //wire
    input  logic         [7:0]      my_data_bd1_i_data_i, //wire
    input  logic         [7:0]      my_data_bd1_i_data_q, //wire
    input  logic                    my_data_bd2_i_vld, //wire
    input  logic         [7:0]      my_data_bd2_i_data_i, //wire
    input  logic         [7:0]      my_data_bd2_i_data_q  //wire
);

logic        [7:0]           wire_data       ; // wire
logic        [7:0]           reg_data        ; // reg
logic        [7:0]           reg_init_data   ; // reg_init
logic                        wire_bundle1_vld; // wire
logic        [7:0]           wire_bundle1_data_i; // wire
logic        [7:0]           wire_bundle1_data_q; // wire
logic                        wire_bundle2_vld; // wire
logic        [7:0]           wire_bundle2_data_i; // wire
logic        [7:0]           wire_bundle2_data_q; // wire
logic                        wire_bundle3_vld; // wire
logic        [7:0]           wire_bundle3_data_i; // wire
logic        [7:0]           wire_bundle3_data_q; // wire
logic                        reg_bundle1_vld ; // reg
logic        [7:0]           reg_bundle1_data_i; // reg
logic        [7:0]           reg_bundle1_data_q; // reg
logic                        reg_init_bundle1_vld; // reg_init
logic        [7:0]           reg_init_bundle1_data_i; // reg_init
logic        [7:0]           reg_init_bundle1_data_q; // reg_init

always_comb begin
    wire_data = data1_i;
    if (sel) begin
        wire_data = data2_i;
    end
    else begin
        wire_data = data3_i;
    end
end
always_ff @(posedge clock ) begin
    if (sel) begin
        reg_data <= data2_i;
    end
    else if (sel2) begin
        reg_data <= data3_i;
    end
    else begin
        reg_data <= data1_i;
    end
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        reg_init_data <= '0;
    end
    else if (sel) begin
        reg_init_data <= data2_i;
    end
    else begin
        reg_init_data <= data3_i;
    end
end
always_comb begin
    wire_bundle1_vld = '0;
    if (sel) begin
        wire_bundle1_vld = my_data_bd1_i_vld;
    end
    else if (sel2) begin
        wire_bundle1_vld = my_data_bd2_i_vld;
    end
end
assign wire_bundle1_data_i = my_data_i_i;
assign wire_bundle1_data_q = my_data_i_q;
always_comb begin
    wire_bundle2_vld = '0;
    wire_bundle2_data_i = '0;
    wire_bundle2_data_q = '0;
    if (sel) begin
        wire_bundle2_vld = my_data_bd1_i_vld;
        wire_bundle2_data_i = my_data_bd1_i_data_i;
        wire_bundle2_data_q = my_data_bd1_i_data_q;
    end
    else if (sel2) begin
        wire_bundle2_vld = my_data_bd2_i_vld;
        wire_bundle2_data_i = my_data_bd2_i_data_i;
        wire_bundle2_data_q = my_data_bd2_i_data_q;
    end
end
always_comb begin
    if (sel) begin
        wire_bundle3_vld = my_data_bd1_i_vld;
        wire_bundle3_data_i = my_data_bd1_i_data_i;
        wire_bundle3_data_q = my_data_bd1_i_data_q;
    end
    else if (sel2) begin
        wire_bundle3_vld = my_data_bd2_i_vld;
        wire_bundle3_data_i = my_data_bd2_i_data_i;
        wire_bundle3_data_q = my_data_bd2_i_data_q;
    end
end
always_ff @(posedge clock ) begin
    if (sel) begin
        reg_bundle1_vld <= my_data_bd1_i_vld;
    end
    else if (sel2) begin
        reg_bundle1_vld <= my_data_bd2_i_vld;
    end
    else begin
        reg_bundle1_vld <= '0;
    end
end
always_ff @(posedge clock ) begin
    reg_bundle1_data_i <= my_data_i_i;
    reg_bundle1_data_q <= my_data_i_q;
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        reg_init_bundle1_vld <= '0;
    end
    else if (sel) begin
        reg_init_bundle1_vld <= my_data_bd1_i_vld;
    end
    else if (sel2) begin
        reg_init_bundle1_vld <= my_data_bd2_i_vld;
    end
    else begin
        reg_init_bundle1_vld <= '0;
    end
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        reg_init_bundle1_data_i <= '0;
        reg_init_bundle1_data_q <= '0;
    end
    else begin
        reg_init_bundle1_data_i <= my_data_i_i;
        reg_init_bundle1_data_q <= my_data_i_q;
    end
end


endmodule
//================= End Module [AssignTest] =================//
