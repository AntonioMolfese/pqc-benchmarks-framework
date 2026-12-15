# PQC Benchmarks Framework

**Experimental performance analysis of post-quantum cryptography**

[Italiano](README.md) | English

Master's thesis project in Computer Engineering (LM-32, Italian degree classification) — Antonio Molfese.

## Project overview

The development of quantum computers poses a challenge to the security of public-key cryptographic systems in use today. Post-quantum cryptography (PQC) studies algorithms designed to resist attacks involving quantum computers while running on conventional computers.

Adopting these algorithms raises a practical question: **how do they affect performance, memory usage and cryptographic data sizes compared with conventional technologies?**

PQC Benchmarks Framework was developed as part of my master's thesis to investigate this question through experimental measurements. It runs benchmarks on post-quantum and classical algorithms, collects results as CSV files, and generates comparative tables and plots.

The framework does not implement new cryptographic algorithms. It relies on implementations provided by [liboqs](https://github.com/open-quantum-safe/liboqs) and [OpenSSL](https://www.openssl.org/), focusing on measurement and comparative analysis.

## Research objectives

- Evaluate the computational cost of key cryptographic operations.
- Compare PQC algorithms with classical references such as RSA-PSS-3072 and X25519.
- Examine trade-offs between speed, memory usage, and the sizes of keys, signatures and ciphertexts.
- Automate experimental execution and result processing.

## Algorithms studied

The experimental matrix comprises **14 post-quantum configurations and 2 classical references**, grouped by cryptographic function.

| Function | Family | Configurations | Library |
| --- | --- | --- | --- |
| Digital signatures | ML-DSA (Dilithium) | 44, 65, 87 | liboqs |
| Digital signatures | Falcon | 512, 1024 | liboqs |
| Digital signatures | SPHINCS+ | SHA2-128s, 192s, 256s (`simple`) | liboqs |
| Classical digital signatures | RSA-PSS | 3072 bits | OpenSSL |
| Key encapsulation | ML-KEM (Kyber) | 512, 768, 1024 | liboqs |
| Key encapsulation | HQC | 128, 192, 256 | liboqs |
| Classical key agreement | X25519 | X25519 | OpenSSL |

**Digital signatures (SIG)** support data authenticity and integrity verification. **Key Encapsulation Mechanisms (KEMs)** establish a shared secret that can subsequently be used for symmetric cryptography.

X25519 is an elliptic-curve Diffie–Hellman key agreement mechanism, not a native KEM. It serves as a functional reference for comparison in this framework.

## Framework architecture

```mermaid
flowchart LR
    A[Experiment configuration] --> B[Bash runner]
    B --> C[bench_sig - C]
    B --> D[bench_kem - C]
    E[liboqs / OpenSSL] --> C
    E --> D
    C --> F[CSV results]
    D --> F
    F --> G[Python analysis]
    G --> H[Tables and plots]
```

The C code performs cryptographic operations and measures their execution time. A Bash script coordinates the experimental matrix, while Python uses pandas and Matplotlib to aggregate and visualize the data. CMake and Ninja manage the build.

### Metrics and methodology

| Metric | Meaning |
| --- | --- |
| Key generation | Time required to generate a key pair |
| Sign / Verify | Signature generation and verification time |
| Encaps / Decaps | Encapsulation and decapsulation time, or corresponding X25519 operations |
| Throughput | Operations per second, estimated from latency |
| Sizes | Keys, signatures, ciphertexts and shared secrets, in bytes |
| Overhead | Size proxy: public key + signature (`pk+sig`) or public key + ciphertext (`pk+ct`) |
| Peak RSS | Peak resident memory of the entire process |
| Slowdown | Measured time divided by the classical reference time |

The matrix specifies three repetitions by default, with iteration counts varying by family. Signature tests cover message sizes from 32 to 65,536 bytes (a subset for more expensive algorithms) and the `none` and `sha256` modes.

Each invocation records mean times and an estimate of the 95th percentile. The analysis computes medians of per-invocation statistics, not a global percentile over all samples. In `sha256` mode, the digest is computed before timed operations; for RSA-PSS, `none` instead includes internal SHA-256 hashing. Signing a digest supplied as a message to liboqs is not necessarily equivalent to a standardized pre-hash signature mode.

## Archived experimental results

The repository preserves CSV files, tables and plots from the academic work. The results illustrate different trade-offs: ML-KEM has low execution times in the measured environment; HQC has higher computational costs and sizes; ML-DSA and Falcon show different signature performance profiles from SPHINCS+, which has substantially higher signing times for the configurations considered.

For illustration, selected values from the [archived KEM table](data/tabella_KEM.csv):

| Configuration | Encaps. / equivalent operation (µs) | Decaps. / equivalent operation (µs) | `pk+ct` (B) |
| --- | ---: | ---: | ---: |
| X25519 | 98.62 | 49.68 | 64 |
| ML-KEM-768 | 22.27 | 26.00 | 2,272 |
| HQC-192 | 39,880.28 | 62,581.27 | 13,500 |

![Historical comparison of KEM and X25519 operation times, logarithmic scale](data/kem_times_ops_log.png)

![Historical signature operation times, 1,024-byte messages in sha256 mode, logarithmic scale](data/sig_times_ops_msg1024_sha256_log.png)

**Explore the results:** [KEM](data/tabella_KEM.csv) · [SIG — both hash modes](data/tabella_SIG_msg1024_tutti.csv) · [Original SIG CSV](data/results_sig.csv) · [Original KEM CSV](data/results_kem.csv) · [All plots](data/)

### Limitations and interpretation

These are microbenchmarks of operations performed by specific implementations, not measurements of complete protocols, network traffic or cryptographic security. Classical reference operations may include different setup costs and encodings. Results depend on hardware, compiler and libraries; some run identifiers in the historical CSV files are reused and do not uniquely identify independent campaigns. The published measurements are therefore descriptive and do not establish the universal superiority of any algorithm.

## Installation, configuration and execution

No build is needed for an initial review: all archived results are in [`data/`](data/).

> **Important:** run new experiments only in a separate working copy. The historical code appends rows to CSV files and rewrites tables in `data/`, even when `OUT_DIR` is set for plots. The procedure below preserves the original artifacts outside the experimental checkout.

### 1. Prerequisites

Git, a C/C++ toolchain, CMake, Ninja, OpenSSL and Python 3.10 or later are required. Python dependencies are listed in [`scripts/requirements.txt`](scripts/requirements.txt).

**Ubuntu**

```bash
sudo apt update
sudo apt install -y git cmake ninja-build gcc g++ libssl-dev python3 python3-venv util-linux
```

**macOS**

With [Homebrew](https://brew.sh/) installed, run:

```bash
xcode-select --install  # only if the Command Line Tools are missing
brew install git cmake ninja openssl@3 python
```

### 2. Prepare an experimental working copy

The following commands apply to both operating systems. The tag identifies the historical repository snapshot; the liboqs commit is the revision recorded in that repository.

```bash
WORK="$(mktemp -d)"
git clone https://github.com/AntonioMolfese/pqc-benchmarks-framework.git "$WORK/framework"
cd "$WORK/framework"
git checkout --detach snapshot-2026-01-24

# Preserve historical data and binaries separately
mv build "$WORK/archived-build"
mv data "$WORK/archived-data"

# Retrieve the liboqs revision recorded in the repository
# The liboqs directory must be absent or empty.
git clone https://github.com/open-quantum-safe/liboqs.git liboqs
git -C liboqs checkout --detach a0acff1d5b18f27f0beb9e7f23dff346435bfe87
```

Keep the same terminal session open for the following steps so that the `WORK` variable remains available.

### 3. Build

**Ubuntu**

```bash
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DOQS_ENABLE_KEM_HQC=ON
cmake --build build
```

**macOS**

```bash
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DOQS_ENABLE_KEM_HQC=ON \
  -DOPENSSL_ROOT_DIR="$(brew --prefix openssl@3)"
cmake --build build
```

CMake configures the project, Ninja compiles the source code, and `Release` selects the optimized build configuration. `OQS_ENABLE_KEM_HQC=ON` explicitly enables HQC at the selected liboqs revision. On macOS, the Homebrew OpenSSL path is also specified.

The build should produce `build/bench_sig` (signatures) and `build/bench_kem` (key encapsulation and agreement):

```bash
ls -l build/bench_sig build/bench_kem
```

### 4. Initial functional check (smoke test)

Before running a complete campaign, both benchmark engines can be checked with a few iterations:

```bash
SMOKE="$(mktemp -d "$WORK/smoke.XXXXXX")"
./build/bench_sig --lib oqs --scheme ML-DSA-44 --hash sha256 --msg-len 1024 \
  --iters-keygen 2 --iters-op 5 --out "$SMOKE/sig.csv" --run-id smoke
./build/bench_kem --lib oqs --scheme ML-KEM-768 \
  --iters-keygen 5 --iters-op 10 --out "$SMOKE/kem.csv" --run-id smoke
```

`--lib` selects the library (`oqs` or `openssl`); `--scheme` identifies the algorithm; `--iters-keygen` and `--iters-op` specify the number of key generations and subsequent operations. For signatures, `--msg-len` is the message length in bytes and `--hash` selects the mode described in the methodology section. `--out` specifies the destination file and `--run-id` labels the execution. The optional `--impl` field is a CSV label, not a cryptographic implementation selector.

The historical binaries append rows without headers. Smoke tests are functional checks and must not be combined with campaign datasets.

### 5. Configure the full campaign

The matrix is defined in [`scripts/run_all.sh`](scripts/run_all.sh). These are the original values per experimental combination:

| Family | Key generation iterations | Iterations per operation |
| --- | ---: | ---: |
| ML-DSA, Falcon | 100 | 500 |
| SPHINCS+ | 30 | 50 |
| RSA-PSS-3072 | 10 | 200 |
| ML-KEM | 100 | 1,000 |
| HQC | 50 | 300 |
| X25519 | 200 | 3,000 |

ML-DSA and Falcon use messages of 32, 128, 1,024, 8,192 and 65,536 bytes; SPHINCS+ and RSA-PSS use 32, 1,024 and 65,536 bytes. Every signature configuration is tested in both `none` and `sha256` modes.

| Variable | Default | Purpose |
| --- | --- | --- |
| `REPEATS` | `3` | Repetitions of the complete matrix |
| `RUN_ID_BASE` | `run` | Identifier prefix (`run1`, `run2`, ...) |

By default, the matrix schedules 74 SIG and 7 KEM/key-agreement configurations per repetition, for an expected 222 and 21 data rows respectively in a new, completed campaign. These are not the historical CSV row counts, which include other executions.

On Linux, if `taskset` is installed, the script requests logical CPU 0. Check its availability using `taskset -c 0 true` before proceeding; if the check fails, reassess the environment before running the matrix. On macOS the script normally applies no such affinity. The historical runner does not expose a variable for selecting another CPU.

```bash
# Standard campaign (in the experimental copy prepared above)
bash scripts/run_all.sh

# Alternative: a single repetition instead of the previous command
# REPEATS=1 bash scripts/run_all.sh
```

The runner creates `data/results_sig.csv` and `data/results_kem.csv` with headers if missing. Do not repeat the command in the same checkout when an independent campaign is intended: the code appends to existing files. Prepare a new experimental copy for each campaign instead.

### 6. Configure analysis and plots

```bash
python3 -m venv "$WORK/venv"
source "$WORK/venv/bin/activate"
python -m pip install -r scripts/requirements.txt
python scripts/analyze.py
```

[`scripts/analyze.py`](scripts/analyze.py) reads CSV files, calculates aggregated statistics, and produces tables and plots. Its main options are:

| Variable | Default | Purpose |
| --- | --- | --- |
| `SIG_CSV` | `data/results_sig.csv` | Signature CSV input |
| `KEM_CSV` | `data/results_kem.csv` | KEM/key-agreement CSV input |
| `SIG_MSG_LEN` | `1024` | Message length selected for SIG analysis |
| `FILTER_RUNS` | `1` | Select identifiers matching `run` followed by digits; `0` disables filtering |
| `SIG_BASELINE` | `RSA-PSS-3072` | Reference for SIG ratios |
| `KEM_BASELINE` | `X25519` | Reference for KEM ratios |
| `OUT_DIR` | `data/` | Destination for PNG plots |

For example, to examine results for 128-byte messages and save plots in a dedicated directory:

```bash
SIG_MSG_LEN=128 OUT_DIR="$WORK/figures-128" python scripts/analyze.py
```

This selects only SIG configurations covering that message length. Use the common length of 1,024 bytes to include RSA-PSS and SPHINCS+ in the comparison. CSV tables are still written to `data/` in the experimental checkout. When changing `RUN_ID_BASE`, check compatibility with `FILTER_RUNS` as well.

These instructions describe a new execution of the historical version; they do not guarantee an exact reconstruction of the thesis execution environment. The repository and liboqs revisions are identifiable, but their exact correspondence with the original execution binaries has not been established. Record the compiler, OpenSSL and Python dependency versions when interpreting new results.

## Repository structure

| Path | Contents |
| --- | --- |
| [`src/`](src/) | C benchmark engines and supporting functions |
| [`scripts/`](scripts/) | Experiment automation and Python analysis |
| [`data/`](data/) | Archived results, tables and plots |
| [`CMakeLists.txt`](CMakeLists.txt) | Build configuration |
| [`build/`](build/) | Historical build artifacts, retained for reference; do not execute them |

## Author and historical reference

**Antonio Molfese** — master's thesis project in Computer Engineering (LM-32).

Reference for the archived source and data: [`snapshot-2026-01-24`](https://github.com/AntonioMolfese/pqc-benchmarks-framework/tree/snapshot-2026-01-24), commit `2a3766f751b5e9a351dfc7faee1db724f98bad8c`. This tag identifies a historical repository snapshot, not a certified thesis execution commit.

The project's contribution is the experimental framework for automating, collecting and comparing measurements, not the design of new cryptographic primitives.
