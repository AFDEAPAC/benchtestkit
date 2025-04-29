import openpyxl
import os
import csv

file_path = "rccl_allreduce_nchannel.xlsx"
workbook = openpyxl.load_workbook(file_path)
sheet_name = "allreduce"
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
    writer.writerow([
        "min_nchannels",
        "np",
        "size",
        "count",
        "type",
        "redop",
        "root",
        "out_of_place_runtime",
        "out_of_place_algbw",
        "out_of_place_busbw",
        "out_of_place_#wrong",
        "in_place_runtime",
        "in_place_algbw",
        "in_place_busbw",
        "in_place_#wrong"
    ])
    for row_index, row in enumerate(sheet.iter_rows(values_only=True), start=1):
        if row_index == 1 or row_index == 2:
            continue
        writer.writerow(row)
