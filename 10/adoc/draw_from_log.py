import re
from datetime import datetime
import matplotlib.pyplot as plt



log_pattern = r"^(\d{4}/\d{2}/\d{2}-\d{2}:\d{2}:\d{2}).*?ops and \(([\d.]+),[\d.]+\) ops/second"   #获取瞬时吞吐量
#log_pattern = r"^(\d{4}/\d{2}/\d{2}-\d{2}:\d{2}:\d{2}).*?\(\d+,\d+\) ops and \([\d.]+,([\d.]+)\) ops/second"

timestamps = []
throughputs = []

# 读取日志文件
try:
    with open("adoc.log", "r") as f:
        for line_num, line in enumerate(f, 1):
            match = re.search(log_pattern, line)
            if match:
                ts_str, avg_throughput = match.groups()
                dt = datetime.strptime(ts_str, "%Y/%m/%d-%H:%M:%S")
                timestamps.append(dt)
                throughputs.append(float(avg_throughput)/1000)
                print(f"Matched line {line_num}: {ts_str}, Tput={avg_throughput}Ops/s")
            else:
                print(f"Unmatched line {line_num}: {line.strip()}")
except FileNotFoundError:
    print("Error: Log file 'your_log.txt' not found.")
    exit(1)

# 检查数据是否有效
if not timestamps:
    print("No valid data parsed. Check regex pattern and log format.")
    exit(1)

# 计算相对时间（秒）
start_time = timestamps[0]
elapsed_sec = [(t - start_time).total_seconds() for t in timestamps]

# 绘图（保持原图风格）
plt.figure(figsize=(12, 6))
plt.plot(elapsed_sec, throughputs, color="#1f77b4", linewidth=2)
plt.title("Normal", fontsize=14, pad=20)
plt.xlabel("Elapsed Time (Sec)", fontsize=12)
plt.ylabel("System Throughput (kOps/Sec)", fontsize=12)
plt.grid(True, linestyle="--", alpha=0.7)
plt.xlim(0, 3600)
plt.ylim(0, 200)
plt.tight_layout()
plt.savefig("throughput_plot_1h_adoc.png", dpi=300)
plt.show()