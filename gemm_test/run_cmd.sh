#!/bin/bash

data_type=$1
combination_file=$2
cold_iters=${3:-100}
# echo $data_type
# echo $combination_file

combinations=()
while IFS=, read -r M N K; do
    if [[ "$M" != "M" ]]; then
        combinations+=("$M $N $K")
    fi
done < "$combination_file"

# for combination in "${combinations[@]}"; do
#     read -r m n k <<< "$combination"
#     echo "$m | $n | $k"
# done

for combination in "${combinations[@]}"; do 
    read -r m n k <<< "$combination"

    case "$data_type" in
        i8)
            cmd="HIP_VISIBLE_DEVICES=7 HIP_FORCE_DEV_KERNARG=1 hipblaslt-bench -m $m -n $n -k $k --alpha 1 --beta 0 -r i8_r --compute_type i32_r --iters 100 --cold_iters $cold_iters --transA T --transB N --initialization trig_float --rotating 512"
            ;;
        fp8)
            cmd="HIP_VISIBLE_DEVICES=7 HIP_FORCE_DEV_KERNARG=1 hipblaslt-bench -m $m -n $n -k $k --alpha 1 --beta 0 -r f8_r --iters 100 --cold_iters $cold_iters --transA T --transB N --initialization trig_float --rotating 512"
            ;;
        fp16)
            cmd="HIP_VISIBLE_DEVICES=7 HIP_FORCE_DEV_KERNARG=1 hipblaslt-bench -m $m -n $n -k $k --alpha 1 --beta 0 -r f16_r --iters 100 --cold_iters $cold_iters --transA N --transB N --initialization trig_float --rotating 512"
            ;;
        bf16)
            cmd="HIP_VISIBLE_DEVICES=7 HIP_FORCE_DEV_KERNARG=1 hipblaslt-bench -m $m -n $n -k $k --alpha 1 --beta 0 -r bf16_r --iters 100 --cold_iters $cold_iters --transA N --transB N --initialization trig_float --rotating 512"
            ;;
        fp32)
            cmd="HIP_VISIBLE_DEVICES=7 HIP_FORCE_DEV_KERNARG=1 hipblaslt-bench -m $m -n $n -k $k --alpha 1 --beta 0 -r f32_r --iters 100 --cold_iters $cold_iters --transA N --transB N --initialization trig_float --rotating 512"
            ;;
        *)
            echo "Unknown data_type: $data_type"
            exit 1
            ;;
    esac

    output=$(eval "$cmd") 

    echo "$m | $n | $k"

    result=$(eval "$cmd" | tail -1)

    result_without_spaces=$(echo "$result" | tr -d ' ')
    substring_after_last_three_commas=$(echo "$result_without_spaces" | awk -F, '{print $(NF-2) "," $(NF-1) "," $NF}')
    echo $substring_after_last_three_commas

done
