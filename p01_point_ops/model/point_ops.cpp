// P01 golden model: brightness/contrast -> invert -> threshold.
// Integer only. This file defines "correct" for the RTL. See docs/spec.md.
//
// Usage: point_ops <in.hex> <out.hex> <gain> <bias> <inv_en> <thr_en> <thr>
//   hex files: one pixel per line, 2 hex digits, raster order ($readmemh format)
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <string>
#include <vector>

struct Config {
    int gain;    // unsigned Q4.4, 0..255 (16 = x1.0)
    int bias;    // signed, -128..127
    int inv_en;  // 0/1
    int thr_en;  // 0/1
    int thr;     // 0..255
};

static int clamp255(int v) { return v < 0 ? 0 : (v > 255 ? 255 : v); }

// Arithmetic right shift = floor division, written explicitly so the
// behaviour does not depend on the compiler's handling of negative >>.
static int asr(int x, int s) {
    return x >= 0 ? (x >> s) : -(((-x) + (1 << s) - 1) >> s);
}

int bc(int p, const Config& c) {
    int d = p - 128;
    int t = d * c.gain;
    int r = asr(t + 8, 4);
    return clamp255(r + 128 + c.bias);
}

int inv(int v, const Config& c) { return c.inv_en ? 255 - v : v; }

int thr(int v, const Config& c) { return c.thr_en ? (v >= c.thr ? 255 : 0) : v; }

int point_ops(int p, const Config& c) { return thr(inv(bc(p, c), c), c); }

static std::vector<int> read_hex(const char* path) {
    std::ifstream f(path);
    if (!f) { std::fprintf(stderr, "cannot open %s\n", path); std::exit(1); }
    std::vector<int> px;
    std::string line;
    while (std::getline(f, line)) {
        if (line.empty() || line[0] == '/') continue;
        px.push_back(std::stoi(line, nullptr, 16));
    }
    return px;
}

int main(int argc, char** argv) {
    if (argc != 8) {
        std::fprintf(stderr, "usage: %s in.hex out.hex gain bias inv_en thr_en thr\n", argv[0]);
        return 1;
    }
    Config c{std::atoi(argv[3]), std::atoi(argv[4]), std::atoi(argv[5]),
             std::atoi(argv[6]), std::atoi(argv[7])};
    if (c.gain < 0 || c.gain > 255 || c.bias < -128 || c.bias > 127 || c.thr < 0 || c.thr > 255) {
        std::fprintf(stderr, "config out of range\n");
        return 1;
    }
    std::vector<int> in = read_hex(argv[1]);
    std::FILE* out = std::fopen(argv[2], "w");
    if (!out) { std::fprintf(stderr, "cannot write %s\n", argv[2]); return 1; }
    for (int p : in) std::fprintf(out, "%02x\n", point_ops(p, c));
    std::fclose(out);
    return 0;
}
