import pandas as pd
import matplotlib.pyplot as plt


plt.rcParams['font.sans-serif'] = ['WenQuanYi Micro Hei', 'SimHei']  # 指定中文字体
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 读取 CSV 文件
df = pd.read_csv("report.csv")

# 取出横轴（时间）和纵轴（每秒吞吐量）
x = df["secs_elapsed"]
y = df["interval_qps"] / 1000.0  # 转换为 kOps/sec

# 开始绘图
plt.figure(figsize=(12, 6))
plt.plot(x, y, color="#1f77b4", linewidth=2)

# 美化图表（仿照论文风格）
plt.title("RocksDB写性能变化", fontsize=15)
#plt.xlabel("Elapsed Time (Sec)", fontsize=12)
plt.xlabel("运行时间(Sec)", fontsize=15)
plt.ylabel("系统吞吐量(kOps/Sec)", fontsize=15)
#plt.xlim(0,3600)
#plt.ylim(bottom=0)
plt.xlim(-x.max()*0.02, x.max()*1.02)
plt.ylim(-y.max()*0.02, y.max()*1.02)  # 下留2%空白，上留2%空间
plt.xticks([0,1000, 2000, 3000]) 
plt.yticks([40, 80, 120,160,200,240]) 
plt.tight_layout()

# 保存图像
plt.savefig("throughput_plot_1h_adoc_kops.png", dpi=300)
plt.show()
