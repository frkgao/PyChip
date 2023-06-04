module IOTest(
    input  logic                clock,
    input  logic                reset_n,
    inout  logic                io_a,
    inout  logic                io_b
);

logic                io_a_i;
logic                io_a_o;
logic                io_a_o_en;
logic                io_cell_1_io;
logic                io_cell_1_i;
logic                io_cell_1_o;
logic                io_cell_1_o_en;
logic                sub_io_clock;
logic                sub_io_reset_n;
logic                sub_io_io;

assign io_a_i = io_cell_1_i;
assign io_cell_1_o = io_a_o;
assign io_cell_1_o_en = io_a_o_en;
assign io_cell_1_io = io_a;
IOCell io_cell_1(
    .io                       (io_cell_1_io),
    .i                        (io_cell_1_i),
    .o                        (io_cell_1_o),
    .o_en                     (io_cell_1_o_en)
);

assign sub_io_clock = clock;
assign sub_io_reset_n = reset_n;
assign sub_io_io = io_b;
SUB sub_io(
    .clock                    (sub_io_clock),
    .reset_n                  (sub_io_reset_n),
    .io                       (sub_io_io)
);

endmodule
//End IOTest
