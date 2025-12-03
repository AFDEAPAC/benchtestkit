#!/usr/bin/env bash
# Define the test items for different datetype 

datatypes=("fp16.yaml" "bf16.yaml" "fp64.yaml" "fp8.yaml" "fp32.yaml" "int8.yaml" "tf32.yaml") 

# Loop through each combination and run the command 

datatypes_length=${#datatypes[@]}
for ((i=0; i<datatypes_length;i++)); do
    file="${datatypes[$i]}"
    basename=$(echo "$file" | awk -F. '{print $1}')
    echo "$basename"
    if [ $i -lt 3 ]; then
        cmd="ROCR_VISIBLE_DEVICES=2 HIP_FORCE_DEV_KERNARG=1 rocblas-bench --yaml ${datatypes[$i]}"
    else
        cmd="ROCR_VISIBLE_DEVICES=2 HIP_FORCE_DEV_KERNARG=1 hipblaslt-bench --yaml ${datatypes[$i]}"
    fi
    output=$(eval "$cmd") 
    result=$(eval "$cmd" | tail -1)
    result_without_spaces=$(echo "$result" | tr -d ' ')
    substring_after_last_three_commas=$(echo "$result_without_spaces" | awk -F, '{print $(NF-2) "," $(NF-1) "," $NF}')
    echo $substring_after_last_three_commas
done

