import subprocess
import openpyxl
from openpyxl import load_workbook
from statistics import mean, geometric_mean
from openpyxl.styles import Font
from openpyxl.styles import Alignment
from openpyxl.utils.dataframe import dataframe_to_rows
import pandas as pd
import os
import re


output_report = "benchTest_gemm.xlsx"

commands = [
    "./gemm_test/run_cmd_fp16.sh > hipblaslt_test_fp16.log",
    "./gemm_test/run_cmd_fp8.sh > hipblaslt_test_fp8.log",
    "./gemm_test/run_cmd_bf16.sh > hipblaslt_test_bf16.log",
    "./gemm_test/run_cmd_i8.sh > hipblaslt_test_int8.log"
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

def extract_and_store_gemm_hipblaslt_mnk(log_file_path, excel_file_path, worksheet_name):
    with open(log_file_path, 'r') as file:
        lines = file.readlines()

    data = []
    for i in range(0, len(lines)):
        line_mnk = lines[i].strip()
        if '|' not in line_mnk:
            continue
        print(line_mnk)
        if not line_mnk:
            continue  
        m, n, k = map(int, line_mnk.split('|'))
        print(line_mnk)
        
        line_gflops_latency = lines[i + 1].strip()
        if not line_gflops_latency:
            continue 
        gflops, latency = map(float, line_gflops_latency.split(','))

        data.append([m, n, k, gflops, latency])

    df = pd.DataFrame(data, columns=['m', 'n', 'k', 'Gflops', 'latency (us)'])

    with pd.ExcelWriter(excel_file_path, engine='openpyxl', mode='a') as writer:
        if worksheet_name not in writer.book.sheetnames:
            df.to_excel(writer, sheet_name=worksheet_name, index=False)
        else:
            startrow = writer.book[worksheet_name].max_row
            df.to_excel(writer, sheet_name=worksheet_name, index=False, startrow=startrow + 1, header=False)

def add_mean_info(file_name, sheet_name):
    workbook = openpyxl.load_workbook(file_name)

    sheet = workbook[sheet_name]

    bold_font = Font(bold=True)

    sheet['G1'] = 'compute bound average (Gflops)'
    sheet['G1'].font = bold_font

    sheet['H1'] = 'compute bound geometric_mean (Gflops)'
    sheet['H1'].font = bold_font

    values = [sheet[f'D{i}'].value for i in range(2, 35)]

    average = mean(values)
    geo_mean = geometric_mean(values)

    sheet['G2'] = average
    sheet['H2'] = geo_mean

    max_length_g = max(len(str(average)), len('compute bound average (Gflops)'))
    max_length_h = max(len(str(geo_mean)), len('compute bound geometric_mean (Gflops)'))

    sheet.column_dimensions['G'].width = max_length_g + 2
    sheet.column_dimensions['H'].width = max_length_h + 2

    workbook.save(file_name)

# Call the function to create a new workbook with the specified file path
create_new_workbook(output_report)

# Call the function to execute the shell commands
execute_shell_commands(commands)

print("analysis and save log... ")

extract_and_store_gemm_hipblaslt_mnk("hipblaslt_test_fp16.log", output_report, "gemm_fp16")
extract_and_store_gemm_hipblaslt_mnk("hipblaslt_test_fp8.log", output_report, "gemm_fp8")
extract_and_store_gemm_hipblaslt_mnk("hipblaslt_test_bf16.log", output_report, "gemm_bf16")
extract_and_store_gemm_hipblaslt_mnk("hipblaslt_test_int8.log", output_report, "gemm_int8")

add_mean_info(output_report, "gemm_fp16")
add_mean_info(output_report, "gemm_fp8")
add_mean_info(output_report, "gemm_bf16")
add_mean_info(output_report, "gemm_int8")

