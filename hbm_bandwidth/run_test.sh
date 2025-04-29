#!/bin/bash

## Clear
rm -f hip-stream

## Execute
make -f ./HIP.make DWORDS_PER_LANE=4 NONTEMPORAL=1 CHUNKS_PER_BLOCK=4 TBSIZE=512
ROCR_VISIBLE_DEVICES=6 HIP_FORCE_DEV_KERNARG=1 ./hip-stream -n 2000 -s 671088640 --float 2>&1 | tee run_test.log

## Generate regression report
python3 gen_report.py
