#!/bin/bash

chmod +x p2pBandwidthLatencyTest/p2pBandwidthLatencyTest
python3 gen_p2p_bw_report.py
python3 gen_report.py
