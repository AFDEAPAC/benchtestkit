# syntax=docker/dockerfile:1

# BenchtestKit image = a framework image + rccl-tests + benchtestkit (and its
# prerequisites). BenchtestKit does not need a bleeding-edge framework, so it
# deliberately does not track the latest framework branch/commit.
#
# Stages:
#   - framework: an inline-built framework image (torch base + aiter),
#     standing in for a real framework image. vLLM is NOT installed by default;
#     the paged_attention benchmark uses the aiter backend (see that plugin's
#     README and the commented-out vLLM block below for the opt-in path).
#   - base:      framework + benchtestkit prerequisites (UCX, MPICH/mpirun,
#                rccl-tests).
#   - downstream: benchtestkit's own prerequisites and benchtestkit itself.

# Stage `framework`: build a framework image inline from a torch base.
# Alternative: if a prebuilt framework image is available, replace this whole
# stage (the aiter install below) with `FROM <framework-image> AS framework`.
# BenchtestKit is fine with an older, pinned framework, so there is no need to
# keep rebuilding aiter from the latest commit.
FROM rocm/ali-private:ubuntu22.04_rocm7.2.0.43_cp312_torch2.9.1_7e1940d_20260129 AS framework

# Remove the internal apt repo baked into this base image. The base was built
# against an AMD-internal site that is no longer reachable, and a shipped image
# should not carry an internal repo at all (every later `apt` step would
# otherwise fail trying to refresh it). This is base-image-specific: revisit /
# update or drop this line whenever the base image is changed.
RUN apt remove -y amdgpu-install-internal

## Install aiter (develop mode; JIT kernels are left to compile lazily at runtime)
# - Pull the latest commit of the branch; ADD does not fetch submodules.
# - AITER_USE_SYSTEM_TRITON keeps the base image's triton instead of overwriting it.
ARG AITER_BRANCH="main"
ADD --keep-git-dir=true https://github.com/ROCm/aiter.git#${AITER_BRANCH} /opt/aiter
WORKDIR /opt/aiter
RUN git submodule sync && git submodule update --init --recursive
RUN pip install -r requirements.txt && pip cache purge
ENV AITER_USE_SYSTEM_TRITON=1
RUN GPU_ARCHS="${PYTORCH_ROCM_ARCH:-gfx942}" python3 setup.py develop
ENV PYTHONPATH="/opt/aiter:${PYTHONPATH}"

## vLLM is intentionally NOT installed. The paged_attention benchmark defaults
## to the aiter backend (it calls aiter's paged-attention kernel directly, which
## is the same kernel ROCm vLLM delegates to). Building ROCm vLLM is slow and its
## internal API churns across the many ROCm vLLM branches, so it is left out by
## default. To use the vLLM backend (benchmarks/paged_attention with
## `backend: vllm`), install the ROCm vLLM fork manually in the running
## container, e.g.:
##   ARG VLLM_BRANCH="main"
##   WORKDIR /opt/vllm
##   ADD --keep-git-dir=true https://github.com/ROCm/vllm.git#${VLLM_BRANCH} /opt/vllm
##   RUN pip uninstall -y sccache || true && \
##       pip install -r requirements/rocm.txt && pip cache purge
##   RUN python3 setup.py clean --all && python3 setup.py develop

# Stage `base`: framework + benchtestkit prerequisites (UCX, MPICH/mpirun, and
# rccl-tests). Everything from here on is required by benchtestkit, not by the
# framework, so it stays independent of the framework's branch/commit.
FROM framework AS base

## Build UCX (transport layer for MPICH)
ARG UCX_COMMIT="v1.20.0"
WORKDIR /srv
RUN apt-get update && \
    apt-get install -y autoconf libtool && \
    apt-get clean && rm -rf /var/lib/apt/lists/*
RUN git clone https://github.com/openucx/ucx.git && \
    cd ucx && \
    git checkout ${UCX_COMMIT} && \
    ./autogen.sh && \
    ./contrib/configure-release --prefix=/opt/ucx && \
    make -j"$(nproc)" && \
    make install && \
    cd /srv && \
    rm -rf ucx

## Build MPICH (provides mpirun; source fetched via wget)
ARG MPI_VERSION="4.3.2"
RUN apt-get update && \
    apt-get install -y wget build-essential gfortran autoconf automake libtool pkg-config && \
    apt-get clean && rm -rf /var/lib/apt/lists/*
RUN wget -q "https://www.mpich.org/static/downloads/${MPI_VERSION}/mpich-${MPI_VERSION}.tar.gz" \
        -O /tmp/mpich.tar.gz && \
    tar zxf /tmp/mpich.tar.gz -C /opt && \
    mkdir -p /opt/mpich-${MPI_VERSION}/build && \
    cd /opt/mpich-${MPI_VERSION}/build && \
    ../configure --prefix=/opt/mpich --with-ucx=/opt/ucx && \
    make -j"$(nproc)" && \
    make install && \
    cd /opt && \
    rm -rf /opt/mpich-${MPI_VERSION} /tmp/mpich.tar.gz
RUN ln -s /opt/mpich /opt/mpich/install
ENV MPI_HOME="/opt/mpich"
ENV PATH="/opt/mpich/bin:${PATH}"

## Build rccl-tests (MPI enabled, linked against the MPICH built above)
RUN apt-get update && \
    apt-get install -y rccl && \
    apt-get clean && rm -rf /var/lib/apt/lists/*
ADD --keep-git-dir=true https://github.com/ROCm/rccl-tests.git /opt/rccl-tests
WORKDIR /opt/rccl-tests/build
RUN CXX=${ROCM_HOME}/bin/amdclang++ cmake \
        -DCMAKE_INSTALL_PREFIX=${ROCM_HOME} \
        -DGPU_TARGETS="${PYTORCH_ROCM_ARCH:-gfx942}" \
        -DMPI_HOME=${MPI_HOME} \
        -DUSE_MPI=ON \
        .. && \
    make -j"$(nproc)" && \
    make install && \
    cd .. && \
    rm -rf build

FROM base AS final

## Basic arguments and environment parameters
ARG BUILD_DATE
ARG ROCM_VERSION="7.2.0"
# Set the full OCI annotation set: labels are inherited from the base image, so
# override every standard key to avoid stale/leaked base values. Keys we cannot
# fill are set empty on purpose to clear any inherited value.
LABEL org.opencontainers.image.title="Benchtestkit on Ubuntu 22.04 with ROCm ${ROCM_VERSION}" \
      org.opencontainers.image.description="A Docker image for benchtestkit based on Ubuntu 22.04 with ROCm ${ROCM_VERSION}, PyTorch 2.9.1 and Python 3.10, built by DCGPU System Eng TWN, AMD Inc." \
      org.opencontainers.image.version="${BUILD_DATE:-20260617}" \
      org.opencontainers.image.created="${BUILD_DATE:-20260617}" \
      org.opencontainers.image.authors="Chen-Hao Ku <Bill.Ku@amd.com>" \
      org.opencontainers.image.vendor="DCGPU System Eng TWN, AMD Inc." \
      org.opencontainers.image.source="https://github.com/maple52046/benchtestkit.git"

## BenchtestKit + its remaining prerequisites.
# Everything benchtestkit needs at run time is now present: torch/aiter
# (framework stage), mpirun + rccl-tests' all_reduce_perf/alltoall_perf (base
# stage), and hipblaslt-bench + hipcc/cmake from the ROCm base image. The steps
# below add benchtestkit itself, plus the native benchmark binaries it builds
# from vendor/ (hip-stream, p2pBandwidthLatencyTest, TransferBench).
#
# Notes:
# - paged_attention defaults to the aiter backend (no vLLM needed). For the
#   vLLM backend, install ROCm vLLM manually (see the commented block above).
# - flash_attn (used by the flash_attention benchmark) is expected from the base
#   image; `benchtestkit check-env` reports anything still missing before a run.

# Install hipblaslt-bench (the GEMM benchmarks' workload tool). This base image
# does not ship it - hipBLASLt is present but its clients/benchmarks are a
# separate package - so the .deb is installed from the build context (bind-mount
# avoids baking it into a layer). The .debs must sit next to this Dockerfile at
# build time. This is base-image-specific: update the .deb versions, or drop
# this step entirely if a future base image already includes hipblaslt-bench.
ARG HIPBLASLT_BENCHMARKS_DEB="hipblaslt-benchmarks_1.2.1.70200-43~22.04_amd64.deb"
ARG HIPBLASLT_CLIENTS_COMMON_DEB="hipblaslt-clients-common_1.2.1.70200-43~22.04_amd64.deb"
RUN --mount=type=bind,source=${HIPBLASLT_BENCHMARKS_DEB},target=/tmp/${HIPBLASLT_BENCHMARKS_DEB} \
    --mount=type=bind,source=${HIPBLASLT_CLIENTS_COMMON_DEB},target=/tmp/${HIPBLASLT_CLIENTS_COMMON_DEB} \
    apt-get update && \
    apt install -y /tmp/${HIPBLASLT_BENCHMARKS_DEB} /tmp/${HIPBLASLT_CLIENTS_COMMON_DEB} libopenblas0 && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

# Copy the benchtestkit sources (including vendored native code and the pinned
# TransferBench submodule). See .dockerignore for what is excluded.
WORKDIR /opt/benchtestkit
COPY . /opt/benchtestkit

# Build the vendored native benchmark binaries and expose them on PATH so
# `benchtestkit check-env` finds them.
# - hip-stream (HBM bandwidth, BabelStream HIP backend)
RUN make -C vendor/babelstream-hip && \
    ln -sf /opt/benchtestkit/vendor/babelstream-hip/hip-stream \
           /usr/local/bin/hip-stream
# - p2pBandwidthLatencyTest (GPU peer-to-peer bandwidth)
#   Its Makefile passes GPU_TARGETS straight into a single --offload-arch, so a
#   ';'-separated multi-arch value (e.g. "gfx942;gfx950") would break; build for
#   the first arch only (the cmake-based TransferBench below handles the list).
RUN GPU_TARGETS="$(echo "${PYTORCH_ROCM_ARCH:-gfx942}" | cut -d';' -f1)" \
        make -C vendor/p2pBandwidthLatencyTest && \
    ln -sf /opt/benchtestkit/vendor/p2pBandwidthLatencyTest/p2pBandwidthLatencyTest \
           /usr/local/bin/p2pBandwidthLatencyTest
# - TransferBench (PCIe bandwidth; cmake submodule)
RUN cmake -S vendor/TransferBench -B vendor/TransferBench/build \
        -DCMAKE_BUILD_TYPE=Release \
        -DGPU_TARGETS="${PYTORCH_ROCM_ARCH:-gfx942}" && \
    cmake --build vendor/TransferBench/build -j"$(nproc)" && \
    ln -sf /opt/benchtestkit/vendor/TransferBench/build/TransferBench \
           /usr/local/bin/TransferBench

# Install benchtestkit. Editable keeps each plugin's config.yaml / baseline /
# thin .sh / workload scripts resolvable on disk (they are not packaged data),
# which is how the plugins locate them at run time.
RUN pip install --no-cache-dir -e . && pip cache purge

# Default to listing the available benchmarks; override with e.g.
#   docker run --rm <image> benchtestkit run --all --regression none
CMD ["benchtestkit", "list"]

