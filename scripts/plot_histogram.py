
#!/usr/bin/env python3

import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

parser = argparse.ArgumentParser()
parser.add_argument("input", help="Cache-miss CSV file")
parser.add_argument(
    "--output",
    default="results/inter_miss_histogram.png"
)
args = parser.parse_args()

timestamps = []

with open(args.input, newline="") as file:
    reader = csv.DictReader(file)
    for row in reader:
        timestamps.append(int(row["time_ns"]))

timestamps = np.asarray(timestamps, dtype=np.int64)

if len(timestamps) < 2:
    raise ValueError("At least two cache misses are required")

intervals = np.diff(timestamps)

if np.any(intervals < 0):
    raise ValueError("Cache-miss timestamps are not ordered")

output = Path(args.output)
output.parent.mkdir(parents=True, exist_ok=True)

plt.figure(figsize=(10, 6))
plt.hist(
    intervals,
    bins=np.arange(0, 505, 5),
    edgecolor="black",
    linewidth=0.3
)
plt.xlabel("Inter-cache-miss time (ns)")
plt.ylabel("Frequency")
plt.title(
    "Inter-Cache-Miss Time Distribution (0–500 ns)\n"
    "Spike + SystemC, 1 GHz, 4 KiB D-Cache"
)
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.xlim(0, 500)
plt.savefig(output, dpi=200)
plt.close()

print(f"Cache misses: {len(timestamps):,}")
print(f"Inter-miss intervals: {len(intervals):,}")
print(f"Mean interval: {np.mean(intervals):.2f} ns")
print(f"Median interval: {np.median(intervals):.2f} ns")
print(f"Minimum interval: {np.min(intervals)} ns")
print(f"Maximum interval: {np.max(intervals)} ns")
print(f"Histogram saved to: {output}")
