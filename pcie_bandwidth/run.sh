#!/usr/bin/env bash

CFG=${1:-pcie_unidi_peak.cfg}

./TransferBench/build/TransferBench $CFG
