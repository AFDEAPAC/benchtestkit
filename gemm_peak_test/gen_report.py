import subprocess
import openpyxl
from openpyxl import load_workbook
from statistics import geometric_mean
from openpyxl.styles import Alignment
from openpyxl.utils.dataframe import dataframe_to_rows
import pandas as pd
import os
import re
import csv

report_dir = "report"
output_report = report_dir + "/gemm_peak_test.xlsx"
csv_report = report_dir + "/report.csv"

commands = [
    "bash gemm_peak_test.sh > gemm_peak_test.log",
]

def create_new_workbook(file_path):
    # Delete the existing file if it exists
    if os.path.exists(file_path):
        os.remove(file_path)

    # Create a new Excel workbook
    workbook = openpyxl.Workbook()
    workbook.save(file_path)

def execute_shell_commands(commands):
    for command in commands:
        print(f"Executing: {command}")
        subprocess.run(command, shell=True)

def gen_csv_report(data, report_file_path):
    # Delete the existing file if it exists
    if os.path.exists(report_file_path):
        os.remove(report_file_path)

    with open(report_file_path, "w", newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['datatype', 'tflops', 'latency'])
        for d in data:
            writer.writerow(d)

def extract_and_store_gemm_hipblaslt_mnk(log_file_path, excel_file_path, worksheet_name):
    with open(log_file_path, 'r') as file:
        lines = file.readlines()

    data = []
    for line in lines:
        line = line.strip()
        if line in ['fp16', 'bf16','fp64', 'fp8', 'fp32', 'tf32', 'int8']:
            current_datatype = line
        else:
            info_arr = line.split(',')
            if current_datatype in ['fp16', 'bf16','fp64']:
                gflops = float(info_arr[-2])
                latency = float(info_arr[-1])
            else:
                gflops = float(info_arr[-3])
                latency = float(info_arr[-1])
            # tflops = round(gflops / 1000, 3)
            data.append([current_datatype, gflops, latency])
    df = pd.DataFrame(data, columns=['datatype', 'Tflops', 'latency (us)'])

    gen_csv_report(data, csv_report)

    with pd.ExcelWriter(excel_file_path, engine='openpyxl', mode='a') as writer:
        if worksheet_name not in writer.book.sheetnames:
            df.to_excel(writer, sheet_name=worksheet_name, index=False)
        else:
            startrow = writer.book[worksheet_name].max_row
            df.to_excel(writer, sheet_name=worksheet_name, index=False, startrow=startrow + 1, header=False)

if not os.path.exists(report_dir):
    os.makedirs(report_dir)

# Call the function to create a new workbook with the specified file path
create_new_workbook(output_report)

# Call the function to execute the shell commands
execute_shell_commands(commands)

print("analysis and save log... ")

extract_and_store_gemm_hipblaslt_mnk("gemm_peak_test.log", output_report, "gemm_peak")

print("anlysis end")
