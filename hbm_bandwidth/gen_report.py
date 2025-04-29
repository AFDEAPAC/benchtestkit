import os
import csv

def parse_log_to_csv(log_file, report_file):
    with open(log_file, "r") as log:
        lines = log.readlines()

    for data_idx in range(len(lines)):
        if "Function" in lines[data_idx] and "Average" in lines[data_idx]:
            break

    data_idx = data_idx + 1
    data_lines = lines[1:]
    csv_data = []
    for line in data_lines:
        columns = list(filter(None, line.strip().split()))
        if len(columns) == 5:
            csv_data.append(columns)

    with open(report_file, "w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["func", "bw", "min", "max", "avg"])
        writer.writerows(csv_data)

report_dir = "report"
if not os.path.exists(report_dir):
    os.makedirs(report_dir)

report_file_path = report_dir + "/report.csv"
if os.path.exists(report_file_path):
    os.remove(report_file_path)

log_file = "run_test.log"
parse_log_to_csv(log_file, report_file_path)

print(f"Log file '{log_file}' has been converted to CSV file '{report_file_path}'.")
