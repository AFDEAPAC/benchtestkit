import openpyxl
import os
import csv

file_path = "benchmark_flash_attention.xlsx"
workbook = openpyxl.load_workbook(file_path)
sheet_name = "fa"
if sheet_name in workbook.sheetnames:
    sheet = workbook[sheet_name]
else:
    print(f"Sheet '{sheet_name}' not found in the workbook.")
    exit()

report_dir = "report"
if not os.path.exists(report_dir):
    os.makedirs(report_dir)

report_file_path = report_dir + "/report.csv"
if os.path.exists(report_file_path):
    os.remove(report_file_path)

with open(report_file_path, "w", newline='') as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(["batch_size", "seq_len", "head_dim", "q_head", "kv_head", "runtime", "tflops_per_s"])
    for row_index, row in enumerate(sheet.iter_rows(values_only=True), start=1):
        if row_index == 1:
            continue
        # Assuming the Excel has columns: bs_seq, head_dim, q_head, kv_head, runtime, tflops_per_s
        # We need to split bs_seq into batch_size and seq_len
        writer.writerow(row)
