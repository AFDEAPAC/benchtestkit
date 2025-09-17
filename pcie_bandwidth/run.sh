#!/usr/bin/env bash

CFG=${1:-pcie_unidi_peak.cfg}

./build/TransferBench $CFG
