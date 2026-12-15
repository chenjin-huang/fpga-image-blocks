# P01 point ops.  make test | make synth | make wave | make clean
VFLAGS = --cc --exe --build -j 2 -Wall --trace -O2 -Mdir
TB     = tb/tb_stream.cpp

all: test

model/point_ops: model/point_ops.cpp
	g++ -O2 -Wall -Wextra -o $@ $<

vectors/.stamp: vectors/gen_vectors.py
	python3 vectors/gen_vectors.py && touch $@

build/bc/Vbc: rtl/bc.sv $(TB)
	mkdir -p build/bc && verilator $(VFLAGS) build/bc --top-module bc -CFLAGS "-DDUT=Vbc -DLATENCY=2 -DHAS_BC" rtl/bc.sv $(CURDIR)/$(TB) -o Vbc

build/inv/Vinv: rtl/inv.sv $(TB)
	mkdir -p build/inv && verilator $(VFLAGS) build/inv --top-module inv -CFLAGS "-DDUT=Vinv -DLATENCY=1 -DHAS_INV" rtl/inv.sv $(CURDIR)/$(TB) -o Vinv

build/thresh/Vthresh: rtl/thresh.sv $(TB)
	mkdir -p build/thresh && verilator $(VFLAGS) build/thresh --top-module thresh -CFLAGS "-DDUT=Vthresh -DLATENCY=1 -DHAS_THR" rtl/thresh.sv $(CURDIR)/$(TB) -o Vthresh

build/top/Vpoint_ops: rtl/*.sv $(TB)
	mkdir -p build/top && verilator $(VFLAGS) build/top --top-module point_ops -CFLAGS "-DDUT=Vpoint_ops -DLATENCY=4 -DHAS_BC -DHAS_INV -DHAS_THR" rtl/point_ops.sv rtl/bc.sv rtl/inv.sv rtl/thresh.sv $(CURDIR)/$(TB) -o Vpoint_ops

sims: build/bc/Vbc build/inv/Vinv build/thresh/Vthresh build/top/Vpoint_ops

test: model/point_ops vectors/.stamp sims
	python3 tb/run_tests.py

# Waveform of the single-bright-pixel image through the full pipeline (open with gtkwave)
wave: model/point_ops vectors/.stamp build/top/Vpoint_ops
	mkdir -p out && build/top/Vpoint_ops vectors/single.hex out/wave_out.hex 40 -30 1 1 100 30 out/single.vcd
	@echo "gtkwave out/single.vcd"

synth:
	bash tb/synth.sh

clean:
	rm -rf build out model/point_ops vectors/*.hex vectors/*.png vectors/.stamp

.PHONY: all sims test wave synth clean
