# Default value (can be overridden by env or command line)
GPU_TARGETS ?= gfx942
HIPCC ?= /opt/rocm/bin/hipcc
BUILD_DIR ?= build
SRC_DIR ?= TransferBench

.PHONY: build clean

build:
	git submodule sync
	git submodule update --init --recursive
	CXX=$(HIPCC) cmake -DGPU_TARGETS=$(GPU_TARGETS) -B $(BUILD_DIR) $(SRC_DIR)/
	$(MAKE) -C $(BUILD_DIR) -j$$(nproc)

clean:
	rm -rf $(BUILD_DIR)
