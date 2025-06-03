#!/usr/bin/env python3

import argparse
import csv
import os

def parse_log_to_csv(log_file, report_file):
    with open(log_file, "r") as log:
        lines = log.readlines()

    # Find the index of the line that contains "Function" and "Average"
    data_idx = 0
    for data_idx in range(len(lines)):
        if "Function" in lines[data_idx] and "Average" in lines[data_idx]:
            break

    data_idx += 1  # Skip the header line
    data_lines = lines[data_idx:]
    csv_data = []
    for line in data_lines:
        columns = list(filter(None, line.strip().split()))
        if len(columns) == 5:
            csv_data.append(columns)

    with open(report_file, "w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["func", "bw", "min", "max", "avg"])
        writer.writerows(csv_data)

def main():
    parser = argparse.ArgumentParser(description="Parse log file and generate CSV report.")
    parser.add_argument("-i", "--log_file", required=True, help="Path to the input log file.")
    parser.add_argument("-o", "--output", required=True, help="Full path to the output CSV file.")

    args = parser.parse_args()

    # Extract directory and check if it exists
    output_dir = os.path.dirname(os.path.abspath(args.output))
    if not os.path.exists(output_dir):
        print(f"Output directory '{output_dir}' does not exist. Creating it...")
        os.makedirs(output_dir)

    # Delete existing output file if it exists
    if os.path.exists(args.output):
        print(f"Output file '{args.output}' already exists. Deleting it...")
        os.remove(args.output)

    parse_log_to_csv(args.log_file, args.output)
    print(f"Log file '{args.log_file}' has been converted to CSV file '{args.output}'.")

if __name__ == "__main__":
    main()
