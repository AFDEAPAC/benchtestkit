#!/bin/bash

chmod +x run_cmd.sh

python3 gen_report.py -type i8
python3 gen_report.py -type i8 -flip
python3 gen_report.py -type fp8
python3 gen_report.py -type fp8 -flip
python3 gen_report.py -type fp16
python3 gen_report.py -type fp16 -flip
python3 gen_report.py -type bf16
python3 gen_report.py -type bf16 -flip
