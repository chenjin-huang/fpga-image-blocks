// P01 top: bc -> inv -> thr. Latency 4 clocks, 1 pixel/clock.
module point_ops (
    input  logic       clk,
    input  logic       rst,
    input  logic [7:0] gain,
    input  logic [7:0] bias,
    input  logic       inv_en,
    input  logic       thr_en,
    input  logic [7:0] thr,
    input  logic [7:0] pix_in,
    input  logic       valid_in,
    output logic [7:0] pix_out,
    output logic       valid_out
);
    logic [7:0] p1, p2;
    logic       v1, v2;

    bc  u_bc  (.clk, .rst, .gain, .bias, .pix_in, .valid_in,
               .pix_out(p1), .valid_out(v1));
    inv u_inv (.clk, .rst, .inv_en, .pix_in(p1), .valid_in(v1),
               .pix_out(p2), .valid_out(v2));
    thresh u_thr (.clk, .rst, .thr_en, .thr, .pix_in(p2), .valid_in(v2),
               .pix_out, .valid_out);
endmodule
