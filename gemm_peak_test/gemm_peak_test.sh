#!/usr/bin/env bash
set -uo pipefail

datatypes=("fp16" "bf16" "fp64" "fp8" "fp32" "int8" "tf32")

mkdir -p logs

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
  local -n _out="$2"   # bash nameref
  _out=()

  case "$datatype" in
    fp32) _out=("${base_args[@]}" --transA T --transB N -m 16384 -n 16384 -k 16384 -r f32_r) ;;
    fp8)  _out=("${base_args[@]}" --transA T --transB N -m 8192  -n 8192  -k 37888 -r f8_r --c_type bf16_r --d_type bf16_r) ;;
    fp16) _out=("${base_args[@]}" --transA N --transB N -m 16384 -n 16384 -k 16384 -r f16_r) ;;
    fp64) _out=("${base_args[@]}" --transA N --transB T -m 16384 -n 16384 -k 16384 -r f64_r --compute_type f64_r) ;;
    int8) _out=("${base_args[@]}" --transA T --transB N -m 16384 -n 16384 -k 16384 -r i8_r --compute_type i32_r) ;;
    tf32) _out=("${base_args[@]}" --transA T --transB N -m 16384 -n 16384 -k 16384 -r f32_r --compute_type xf32_r) ;;
    bf16) _out=("${base_args[@]}" --transA T --transB N -m 8192  -n 8192  -k 37888 -r bf16_r) ;;
    *)
      echo "Unknown datatype: $datatype" >&2
      return 2
      ;;
  esac
}

extract_last3() {
  # stdin: last line
  # stdout: last3 csv fields
  local compact
  compact="$(tr -d '[:space:]')"

  awk -F, '
    NF >= 3 { print $(NF-2) "," $(NF-1) "," $NF; exit 0 }
    { exit 3 }
  ' <<<"$compact"
}

run_one() {
  local dt="$1"
  local logfile="logs/gemm_${dt}.log"
  local -a cmd=()

  if ! build_cmd "$dt" cmd; then
    echo "${dt},FAIL,build_cmd_error"
    return 0
  fi

  echo "=== [$dt] $(date '+%F %T') ===" >"$logfile"
  echo "CMD: ${cmd[*]}" >>"$logfile"
  echo >>"$logfile"

  "${cmd[@]}" >>"$logfile" 2>&1
  local rc=$?

  if [[ $rc -ne 0 ]]; then
    echo "${dt},FAIL,exit=${rc},log=${logfile}"
    return 0
  fi

  local last_line
  last_line="$(tail -n 1 "$logfile" || true)"

  local last3=""
  if last3="$(printf '%s' "$last_line" | extract_last3)"; then
    echo "${dt},${last3}"
  else
    echo "${dt},FAIL,parse_error,log=${logfile}"
  fi
}

for dt in "${datatypes[@]}"; do
  run_one "$dt"
done