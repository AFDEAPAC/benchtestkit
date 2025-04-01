#!/bin/bash

RUN_REGRESSION=1
# EXIT_STATUS=0
current_dir=$(pwd)

# find "$current_dir" -type f -name "report.csv" -exec rm -f {} \;

run_regression() {
	if [ "$RUN_REGRESSION" -eq 1 ]; then
		test_name=$1
		error_msg=$(python3 regression.py 2>&1)
		exit_code=$?
		if [ $exit_code -ne 0 ]; then
			echo "Failed with exit code $exit_code"
			echo "Error message: $error_msg"
		else
			echo "$test_name test regression pass"
		fi
	fi
}

# allreduce test
echo -e "[+] Allreduce test start"
cd "${current_dir%/}/allreduce_test"
bash run_test.sh 2>&1 | tee run_test.log
run_regression "Allreduce"
echo -e "[-] Allreduce test end\n"

# alltoall test
echo -e "[+] Alltoall test start"
cd "${current_dir%/}/alltoall_test"
bash run_test.sh 2>&1 | tee run_test.log
run_regression "Alltoall"
echo -e "[-] Alltoall test end\n"

# Flash attention test
echo -e "[+] Flash attention test start"
cd "${current_dir%/}/fa"
bash run_test.sh 2>&1 | tee run_test.log
run_regression "Flash attention"
echo -e "[-] Flash attention test end\n"

# Gemm peak test
echo -e "[+] Gemm peak test start"
cd "${current_dir%/}/gemm_peak_test"
bash run_test.sh 2>&1 | tee run_test.log
run_regression "Peak gemm"
echo -e "[-] Gemm peak test end\n"

# gemm test
echo -e "[+] Gemm test start"
cd "${current_dir%/}/gemm_test"
bash run_test.sh 2>&1 | tee run_test.log
run_regression "Gemm"
echo -e "[-] Gemm test end\n"

# hHBM bandwidth test
echo -e "[+] HBM bandwidth test start"
cd "${current_dir%/}/hbm_bandwidth"
bash run_test.sh 2>&1 | tee run_test.log
run_regression "HBM bandwidth"
echo -e "[-] HBM bandwidth test end\n"

# P2P bandwidth test
echo -e "[+] P2P bandwidth test start"
cd "${current_dir%/}/p2p_bandwidth"
bash run_test.sh 2>&1 | tee run_test.log
run_regression "P2P bandwidth"
echo -e "[-] P2P bandwidth test end\n"

# Paged attention test
echo -e "[+] Paged attention test start"
cd "${current_dir%/}/pa_fiexed"
bash run_test.sh 2>&1 | tee run_test.log
run_regression "Paged attention"
echo -e "[-] Paged attention test end\n"

# PCIE bandwidth test
echo -e "[+] PCIE bandwidth test start"
cd "${current_dir%/}/pcie_bandwidth"
bash run_test.sh 2>&1 | tee run_test.log
run_regression "PCIE bandwidth"
echo -e "[-] PCIE bandwidth test end\n"
