# SystemC-Controlled Spike RISC-V Cache-Miss Analysis

**COE — SoC Assignment 4**  
**Repository:** `SoC_Assignment_4_Spike_SC`

A reproducible Docker-based experiment that integrates the **Spike RISC-V instruction-set simulator** with **SystemC**. A 1 GHz SystemC clock requests one Spike instruction step per rising edge, while Spike's data-cache model reports misses. A MESS-derived pointer-chasing workload generates memory traffic; Python produces a CSV log and two histograms of the time **between** consecutive cache misses.

> **Timing interpretation:** One requested Spike instruction step is assigned a 1 ns SystemC clock interval. This is **not** a cycle-accurate processor model, and inter-miss intervals are **not** individual cache-miss latencies.

## Requirements

- Git (to clone the repository)
- Docker Engine or Docker Desktop, configured for **Linux containers**
- Internet access for the initial image build
- Sufficient disk space and memory to compile Spike and the RISC-V toolchain dependencies

No host installation of Spike, SystemC, or a RISC-V compiler is required.

## Quick start

Clone the public repository:

```bash
git clone https://github.com/m-alayash/SoC_Assignment_4_Spike_SC.git
cd SoC_Assignment_4_Spike_SC
```

Build the image from the project root:

```bash
docker build -t soc-spike-systemc .
```

Run the complete simulation and plotting pipeline, writing results to the host's `results` directory:

**Windows PowerShell**

```powershell
docker run --rm --mount "type=bind,source=$((Get-Location).Path)/results,target=/app/results" soc-spike-systemc
```

**Linux / macOS (Bash)**

```bash
docker run --rm --mount "type=bind,source=$(pwd)/results,target=/app/results" soc-spike-systemc
```

The container executes `scripts/run.sh`, runs the RISC-V benchmark, logs data-cache misses, and generates both histograms. The run completes when the simulator exits and the script prints `Simulation and plotting complete.`

## Generated outputs

| File | Description |
|---|---|
| `results/cache_misses.csv` | One row per data-cache miss: `time_ns,address,access_type` |
| `results/inter_miss_histogram.png` | Full-range distribution of consecutive inter-miss intervals |
| `results/inter_miss_histogram_zoomed.png` | Zoomed distribution from 0 to 500 ns, using 5 ns bins |

The interval series is computed as `time_ns[i] - time_ns[i-1]`; a log with *N* misses therefore yields *N − 1* intervals.

## Architecture

```text
SystemC clock (1 GHz; 1 ns period)
             |
             v
SystemC bridge -> Spike sim_t::idle() -> step(1)
                          |
                          v
                RISC-V program under pk
                          |
                          v
               Spike MMU memory tracer
                          |
                          v
                4 KiB data-cache model
                          |
                    cache miss event
                          |
                          v
               SystemC timestamp callback
                          |
                          v
                 cache_misses.csv
                          |
                          v
                Python plotting script
                          |
                          v
               Full + zoomed histograms
```

The implementation preserves Spike's program loading and host-target interface (HTIF), and patches its instruction-stepping and cache-miss reporting paths. Cache-miss logging is invoked after Spike's cache-tag lookup determines a miss.

## Simulation configuration

| Parameter | Value |
|---|---|
| RISC-V ISA | RV64GC |
| SystemC clock | 1 GHz (1 ns period) |
| Data-cache sets | 32 |
| Associativity | 2-way |
| Cache block size | 64 bytes |
| Data-cache capacity | 4 KiB (`32 × 2 × 64`) |
| Pointer-chasing working set | 64 KiB (1,024 × 64 bytes) |
| Pointer-chasing iterations | 100 |
| Spike source commit | `7df94dc089650d157b48cfb2f6bf935166fc6124` |
| RISC-V Proxy Kernel source commit | `9c61d29846d8521d9487a57739330f9682d5b542` |
| MESS source revision used for adaptation | `bdf1beb8f7619e7bdff5b5a58f2dc78a6bd1830a` |

The benchmark is a **modified pointer-chasing component of MESS**, not the full original hardware benchmarking suite. Its original performance-counter dependencies were removed for Spike execution. The access-pattern input `benchmarks/mess/array.dat` is included in the repository.

## Verified results

Two independent Docker builds were tested: one on Linux Mint and one using Docker Desktop on Windows. Both built and completed the pipeline, but the independently built images produced slightly different cache-miss counts.

| Metric | Linux Mint Docker build | Windows Docker build |
|---|---:|---:|
| Cache misses | 142,035 | 145,018 |
| Inter-miss intervals | 142,034 | 145,017 |
| Mean inter-miss interval | 63.98 ns | 65.03 ns |
| Median inter-miss interval | 24 ns | 24 ns |
| Minimum interval | 1 ns | 1 ns |
| Maximum interval | 5,757 ns | 5,757 ns |

**Repeatability:** Two successive runs of each tested image generated byte-identical CSV logs, verified using SHA-256.

- Linux Mint image: `f598b1a654879d260a3b7745871117d0ea73b43d7b0e1f68cb499153a3800743`
- Windows-built image: `b01fa3f6fb96b1e8d2f3e270da7d38138c276cb22b2aefff90492ec3a7c2a3c9`

These hashes document the **tested images**, not a guarantee that every independent image rebuild will have the same hash. The cause of the cross-build count difference has not been isolated.

### Histograms

**Full range**

![Full-range inter-cache-miss histogram](results/inter_miss_histogram.png)

**0–500 ns detail**

![Zoomed inter-cache-miss histogram](results/inter_miss_histogram_zoomed.png)

## Validate a reproduction

After a run, check that the three output files exist and that the number of CSV data rows equals the reported total misses. For a SHA-256 check:

**PowerShell**

```powershell
(Get-FileHash .\results\cache_misses.csv -Algorithm SHA256).Hash
```

**Linux / macOS**

```bash
sha256sum results/cache_misses.csv
```

For a repeatability test, run the **same image** twice and compare the resulting hashes. This is a stronger claim than merely observing similar summary statistics; results from separately built images should be compared and reported separately.

## Repository layout

```text
SoC_Assignment_4_Spike_SC/
├── Dockerfile
├── .gitattributes
├── benchmarks/mess/
│   ├── ptr_chase_spike.cpp
│   ├── arraygen.c
│   ├── array.dat
│   └── LICENSE
├── patches/
│   ├── spike_systemc.patch
│   ├── spike_cache_logger.patch
│   └── spike_entrypoint.patch
├── src/
│   ├── main.cpp
│   ├── systemc_bridge.cpp
│   ├── systemc_bridge.h
│   └── cache_logger.cpp
├── scripts/
│   ├── run.sh
│   └── plot_histogram.py
└── results/
    ├── cache_misses.csv
    ├── inter_miss_histogram.png
    └── inter_miss_histogram_zoomed.png
```

## Limitations

- The 1 ns step interval is an assumed instruction-timing model; no realistic pipeline stalls or cache-miss penalties are modeled.
- Misses are logged across the **entire program execution**, including startup, runtime library activity, and file I/O, not exclusively the pointer-chasing loop.
- The two independently built Docker images were functionally reproducible and repeatable within each image, but **not numerically identical across builds**.
- The workload is an adaptation of MESS's pointer-chasing kernel rather than a reproduction of MESS's complete bandwidth–latency measurement methodology.

## Attribution

- **Spike RISC-V ISA Simulator:** [riscv-software-src/riscv-isa-sim](https://github.com/riscv-software-src/riscv-isa-sim)
- **RISC-V Proxy Kernel:** [riscv-software-src/riscv-pk](https://github.com/riscv-software-src/riscv-pk)
- **MESS benchmark:** Barcelona Supercomputing Center, [bsc-mem/Mess-benchmark](https://github.com/bsc-mem/Mess-benchmark). Adapted benchmark source retains its original copyright notice; see `benchmarks/mess/LICENSE`.
- **SystemC:** [Accellera SystemC](https://www.accellera.org/downloads/standards/systemc)

The accompanying reproduction report documents the methodology, simulation results, and verification procedure.
