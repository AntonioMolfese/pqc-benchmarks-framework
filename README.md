# pqc-bench (baseline unica per famiglia)

Framework sperimentale per confrontare:
- PQC via liboqs (SIG + KEM)
- Classici via OpenSSL:
  - SIG baseline: RSA-PSS-3072
  - KEM/key-establishment baseline: X25519

## Dipendenze (Ubuntu)
sudo apt update
sudo apt install -y git cmake ninja-build gcc g++ libssl-dev python3 python3-pip time

## Dipendenze (macOS) - per build locale (test/funzionalità)
brew install cmake ninja openssl@3

> Nota: per benchmark "seri" conviene eseguire su una VM cloud x86_64. Sul Mac puoi comunque compilare e fare smoke test.

## Setup liboqs
Se NON hai clonato liboqs con lo script:
git clone https://github.com/open-quantum-safe/liboqs.git liboqs

## Build (Ubuntu)
cmake -S . -B build -GNinja -DCMAKE_BUILD_TYPE=Release
ninja -C build

## Build (macOS) - spesso serve indicare OpenSSL Homebrew
cmake -S . -B build -GNinja -DCMAKE_BUILD_TYPE=Release -DOPENSSL_ROOT_DIR="$(brew --prefix openssl@3)"
ninja -C build

## Smoke test
./build/bench_sig --lib openssl --scheme RSA-PSS-3072 --hash sha256 --msg-len 1024 \
  --iters-keygen 2 --iters-op 5 --out data/results_sig.csv --run-id smoke

./build/bench_kem --lib openssl --scheme X25519 \
  --iters-keygen 5 --iters-op 10 --out data/results_kem.csv --run-id smoke

## Esecuzione completa matrice esperimenti
bash scripts/run_all.sh

## Analisi / grafici
pip3 install -r scripts/requirements.txt
python3 scripts/analyze.py
