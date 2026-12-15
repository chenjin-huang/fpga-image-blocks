// Generic Verilator streaming testbench, reused for every P01 block.
// Compile with -DDUT=Vbc (or Vinv, Vthr, Vpoint_ops) -DLATENCY=<clocks>.
//
// Usage: tb <in.hex> <out.hex> <gain> <bias> <inv_en> <thr_en> <thr> [bubble_pct] [wave.vcd]
//   bubble_pct: % of clocks with valid_in = 0 (random, fixed seed); default 0
// Checks: output count == input count, and first-output latency == LATENCY.
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <memory>
#include <random>
#include <string>
#include <vector>

#include "verilated.h"
#include "verilated_vcd_c.h"

#define STR2(x) #x
#define STR(x) STR2(x)
#include STR(DUT.h)

int main(int argc, char** argv) {
    if (argc < 8) {
        std::fprintf(stderr, "usage: tb in.hex out.hex gain bias inv_en thr_en thr [bubble_pct] [wave.vcd]\n");
        return 2;
    }
    auto ctx = std::make_unique<VerilatedContext>();
    ctx->traceEverOn(true);  // must be set on the context before the model is created
    auto dut = std::make_unique<DUT>(ctx.get());

    // Config: each block only has some of these ports.
    int gain = std::atoi(argv[3]), bias = std::atoi(argv[4]);
    int inv_en = std::atoi(argv[5]), thr_en = std::atoi(argv[6]), thr = std::atoi(argv[7]);
#if defined(HAS_BC)
    dut->gain = gain;
    dut->bias = static_cast<uint8_t>(bias);
#endif
#if defined(HAS_INV)
    dut->inv_en = inv_en;
#endif
#if defined(HAS_THR)
    dut->thr_en = thr_en;
    dut->thr = thr;
#endif
    (void)gain; (void)bias; (void)inv_en; (void)thr_en; (void)thr;

    int bubble_pct = argc > 8 ? std::atoi(argv[8]) : 0;
    std::unique_ptr<VerilatedVcdC> vcd;
    if (argc > 9) {
        vcd = std::make_unique<VerilatedVcdC>();
        dut->trace(vcd.get(), 99);
        vcd->open(argv[9]);
    }

    std::vector<uint8_t> in;
    {
        std::ifstream f(argv[1]);
        std::string line;
        while (std::getline(f, line))
            if (!line.empty() && line[0] != '/') in.push_back(std::stoi(line, nullptr, 16));
    }

    uint64_t t = 0;
    auto tick = [&] {
        dut->clk = 0; dut->eval(); if (vcd) vcd->dump(t++);
        dut->clk = 1; dut->eval(); if (vcd) vcd->dump(t++);
    };

    dut->valid_in = 0;
    dut->rst = 1; tick(); tick(); dut->rst = 0;

    std::mt19937 rng(42);
    std::vector<uint8_t> out;
    size_t next = 0;
    long cycle = 0, first_in = -1, first_out = -1;
    long idle_limit = 0;
    while (out.size() < in.size()) {
        bool send = next < in.size() && (int)(rng() % 100) >= bubble_pct;
        dut->valid_in = send;
        dut->pix_in = send ? in[next] : 0;
        if (send && first_in < 0) first_in = cycle;
        if (send) next++;
        tick();
        cycle++;
        if (dut->valid_out) {
            if (first_out < 0) first_out = cycle;
            out.push_back(dut->pix_out);
        }
        if (next == in.size() && ++idle_limit > 1000) break;  // safety: stuck pipeline
    }
    if (vcd) vcd->close();

    std::FILE* fo = std::fopen(argv[2], "w");
    for (uint8_t p : out) std::fprintf(fo, "%02x\n", p);
    std::fclose(fo);

    int rc = 0;
    if (out.size() != in.size()) {
        std::printf("FAIL  output count %zu != input count %zu\n", out.size(), in.size());
        rc = 1;
    }
    long lat = first_out - first_in;
    if (lat != LATENCY) {
        std::printf("FAIL  latency %ld clocks, spec says %d\n", lat, LATENCY);
        rc = 1;
    }
    std::printf("      cycles=%ld latency=%ld bubbles=%d%%\n", cycle, lat, bubble_pct);
    return rc;
}
