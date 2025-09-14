#!/bin/bash

# Run the pa_config.sh script and capture its output
output=$(bash pa_config.sh)

if [ -f benchmark_paged_attention.xlsx ]; then
    echo "Removing existing benchmark_paged_attention.xlsx"
    rm benchmark_paged_attention.xlsx
fi

# Pass the output to Python for parsing and generating the Excel file
python3 - <<EOF
import re
import pandas as pd

# Raw output from pa_config.sh
output = """$output"""

# Regular expression to extract fields from the Namespace line and runtime
pattern = r"Namespace.*?batch_size=(\\d+), context_len=(\\d+), num_query_heads=(\\d+), num_kv_heads=(\\d+), head_size=(\\d+), block_size=(\\d+).*?Kernel running time: ([0-9.]+) us"

# Extract data into rows
rows = []
for match in re.finditer(pattern, output, re.DOTALL):
    batch_size, context_len, num_query_heads, num_kv_heads, head_size, block_size, runtime = match.groups()
    rows.append({
        "BlockSize": int(block_size),
        "BS": int(batch_size),
        "Q_Length": 1,
        "KV_Length": int(context_len),
        "HeadDim": int(head_size),
        "Q_Head": int(num_query_heads),
        "KV_Head": int(num_kv_heads),
        "runtime(us)": float(runtime)
    })

# Create a DataFrame and save to Excel
if rows:
    df = pd.DataFrame(rows)
    output_file = "benchmark_paged_attention.xlsx"
    with pd.ExcelWriter(output_file) as writer:
        df.to_excel(writer, index=False, sheet_name="pa")
    print(f"Report saved to {output_file}")
else:
    print("No valid data found in output.")
EOF

python3 gen_report.py
