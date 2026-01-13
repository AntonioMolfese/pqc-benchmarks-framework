<!-- .github/copilot-instructions.md: guidance for coding agents in this repo -->
# Copilot instructions — pqc-benchmarks-framework

Purpose: help an AI agent be productive quickly in this repository: how the pieces fit, where to make changes, and exact commands to build/run/validate.

- **Big picture**: this repo builds two C benchmark programs (`bench_kem`, `bench_sig`) that exercise PQC algorithms via a local `liboqs/` tree and an OpenSSL baseline. Results are appended as CSVs under `data/` and analyzed with Python scripts in `scripts/`.

- **Major files / folders**:
  - `src/bench_kem.c`, `src/bench_sig.c`: benchmark implementations and CLI argument conventions.
  - `liboqs/`: upstream liboqs expected as a subfolder and included by `CMakeLists.txt`.
  - `CMakeLists.txt`: config that sets include dirs and links `oqs` + `OpenSSL::Crypto`.
  - `scripts/run_all.sh`: experiment matrix runner that produces `data/results_*.csv`.
  - `scripts/requirements.txt`, `scripts/analyze.py`: Python analysis pipeline for CSV outputs.

- **How to build (exact commands)**
  - Linux:
    ```bash
    cmake -S . -B build -GNinja -DCMAKE_BUILD_TYPE=Release
    ninja -C build
    ```
  - macOS (Homebrew OpenSSL):
    ```bash
    cmake -S . -B build -GNinja -DCMAKE_BUILD_TYPE=Release -DOPENSSL_ROOT_DIR="$(brew --prefix openssl@3)"
    ninja -C build
    ```

- **Smoke/test commands (concrete examples)**
  - SIG smoke:
    ```bash
    ./build/bench_sig --lib openssl --scheme RSA-PSS-3072 --hash sha256 --msg-len 1024 \
      --iters-keygen 2 --iters-op 5 --out data/results_sig.csv --run-id smoke
    ```
  - KEM smoke:
    ```bash
    ./build/bench_kem --lib openssl --scheme X25519 \
      --iters-keygen 5 --iters-op 10 --out data/results_kem.csv --run-id smoke
    ```

- **Run full experiment matrix**
  - Use `scripts/run_all.sh` which enumerates algorithm lists, message sizes and repeats and appends CSV rows to `data/`.
  - Examples of control env vars used by the script: `REPEATS`, `RUN_ID_BASE`. Example run:
    ```bash
    REPEATS=1 RUN_ID_BASE=test bash scripts/run_all.sh
    ```

- **Bench CLI options (from `src/bench_*.c`)**
  - Common: `--lib` (oqs|openssl), `--scheme <name>`, `--iters-keygen <k>`, `--iters-op <n>`, `--out <csv>`, `--impl <tag>`, `--run-id <id>`.
  - `bench_sig` also accepts `--hash none|sha256` and `--msg-len <n>`.

- **Integration & build notes**
  - `CMakeLists.txt` calls `add_subdirectory(liboqs)`; ensure a liboqs clone exists at the repository root if you run CMake.
  - The benches include generated headers from liboqs located under `${CMAKE_BINARY_DIR}/liboqs/include` (the build step for liboqs must complete before `bench_*` compile uses those). The root `CMakeLists.txt` already arranges this.
  - OpenSSL is required and found via `find_package(OpenSSL REQUIRED)`; on macOS prefer passing `-DOPENSSL_ROOT_DIR` as shown above.

- **Data / CSV conventions**
  - CSV outputs are stored in `data/results_sig.csv` and `data/results_kem.csv`; headers are created by `scripts/run_all.sh` if missing.
  - Bench programs append rows (`fopen(out, "a")`), so tests should create or rotate CSV files explicitly when running experiments.

- **Python analysis**
  - Install `scripts/requirements.txt` (simple set: `pandas`, `matplotlib`) and run `python3 scripts/analyze.py` to regenerate plots/metrics from CSVs.

- **Patterns to follow when editing**
  - Keep CLI flags and CSV headers stable: downstream scripts parse specific columns (see header lines in `scripts/run_all.sh`).
  - When adding an algorithm to the matrix, update `scripts/run_all.sh` arrays (e.g. `PQC_SIG_FAST`) and prefer algorithm names in the same form used by liboqs (check `liboqs` API/strings).
  - If touching build rules, adjust `CMakeLists.txt` and ensure `target_include_directories(... ${CMAKE_BINARY_DIR}/liboqs/include)` remains for generated headers.

- **Key files to inspect for context/examples**
  - `src/bench_kem.c`, `src/bench_sig.c` — CLI parsing, timing, CSV format.
  - `scripts/run_all.sh` — full runner with env knobs and CSV header expectations.
  - `CMakeLists.txt` — how liboqs is integrated and OpenSSL is linked.
  - `scripts/requirements.txt`, `scripts/analyze.py` — analysis flow.

If any of these sections are unclear or you'd like more examples (e.g., exact CSV schema mapping to `analyze.py`), tell me which part to expand and I will iterate.
