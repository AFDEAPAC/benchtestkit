"""Paged-attention kernel latency workload (aiter or vLLM backend).

Times the decode-phase paged-attention kernel: a single query token per sequence
attends over a paged KV cache, run for a warmup phase then a timed phase, and the
mean per-iteration latency is printed as ``Kernel running time: X us``.

Two backends, selected with ``--backend``:

- ``aiter`` (default): calls ``aiter.paged_attention_rocm`` with KV caches from
  ``aiter.dist.utils.create_kv_caches_with_random``. This is the kernel the ROCm
  vLLM custom paged attention delegates to, and it avoids vLLM's version churn.
- ``vllm`` (opt-in): the original vLLM-based path. Requires a manual vLLM
  install; it is version-gated against vLLM's shifting internal API.

Imports for each backend are deferred into that backend's code path so the
default (aiter) backend works in an image without vLLM installed.
"""

import argparse
import random
import time

import torch

NUM_BLOCKS = 1024
# ROCm paged-attention partition size (matches aiter.paged_attention_rocm).
PARTITION_SIZE_ROCM = 256

_STR_DTYPE_TO_TORCH_DTYPE = {
    "half": torch.float16,
    "bfloat16": torch.bfloat16,
    "float": torch.float32,
}


def _make_kv_caches(
    num_blocks: int,
    block_size: int,
    num_kv_heads: int,
    head_size: int,
    dtype: "torch.dtype",
    device: str,
) -> "tuple[torch.Tensor, torch.Tensor]":
    """Build random paged key/value caches in aiter's expected layout.

    This mirrors ``aiter.dist.utils.create_kv_caches_with_random`` (key cache
    ``(num_blocks, num_kv_heads, head_size // x, block_size, x)``, value cache
    ``(num_blocks, num_kv_heads, head_size, block_size)``) but is inlined because
    that helper is broken in some aiter builds (it references an undefined
    ``current_platform``).
    """
    scale = head_size**-0.5
    x = 16 // torch.tensor([], dtype=dtype).element_size()
    key_cache = torch.empty(
        num_blocks,
        num_kv_heads,
        head_size // x,
        block_size,
        x,
        dtype=dtype,
        device=device,
    )
    key_cache.uniform_(-scale, scale)
    value_cache = torch.empty(
        num_blocks,
        num_kv_heads,
        head_size,
        block_size,
        dtype=dtype,
        device=device,
    )
    value_cache.uniform_(-scale, scale)
    return key_cache, value_cache


def _benchmark(run_once, do_profile: bool) -> None:
    """Run warmup + timed iterations and print the mean latency.

    The warmup phase runs before timing, so its first iteration absorbs aiter's
    one-time lazy JIT kernel compile (and any allocator/autotune warmup); the
    timed phase therefore measures only steady-state kernel latency.

    Args:
        run_once: Callable that launches the kernel once.
        do_profile: If set, time a single iteration instead of 100.
    """

    def run(num_iters: int) -> float:
        torch.cuda.synchronize()
        start = time.perf_counter()
        for _ in range(num_iters):
            run_once()
        torch.cuda.synchronize()
        return (time.perf_counter() - start) / num_iters

    # Warmup: triggers (and discards the cost of) the first-call JIT compile.
    print("Warming up...")
    run(500)
    # Timed: steady-state, post-warmup.
    latency = run(1 if do_profile else 100)
    print(f"Kernel running time: {latency * 1000000:.3f} us")


@torch.inference_mode()
def _main_aiter(args: argparse.Namespace, device: str = "cuda") -> None:
    """Benchmark aiter's ROCm paged-attention kernel."""
    import aiter

    random.seed(args.seed)
    torch.random.manual_seed(args.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed(args.seed)

    dtype = _STR_DTYPE_TO_TORCH_DTYPE[args.dtype]
    num_seqs = args.batch_size
    num_query_heads = args.num_query_heads
    num_kv_heads = args.num_kv_heads
    head_size = args.head_size
    block_size = args.block_size
    context_len = args.context_len
    scale = float(1.0 / (head_size**0.5))

    query = torch.empty(
        num_seqs, num_query_heads, head_size, dtype=dtype, device=device
    )
    query.uniform_(-scale, scale)

    context_lens = torch.full(
        (num_seqs,), context_len, dtype=torch.int, device=device
    )
    max_context_len = context_len
    max_num_blocks = (max_context_len + block_size - 1) // block_size
    block_tables = torch.randint(
        0, NUM_BLOCKS, (num_seqs, max_num_blocks), dtype=torch.int, device=device
    )

    key_cache, value_cache = _make_kv_caches(
        NUM_BLOCKS, block_size, num_kv_heads, head_size, dtype, device
    )

    output = torch.empty_like(query)
    num_partitions = (
        max_context_len + PARTITION_SIZE_ROCM - 1
    ) // PARTITION_SIZE_ROCM
    tmp_out = torch.empty(
        num_seqs,
        num_query_heads,
        num_partitions,
        head_size,
        dtype=output.dtype,
        device=device,
    )
    exp_sums = torch.empty(
        num_seqs,
        num_query_heads,
        num_partitions,
        dtype=torch.float32,
        device=device,
    )
    max_logits = torch.empty_like(exp_sums)

    def run_once() -> None:
        aiter.paged_attention_rocm(
            out=output,
            exp_sums=exp_sums,
            max_logits=max_logits,
            tmp_out=tmp_out,
            query=query,
            key_cache=key_cache,
            value_cache=value_cache,
            num_kv_heads=num_kv_heads,
            scale=scale,
            block_tables=block_tables,
            context_lens=context_lens,
            block_size=block_size,
            max_context_len=max_context_len,
            alibi_slopes=None,
            kv_cache_dtype=args.kv_cache_dtype,
            k_scale=None,
            v_scale=None,
            fp8_out_scale=None,
            partition_size=PARTITION_SIZE_ROCM,
            mtp=1,
            q_scale=None,
        )

    _benchmark(run_once, args.profile)


@torch.inference_mode()
def _main_vllm(args: argparse.Namespace, device: str = "cuda") -> None:
    """Benchmark vLLM's paged-attention kernel (opt-in; version-gated)."""
    try:
        import vllm
        from packaging.version import Version
    except ImportError as exc:  # pragma: no cover - environment dependent
        raise SystemExit(
            "vLLM backend selected but vLLM is not installed. Install the ROCm "
            "vLLM fork, or use --backend aiter (the default)."
        ) from exc

    try:
        vllm_version = Version(vllm.__version__)
    except Exception:  # noqa: BLE001 - version string can be malformed
        vllm_version = None

    if vllm_version and vllm_version >= Version("0.11.0"):
        from vllm import _custom_ops as ops
        from vllm._custom_ops import paged_attention_rocm as paged_attention_custom
        from vllm.utils.torch_utils import (
            STR_DTYPE_TO_TORCH_DTYPE,
            create_kv_caches_with_random,
        )
    elif vllm_version and vllm_version > Version("0.4.3"):
        from vllm import _custom_ops as ops
        from vllm._custom_ops import paged_attention_rocm as paged_attention_custom
        from vllm.utils import (
            STR_DTYPE_TO_TORCH_DTYPE,
            create_kv_caches_with_random,
        )
    else:
        from vllm._C import ops
        from vllm._custom_C import paged_attention_custom
        from vllm.utils import (
            STR_DTYPE_TO_TORCH_DTYPE,
            create_kv_caches_with_random,
        )

    random.seed(args.seed)
    torch.random.manual_seed(args.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed(args.seed)

    dtype = STR_DTYPE_TO_TORCH_DTYPE[args.dtype]
    num_seqs = args.batch_size
    num_query_heads = args.num_query_heads
    num_kv_heads = args.num_kv_heads
    head_size = args.head_size
    block_size = args.block_size
    context_len = args.context_len
    scale = float(1.0 / (head_size**0.5))

    query = torch.empty(
        num_seqs, num_query_heads, head_size, dtype=dtype, device=device
    )
    query.uniform_(-scale, scale)

    context_lens = torch.full(
        (num_seqs,), context_len, dtype=torch.int, device=device
    )
    max_context_len = context_len
    max_num_blocks = (max_context_len + block_size - 1) // block_size
    block_tables = torch.randint(
        0, NUM_BLOCKS, (num_seqs, max_num_blocks), dtype=torch.int, device=device
    )

    key_caches, value_caches = create_kv_caches_with_random(
        NUM_BLOCKS,
        block_size,
        1,
        num_kv_heads,
        head_size,
        args.kv_cache_dtype,
        dtype,
        device=device,
    )
    key_cache, value_cache = key_caches[0], value_caches[0]

    partition_size = 512 if not args.custom_paged_attn else PARTITION_SIZE_ROCM
    num_partitions = (max_context_len + partition_size - 1) // partition_size
    output = torch.empty_like(query)
    tmp_out = torch.empty(
        num_seqs,
        num_query_heads,
        num_partitions,
        head_size,
        dtype=output.dtype,
        device=device,
    )
    exp_sums = torch.empty(
        num_seqs,
        num_query_heads,
        num_partitions,
        dtype=torch.float32,
        device=device,
    )
    max_logits = torch.empty_like(exp_sums)
    k_scale = torch.tensor(1.0, dtype=torch.float, device=device)
    v_scale = torch.tensor(1.0, dtype=torch.float, device=device)

    def run_once() -> None:
        if args.custom_paged_attn:
            paged_attention_custom(
                output,
                exp_sums,
                max_logits,
                tmp_out,
                query,
                key_cache,
                value_cache,
                num_kv_heads,
                scale,
                block_tables,
                context_lens,
                None,
                block_size,
                max_context_len,
                None,
                args.kv_cache_dtype,
                k_scale,
                v_scale,
                None,
            )
        else:
            ops.paged_attention_v2(
                output,
                exp_sums,
                max_logits,
                tmp_out,
                query,
                key_cache,
                value_cache,
                num_kv_heads,
                scale,
                block_tables,
                context_lens,
                block_size,
                max_context_len,
                None,
                args.kv_cache_dtype,
                k_scale,
                v_scale,
            )

    _benchmark(run_once, args.profile)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Benchmark the paged attention kernel."
    )
    parser.add_argument(
        "--backend", type=str, choices=["aiter", "vllm"], default="aiter"
    )
    parser.add_argument(
        "--version", type=str, choices=["v1", "v2"], default="v2"
    )
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--context-len", type=int, default=4096)
    parser.add_argument("--num-query-heads", type=int, default=64)
    parser.add_argument("--num-kv-heads", type=int, default=8)
    parser.add_argument(
        "--head-size",
        type=int,
        choices=[64, 80, 96, 112, 128, 256],
        default=128,
    )
    parser.add_argument("--block-size", type=int, choices=[16, 32], default=16)
    parser.add_argument("--use-alibi", action="store_true")
    parser.add_argument(
        "--dtype",
        type=str,
        choices=["half", "bfloat16", "float"],
        default="half",
    )
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--profile", action="store_true")
    parser.add_argument(
        "--kv-cache-dtype",
        type=str,
        choices=["auto", "fp8"],
        default="auto",
    )
    parser.add_argument(
        "--custom-paged-attn",
        action="store_true",
        help="Use the custom (ROCm) paged attention kernel (vLLM backend).",
    )
    return parser


if __name__ == "__main__":
    args = _build_parser().parse_args()
    print(args)

    if args.num_query_heads % args.num_kv_heads != 0:
        raise ValueError("num_query_heads must be divisible by num_kv_heads")

    if args.backend == "aiter":
        _main_aiter(args)
    else:
        _main_vllm(args)
