# Install the newest triton version with
# pip install "git+https://github.com/openai/triton.git#egg=triton&subdirectory=python"
import argparse
import csv
import math
import os
import pickle
import torch
import torch.nn as nn
import torch.nn.functional as F

from einops import rearrange, repeat
from flash_attn.utils.benchmark import benchmark_all, benchmark_forward, benchmark_backward
from flash_attn.utils.benchmark import benchmark_fwd_bwd, benchmark_combined

try:
    from flash_attn import flash_attn_qkvpacked_func, flash_attn_kvpacked_func
except:
    print("flash_attn_func import error")
    flash_attn_qkvpacked_func = None
    flash_attn_kvpacked_func = None

try:
    from triton.ops.flash_attention import attention as attention_triton
except ImportError:
    print("attention_triton import error")
    attention_triton = None

try:
    import xformers.ops as xops
except ImportError:
    print("xops import error")
    xops = None

USE_TRITON_ROCM = os.getenv("FLASH_ATTENTION_TRITON_AMD_ENABLE", "FALSE") == "TRUE"
if USE_TRITON_ROCM:
    kernel = "Triton"
    print("Enable Triton")
else:
    kernel = "Torch"
    print("Disable Triton")

def flops(batch, seqlen, headdim, nheads, causal, mode="fwd"):
    assert mode in ["fwd", "bwd", "fwd_bwd"]
    f = 4 * batch * seqlen ** 2 * nheads * headdim // (2 if causal else 1)
    return f if mode == "fwd" else (2.5 * f if mode == "bwd" else 3.5 * f)

def efficiency(flop, time):
    return (flop / time / 10 ** 12) if not math.isnan(time) else 0.0

def time_fwd_bwd(func, *args, **kwargs):
    time_f, time_b = benchmark_fwd_bwd(func, *args, **kwargs)
    return time_f[1].mean, time_b[1].mean

def parse_args():
    parser = argparse.ArgumentParser(description="lash attention parameters")

    parser.add_argument("--b", type=int, default=1, help="Batch size (default: 1)")
    parser.add_argument("--s", type=int, default=8192, help="Sequence length (default: 8192)")

    parser.add_argument("--causal", action="store_true", help="Use causal attention (default: True)")
    parser.add_argument("--no-causal", dest="causal", action="store_false", help="Disable causal attention")
    parser.set_defaults(causal=True)

    parser.add_argument("--repeat", type=int, default=30, help="Number of repeats (default: 30)")
    parser.add_argument("--d", type=int, default=128, help="Head dimension (default: 128)")
    parser.add_argument("--h", type=int, default=8, help="Number of query heads (default: 8)")
    parser.add_argument("--h_k", type=int, default=8, help="Number of key/value heads (default: 8)")

    parser.add_argument("--mode", type=str, default="fwd", choices=["fwd", "bwd"], help="Mode: 'fwd' or 'bwd' (default: fwd)")
    parser.add_argument("--dtype", type=str, default="fp16", help="Data type (default: fp16)")

    return parser.parse_args()

def get_torch_dtype(dtype_str):
    if dtype_str == "fp16":
        return torch.float16
    elif dtype_str == "bf16":
        return torch.bfloat16
    else:
        raise ValueError(f"Unsupported dtype: {dtype_str}")

def write_to_csv(args, time, speed):
    report_dir = "report"
    if not os.path.exists(report_dir):
        os.makedirs(report_dir)

    report_file_path = report_dir + "/report.csv"
    file_exists = os.path.isfile(report_file_path)

    # bs_seq,head_dim,q_head,kv_head,runtime,tflops_per_s
    with open(report_file_path, "a", newline="") as csvfile:
        fieldnames = ["mode",
                      "kernel",
                      "dtype",
                      "batch_size",
                      "seq_len",
                      "head_dim",
                      "q_head",
                      "kv_head",
                      "runtime",
                      "tflops_per_s"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()  # create and write header if file doesn't exist
        writer.writerow({"mode": args.mode,
                         "kernel": kernel,
                         "dtype": args.dtype,
                         "batch_size": args.b,
                         "seq_len": args.s,
                         "head_dim": args.d,
                         "q_head": args.h,
                         "kv_head": args.h_k,
                         "runtime": round(time, 3),
                         "tflops_per_s": round(speed, 3)})

if __name__ == "__main__":
    args = parse_args()

    batch_size = args.b
    causal = args.causal
    device = 'cuda'
    dim = 2048
    dropout_p = 0.0
    dtype = get_torch_dtype(args.dtype)
    headdim = args.d
    method = "Flash2"
    nheads_q = args.h
    nheads_k = args.h_k
    repeats = args.repeat
    seqlen = args.s
    
    config = (causal, headdim, batch_size, seqlen)
    nheads = dim // headdim
    # qkv = torch.randn(batch_size, seqlen, 3, nheads, headdim, device=device, dtype=dtype,
    #                   requires_grad=True)
    q = torch.randn(batch_size, seqlen, nheads_q, headdim, device=device, dtype=dtype, requires_grad=True)
    kv = torch.randn(batch_size, seqlen, 2, nheads_k, headdim, device=device, dtype=dtype, requires_grad=True)

    f, b = time_fwd_bwd(
        flash_attn_kvpacked_func, q, kv, dropout_p, causal=causal, repeats=repeats, verbose=False
    )

    time_f = {}
    time_b = {}
    time_f_b = {}
    speed_f = {}
    speed_b = {}
    speed_f_b = {}

    time_f[config, "Flash2"] = f
    time_b[config, "Flash2"] = b

    if args.mode == "fwd":
        speed_f[config, method] = efficiency(
            flops(batch_size, seqlen, headdim, nheads_q, causal, mode="fwd"),
            time_f[config, method]
        )
        time = time_f[config, method] * 1e3
        speed = speed_f[config, method]
    elif args.mode == "bwd":
        speed_b[config, method] = efficiency(
            flops(batch_size, seqlen, headdim, nheads_q, causal, mode="bwd"),
            time_b[config, method]
        )
        time = time_b[config, method] * 1e3
        speed = speed_b[config, method]
    else:
        raise ValueError(f"Unsupported mode: {args.mode}")

    print(f"### Flash2 {args.mode}, b:{batch_size}, h:{nheads_q}/{nheads_k}, s:{seqlen}/{seqlen} d:{headdim}/{headdim}, causal:{causal}, {time:.3f} ms, {speed:.3f} TFLOPs/s")

    write_to_csv(args, time, speed)



# repeats = 30
# device = 'cuda'
# dtype = torch.float16

# bs_seqlen_vals = [(1, 8192)]
# causal_vals = [True]
# headdim_vals = [128]
# dim = 2048
# dropout_p = 0.0
# nheads_vals = [(16, 16), (32, 32), (32, 4), (52, 4), (16, 2), (26, 2), (8, 1), (13, 1)]

# # methods = (["Flash2", "Pytorch"]
# #            + (["Triton"] if attention_triton is not None else [])
# #            + (["xformers.c"] if xops is not None else [])
# #            + (["xformers.f"] if xops is not None else []))
# methods = (["Flash2"])

# time_f = {}
# time_b = {}
# time_f_b = {}
# speed_f = {}
# speed_b = {}
# speed_f_b = {}
# # for causal in causal_vals:
# causal = causal_vals[0]
# for nheads_q, nheads_k in nheads_vals:
#     for headdim in headdim_vals:
#         for batch_size, seqlen in bs_seqlen_vals:

#             config = (causal, headdim, batch_size, seqlen)
#             nheads = dim // headdim
#             # qkv = torch.randn(batch_size, seqlen, 3, nheads, headdim, device=device, dtype=dtype,
#             #                  requires_grad=True)
#             q = torch.randn(batch_size, seqlen, nheads_q, headdim, device=device, dtype=dtype, requires_grad=True)
#             kv = torch.randn(batch_size, seqlen, 2, nheads_k, headdim, device=device, dtype=dtype, requires_grad=True)

#             f, b = time_fwd_bwd(
#                 flash_attn_kvpacked_func, q, kv, dropout_p, causal=causal, repeats=repeats, verbose=False
#             )
#             time_f[config, "Flash2"] = f
#             time_b[config, "Flash2"] = b

#             # print(f"### causal={causal}, headdim={headdim}, batch_size={batch_size}, seqlen={seqlen} nheads:{nheads_q}/{nheads_k} ", end='')
#             # print(
#             #     f"### Flash2 fwd, b:{batch_size}, h:{nheads_q}/{nheads_k}, s:{seqlen}/{seqlen} d:{headdim}/{headdim}, causal:{causal}",
#             #     end='')
#             print(
#                 f"### Flash2 bwd, b:{batch_size}, h:{nheads_q}/{nheads_k}, s:{seqlen}/{seqlen} d:{headdim}/{headdim}, causal:{causal}",
#                 end='')
#             for method in methods:
#                 # time_f_b[config, method] = time_f[config, method] + time_b[config, method]
#                 # speed_f[config, method] = efficiency(
#                 #     flops(batch_size, seqlen, headdim, nheads_q, causal, mode="fwd"),
#                 #     time_f[config, method]
#                 # )

#                 """
#                 batch_size = 1
#                 seq_len = 8192
#                 headdim = 128
#                 nheads = 2048 / headdim
#                 time_f, time_b = benchmark_fwd_bwd(func, *args, **kwargs)
#                 time = time_f[1].mean
#                 flop = 4 * batch_size * seq_len**2 * nheads * headdim // 2
#                 (flop / time / 10 ** 12) if not math.isnan(time) else 0.0
#                 """

#                 # nheads = 2048 / headdim
#                 speed_b[config, method] = efficiency(
#                     flops(batch_size, seqlen, headdim, nheads_q, causal, mode="bwd"),
#                     time_b[config, method]
#                 )
#                 # speed_f_b[config, method] = efficiency(
#                 #     flops(batch_size, seqlen, headdim, nheads, causal, mode="fwd_bwd"),
#                 #     time_f_b[config, method]
#                 # )
#                 print(
#                     f", {time_b[config, method] * 1e3} ms, {speed_b[config, method]:.2f} TFLOPs/s, "
#                     # f"bwd: {speed_b[config, method]:.2f} TFLOPs/s, "
#                     # f"fwd + bwd: {speed_f_b[config, method]:.2f} TFLOPs/s"
#                 )