import os
import csv
import sys

def collect_baseline_csv():
    report_files = []
    current_dir = os.getcwd()

    for root, _, files in os.walk(current_dir):
        for file in files:
            if file == "baseline.csv":
                full_path = os.path.join(root, file)
                report_files.append(full_path)

    return report_files

def compare_report_with_baseline(baselines):
    error_msgs = []
    for baseline in baselines:
        report = baseline.replace("baseline", "report")
        if not os.path.exists(report):
            error_msgs.append(f"Report '{report}' does not exist.")
            continue

        with open(report, newline='') as csvfile:
            reader = csv.reader(csvfile)
            report_rows = list(reader)

        with open(baseline, newline='') as csvfile:
            reader = csv.reader(csvfile)
            baseline_rows = list(reader)

        out_of_place_busbw_idx = 9
        tolerance = 0.95
        for row_index, baseline_row in enumerate(baseline_rows):
            report_row = report_rows[row_index]
            if row_index == 0 or len(baseline_row) <= out_of_place_busbw_idx:
                continue

            # TODO: re-design regression formula
            if float(report_row[out_of_place_busbw_idx]) < float(baseline_row[out_of_place_busbw_idx]) * tolerance:
                error_msgs.append("_".join(baseline_row[:out_of_place_busbw_idx]))
            # if float(report_row[out_of_place_busbw_idx]) != float(baseline_row[out_of_place_busbw_idx]):
            #     error_msgs.append("_".join(baseline_row[:out_of_place_busbw_idx]))

    if error_msgs:
        return 1, error_msgs
    else:
        return 0, []


# Example usage
if __name__ == "__main__":
    baselines = collect_baseline_csv()
    exit_code, error_msg = compare_report_with_baseline(baselines)
    if exit_code == 0:
        sys.exit(0)
    else:
        sys.exit(error_msg)
