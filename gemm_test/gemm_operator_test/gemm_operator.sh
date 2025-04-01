#!/bin/bash

bash /rocm/benchTest/gemm_test/gemm_operator_test/run_gemm_size.sh |& tee gemm-perf.txt &&
cat gemm-perf.txt | grep 'N,N' | awk -F',' '{print $(NF)}'
