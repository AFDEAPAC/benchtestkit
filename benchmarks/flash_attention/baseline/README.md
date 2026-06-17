# flash_attention baseline: needs regeneration

No baseline ships for `flash_attention`. The legacy `fa/baseline/baseline.csv`
from the old harness did not match the current 78-point matrix or the report
schema (it used a single `bs_seq` column and paged-attention-style head pairs),
so it was not migrated.

To produce a baseline, run the benchmark on the target hardware and store the
tidy result CSV here as `baseline.csv`:

```
benchtestkit run flash_attention --regression none
cp runs/<run_id>/flash_attention/result.csv \
   benchmarks/flash_attention/baseline/baseline.csv
```

Until then, `benchtestkit run flash_attention --regression local` will report a
missing baseline rather than a false pass.
