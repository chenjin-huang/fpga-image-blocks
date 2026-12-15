// Brightness/contrast. 2-stage pipeline. See docs/spec.md for the exact math.
module bc (
    input  logic       clk,
    input  logic       rst,
    input  logic [7:0] gain,      // unsigned Q4.4, 16 = x1.0
    input  logic [7:0] bias,      // signed -128..127
    input  logic [7:0] pix_in,
    input  logic       valid_in,
    output logic [7:0] pix_out,
    output logic       valid_out
);
    // Stage A: t = (p - 128) * gain
    logic signed [8:0]  d;
    logic signed [16:0] t_a;
    logic               v_a;
    assign d = $signed({1'b0, pix_in}) - 9'sd128;

    always_ff @(posedge clk) begin
        // Extend both operands to 17 bits so the product is signed and cannot overflow.
        t_a <= 17'($signed({{8{d[8]}}, d}) * $signed({9'b0, gain}));
        v_a <= rst ? 1'b0 : valid_in;
    end

    // Stage B: r = (t + 8) >>> 4; v = r + 128 + bias; clamp to 0..255
    logic signed [16:0] t_round;
    logic signed [12:0] r, v;
    assign t_round = t_a + 17'sd8;
    assign r       = 13'(t_round >>> 4);
    assign v       = r + 13'sd128 + 13'($signed(bias));

    always_ff @(posedge clk) begin
        if (v < 0)          pix_out <= 8'd0;
        else if (v > 255)   pix_out <= 8'd255;
        else                pix_out <= v[7:0];
        valid_out <= rst ? 1'b0 : v_a;
    end
endmodule
