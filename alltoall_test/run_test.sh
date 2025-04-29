#!/bin/bash

cd alltoall_log
python3 gen_alltoall.py

cd ../
python3 gen_alltoall_report.py

python3 gen_report.py
