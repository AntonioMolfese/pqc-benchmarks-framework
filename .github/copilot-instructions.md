<!-- Copilot / AI agent instructions for pqc-benchmarks-framework -->
# Istruzioni rapide per agenti AI

Questo repository è un framework di benchmark PQC basato su liboqs e OpenSSL.
Fornire risposte e patch focalizzate su build CMake, esecuzione dei bench e analisi dei CSV.

- **Build principale:** la build usa CMake + Ninja. Vedi [CMakeLists.txt](CMakeLists.txt#L1).
  - Linux: `cmake -S . -B build -GNinja -DCMAKE_BUILD_TYPE=Release && ninja -C build`
  - macOS: passare `-DOPENSSL_ROOT_DIR="$(brew --prefix openssl@3)"` come suggerito in [README.md](README.md#L1).

- **Liboqs:** la libreria `liboqs/` è inclusa come subfolder e viene configurata con
  `OQS_BUILD_ONLY_LIB` e `OQS_DIST_BUILD` (opzioni forzate nel CMakeLists). Evita di modificare
  quelle opzioni salvo che tu sappia cosa stai facendo.

- **Binaries attesi:** dopo la build i binari sono `build/bench_sig` e `build/bench_kem`.
  - Esempio smoke test:
    - [README.md](README.md#L1) contiene gli esempi:
      `./build/bench_sig --lib openssl --scheme RSA-PSS-3072 --hash sha256 --msg-len 1024 --iters-keygen 2 --iters-op 5 --out data/results_sig.csv --run-id smoke`

- **Matrix di esecuzione:** usare lo script `scripts/run_all.sh` per lanciare la matrice completa.
  Lo script popola `data/results_sig.csv` e `data/results_kem.csv` (header e formati previsti).

- **Parametri dei bench (pattern ricorrente):** i binari supportano flag uniformi:
  `--lib oqs|openssl`, `--scheme <name>`, `--iters-keygen <k>`, `--iters-op <n>`, `--out <csv>`, `--impl <tag>`, `--run-id <id>`.
  Vedi `src/bench_kem.c` e `src/bench_sig.c` per esempi concreti di parsing e output CSV.

- **Analisi e grafici:** usare `scripts/analyze.py`. Dipendenze Python sono in `scripts/requirements.txt`.
  L'analisi legge `data/results_*.csv` e ha variabili d'ambiente utili: `SIG_CSV`, `KEM_CSV`, `SIG_MSG_LEN`, `FILTER_RUNS`, `OUT_DIR`.

- **Convenzioni di codice:** codice C in `src/` usa C11, helper comuni in `src/common.h`, `src/timer.h`, `src/stats.h`.
  - Preferisci modifiche locali ai file `src/*` per estendere i bench. Non alterare costruzione di `liboqs/` senza testare.

- **Debug / test rapidi:** usare target build e lanciare singoli bench con parametri ridotti (`--iters-*` bassi) e `--run-id smoke`.

- **Dove aggiungere nuovi algoritmi o baseline:** registrare il nome esatto usato da liboqs/OpenSSL (es. `X25519`, `RSA-PSS-3072`, `ML-KEM-512`) e aggiornare `scripts/run_all.sh` se deve essere incluso nella matrice.

- **File chiave da consultare:**
  - [CMakeLists.txt](CMakeLists.txt#L1) — integrazione liboqs e target `bench_sig/bench_kem`
  - [README.md](README.md#L1) — comandi di setup e build rapida
  - [scripts/run_all.sh](scripts/run_all.sh#L1) — matrice esperimenti e formati CSV
  - [scripts/analyze.py](scripts/analyze.py#L1) — come vengono aggregati e visualizzati i risultati
  - `src/bench_kem.c`, `src/bench_sig.c` — parsing CLI e formato CSV di output

Se qualcosa non è chiaro o servono esempi più dettagliati (es. modifica di `liboqs` o integrazione di nuove impl), chiedi e aggiorno questo file con esempi mirati.
