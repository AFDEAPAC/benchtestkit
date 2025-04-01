import itertools
import os
import time
import re
 
# Define the values for -np and -e flags
np_values = [2, 4, 8]

e_values = [ 134217728, 218103808, 536870912, 1073741824, 2147483648, 4294967296, 8589934592 ]

os.system("rm alltoall_rccl*.log")

# Generate all permutations using itertools.product()
permutations = list(itertools.product(np_values, e_values))
 
def check_log(log_file):
    with open(log_file, 'r') as file:
        for line in file:
            pattern = r"\s+(\d+)\s+(\d+)\s+(\w+)\s+(\w*)\s+(-?\d+(\.\d+)?)\s+(\d+(\.\d+)?)\s+(\d+(\.\d+)?)\s+(\d+(\.\d+)?)\s+(\d+)\s+(\d+(\.\d+)?)\s+(\d+(\.\d+)?)\s+(\d+(\.\d+)?)\s+(?:(\d+(\.\d+)?)|N/A)"
            match = re.match(pattern, line)
            if match:
                return True
    return False
 
# Print each permutation
for permutation in permutations:
    np_value, e_value = permutation
    log_file = f"alltoall_rccl_56_{np_value}_{e_value}.log"
    # command = f"RCCL_MSCCL_ENABLE=0 NCCL_MIN_NCHANNELS={nchannel} NCCL_DEBUG=INFO mpirun.mpich --bind-to numa -np {np_value} ../build/all_reduce_perf -b {e_value} -e {e_value} -f 2 -g 1 -d half 2>&1 | tee {log_file}"
    command = f"NCCL_DEBUG=INFO /opt/mpich/install/bin/mpirun --bind-to numa -np {np_value} /opt/rocm/bin/alltoall_perf -b {e_value} -e {e_value} -f 2 -g 1 -d half 2>&1 | tee {log_file}"
    print(command)
    os.system(command)
 
    # Check if log file contains expected format
    found_expected = False
    while not found_expected:
        found_expected = check_log(log_file)
        if not found_expected:
            print(f"Expected format not found in {log_file}, retrying...")
            time.sleep(1)
            os.system(command)
            time.sleep(1)
 
print("All commands executed.")
