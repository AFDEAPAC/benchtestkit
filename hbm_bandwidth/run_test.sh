#!/bin/bash

## Clear
rm -f hip-stream

## Build
make -f ./HIP.make DWORDS_PER_LANE=4 NONTEMPORAL=1 CHUNKS_PER_BLOCK=4 TBSIZE=512

## Define function
execute() {
  echo "Running hip-stream..."
  ROCR_VISIBLE_DEVICES=6 HIP_FORCE_DEV_KERNARG=1 ./hip-stream -n 2000 -s 671088640 --float \
    > stdout.log 2> stderr.log
  echo "hip-stream done."
}

## Run and check exit status
execute
if [ $? -eq 0 ]; then
  echo "Generate regression report"
  python3 gen_report.py -i stdout.log -o report/report.csv
else
  echo "Execution failed. Check run_err.log for details."
  exit 1
fi