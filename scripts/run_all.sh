#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BIN="$ROOT/build"
DATA="$ROOT/data"
mkdir -p "$DATA"

SIG_CSV="$DATA/results_sig.csv"
KEM_CSV="$DATA/results_kem.csv"

REPEATS="${REPEATS:-3}"
RUN_ID_BASE="${RUN_ID_BASE:-run}"

# Headers
if [ ! -f "$SIG_CSV" ] || [ ! -s "$SIG_CSV" ]; then
  echo "run_id,host,utc,library,scheme,impl,hash_mode,msg_len,signed_input_len,iters_keygen,iters_op,pk_bytes,sk_bytes,sig_bytes,keygen_mean_us,keygen_p95_us,sign_mean_us,sign_p95_us,verify_mean_us,verify_p95_us,rss_peak_kb" > "$SIG_CSV"
fi
if [ ! -f "$KEM_CSV" ] || [ ! -s "$KEM_CSV" ]; then
  echo "run_id,host,utc,library,scheme,impl,iters_keygen,iters_op,pk_bytes,sk_bytes,ct_bytes,ss_bytes,keypair_mean_us,keypair_p95_us,encaps_mean_us,encaps_p95_us,decaps_mean_us,decaps_p95_us,rss_peak_kb" > "$KEM_CSV"
fi

PIN=""
if command -v taskset >/dev/null 2>&1; then
  PIN="taskset -c 0"
fi

# -------- SIG MATRIX --------
SIG_MSG_FAST=(32 128 1024 8192 65536)
SIG_MSG_SLOW=(32 1024 65536)
HASHES=("none" "sha256")

PQC_SIG_FAST=("ML-DSA-44" "ML-DSA-65" "ML-DSA-87" "Falcon-512" "Falcon-1024")
PQC_SIG_SLOW=("SPHINCS+-SHA2-128s-simple" "SPHINCS+-SHA2-192s-simple" "SPHINCS+-SHA2-256s-simple")

BASE_SIG=("RSA-PSS-3072")

ITER_PQC_FAST_K=100; ITER_PQC_FAST_OP=500
ITER_PQC_SLOW_K=30;  ITER_PQC_SLOW_OP=50
ITER_RSA_K=10;       ITER_RSA_OP=200

# -------- KEM MATRIX --------
PQC_KEM_FAST=("ML-KEM-512" "ML-KEM-768" "ML-KEM-1024")
PQC_KEM_SLOW=("HQC-128" "HQC-192" "HQC-256")

BASE_KEM=("X25519")

ITER_KEM_FAST_K=100; ITER_KEM_FAST_OP=1000
ITER_KEM_SLOW_K=50;  ITER_KEM_SLOW_OP=300
ITER_X_K=200;        ITER_X_OP=3000

echo "[*] Running experiments (REPEATS=$REPEATS) ..."

for r in $(seq 1 "$REPEATS"); do
  RUN_ID="${RUN_ID_BASE}${r}"
  echo "[*] Repeat $r / $REPEATS (run_id=$RUN_ID)"

  # SIG PQC FAST
  for alg in "${PQC_SIG_FAST[@]}"; do
    for h in "${HASHES[@]}"; do
      for m in "${SIG_MSG_FAST[@]}"; do
        $PIN "$BIN/bench_sig" --lib oqs --scheme "$alg" --hash "$h" --msg-len "$m" \
          --iters-keygen "$ITER_PQC_FAST_K" --iters-op "$ITER_PQC_FAST_OP" \
          --out "$SIG_CSV" --impl default --run-id "$RUN_ID"
      done
    done
  done

  # SIG PQC SLOW (SPHINCS)
  for alg in "${PQC_SIG_SLOW[@]}"; do
    for h in "${HASHES[@]}"; do
      for m in "${SIG_MSG_SLOW[@]}"; do
        $PIN "$BIN/bench_sig" --lib oqs --scheme "$alg" --hash "$h" --msg-len "$m" \
          --iters-keygen "$ITER_PQC_SLOW_K" --iters-op "$ITER_PQC_SLOW_OP" \
          --out "$SIG_CSV" --impl default --run-id "$RUN_ID"
      done
    done
  done

  # SIG BASELINE (RSA)
  for alg in "${BASE_SIG[@]}"; do
    for h in "${HASHES[@]}"; do
      for m in "${SIG_MSG_SLOW[@]}"; do
        $PIN "$BIN/bench_sig" --lib openssl --scheme "$alg" --hash "$h" --msg-len "$m" \
          --iters-keygen "$ITER_RSA_K" --iters-op "$ITER_RSA_OP" \
          --out "$SIG_CSV" --impl default --run-id "$RUN_ID"
      done
    done
  done

  # KEM PQC FAST (ML-KEM)
  for alg in "${PQC_KEM_FAST[@]}"; do
    $PIN "$BIN/bench_kem" --lib oqs --scheme "$alg" \
      --iters-keygen "$ITER_KEM_FAST_K" --iters-op "$ITER_KEM_FAST_OP" \
      --out "$KEM_CSV" --impl default --run-id "$RUN_ID"
  done

  # KEM PQC SLOW (HQC)
  for alg in "${PQC_KEM_SLOW[@]}"; do
    $PIN "$BIN/bench_kem" --lib oqs --scheme "$alg" \
      --iters-keygen "$ITER_KEM_SLOW_K" --iters-op "$ITER_KEM_SLOW_OP" \
      --out "$KEM_CSV" --impl default --run-id "$RUN_ID"
  done

  # KEM BASELINE (X25519)
  for alg in "${BASE_KEM[@]}"; do
    $PIN "$BIN/bench_kem" --lib openssl --scheme "$alg" \
      --iters-keygen "$ITER_X_K" --iters-op "$ITER_X_OP" \
      --out "$KEM_CSV" --impl default --run-id "$RUN_ID"
  done

done

echo "[*] Done. CSV in: $DATA"
