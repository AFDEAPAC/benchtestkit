from __future__ import annotations

from benchmarks._collective import parse_collective

_SAMPLE = """\
#BTK np=2 size=134217728
# nThread 1 nGpus 1 minBytes 134217728 maxBytes 134217728
#       size         count      type    redop    root     time   algbw   busbw  #wrong     time   algbw   busbw  #wrong
   134217728      33554432     float      sum      -1    150.2   893.6   893.6       0    148.0   906.9   906.9       0
#BTK np=4 size=536870912
   536870912     134217728     float      sum      -1    600.1   894.6   1341.9      0    590.0   910.0   1365.0      0
"""


def test_parse_collective_keys_by_np_and_size() -> None:
    records = parse_collective(_SAMPLE, "run1", "allreduce")
    busbw = [r for r in records if r.metric == "out_of_place_busbw"]
    assert {(r.params["np"], r.params["size"]) for r in busbw} == {
        (2, 134217728),
        (4, 536870912),
    }


def test_parse_collective_extracts_correct_columns() -> None:
    records = parse_collective(_SAMPLE, "run1", "allreduce")
    point = {
        r.metric: r.value
        for r in records
        if r.params == {"np": 2, "size": 134217728}
    }
    assert point["out_of_place_busbw"] == 893.6
    assert point["out_of_place_algbw"] == 893.6
    assert point["in_place_busbw"] == 906.9


def test_parse_collective_benchmark_name_stamped() -> None:
    records = parse_collective(_SAMPLE, "run1", "alltoall")
    assert all(r.benchmark == "alltoall" for r in records)
    assert records[0].unit == "GB/s"


def test_parse_collective_ignores_rows_without_marker() -> None:
    text = "   134217728  33554432 float sum -1 1 2 3 0 4 5 6 0"
    assert parse_collective(text, "run1", "allreduce") == []


def test_parse_collective_accepts_na_wrong_column() -> None:
    # alltoall_perf reports "N/A" in the #wrong columns.
    text = (
        "#BTK np=2 size=134217728\n"
        "   134217728   33554432   half   none   -1   "
        "1460.9   91.88   45.94   0   1461.6   91.83   45.92   N/A\n"
    )
    records = parse_collective(text, "run1", "alltoall")
    busbw = next(r for r in records if r.metric == "out_of_place_busbw")
    assert busbw.value == 45.94
    assert busbw.params == {"np": 2, "size": 134217728}
