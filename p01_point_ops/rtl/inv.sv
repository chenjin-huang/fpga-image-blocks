// Invert. 1-stage pipeline.
module inv (
    input  logic       clk,
    input  logic       rst,
    input  logic       inv_en,
    input  logic [7:0] pix_in,
    input  logic       valid_in,
    output logic [7:0] pix_out,
    output logic       valid_out
);
    always_ff @(posedge clk) begin
        pix_out   <= inv_en ? ~pix_in : pix_in;   // 255 - v == ~v for 8 bits
        valid_out <= rst ? 1'b0 : valid_in;
    end
endmodule
