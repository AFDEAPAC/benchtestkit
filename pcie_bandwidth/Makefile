build:
	git submodule sync
	git submodule update --init --recursive
	CXX=/opt/rocm/bin/hipcc cmake -DGPU_TARGETS=gfx942 -B build TransferBench/
	make -C build -j$(nproc)

clean:
	rm -rf build