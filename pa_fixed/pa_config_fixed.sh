python3 ./benchmark_paged_attention_kv_scale_cpu_tensor.py --block-size 16 --batch-size 1 --context-len 8192 --head-size 128 --num-query-heads 16 --num-kv-heads 16 --custom-paged-attn
python3 ./benchmark_paged_attention_kv_scale_cpu_tensor.py --block-size 16 --batch-size 1 --context-len 8192 --head-size 128 --num-query-heads 32 --num-kv-heads 32 --custom-paged-attn
python3 ./benchmark_paged_attention_kv_scale_cpu_tensor.py --block-size 16 --batch-size 1 --context-len 8192 --head-size 128 --num-query-heads 32 --num-kv-heads 4 --custom-paged-attn
python3 ./benchmark_paged_attention_kv_scale_cpu_tensor.py --block-size 16 --batch-size 64 --context-len 8192 --head-size 128 --num-query-heads 32 --num-kv-heads 4 --custom-paged-attn
python3 ./benchmark_paged_attention_kv_scale_cpu_tensor.py --block-size 16 --batch-size 1 --context-len 8192 --head-size 128 --num-query-heads 52 --num-kv-heads 4 --custom-paged-attn
python3 ./benchmark_paged_attention_kv_scale_cpu_tensor.py --block-size 16 --batch-size 64 --context-len 8192 --head-size 128 --num-query-heads 52 --num-kv-heads 4 --custom-paged-attn
python3 ./benchmark_paged_attention_kv_scale_cpu_tensor.py --block-size 16 --batch-size 1 --context-len 8192 --head-size 128 --num-query-heads 16 --num-kv-heads 2 --custom-paged-attn
python3 ./benchmark_paged_attention_kv_scale_cpu_tensor.py --block-size 16 --batch-size 64 --context-len 8192 --head-size 128 --num-query-heads 16 --num-kv-heads 2 --custom-paged-attn
python3 ./benchmark_paged_attention_kv_scale_cpu_tensor.py --block-size 16 --batch-size 1 --context-len 8192 --head-size 128 --num-query-heads 26 --num-kv-heads 2 --custom-paged-attn
python3 ./benchmark_paged_attention_kv_scale_cpu_tensor.py --block-size 16 --batch-size 64 --context-len 8192 --head-size 128 --num-query-heads 26 --num-kv-heads 2 --custom-paged-attn
python3 ./benchmark_paged_attention_kv_scale_cpu_tensor.py --block-size 16 --batch-size 1 --context-len 8192 --head-size 128 --num-query-heads 8 --num-kv-heads 1 --custom-paged-attn
python3 ./benchmark_paged_attention_kv_scale_cpu_tensor.py --block-size 16 --batch-size 64 --context-len 8192 --head-size 128 --num-query-heads 8 --num-kv-heads 1 --custom-paged-attn
python3 ./benchmark_paged_attention_kv_scale_cpu_tensor.py --block-size 16 --batch-size 1 --context-len 8192 --head-size 128 --num-query-heads 13 --num-kv-heads 1 --custom-paged-attn
python3 ./benchmark_paged_attention_kv_scale_cpu_tensor.py --block-size 16 --batch-size 64 --context-len 8192 --head-size 128 --num-query-heads 13 --num-kv-heads 1 --custom-paged-attn


