#!/usr/bin/env bash
set -euo pipefail

echo "Starting reproducible SystemC + Spike simulation"

mkdir -p /app/results

# The benchmark expects array.dat in its working directory
cd /app/benchmarks/mess

# The logger writes to results/ relative to the working directory
mkdir -p results
rm -f results/cache_misses.csv

/app/spike_systemc \
    --isa=rv64gc \
    --dc=32:2:64 \
    /opt/riscv-pk-install/riscv64-linux-gnu/bin/pk \
    ./ptr_chase_rv64


cp results/cache_misses.csv /app/results/cache_misses.csv

cd /app

python3 scripts/plot_histogram.py \
    results/cache_misses.csv \
    --output results/inter_miss_histogram.png

echo "Simulation and plotting complete."
