import re
import csv

# 输入文件路径
log_file = "latency.log"   # 替换为你的 RocksDB 日志文件名

# 输出文件
output_file = "latency.csv"

# 正则：精准匹配类似 "(15000,30000) ops and (14268.1,14613.1) ops/second in (1.051298,2.052952)"
pattern = re.compile(
    r"thread 0: \((\d+),\d+\) ops and \([\d.]+,[\d.]+\) ops/second in \(([\d.]+),[\d.]+\) seconds"
)

results = []

with open(log_file, "r") as f:
    for line in f:
        match = pattern.search(line)
        if match:
            ops = int(match.group(1))
            duration = float(match.group(2))
            latency = duration / ops
            results.append([latency])

# 写入 CSV
with open(output_file, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Latency_Seconds_per_Op"])
    writer.writerows(results)

print(f"已提取 {len(results)} 条记录，写入 {output_file}")
