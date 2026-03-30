`timescale 1ns/1ps
module fifo #(
    parameter DEPTH = 8,
    parameter ADDR_WIDTH = 3
)(
    input clk,
    input rst,

    input wr_en,
    input rd_en,
    input [7:0] din,

    output reg [7:0] dout,
    output full,
    output empty
);
   reg [7:0] mem [0:DEPTH-1];

   reg [ADDR_WIDTH:0] wr_ptr;
    reg [ADDR_WIDTH:0] rd_ptr;

    wire [ADDR_WIDTH-1:0] wr_addr = wr_ptr[ADDR_WIDTH-1:0];
    wire [ADDR_WIDTH-1:0] rd_addr = rd_ptr[ADDR_WIDTH-1:0];

   assign empty = (wr_ptr == rd_ptr);

    assign full  = (wr_ptr[ADDR_WIDTH] != rd_ptr[ADDR_WIDTH]) &&
                   (wr_addr == rd_addr);

    wire will_read  = rd_en && !empty;
    wire will_write = wr_en && (!full || will_read);

    // =========================
    // Sequential logic
    // =========================
    always @(posedge clk) begin
        if (rst) begin
            wr_ptr <= 0;
            rd_ptr <= 0;
            dout   <= 0;
        end else begin

            // WRITE
            if (will_write) begin
                mem[wr_addr] <= din;
                wr_ptr <= wr_ptr + 1;
            end

            // READ
            if (will_read) begin
                dout <= mem[rd_addr];
                rd_ptr <= rd_ptr + 1;
            end

        end
    end

endmodule
