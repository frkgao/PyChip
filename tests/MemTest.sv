module MemTest(
    input  logic                clock,
    input  logic                reset_n,
    input  logic                wr,
    input  logic                wr_1,
    input  logic [5:0]          wdata,
    input  logic [5:0]          wdata_1,
    input  logic [3:0]          waddr,
    input  logic [3:0]          raddr,
    output logic [5:0]          rdata
);

logic [5:0]          mem [10];
logic [5:0]          mem1 [10];

always_ff @(posedge clock ) begin
    if (wr) begin
        mem[waddr] <= wdata;
    end
    else if (wr_1) begin
        mem[waddr] <= wdata_1;
    end
end

assign rdata = mem[raddr];
endmodule
//End MemTest
