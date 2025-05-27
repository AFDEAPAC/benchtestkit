
#!/bin/bash

rm -rf report

for enable_triton in "FALSE" "TRUE"; do

### Forward ###

for prec in "fp16" "bf16"; do
for hdim in 64 128 256; do
nhead=$((2048 / $hdim))   # follow fav2 setup
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=fwd --dtype=$prec --b=32 --h=$nhead --h_k=$nhead --d=$hdim --s=512;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=fwd --dtype=$prec --b=16 --h=$nhead --h_k=$nhead --d=$hdim --s=1024;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=fwd --dtype=$prec --b=8 --h=$nhead --h_k=$nhead --d=$hdim --s=2048;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=fwd --dtype=$prec --b=4 --h=$nhead --h_k=$nhead --d=$hdim --s=4096;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=fwd --dtype=$prec --b=2 --h=$nhead --h_k=$nhead --d=$hdim --s=8192;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=fwd --dtype=$prec --b=1 --h=$nhead --h_k=$nhead --d=$hdim --s=16384;
done
done

# for perm in 0 1; do
# FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=fwd --dtype=fp8 --squant=1 --b=32 --h=16 --d=128 --s=512;
# FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=fwd --dtype=fp8 --squant=1 --b=16 --h=16 --d=128 --s=1024;
# FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=fwd --dtype=fp8 --squant=1 --b=8 --h=16 --d=128 --s=2048;
# FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=fwd --dtype=fp8 --squant=1 --b=4 --h=16 --d=128 --s=4096;
# FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=fwd --dtype=fp8 --squant=1 --b=2 --h=16 --d=128 --s=8192;
# FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=fwd --dtype=fp8 --squant=1 --b=1 --h=16 --d=128 --s=16384;
# done

FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=fwd --dtype=fp16 --b=1 --s=8192 --d=128 --h=16 --h_k=16;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=fwd --dtype=fp16 --b=1 --s=8192 --d=128 --h=32 --h_k=32;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=fwd --dtype=fp16 --b=1 --s=8192 --d=128 --h=32 --h_k=4;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=fwd --dtype=fp16 --b=1 --s=8192 --d=128 --h=52 --h_k=4;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=fwd --dtype=fp16 --b=1 --s=8192 --d=128 --h=16 --h_k=2;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=fwd --dtype=fp16 --b=1 --s=8192 --d=128 --h=26 --h_k=2;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=fwd --dtype=fp16 --b=1 --s=8192 --d=128 --h=8 --h_k=1;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=fwd --dtype=fp16 --b=1 --s=8192 --d=128 --h=13 --h_k=1;

### Backward ###

for prec in "fp16" "bf16" ; do
for hdim in 32 64 128 ; do
nhead=$((2048 / $hdim))     # follow fav2 setup
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=bwd --dtype=$prec --b=32 --h=$nhead --h_k=$nhead --d=$hdim --s=512;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=bwd --dtype=$prec --b=16 --h=$nhead --h_k=$nhead --d=$hdim --s=1024;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=bwd --dtype=$prec --b=8 --h=$nhead --h_k=$nhead --d=$hdim --s=2048;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=bwd --dtype=$prec --b=4 --h=$nhead --h_k=$nhead --d=$hdim --s=4096;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=bwd --dtype=$prec --b=2 --h=$nhead --h_k=$nhead --d=$hdim --s=8192;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=bwd --dtype=$prec --b=1 --h=$nhead --h_k=$nhead --d=$hdim --s=16384;
done
done

FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=bwd --dtype=fp16 --b=1 --s=8192 --d=128 --h=16 --h_k=16;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=bwd --dtype=fp16 --b=1 --s=8192 --d=128 --h=32 --h_k=32;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=bwd --dtype=fp16 --b=1 --s=8192 --d=128 --h=32 --h_k=4;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=bwd --dtype=fp16 --b=1 --s=8192 --d=128 --h=52 --h_k=4;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=bwd --dtype=fp16 --b=1 --s=8192 --d=128 --h=16 --h_k=2;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=bwd --dtype=fp16 --b=1 --s=8192 --d=128 --h=26 --h_k=2;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=bwd --dtype=fp16 --b=1 --s=8192 --d=128 --h=8 --h_k=1;
FLASH_ATTENTION_TRITON_AMD_ENABLE=$enable_triton python3 benchmark_flash_attention_new.py --mode=bwd --dtype=fp16 --b=1 --s=8192 --d=128 --h=13 --h_k=1;

done
