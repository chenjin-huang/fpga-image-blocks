// Threshold. 1-stage pipeline. Output 255 when pix_in >= thr.
module thresh (
    input  logic       clk,
    input  logic       rst,
    input  logic       thr_en,
    input  logic [7:0] thr,
    input  logic [7:0] pix_in,
    input  logic       valid_in,
    output logic [7:0] pix_out,
    output logic       valid_out
);
    always_ff @(posedge clk) begin
        if (thr_en) pix_out <= (pix_in >= thr) ? 8'd255 : 8'd0;
        else        pix_out <= pix_in;
        valid_out <= rst ? 1'b0 : valid_in;
    end
endmodule
