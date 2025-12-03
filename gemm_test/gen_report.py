import argparse
import csv
import openpyxl
import os
import pandas as pd
import re
import subprocess
from openpyxl import load_workbook
from openpyxl.styles import Alignment
from openpyxl.utils.dataframe import dataframe_to_rows
from statistics import geometric_mean

# Set up argparse
def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("-type", choices=["i8", "fp8", "fp16", "bf16"], default="i8", help="Select data type, default is i8")
    parser.add_argument("combination", nargs="?", default="combination.csv", help="Path to the CSV file, default is combination.csv")
    parser.add_argument("-flip", action="store_true", help="Reverse the order of values, default is False")
    parser.add_argument("report", nargs="?", default="report.xlsx", help="Path to the output report file, default is report.xlsx")
    return parser.parse_args()

def create_new_report(file_path):
    if os.path.exists(file_path):
        return
    # Create a new Excel workbook
    workbook = openpyxl.Workbook()
    workbook.save(file_path)

def execute_shell_command(command):
    for command in commands:
        print(f"Executing: {command}")
        subprocess.run(command, shell=True)

def create_flip_combination(combination, flip_combination):
    if os.path.exists(flip_combination):
        return
    # Read the original combinations
    with open(combination, newline='') as csvfile:
        reader = csv.reader(csvfile)
        rows = list(reader)  # Read all rows
    # Swap the first two values of each row except the header
    with open(flip_combination, "w", newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(rows[0])  # Write the header row
        for row in rows[1:]:
            if len(row) >= 2 and int(row[0]) == 1:
                row[0], row[1] = row[1], row[0]
            writer.writerow(row)

def gen_csv_report(data, sub_dir):
    report_file_path = sub_dir + "/report.csv"

    # Delete the existing file if it exists
    if os.path.exists(report_file_path):
        os.remove(report_file_path)

    with open(report_file_path, "w", newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['m', 'n', 'k', 'tflops', 'latency'])
        for d in data:
            writer.writerow(d)

def extract_and_store_gemm_hipblaslt_mnk(log_file_path, excel_file_path, worksheet_name, sub_dir):
    with open(log_file_path, 'r') as file:
        lines = file.readlines()

    data = []
    for i in range(0, len(lines)):
        line_mnk = lines[i].strip()
        if '|' not in line_mnk:
            continue
        # print(line_mnk)
        if not line_mnk:
            continue  
        m, n, k = map(int, line_mnk.split('|'))
        # print(line_mnk)
        
        line_gflops_latency = lines[i + 1].strip()
        if not line_gflops_latency:
            continue 
        info_arr = line_gflops_latency.split(',')
        gflops = float(info_arr[-3])
        tflops = round(gflops / 1000, 3)
        latency = float(info_arr[-1])

        data.append([m, n, k, tflops, latency])

    gen_csv_report(data, sub_dir)

    df = pd.DataFrame(data, columns=['m', 'n', 'k', 'Tflops', 'latency (us)'])

    with pd.ExcelWriter(excel_file_path, engine='openpyxl', mode='a') as writer:
        if worksheet_name in writer.book.sheetnames:
            del writer.book[worksheet_name]
            writer.book.save(excel_file_path)
        df.to_excel(writer, sheet_name=worksheet_name, index=False)

def main():
    args = parse_args()
    print(args.type, flush=True)
    print(args.combination, flush=True)
    print(args.flip, flush=True)
    print(args.report, flush=True)

    # Step 1: Create the output report xlsx
    report_dir = "report"
    if not os.path.exists(report_dir):
        os.makedirs(report_dir)
    report_path = report_dir + "/" + args.report
    create_new_report(report_path)

    # Step 2: Check the flip flag
    combination_path = args.combination
    flip_combination = args.combination.replace(".csv", "_flip.csv")
    if args.flip:
        create_flip_combination(args.combination, flip_combination)
        combination_path = flip_combination

    # Step 3: Execute shell command
    shell_script = "./run_cmd.sh"
    suffix = args.type
    if args.flip:
        suffix = suffix + "_flip"
    output_log = "test_" + suffix + ".log"
    command = " ".join([shell_script, args.type, combination_path, ">", output_log])
    print(f"Executing: {command}", flush=True)
    subprocess.run(command, shell=True)

    # Step 4: Analyze the output log and save the report
    sub_dir = report_dir + "/" + suffix
    if not os.path.exists(sub_dir):
        os.makedirs(sub_dir)
    worksheet = "gemm_" + suffix;
    extract_and_store_gemm_hipblaslt_mnk(output_log, report_path, worksheet, sub_dir)

if __name__ == "__main__":
    main()
