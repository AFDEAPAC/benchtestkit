#!/usr/bin/env bash

# Run the run.sh script and capture its output
if [ ! -f TransferBench/build/TransferBench ]; then
    echo "Error: TransferBench binary not found!"
    exit 1
fi

chmod +x TransferBench/build/TransferBench
output=$(bash run.sh)

if [ -f pcie_bandwidth_report.xlsx ]; then
    echo "Removing existing pcie_bandwidth_report.xlsx"
    rm pcie_bandwidth_report.xlsx
fi

# Pass the output to Python for parsing and generating the Excel file
python3 - <<EOF
import re
import pandas as pd

# Raw output from run.sh
output = """$output"""

# Regular expressions to extract the required bandwidth values
pattern_h2d = r"\|\s+([0-9.]+)\s+GB/s \(sum\)"  # Matches h2d bandwidth
pattern_d2h = r"\|\s+([0-9.]+)\s+GB/s \(sum\)"  # Matches d2h bandwidth

# Extract bandwidth values
h2d_bandwidths = re.findall(pattern_h2d, output)[:8]  # First 8 matches for h2d

# For d2h, we assume the last 8 matches are for d2h bandwidths.
d2h_bandwidths = re.findall(pattern_d2h, output)[8:16]

# Ensure we have 8 rows of data
if len(h2d_bandwidths) == 8 and len(d2h_bandwidths) == 8:
    rows = []
    for device_id, (h2d, d2h) in enumerate(zip(h2d_bandwidths, d2h_bandwidths)):
        rows.append({
            "Device id": device_id,
            "h2d bandwidth (GB/s)": float(h2d),
            "d2h bandwidth (GB/s)": float(d2h)
        })

    # Create a DataFrame
    df = pd.DataFrame(rows)

    # Save to an Excel file
    output_file = "pcie_bandwidth_report.xlsx"
    with pd.ExcelWriter(output_file) as writer:
        df.to_excel(writer, index=False, sheet_name="pcie_bw")

    print(f"Report saved to {output_file}")
else:
    print("Error: Unexpected output format or missing data.")
EOF

python3 gen_report.py
