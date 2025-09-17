ALL: p2p_bandwidth pcie_bandwidth

p2p_bandwidth:
	make -C p2p_bandwidth/p2pBandwidthLatencyTest -j($nproc)

pcie_bandwidth:
	git submodule sync
	git submodule update --init --recursive
	mkdir -p pcie_bandwidth/TransferBench/build
	cd pcie_bandwidth/TransferBench/build
	CXX=/opt/rocm/bin/hipcc cmake -DGPU_TARGETS=gfx942 ..
	make -j($nproc)