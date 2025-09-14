import re
import os
import pandas as pd
import subprocess

os.system("rm -f p2p_bandwidth_report.xlsx")

# Helper function to execute command and capture output
def run_command(command):
    try:
        result = subprocess.run(command, shell=True, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"Error executing command: {e.stderr}")
        return ""

# Helper function to extract specific indices of bandwidth values from output
def extract_specific_bandwidths(output, indices):
    values = []
    # Extract all values within square brackets []
    matches = re.findall(r"\[(\d+\.\d+|\d+)\]", output)
    for index in indices:
        if index - 1 < len(matches):
            values.append(float(matches[index - 1]))
    return values

# Define the indices for each bandwidth type
unidirectional_disable_indices = [4, 5, 6, 7, 8, 9, 10, 13, 15, 16, 17, 18, 19, 20,
                                  23, 24, 26, 27, 28, 29, 30, 33, 34, 35, 37, 38, 39, 40,
                                  43, 44, 45, 46, 48, 49, 50, 53, 54, 55, 56, 57, 59, 60,
                                  63, 64, 65, 66, 67, 68, 70, 73, 74, 75, 76, 77, 78, 79]

unidirectional_enable_indices = [84, 85, 86, 87, 88, 89, 90, 93, 95, 96, 97, 98, 99, 100,
                                 103, 104, 106, 107, 108, 109, 110, 113, 114, 115, 117, 118, 119, 120,
                                 123, 124, 125, 126, 128, 129, 130, 133, 134, 135, 136, 137, 139, 140,
                                 143, 144, 145, 146, 147, 148, 150, 153, 154, 155, 156, 157, 158, 159]

bidirectional_disable_indices = unidirectional_disable_indices
bidirectional_enable_indices = unidirectional_enable_indices

# Run the unidirectional test
unidirectional_output = run_command("./p2pBandwidthLatencyTest/p2pBandwidthLatencyTest")
print("Unidirectional Output:\n", unidirectional_output)

# Extract unidirectional data
unidirectional_p2p_bw_disable = extract_specific_bandwidths(unidirectional_output, unidirectional_disable_indices)
unidirectional_p2p_bw_enable = extract_specific_bandwidths(unidirectional_output, unidirectional_enable_indices)

print("Unidirectional P2P BW Disable:", len(unidirectional_p2p_bw_disable), unidirectional_p2p_bw_disable)
print("Unidirectional P2P BW Enable:", len(unidirectional_p2p_bw_enable), unidirectional_p2p_bw_enable)

# Run the bidirectional test
bidirectional_output = run_command("./p2pBandwidthLatencyTest/p2pBandwidthLatencyTest --bi")
print("Bidirectional Output:\n", bidirectional_output)

# Extract bidirectional data
bidirectional_p2p_bw_disable = extract_specific_bandwidths(bidirectional_output, bidirectional_disable_indices)
bidirectional_p2p_bw_enable = extract_specific_bandwidths(bidirectional_output, bidirectional_enable_indices)

print("Bidirectional P2P BW Disable:", len(bidirectional_p2p_bw_disable), bidirectional_p2p_bw_disable)
print("Bidirectional P2P BW Enable:", len(bidirectional_p2p_bw_enable), bidirectional_p2p_bw_enable)

# Create the Device id (From) and Device id (To) columns
device_ids = []
for from_id in range(8):
    for to_id in range(8):
        if from_id != to_id:
            device_ids.append((from_id, to_id))

# Combine all data into a DataFrame
if len(device_ids) == len(unidirectional_p2p_bw_disable) == len(unidirectional_p2p_bw_enable) == len(bidirectional_p2p_bw_disable) == len(bidirectional_p2p_bw_enable):
    data = []
    for idx, (from_id, to_id) in enumerate(device_ids):
        data.append({
            "Device id (From)": from_id,
            "Device id (To)": to_id,
            "unidirectional p2p (bw disable)": unidirectional_p2p_bw_disable[idx],
            "bidirectional p2p (bw disable)": bidirectional_p2p_bw_disable[idx],
            "unidirectional p2p (bw enable)": unidirectional_p2p_bw_enable[idx],
            "bidirectional p2p (bw enable)": bidirectional_p2p_bw_enable[idx],
        })

    df = pd.DataFrame(data)

    # Save to an Excel file
    output_file = "p2p_bandwidth_report.xlsx"
    with pd.ExcelWriter(output_file) as writer:
        df.to_excel(writer, index=False, sheet_name="p2p_bw")

    print(f"Report saved to {output_file}")
else:
    print("Error: Mismatched data lengths. Ensure test outputs are complete.")
    print(f"Expected: {len(device_ids)} rows, but got:")
    print(f"Unidirectional Disable: {len(unidirectional_p2p_bw_disable)}")
    print(f"Unidirectional Enable: {len(unidirectional_p2p_bw_enable)}")
    print(f"Bidirectional Disable: {len(bidirectional_p2p_bw_disable)}")
    print(f"Bidirectional Enable: {len(bidirectional_p2p_bw_enable)}")

