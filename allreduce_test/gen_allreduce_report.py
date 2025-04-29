import os
import re
import openpyxl
from openpyxl.styles import Alignment
 
# Initialize the workbook and worksheet
wb = openpyxl.Workbook()
ws = wb.create_sheet(title="allreduce")
wb.remove(wb.active)

# Merge cells and set alignment for headers
ws.merge_cells('H1:K1')
ws['H1'] = "out-of-place"
ws['H1'].alignment = Alignment(horizontal='center', vertical='center')
 
ws.merge_cells('L1:O1')
ws['L1'] = "in-place"
ws['L1'].alignment = Alignment(horizontal='center', vertical='center')
 
# Append headers
ws.append([
    "MIN_NCHANNELS", "np", "size (B)", "count (elements)", "type", "redop",
    "root", "time (us)", "algbw (GB/s)", "busbw (GB/s)", "#wrong",
    "time (us)", "algbw (GB/s)", "busbw (GB/s)", "#wrong"
])
 
log_dir = "./allreduce_nchannels_log"
log_files = [f for f in os.listdir(log_dir) if f.endswith(".log")]
log_files.sort(key=lambda x: (int(re.findall(r'\d+', x)[1]), int(re.findall(r'\d+', x)[2])))
 
# Regular expression to match the log lines
regex_pattern = (
    r"\s*(\d+)\s+"  # size (B)
    r"(\d+)\s+"  # count (elements)
    r"(\w+)\s+"  # type
    r"(\w+)\s+"  # redop
    r"(-?\d+)\s+"  # root
    r"(-?\d+(?:\.\d+)?)\s+"  # time (us) out-of-place
    r"(-?\d+(?:\.\d+)?)\s+"  # algbw (GB/s) out-of-place
    r"(-?\d+(?:\.\d+)?)\s+"  # busbw (GB/s) out-of-place
    r"(\d+)\s+"  # #wrong out-of-place
    r"(-?\d+(?:\.\d+)?)\s+"  # time (us) in-place
    r"(-?\d+(?:\.\d+)?)\s+"  # algbw (GB/s) in-place
    r"(-?\d+(?:\.\d+)?)\s+"  # busbw (GB/s) in-place
    r"(\d+)"  # #wrong in-place
)
 
for log_file in log_files:
    filename_parts = log_file.split("_")
    min_nchannels = filename_parts[2]
    np_value = filename_parts[3].split(".")[0]
 
    verify_match = False
    with open(os.path.join(log_dir, log_file), "r") as file:
        for line in file:
            match = re.match(regex_pattern, line)
            if match:
                data = match.groups()
                ws.append([
                    min_nchannels, np_value, data[0], data[1], data[2], data[3],
                    data[4], float(data[5]), float(data[6]), float(data[7]), int(data[8]),
                    float(data[9]), float(data[10]), float(data[11]), int(data[12])
                ])
                verify_match = True
    if not verify_match:
        print("not match file:", log_file)
 
wb.save("rccl_allreduce_nchannel.xlsx")
