import math
import torch
import torch.nn as nn
import torch.nn.functional as F

from flash_attn.utils.benchmark import benchmark_fwd_bwd
from flash_attn import flash_attn_kvpacked_func

def flops(batch, seqlen, headdim, nheads, causal, mode="fwd"):
    assert mode in ["fwd", "bwd", "fwd_bwd"]
    f = 4 * batch * seqlen ** 2 * nheads * headdim // (2 if causal else 1)
    return f if mode == "fwd" else (2.5 * f if mode == "bwd" else 3.5 * f)

def efficiency(flop, time):
    return (flop / time / 10 ** 12) if not math.isnan(time) else 0.0

def time_fwd_bwd(func, *args, **kwargs):
    time_f, time_b = benchmark_fwd_bwd(func, *args, **kwargs)
    return time_f[1].mean, time_b[1].mean

def benchmark(batch_size, seqlen, headdim, nheads_q, nheads_k, dropout_p, causal, device, dtype, repeats=30):
    q = torch.randn(batch_size, seqlen, nheads_q, headdim, device=device, dtype=dtype, requires_grad=True)
    kv = torch.randn(batch_size, seqlen, 2, nheads_k, headdim, device=device, dtype=dtype, requires_grad=True)
    f, _ = time_fwd_bwd(flash_attn_kvpacked_func, q, kv, dropout_p, causal=causal, repeats=repeats, verbose=False)
    speed_f = efficiency(flops(batch_size, seqlen, headdim, nheads_q, causal, mode="fwd"), f)
    print(f"### Flash2 fwd, b:{batch_size}, h:{nheads_q}/{nheads_k}, s:{seqlen}/{seqlen} d:{headdim}/{headdim}, causal:{causal}", end='')
    print(f", {f * 1e3} ms, {speed_f:.2f} TFLOPs/s, ")

if __name__ == "__main__":

    repeats = 30

    device = 'cuda'
    dtype = torch.float16

    bs_seqlen_vals = [(1, 8192)]
    causal_vals = [True]
    headdim_vals = [128]
    dim = 2048
    dropout_p = 0.0
    nheads_vals = [(16, 16), (32, 32), (32, 4), (52, 4), (16, 2), (26, 2), (8, 1), (13, 1)]

    methods = (["Flash2"])

    causal = causal_vals[0]
    for nheads_q, nheads_k in nheads_vals:
        for headdim in headdim_vals:
            for batch_size, seqlen in bs_seqlen_vals:
                benchmark(batch_size, seqlen, headdim, nheads_q, nheads_k, dropout_p, causal, device, dtype, repeats)