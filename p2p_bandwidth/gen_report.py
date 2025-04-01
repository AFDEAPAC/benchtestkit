import openpyxl
import os
import csv

file_path = "p2p_bandwidth_report.xlsx"
workbook = openpyxl.load_workbook(file_path)
sheet_name = "p2p_bw"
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
        "from_device_id",
        "to_device_id",
        "unidirectional_p2p_bw_disable",
        "bidirectional_p2p_bw_disable",
        "unidirectional_p2p_bw_enable",
        "bidirectional_p2p_bw_enable"
    ])
    for row_index, row in enumerate(sheet.iter_rows(values_only=True), start=1):
        if row_index == 1:
            continue
        writer.writerow(row)
