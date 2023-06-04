module SUB(
    input  logic                clock,
    input  logic                reset_n,
    inout  logic                io
);

logic                io_i;
logic                io_o;
logic                io_o_en;
logic                io_cell_io;
logic                io_cell_i;
logic                io_cell_o;
logic                io_cell_o_en;

assign io_i = io_cell_i;
assign io_cell_o = io_o;
assign io_cell_o_en = io_o_en;
assign io_cell_io = io;
IOCell io_cell(
    .io                       (io_cell_io),
    .i                        (io_cell_i),
    .o                        (io_cell_o),
    .o_en                     (io_cell_o_en)
);

endmodule
//End SUB
