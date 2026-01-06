PROG := p2pBandwidthLatencyTest
GPU_RUNTIME := HIP

# HIP variables
ROCM_INSTALL_DIR := /opt/rocm
HIP_INCLUDE_DIR  := $(ROCM_INSTALL_DIR)/include

HIPCXX ?= $(ROCM_INSTALL_DIR)/bin/hipcc

# --- GPU targets (default + override) ---
# Usage:
#   make                          # default gfx942
#   GPU_TARGETS=gfx950 make       # override
GPU_TARGETS ?= gfx942
ifeq ($(strip $(GPU_TARGETS)),)
$(error GPU_TARGETS is empty. Example: GPU_TARGETS=gfx950 make)
endif

# Common variables and flags
CXX_STD   := c++17
ICXXFLAGS := -std=$(CXX_STD)
ICPPFLAGS := -g -ggdb -save-temps --offload-arch=$(GPU_TARGETS)
# 包含的头文件路径
ICPPFLAGS += -I$(HIP_INCLUDE_DIR) -I$(CURDIR)
ILDFLAGS  :=
ILDLIBS   :=

ifeq ($(GPU_RUNTIME), CUDA)
	ICXXFLAGS += -x cu
	ICPPFLAGS += -isystem $(HIP_INCLUDE_DIR)
else ifeq ($(GPU_RUNTIME), HIP)
	CXXFLAGS ?= -Wall -Wextra
else
	$(error GPU_RUNTIME is set to "$(GPU_RUNTIME)". GPU_RUNTIME must be either CUDA or HIP)
endif

ICXXFLAGS += $(CXXFLAGS)
ICPPFLAGS += $(CPPFLAGS)
ILDFLAGS  += $(LDFLAGS)
ILDLIBS   += $(LDLIBS)

$(PROG): p2pBandwidthLatencyTest.cu_v2.cpp
	$(HIPCXX) $(ICXXFLAGS) $(ICPPFLAGS) $(ILDFLAGS) -o $@ $< $(ILDLIBS)

clean:
	$(RM) $(PROG)

.PHONY: clean
