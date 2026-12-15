// Synthesis-only wrapper (not used in simulation tests).
// - Config is loaded through a 2-pin shift register (cfg_sin, cfg_shift) to save pins.
// - Pixel I/O is registered so the reported Fmax reflects the core, not the pads.
module synth_top (
    input  logic       clk,
    input  logic       rst,
    input  logic       cfg_sin,
    input  logic       cfg_shift,
    input  logic [7:0] pix_in,
    input  logic       valid_in,
    output logic [7:0] pix_out,
    output logic       valid_out
);
    // {gain[7:0], bias[7:0], inv_en, thr_en, thr[7:0]} = 26 bits
    logic [25:0] cfg;
    always_ff @(posedge clk)
        if (cfg_shift) cfg <= {cfg[24:0], cfg_sin};

    logic [7:0] pi, po;
    logic       vi, vo;
    always_ff @(posedge clk) begin
        pi <= pix_in;   vi <= rst ? 1'b0 : valid_in;
        pix_out <= po;  valid_out <= rst ? 1'b0 : vo;
    end

    point_ops u_core (
        .clk, .rst,
        .gain(cfg[25:18]), .bias(cfg[17:10]), .inv_en(cfg[9]), .thr_en(cfg[8]), .thr(cfg[7:0]),
        .pix_in(pi), .valid_in(vi), .pix_out(po), .valid_out(vo)
    );
endmodule
