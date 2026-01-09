
#!/bin/bash

rm -f benchmark_flash_attention.xlsx

# Run the benchmark script and capture the output with preserved newlines
output=$(python3 benchmark_flash_attention.py)

# Print the raw output for debugging
echo -e "Raw output:\n$output"

# Pass the output to Python and handle multi-line parsing
python3 - <<EOF
import re
import pandas as pd

# Raw output from benchmark_flash_attention.py
output = """$output"""

# Ensure newlines are preserved in the output
lines = output.strip().split("\\n")

# Regular expression to extract required fields
pattern = r"^### Flash2 fwd, b:(\d+), h:(\d+)/(\d+), s:(\d+)/(\d+) d:(\d+)/(\d+), causal:True, ([0-9.]+) ms, ([0-9.]+) TFLOPs/s,"

# Extract data
rows = []
for line in lines:
    match = re.match(pattern, line)
    if match:
        batch_size, q_head, kv_head, bs_seq, _, head_dim, _, runtime, tflops = match.groups()
        rows.append({
            "BS": batch_size,
            "Seq": bs_seq,
            "HeadDim": head_dim,
            "Q_Head": q_head,
            "KV_Head": kv_head,
            "runtime(ms)": f"{float(runtime):.3f}",
            "TFLOPs/s": float(tflops)
        })

# Create a DataFrame and save to Excel
if rows:
    df = pd.DataFrame(rows)
    output_file = "benchmark_flash_attention.xlsx"
    with pd.ExcelWriter(output_file) as writer:
        df.to_excel(writer, index=False, sheet_name="fa")
    print(f"Report saved to {output_file}")
else:
    print("No valid data found in output.")
EOF

# Generate regression report
python3 gen_report.py
