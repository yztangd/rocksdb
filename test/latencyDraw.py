import matplotlib.pyplot as plt

# 数据集 A
cdf_data_A = [
    (2, 0.0002),
    (3, 0.00836),
    (4, 0.08494),
    (6, 0.50508),
    (10, 0.85590),
    (15, 0.93313),
    (22, 0.95228),
    (34, 0.95659),
    (51, 0.95948),
    (76, 0.96157),
    (110, 0.96237),
    (170, 0.96278),
    (250, 0.96290),
    (380, 0.96294),
    (580, 0.96295),
    (870, 0.96295),
    (1300, 0.98787),
    (1900, 0.98838),
    (2900, 0.99999),
    (14000, 1.00000),
]

# 数据集 B
cdf_data_B = [
    (51, 0.00001),
    (76, 0.00030),
    (110, 0.00135),
    (170, 0.00658),
    (250, 0.01615),
    (380, 0.04576),
    (580, 0.53560),
    (870, 0.95730),
    (1300, 0.99717),
    (1900, 0.99932),
    (2900, 0.99972),
    (4400, 0.99986),
    (6600, 0.99993),
    (9900, 0.99999),
    (14000, 1.00000),
]

x_A, y_A = zip(*cdf_data_A)
x_B, y_B = zip(*cdf_data_B)

plt.figure(figsize=(10, 6))
plt.plot(x_A, y_A, marker='.', linestyle='-', color='blue', label='Dataset A')
plt.plot(x_B, y_B, marker='.', linestyle='-', color='orange', label='Dataset B')

plt.xscale('log')  # 对数横轴
plt.xlabel("Write Latency (μs)")
plt.ylabel("Cumulative Distribution Function (CDF)")
plt.title("RocksDB Write Latency - CDF Comparison")
plt.grid(True, which="both", ls="--")
plt.legend()
plt.tight_layout()
plt.savefig("latency3.png", dpi=300)
plt.show()