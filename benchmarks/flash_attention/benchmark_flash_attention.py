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

    # Extended test combinations
    # Format: (batch_size, seq_len, nhead_q, nhead_kv, head_dim)
    test_configs = [
        # batch_size=1, seq_len=1024
        (1, 1024, 16, 1, 128),
        (1, 1024, 16, 2, 128),
        (1, 1024, 32, 2, 128),
        (1, 1024, 64, 4, 128),
        (1, 1024, 64, 8, 128),
        (1, 1024, 128, 8, 128),
        # batch_size=1, seq_len=2048
        (1, 2048, 16, 1, 128),
        (1, 2048, 16, 2, 128),
        (1, 2048, 32, 2, 128),
        (1, 2048, 64, 4, 128),
        (1, 2048, 64, 8, 128),
        (1, 2048, 128, 8, 128),
        # batch_size=1, seq_len=8192
        (1, 8192, 16, 1, 128),
        (1, 8192, 16, 2, 128),
        (1, 8192, 32, 2, 128),
        (1, 8192, 64, 4, 128),
        (1, 8192, 64, 8, 128),
        (1, 8192, 128, 8, 128),
        # batch_size=4, seq_len=1024
        (4, 1024, 16, 1, 128),
        (4, 1024, 16, 2, 128),
        (4, 1024, 32, 2, 128),
        (4, 1024, 64, 4, 128),
        (4, 1024, 64, 8, 128),
        (4, 1024, 128, 8, 128),
        # batch_size=4, seq_len=2048
        (4, 2048, 16, 1, 128),
        (4, 2048, 16, 2, 128),
        (4, 2048, 32, 2, 128),
        (4, 2048, 64, 4, 128),
        (4, 2048, 64, 8, 128),
        (4, 2048, 128, 8, 128),
        # batch_size=4, seq_len=8192
        (4, 8192, 16, 1, 128),
        (4, 8192, 16, 2, 128),
        (4, 8192, 32, 2, 128),
        (4, 8192, 64, 4, 128),
        (4, 8192, 64, 8, 128),
        (4, 8192, 128, 8, 128),
        # batch_size=8, seq_len=1024
        (8, 1024, 16, 1, 128),
        (8, 1024, 16, 2, 128),
        (8, 1024, 32, 2, 128),
        (8, 1024, 64, 4, 128),
        (8, 1024, 64, 8, 128),
        (8, 1024, 128, 8, 128),
        # batch_size=8, seq_len=2048
        (8, 2048, 16, 1, 128),
        (8, 2048, 16, 2, 128),
        (8, 2048, 32, 2, 128),
        (8, 2048, 64, 4, 128),
        (8, 2048, 64, 8, 128),
        (8, 2048, 128, 8, 128),
        # batch_size=8, seq_len=8192
        (8, 8192, 16, 1, 128),
        (8, 8192, 16, 2, 128),
        (8, 8192, 32, 2, 128),
        (8, 8192, 64, 4, 128),
        (8, 8192, 64, 8, 128),
        (8, 8192, 128, 8, 128),
    ]

    causal = True
    dropout_p = 0.0

    print(f"Total test configurations: {len(test_configs)}")
    print("=" * 80)

    for batch_size, seqlen, nheads_q, nheads_k, headdim in test_configs:
        benchmark(batch_size, seqlen, headdim, nheads_q, nheads_k, dropout_p, causal, device, dtype, repeats)
