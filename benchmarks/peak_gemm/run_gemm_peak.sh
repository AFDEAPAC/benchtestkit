#!/usr/bin/env bash
# Thin command template for the peak-GEMM benchmark.
#
# Per the shell boundary (docs/standards/shell-style.md), this script only
# *builds* the hipblaslt-bench command per dtype and *runs* it, emitting a
# marker line plus the tool's raw stdout. All parsing/arithmetic is done in
# Python (benchmark.py); no parsing happens here.
set -uo pipefail

datatypes=("fp16" "bf16" "fp64" "fp8" "fp32" "int8" "tf32")

base_args=(
  hipblaslt-bench
  --device 7
  --initialization trig_float
  --iters 10
  --cold_iters 10
  --rotating 512
  --requested_solution -1
  --skip_slow_solution_ratio 0.8
)

build_cmd() {
  local datatype="$1"
  local -n _out="$2"
  _out=()
  case "$datatype" in
    fp32) _out=("${base_args[@]}" --transA T --transB N -m 16384 -n 16384 -k 16384 -r f32_r) ;;
    fp8)  _out=("${base_args[@]}" --transA T --transB N -m 8192  -n 8192  -k 37888 -r f8_r --c_type bf16_r --d_type bf16_r) ;;
    fp16) _out=("${base_args[@]}" --transA N --transB N -m 16384 -n 16384 -k 16384 -r f16_r) ;;
    fp64) _out=("${base_args[@]}" --transA N --transB T -m 16384 -n 16384 -k 16384 -r f64_r --compute_type f64_r) ;;
    int8) _out=("${base_args[@]}" --transA T --transB N -m 16384 -n 16384 -k 16384 -r i8_r --compute_type i32_r) ;;
    tf32) _out=("${base_args[@]}" --transA T --transB N -m 16384 -n 16384 -k 16384 -r f32_r --compute_type xf32_r) ;;
    bf16) _out=("${base_args[@]}" --transA T --transB N -m 8192  -n 8192  -k 37888 -r bf16_r) ;;
    *) return 2 ;;
  esac
}

for dt in "${datatypes[@]}"; do
  cmd=()
  if ! build_cmd "$dt" cmd; then
    echo "#BTK gemm_peak dtype=$dt FAIL build"
    continue
  fi
  echo "#BTK gemm_peak dtype=$dt"
  "${cmd[@]}" 2>&1 || echo "#BTK gemm_peak dtype=$dt FAIL rc=$?"
done
