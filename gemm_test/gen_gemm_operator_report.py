import subprocess
import openpyxl
from openpyxl import load_workbook
from statistics import geometric_mean
from openpyxl.styles import Alignment
from openpyxl.utils.dataframe import dataframe_to_rows
import pandas as pd
import os
import re


output_report = "benchTest_gemm.xlsx"

commands = [
    "./gemm_operator_test/gemm_operator.sh > gemm_operator.log"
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

def extract_and_store_gemm_operator(log_file_path, excel_file_path, worksheet_name): 
    # Read the contents of gemm_bench.log and store them in the output variable
    with open(log_file_path, "r") as log_file:
        output = log_file.readlines()

    # Split the output into lines
    lines = [line.strip() for line in output]

    # Extract the last three numbers from the output
    data = [float(num) for num in lines[-71:]]

    # Load the existing Excel workbook
    workbook = openpyxl.load_workbook("./gemm_operator_test/mi_ai_sw_perf_size.xlsx")

    # Select the appropriate sheet
    sheet = workbook.active

    data = [float(num) for num in lines[-71:]]

    # Write the data to the specified range (H2 to H28)
    for row, value in enumerate(data, start=2):
        sheet.cell(row=row, column=8, value=value)  # Column H corresponds to column index 8

    # Save the modified workbook
    workbook.save("./gemm_operator_test/mi_ai_sw_perf_size.xlsx")

    # Load the Excel file with data_only=True to get calculated values
    wb = load_workbook('./gemm_operator_test/mi_ai_sw_perf_size.xlsx', data_only=True)

    # Select the current worksheet
    worksheet = wb.active

    values = [worksheet[cell].value for cell in ['H2', 'H3', 'H4', 'H5', 'H6']]


    # Filter out None values
    values = [value for value in values if value is not None]

    # Calculate the geometric mean
    geomean_h = geometric_mean(values)
    print("geomean_h (latency) = ", geomean_h)

    # Calculate values in cells E2 to E28 based on the formula
    for row_num in range(2, 73):
        cell_e = f'E{row_num}'
        cell_b = f'B{row_num}'
        cell_c = f'C{row_num}'
        cell_d = f'D{row_num}'
        
        # Get the values from cells B, C, and D
        value_b = worksheet[cell_b].value
        value_c = worksheet[cell_c].value
        value_d = worksheet[cell_d].value
        
        # Calculate the value for cell E
        value_e = 2 * value_b * value_c * value_d / 1000000000000
        
        # Update the value in cell E
        worksheet[cell_e] = value_e

    # Calculate values in cells K2 to K28 based on the formula
    for row_num in range(2, 73):
        cell_k = f'K{row_num}'
        cell_e = f'E{row_num}'
        cell_h = f'H{row_num}'
        
        # Get the values from cells E and H
        value_e = worksheet[cell_e].value
        value_h = worksheet[cell_h].value
        
        # Calculate the value for cell K
        value_k = value_e / (value_h / 1000000)
        
        # Update the value in cell K
        worksheet[cell_k] = value_k

    # Extract the values from cells K14 to K19 and K23 to K28
    values_k_range1 = [worksheet[f'K{i}'].value for i in range(7, 16)]
    values_k_range2 = [worksheet[f'K{i}'].value for i in range(16, 40)]
    values = values_k_range1 + values_k_range2

    # Calculate the geometric mean
    geomean_k = geometric_mean(values)
    print("geomean_k (compute) = ", geomean_k)

    # Loop through rows 2 to 28 and calculate the values for column F
    for row in range(2, 73):
        # Get the values from columns B, C, and D for the current row
        b_value = worksheet[f'B{row}'].value
        c_value = worksheet[f'C{row}'].value
        d_value = worksheet[f'D{row}'].value

        # Calculate the value for column F using the provided formula
        f_value = 2 * (b_value * c_value + c_value * d_value + d_value * b_value) / 1000000000

        # Assign the calculated value to column F for the current row
        worksheet[f'F{row}'] = f_value

    # Loop through rows 2 to 28 and calculate the values for column N
    for row in range(2, 73):
        # Get the values from columns F and H for the current row
        f_value = worksheet[f'F{row}'].value
        h_value = worksheet[f'H{row}'].value

        # Calculate the value for column N using the provided formula
        n_value = f_value / (h_value / 1000000)

        # Assign the calculated value to column N for the current row
        worksheet[f'N{row}'] = n_value

    values_n_range1 = [worksheet[f'N{i}'].value for i in range(40, 44)]
    values_n_range2 = [worksheet[f'N{i}'].value for i in range(44, 50)]
    values_n_range3 = [worksheet[f'N{i}'].value for i in range(50, 73)]
    values = values_n_range1 + values_n_range2 + values_n_range3

    # Calculate the geometric mean
    geomean_n = geometric_mean(values)
    print("geomean_n (BW) = ", geomean_n)

    # Check if the Excel file exists
    if not os.path.exists(excel_file_path):
        raise FileNotFoundError(f"The Excel file '{excel_file_path}' does not exist.")

    # Load the Excel workbook
    workbook = openpyxl.load_workbook(excel_file_path)

    # Check if the worksheet 'GEMM_OPERATOR' exists, create it if not
    if worksheet_name not in workbook.sheetnames:
        workbook.create_sheet(title=worksheet_name)
    worksheet = workbook[worksheet_name]

    # Add column headers 'Compute', 'Latency', 'Bandwidth' if not already present
    if not worksheet['A1'].value:
        worksheet['A1'] = 'Compute (TF)'
    if not worksheet['B1'].value:
        worksheet['B1'] = 'Latency (us)'
    if not worksheet['C1'].value:
        worksheet['C1'] = 'Bandwidth (GB/sec)'

    # Get the values of N, F, K (assuming these are already defined)
    A = geomean_k
    B = geomean_h
    C = geomean_n

    # Add the values of N, F, K to the next row in the respective columns
    next_row = worksheet.max_row + 1
    worksheet[f'A{next_row}'] = A
    worksheet[f'B{next_row}'] = B
    worksheet[f'C{next_row}'] = C

    # Save the updated workbook
    workbook.save(excel_file_path)

# Call the function to create a new workbook with the specified file path
# create_new_workbook(output_report)

# Call the function to execute the shell commands
execute_shell_commands(commands)

print("analysis and save log... ")

extract_and_store_gemm_operator("gemm_operator.log", output_report, "FP16_GEMM_OPERATOR")

