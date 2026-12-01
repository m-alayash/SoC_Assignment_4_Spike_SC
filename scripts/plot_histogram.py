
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
    default="results/inter_miss_histogram.png",
    help="Full-range histogram output path"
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

full_output = Path(args.output)
full_output.parent.mkdir(parents=True, exist_ok=True)

zoom_output = full_output.with_name(
    "inter_miss_histogram_zoomed.png"
)

# Figure 1: Full distribution
plt.figure(figsize=(10, 6))
plt.hist(intervals, bins=100, edgecolor="black", linewidth=0.3)
plt.xlabel("Inter-cache-miss time (ns)")
plt.ylabel("Frequency")
plt.title(
    "Inter-Cache-Miss Time Distribution (Full Range)\n"
    "Spike + SystemC, 1 GHz, 4 KiB D-Cache"
)
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(full_output, dpi=200)
plt.close()

# Figure 2: Zoomed distribution
plt.figure(figsize=(10, 6))
plt.hist(
    intervals,
    bins=np.arange(0, 505, 5),
    edgecolor="black",
    linewidth=0.3
)
plt.xlim(0, 500)
plt.xlabel("Inter-cache-miss time (ns)")
plt.ylabel("Frequency")
plt.title(
    "Inter-Cache-Miss Time Distribution (0-500 ns)\n"
    "Spike + SystemC, 1 GHz, 4 KiB D-Cache"
)
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(zoom_output, dpi=200)
plt.close()

print(f"Cache misses: {len(timestamps):,}")
print(f"Inter-miss intervals: {len(intervals):,}")
print(f"Mean interval: {np.mean(intervals):.2f} ns")
print(f"Median interval: {np.median(intervals):.2f} ns")
print(f"Minimum interval: {np.min(intervals)} ns")
print(f"Maximum interval: {np.max(intervals)} ns")
print(f"Full histogram: {full_output}")
print(f"Zoomed histogram: {zoom_output}")
