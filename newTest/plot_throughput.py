'''
import re
import sys
import matplotlib.pyplot as plt
from collections import defaultdict

def parse_log(filename):
    # 使用 defaultdict 存储每秒钟的所有线程 ops/sec 累计值
    time_to_ops = defaultdict(float)

    with open(filename, 'r') as f:
        for line in f:
            # 匹配包含时间戳、线程号和 ops/sec 的行
            if 'thread' in line and 'ops and' in line:
                # 匹配时间戳
                timestamp_match = re.search(r'(\d{4}/\d{2}/\d{2}-\d{2}:\d{2}):\d{2}', line)
                if not timestamp_match:
                    continue
                time_minute = timestamp_match.group(1)

                # 匹配 ops/sec 数值（取最后一个）
                ops_match = re.findall(r'(\d+\.\d+),? ops/second', line)
                if not ops_match:
                    continue
                ops = float(ops_match[0])  # 使用每行的最后一个 ops/sec

                # 获取时间戳秒，用于 x 轴（相对秒）
                timestamp_sec_match = re.search(r'(\d{4}/\d{2}/\d{2}-\d{2}:\d{2}:\d{2})', line)
                if not timestamp_sec_match:
                    continue
                full_timestamp = timestamp_sec_match.group(1)

                # 抽取 HH:MM:SS → 秒数
                h, m, s = map(int, full_timestamp.split('-')[-1].split(':'))
                total_seconds = h * 3600 + m * 60 + s

                # 累计该秒所有线程的 ops/sec
                time_to_ops[total_seconds] += ops

    # 按时间排序并转换为 list
    sorted_items = sorted(time_to_ops.items())
    if not sorted_items:
        print("未提取到任何吞吐量数据。")
        return [], []

    start_time = sorted_items[0][0]
    x = [t - start_time for t, _ in sorted_items]
    y = [ops / 1000.0 for _, ops in sorted_items]  # 转换为 kOps/sec

    return x, y

def plot_throughput(x, y, title, outfile):
    plt.figure(figsize=(14, 6))
    plt.plot(x, y, linewidth=2)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.xlabel('Elapsed Time (Sec)', fontsize=12)
    plt.ylabel('System Throughput (kOps/Sec)', fontsize=12)
    plt.title(title, fontsize=14)
    plt.ylim(bottom=0)
    plt.savefig(outfile, bbox_inches='tight')
    print(f'图已保存为 {outfile}')

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python plot_throughput.py <log_file>")
        sys.exit(1)

    log_file = sys.argv[1]
    title = f"{log_file.split('.')[0]} Write Throughput"
    outfile = "throughput_plot.png"

    x, y = parse_log(log_file)
    if x and y:
        plot_throughput(x, y, title, outfile)
'''
import re
from datetime import datetime
import matplotlib.pyplot as plt

log_pattern = r"^(\d{4}/\d{2}/\d{2}-\d{2}:\d{2}:\d{2}).*?ops and \(([\d.]+),[\d.]+\) ops/second"
#log_pattern = r"^(\d{4}/\d{2}/\d{2}-\d{2}:\d{2}:\d{2}).*?\(\d+,\d+\) ops and \([\d.]+,([\d.]+)\) ops/second"

timestamps = []
throughputs = []

# 读取日志文件
try:
    with open("log_15MBs.txt", "r") as f:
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
plt.title("PM @ 5MB/s Write Throughput", fontsize=14, pad=20)
plt.xlabel("Elapsed Time (Sec)", fontsize=12)
plt.ylabel("System Throughput (kOps/Sec)", fontsize=12)
plt.grid(True, linestyle="--", alpha=0.7)
plt.xlim(0, 600)
plt.ylim(0, 200)
plt.tight_layout()
plt.savefig("15mbs.png", dpi=300)
plt.show()