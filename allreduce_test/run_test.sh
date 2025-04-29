#!/bin/bash

cd allreduce_nchannels_log
python3 gen_allreduce.py

cd ../
python3 gen_allreduce_report.py

python3 gen_report.py
