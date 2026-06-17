#!/usr/bin/env bash
# Thin command template for the GEMM shape sweep.
#
# Per the shell boundary (docs/standards/shell-style.md), this script only
# *builds* the hipblaslt-bench command per (dtype, shape) and *runs* it, emitting
# a marker line plus the tool's raw stdout. All parsing/arithmetic happens in
# Python (benchmark.py); none happens here.
#
# Usage: run_gemm.sh <dtype> <combination_csv> [flip 0|1] [cold_iters]
set -uo pipefail

data_type=$1
combination_file=$2
flip=${3:-0}
cold_iters=${4:-100}

while IFS=, read -r M N K; do
  [[ "$M" == "M" || -z "$M" ]] && continue
  m=$M; n=$N; k=$K
  # Flip variant: swap M/N for the small-batch (M==1) rows.
  if [[ "$flip" == "1" && "$m" == "1" ]]; then
    tmp=$m; m=$n; n=$tmp
  fi

  case "$data_type" in
    i8)   cmd=(hipblaslt-bench -m "$m" -n "$n" -k "$k" --alpha 1 --beta 0 -r i8_r --compute_type i32_r --iters 100 --cold_iters "$cold_iters" --transA T --transB N --initialization trig_float --rotating 512) ;;
    fp8)  cmd=(hipblaslt-bench -m "$m" -n "$n" -k "$k" --alpha 1 --beta 0 -r f8_r --iters 100 --cold_iters "$cold_iters" --transA T --transB N --initialization trig_float --rotating 512) ;;
    fp16) cmd=(hipblaslt-bench -m "$m" -n "$n" -k "$k" --alpha 1 --beta 0 -r f16_r --iters 100 --cold_iters "$cold_iters" --transA N --transB N --initialization trig_float --rotating 512) ;;
    bf16) cmd=(hipblaslt-bench -m "$m" -n "$n" -k "$k" --alpha 1 --beta 0 -r bf16_r --iters 100 --cold_iters "$cold_iters" --transA N --transB N --initialization trig_float --rotating 512) ;;
    fp32) cmd=(hipblaslt-bench -m "$m" -n "$n" -k "$k" --alpha 1 --beta 0 -r f32_r --iters 100 --cold_iters "$cold_iters" --transA N --transB N --initialization trig_float --rotating 512) ;;
    *) echo "Unknown data_type: $data_type" >&2; exit 1 ;;
  esac

  echo "#BTK gemm dtype=$data_type m=$m n=$n k=$k"
  HIP_VISIBLE_DEVICES=7 HIP_FORCE_DEV_KERNARG=1 "${cmd[@]}" 2>&1 || \
    echo "#BTK gemm dtype=$data_type FAIL rc=$?"
done < "$combination_file"
