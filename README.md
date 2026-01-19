# pqc-benchmarks-framework


Framework di benchmark per **Post-Quantum Cryptography (PQC)** basato su **liboqs** e **OpenSSL**, pensato per confrontare prestazioni e overhead in scenari realistici.
Il framework esegue benchmark riproducibili e produce **CSV** e **grafici** (pipeline: build → bench → CSV → plot).

Confronta:
- **PQC via liboqs** (SIG + KEM)
- **Baseline classiche via OpenSSL**
  - SIG: **RSA-PSS-3072**
  - KEM / key establishment: **X25519**

---

## Quickstart

Questo quickstart permette di **buildare il framework ed eseguire uno smoke test** su Ubuntu e macOS.
Per benchmark riproducibili e confrontabili.

### Ubuntu

```sh
# 0) Clonare il repository
git clone https://github.com/AntonioMolfese/pqc-benchmarks-framework.git
cd pqc-benchmarks-framework

# 1) Dipendenze
sudo apt update
sudo apt install -y git cmake ninja-build gcc g++ libssl-dev python3 python3-pip time

# 2) liboqs (se non presente nella repo)
git clone https://github.com/open-quantum-safe/liboqs.git liboqs

# 3) Build
cmake -S . -B build -GNinja -DCMAKE_BUILD_TYPE=Release
ninja -C build

# 4) Smoke test
mkdir -p data

./build/bench_sig --lib openssl --scheme RSA-PSS-3072 --hash sha256 --msg-len 1024 \
  --iters-keygen 2 --iters-op 5 --out data/results_sig.csv --run-id smoke

./build/bench_kem --lib openssl --scheme X25519 \
  --iters-keygen 5 --iters-op 10 --out data/results_kem.csv --run-id smoke
```


### macOS

```sh
# 0) Clonare il repository
git clone https://github.com/AntonioMolfese/pqc-benchmarks-framework.git
cd pqc-benchmarks-framework

# 1) Dipendenze
brew install cmake ninja openssl@3

# 2) liboqs (se non presente nella repo)
git clone https://github.com/open-quantum-safe/liboqs.git liboqs

# 3) Build (specificando OpenSSL Homebrew)
cmake -S . -B build -GNinja -DCMAKE_BUILD_TYPE=Release \
  -DOPENSSL_ROOT_DIR="$(brew --prefix openssl@3)"
ninja -C build

# 4) Smoke test
mkdir -p data

./build/bench_sig --lib openssl --scheme RSA-PSS-3072 --hash sha256 --msg-len 1024 \
  --iters-keygen 2 --iters-op 5 --out data/results_sig.csv --run-id smoke

./build/bench_kem --lib openssl --scheme X25519 \
  --iters-keygen 5 --iters-op 10 --out data/results_kem.csv --run-id smoke
```


## Binaries attesi

Dopo la build devono essere presenti:
- `build/bench_sig`
- `build/bench_kem`

Verifica rapida:
```sh
ls -la build/bench_*
```

Se i binari non vengono prodotti, verificare:
- toolchain (gcc/clang)
- OpenSSL (path su macOS)
- presenza e corretto setup di `liboqs/`


## Esecuzione completa matrice esperimenti
- Usare `scripts/run_all.sh` per lanciare la matrice completa.
```sh
bash scripts/run_all.sh
```
- Lo script popola tipicamente:
  - `data/results_sig.csv`
  - `data/results_kem.csv`
- (Se supportato dallo script) opzioni/override:
  - `REPEATS` (default: 3)
  - `RUN_ID_BASE` (default: `run`)
  - pinning CPU su Linux: `taskset -c 0` se disponibile (riduce varianza)
 
---

## Analisi / grafici
- Script principale: `scripts/analyze.py`
```sh
pip3 install -r scripts/requirements.txt
python3 scripts/analyze.py
```

Esempio:
```sh
OUT_DIR=data/figures SIG_MSG_LEN=1024 python3 scripts/analyze.py
```

- Dipendenze: `scripts/requirements.txt`
- Legge: `data/results_*.csv`
- Variabili d’ambiente utili:
  - `SIG_CSV`, `KEM_CSV`
  - `SIG_MSG_LEN`
  - `FILTER_RUNS` (default: filtra solo `run\d+`; `FILTER_RUNS=0` include smoke/test)
  - `OUT_DIR` (directory output)

---


## Risultati attesi
Quando si analizzano i risultati della campagna:
- **KEM**
  - `ML-KEM`: profilo generalmente favorevole (enc/dec contenuti, buon throughput, overhead (pk+ct) in pochi KB)
  - `HQC`: overhead (pk+ct) sensibilmente più alto e costo computazionale maggiore (ordine decine di KB per comunicazione)
- **Firme (hash SHA-256 come riferimento; confronto anche con `none`)**
  - `Falcon` e `ML-DSA`: in genere efficienti (tempi sub-ms e throughput elevato nei setup tipici)
  - `SPHINCS+`: più costoso in firma e spesso con firme molto grandi (impattante per banda/storage)
- Il confronto normalizzato **slowdown vs RSA-PSS-3072** aiuta a distinguere scenari **sign-intensive** vs **verify-intensive**.

> Nota: questi punti sono indicazioni qualitative; numeri e grafici ufficiali si ricavano da `data/` tramite `scripts/analyze.py`.


---

## Dove aggiungere nuovi algoritmi o baseline
- Usare il **nome esatto** richiesto da liboqs/OpenSSL (es. `ML-KEM-512`, `ML-DSA-65`, `X25519`, `RSA-PSS-3072`)
- Aggiornare `scripts/run_all.sh` per includerlo nella matrice
- Verificare:
  1) build ok
  2) smoke test mirato ok
  3) `scripts/analyze.py` non si rompe (etichette/filtri/plot)

---

## File chiave
- `CMakeLists.txt` — build, integrazione liboqs, target `bench_sig/bench_kem`
- `README.md` — setup e quickstart
- `scripts/run_all.sh` — matrice esperimenti, parametri, output CSV
- `scripts/analyze.py` — aggregazione e grafici
- `src/bench_sig.c`, `src/bench_kem.c` — parsing CLI e formato CSV
- `src/openssl_sig.h`, `src/openssl_kem.h` — implementazioni baseline OpenSSL


---

## Convenzioni di codice

- Codice C in `src/` (C11)
- Helper comuni: `src/common.h`, `src/timer.h`, `src/stats.h`
<<<<<<< HEAD
- Preferire modifiche locali e minimali. Non alterare build di `liboqs/` senza testare l’intera pipeline.
=======
- Preferire modifiche locali e minimali. Non alterare build di `liboqs/` senza testare l’intera pipeline.
>>>>>>> 9623612 (Fix: build settings and benchmark scripts)
