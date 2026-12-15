# PQC Benchmarks Framework

**Analisi sperimentale delle prestazioni della crittografia post-quantistica**

Italiano | [English](README.en.md)

Progetto di tesi magistrale in Ingegneria Informatica (LM-32) — Antonio Molfese.

## Il progetto in breve

La diffusione dei computer quantistici pone una sfida alla sicurezza dei sistemi crittografici a chiave pubblica oggi utilizzati. La crittografia post-quantistica (*Post-Quantum Cryptography*, PQC) studia algoritmi progettati per resistere anche agli attacchi condotti mediante computer quantistici, eseguibili sui computer tradizionali.

Adottare questi algoritmi significa però confrontarsi con una domanda concreta: **quale impatto hanno sulle prestazioni, sulla memoria e sulle dimensioni dei dati crittografici rispetto alle tecnologie classiche?**

PQC Benchmarks Framework nasce per studiare questa domanda attraverso misurazioni sperimentali. Sviluppato nell'ambito della mia tesi magistrale, permette di eseguire benchmark su algoritmi post-quantistici e classici, raccogliere i risultati in formato CSV e generare tabelle e grafici per il confronto.

Il framework non implementa nuovi algoritmi crittografici: utilizza le implementazioni di [liboqs](https://github.com/open-quantum-safe/liboqs) e [OpenSSL](https://www.openssl.org/), concentrandosi sulla misurazione e sull'analisi comparativa.

## Obiettivi della ricerca

- Valutare il costo computazionale delle principali operazioni crittografiche.
- Confrontare gli algoritmi PQC con riferimenti classici, come RSA-PSS-3072 e X25519.
- Analizzare il compromesso tra velocità, memoria e dimensione di chiavi, firme e ciphertext.
- Automatizzare l'esecuzione degli esperimenti e l'elaborazione dei risultati.

## Algoritmi analizzati

La matrice sperimentale comprende **14 configurazioni post-quantistiche e 2 riferimenti classici**, suddivisi per funzione crittografica.

| Funzione | Famiglia | Configurazioni | Libreria |
| --- | --- | --- | --- |
| Firma digitale | ML-DSA (Dilithium) | 44, 65, 87 | liboqs |
| Firma digitale | Falcon | 512, 1024 | liboqs |
| Firma digitale | SPHINCS+ | SHA2-128s, 192s, 256s (`simple`) | liboqs |
| Firma digitale classica | RSA-PSS | 3072 bit | OpenSSL |
| Incapsulamento di chiavi | ML-KEM (Kyber) | 512, 768, 1024 | liboqs |
| Incapsulamento di chiavi | HQC | 128, 192, 256 | liboqs |
| Accordo di chiavi classico | X25519 | X25519 | OpenSSL |

Le **firme digitali (SIG)** consentono di verificare autenticità e integrità dei dati. I **KEM (Key Encapsulation Mechanisms)** consentono di stabilire un segreto condiviso, utilizzabile successivamente dalla crittografia simmetrica.

X25519 è un meccanismo di accordo di chiavi Diffie–Hellman su curva ellittica, non un KEM nativo: nel framework costituisce un riferimento funzionale per il confronto.

## Come funziona il framework

```mermaid
flowchart LR
    A[Configurazione degli esperimenti] --> B[Runner Bash]
    B --> C[bench_sig - C]
    B --> D[bench_kem - C]
    E[liboqs / OpenSSL] --> C
    E --> D
    C --> F[Risultati CSV]
    D --> F
    F --> G[Analisi Python]
    G --> H[Tabelle e grafici]
```

Il codice C esegue le operazioni crittografiche e rileva i tempi. Lo script Bash coordina la matrice sperimentale, mentre Python, attraverso pandas e Matplotlib, aggrega e visualizza i dati. CMake e Ninja gestiscono la compilazione.

### Metriche e metodologia

| Metrica | Significato |
| --- | --- |
| Key generation | Tempo di generazione della coppia di chiavi |
| Sign / Verify | Tempo di firma e di verifica |
| Encaps / Decaps | Tempo di incapsulamento e decapsulamento, o operazioni corrispondenti per X25519 |
| Throughput | Operazioni al secondo, stimate a partire dalla latenza |
| Dimensioni | Chiavi, firme, ciphertext e segreto condiviso, in byte |
| Overhead | Proxy dimensionale: chiave pubblica + firma (`pk+sig`) o chiave pubblica + ciphertext (`pk+ct`) |
| Peak RSS | Picco di memoria residente dell'intero processo |
| Slowdown | Rapporto tra il tempo misurato e quello del riferimento classico |

La matrice prevede tre ripetizioni per impostazione predefinita e un numero di iterazioni differenziato per famiglia. Per le firme sono previste dimensioni dei messaggi da 32 a 65.536 byte (un sottoinsieme per gli algoritmi più costosi) e le modalità `none` e `sha256`.

Ogni invocazione registra tempi medi e una stima del 95º percentile. L'analisi aggrega i risultati mediante mediane delle statistiche per invocazione; non calcola un percentile globale di tutti i campioni. In modalità `sha256` il digest è calcolato prima delle operazioni temporizzate; per RSA-PSS la modalità `none` include invece l'hashing interno SHA-256. Per liboqs, la firma di un digest fornito come messaggio non equivale necessariamente alla modalità pre-hash prevista dallo standard.

## Risultati sperimentali archiviati

Il repository conserva i CSV, le tabelle e i grafici del lavoro accademico. I risultati consentono di osservare differenti compromessi: ML-KEM presenta tempi contenuti nell'ambiente misurato; HQC mostra costi computazionali e dimensioni maggiori; ML-DSA e Falcon presentano profili di firma differenti da SPHINCS+, che ha tempi di firma sensibilmente più elevati nelle configurazioni considerate.

A titolo illustrativo, alcuni dati della [tabella KEM archiviata](data/tabella_KEM.csv):

| Configurazione | Incaps. / operazione equivalente (µs) | Decaps. / operazione equivalente (µs) | `pk+ct` (B) |
| --- | ---: | ---: | ---: |
| X25519 | 98,62 | 49,68 | 64 |
| ML-KEM-768 | 22,27 | 26,00 | 2.272 |
| HQC-192 | 39.880,28 | 62.581,27 | 13.500 |

![Confronto storico dei tempi KEM e X25519, scala logaritmica](data/kem_times_ops_log.png)

![Confronto storico dei tempi delle firme, messaggi da 1.024 byte in modalità sha256, scala logaritmica](data/sig_times_ops_msg1024_sha256_log.png)

**Esplora i risultati:** [KEM](data/tabella_KEM.csv) · [SIG — entrambe le modalità hash](data/tabella_SIG_msg1024_tutti.csv) · [CSV originali SIG](data/results_sig.csv) · [CSV originali KEM](data/results_kem.csv) · [Tutti i grafici](data/)

### Limiti e interpretazione

Si tratta di microbenchmark delle operazioni eseguite dalle specifiche implementazioni, non di misure di protocolli completi, traffico di rete o sicurezza crittografica. I riferimenti classici possono avere costi di preparazione e codifiche differenti. I risultati dipendono da hardware, compilatore e librerie; inoltre, alcuni identificativi di esecuzione nei CSV storici sono riutilizzati e non identificano univocamente campagne indipendenti. Le misure pubblicate hanno pertanto valore descrittivo e non dimostrano una superiorità universale di un algoritmo.

## Installazione, configurazione ed esecuzione

Per una prima consultazione non occorre compilare: tutti i risultati archiviati sono in [`data/`](data/).

> **Importante:** eseguire nuovi esperimenti soltanto in una copia di lavoro separata. Il codice storico aggiunge righe ai CSV e riscrive le tabelle in `data/`, anche quando si imposta `OUT_DIR` per i grafici. La procedura seguente conserva gli artefatti originali fuori dalla copia sperimentale.

### 1. Prerequisiti

Sono necessari Git, un compilatore C/C++, CMake, Ninja, OpenSSL e Python 3.10 o successivo. Le dipendenze Python sono indicate in [`scripts/requirements.txt`](scripts/requirements.txt).

**Ubuntu**

```bash
sudo apt update
sudo apt install -y git cmake ninja-build gcc g++ libssl-dev python3 python3-venv util-linux
```

**macOS**

Con [Homebrew](https://brew.sh/) installato, eseguire:

```bash
xcode-select --install  # solo se mancano i Command Line Tools
brew install git cmake ninja openssl@3 python
```

### 2. Preparazione della copia sperimentale

I comandi seguenti valgono per entrambi i sistemi. Il tag identifica la versione storica del repository; il commit di liboqs corrisponde alla revisione registrata nel repository stesso.

```bash
WORK="$(mktemp -d)"
git clone https://github.com/AntonioMolfese/pqc-benchmarks-framework.git "$WORK/framework"
cd "$WORK/framework"
git checkout --detach snapshot-2026-01-24

# Conservare separatamente dati e binari storici
mv build "$WORK/archived-build"
mv data "$WORK/archived-data"

# Recuperare liboqs alla revisione registrata nel repository
# Il percorso liboqs deve essere assente o vuoto.
git clone https://github.com/open-quantum-safe/liboqs.git liboqs
git -C liboqs checkout --detach a0acff1d5b18f27f0beb9e7f23dff346435bfe87
```

Mantenere aperta la stessa sessione di terminale per i passaggi successivi, così la variabile `WORK` rimane disponibile.

### 3. Compilazione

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

CMake configura il progetto, Ninja compila i sorgenti e `Release` abilita la configurazione ottimizzata. L'opzione `OQS_ENABLE_KEM_HQC=ON` abilita esplicitamente HQC nella revisione di liboqs selezionata. Su macOS si indica anche il percorso di OpenSSL installato tramite Homebrew.

Al termine devono essere presenti i due motori `build/bench_sig` (firme) e `build/bench_kem` (incapsulamento e accordo di chiavi):

```bash
ls -l build/bench_sig build/bench_kem
```

### 4. Primo test funzionale (smoke test)

Prima di avviare l'intera campagna, è possibile verificare le due funzioni principali con poche iterazioni:

```bash
SMOKE="$(mktemp -d "$WORK/smoke.XXXXXX")"
./build/bench_sig --lib oqs --scheme ML-DSA-44 --hash sha256 --msg-len 1024 \
  --iters-keygen 2 --iters-op 5 --out "$SMOKE/sig.csv" --run-id smoke
./build/bench_kem --lib oqs --scheme ML-KEM-768 \
  --iters-keygen 5 --iters-op 10 --out "$SMOKE/kem.csv" --run-id smoke
```

`--lib` seleziona la libreria (`oqs` oppure `openssl`); `--scheme` identifica l'algoritmo; `--iters-keygen` e `--iters-op` impostano il numero di generazioni delle chiavi e di operazioni successive. Per le firme, `--msg-len` indica la lunghezza del messaggio in byte e `--hash` seleziona la modalità descritta nella metodologia. `--out` indica il file di destinazione e `--run-id` l'etichetta dell'esecuzione. L'opzione facoltativa `--impl` è un'etichetta nei CSV, non un selettore dell'implementazione crittografica.

I binari storici aggiungono righe senza intestazione: gli smoke test sono verifiche funzionali e non vanno uniti ai dataset della campagna.

### 5. Configurazione della campagna completa

La matrice è definita in [`scripts/run_all.sh`](scripts/run_all.sh). Questi sono i valori originali per ogni combinazione sperimentale:

| Famiglia | Generazioni chiavi | Iterazioni per operazione |
| --- | ---: | ---: |
| ML-DSA, Falcon | 100 | 500 |
| SPHINCS+ | 30 | 50 |
| RSA-PSS-3072 | 10 | 200 |
| ML-KEM | 100 | 1.000 |
| HQC | 50 | 300 |
| X25519 | 200 | 3.000 |

Per ML-DSA e Falcon si utilizzano messaggi da 32, 128, 1.024, 8.192 e 65.536 byte; per SPHINCS+ e RSA-PSS da 32, 1.024 e 65.536 byte. Tutte le configurazioni di firma prevedono entrambe le modalità `none` e `sha256`.

| Variabile | Default | Funzione |
| --- | --- | --- |
| `REPEATS` | `3` | Ripetizioni dell'intera matrice |
| `RUN_ID_BASE` | `run` | Prefisso degli identificativi (`run1`, `run2`, ...) |

Con i valori predefiniti la matrice programma 74 configurazioni SIG e 7 KEM/accordo di chiavi per ripetizione, per un totale atteso di 222 e 21 righe di dati rispettivamente in una campagna nuova e completata. Non sono i conteggi dei CSV storici, che contengono anche altre esecuzioni.

Su Linux, se `taskset` è disponibile, lo script utilizza la CPU logica 0. Prima di procedere verificare che sia accessibile con `taskset -c 0 true`; in caso di errore, non avviare la matrice senza riesaminare l'ambiente. Su macOS lo script normalmente non applica questa affinità. Il runner storico non prevede una variabile per scegliere un'altra CPU.

```bash
# Campagna standard (nella copia sperimentale preparata sopra)
bash scripts/run_all.sh

# Alternativa: una sola ripetizione, al posto del comando precedente
# REPEATS=1 bash scripts/run_all.sh
```

Il runner crea `data/results_sig.csv` e `data/results_kem.csv` con le relative intestazioni se assenti. Non ripetere il comando nella stessa copia se si desidera una campagna indipendente: il codice aggiunge righe ai file esistenti. Preparare invece una nuova copia sperimentale per ogni campagna.

### 6. Configurazione dell'analisi e dei grafici

```bash
python3 -m venv "$WORK/venv"
source "$WORK/venv/bin/activate"
python -m pip install -r scripts/requirements.txt
python scripts/analyze.py
```

Lo script [`scripts/analyze.py`](scripts/analyze.py) legge i CSV, calcola le statistiche aggregate e genera tabelle e grafici. Le principali opzioni sono:

| Variabile | Default | Funzione |
| --- | --- | --- |
| `SIG_CSV` | `data/results_sig.csv` | CSV delle firme da analizzare |
| `KEM_CSV` | `data/results_kem.csv` | CSV KEM/accordo di chiavi da analizzare |
| `SIG_MSG_LEN` | `1024` | Dimensione del messaggio selezionata per l'analisi SIG |
| `FILTER_RUNS` | `1` | Seleziona identificativi `run` seguiti da cifre; `0` disabilita il filtro |
| `SIG_BASELINE` | `RSA-PSS-3072` | Riferimento per i rapporti SIG |
| `KEM_BASELINE` | `X25519` | Riferimento per i rapporti KEM |
| `OUT_DIR` | `data/` | Destinazione dei grafici PNG |

Per esempio, per visualizzare i risultati relativi ai messaggi da 128 byte e salvare i grafici in una cartella dedicata:

```bash
SIG_MSG_LEN=128 OUT_DIR="$WORK/figures-128" python scripts/analyze.py
```

L'esempio seleziona soltanto le configurazioni SIG che includono tale lunghezza; per confrontare anche RSA-PSS e SPHINCS+ usare la lunghezza comune di 1.024 byte. Le tabelle CSV vengono comunque scritte in `data/` nella copia sperimentale. Se si cambia `RUN_ID_BASE`, verificare anche la compatibilità con `FILTER_RUNS`.

Queste indicazioni descrivono una nuova esecuzione della versione storica: non garantiscono la ricostruzione esatta dell'ambiente utilizzato per la tesi. La revisione del repository e quella di liboqs sono identificabili; la corrispondenza esatta con i binari di esecuzione originali non è accertata. Le versioni del compilatore, di OpenSSL e delle dipendenze Python devono essere registrate per interpretare i nuovi risultati.

## Struttura del repository

| Percorso | Contenuto |
| --- | --- |
| [`src/`](src/) | Motori di benchmark C e funzioni di supporto |
| [`scripts/`](scripts/) | Automazione degli esperimenti e analisi Python |
| [`data/`](data/) | Risultati, tabelle e grafici archiviati |
| [`CMakeLists.txt`](CMakeLists.txt) | Configurazione della compilazione |
| [`build/`](build/) | Artefatti storici di compilazione, conservati come riferimento; non eseguirli |

## Autore e riferimento storico

**Antonio Molfese** — progetto di tesi magistrale in Ingegneria Informatica (LM-32).

Riferimento al codice e ai dati archiviati: [`snapshot-2026-01-24`](https://github.com/AntonioMolfese/pqc-benchmarks-framework/tree/snapshot-2026-01-24), commit `2a3766f751b5e9a351dfc7faee1db724f98bad8c`. Il tag identifica lo stato storico del repository, non un commit di esecuzione della tesi certificato.

Il contributo del progetto è il framework sperimentale di automazione, raccolta e confronto delle misure, non la progettazione di nuove primitive crittografiche.
