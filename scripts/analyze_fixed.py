#!/usr/bin/env python3
import os
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

import re
import textwrap

# Plot rendering
FIGSIZE = (11.5, 4.8)  # tuned for thesis pages
TICK_FONTSIZE = 9

def _pretty_scheme_label(s: str) -> str:
    """Shorten/format scheme names for x-axis tick labels."""
    if s is None:
        return ""
    s = str(s)
    # Common cleanups
    s = s.replace("-simple", "")  # SPHINCS+ variants
    # Split into head + param (best effort)
    if s.startswith("RSA-PSS-"):
        return "RSA-PSS\n" + s.split("-")[-1]
    if s.startswith("Falcon-"):
        return "Falcon\n" + s.split("-")[-1]
    if s.startswith("ML-DSA-"):
        return "ML-DSA\n" + s.split("-")[-1]
    if s.startswith("SPHINCS+"):
        # e.g., SPHINCS+-SHA2-128s -> SPHINCS+\nSHA2-128s
        s2 = s.replace("SPHINCS+-", "SPHINCS+ ")
        parts = s2.split()
        if len(parts) >= 2:
            return parts[0] + "\n" + " ".join(parts[1:])
        return "SPHINCS+"
    # Generic fallback: wrap long labels
    s = re.sub(r"\s+", " ", s).strip()
    return textwrap.fill(s, width=14)

# =========================
# Config
# =========================
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

SIG_CSV = Path(os.getenv("SIG_CSV", DATA_DIR / "results_sig.csv"))
KEM_CSV = Path(os.getenv("KEM_CSV", DATA_DIR / "results_kem.csv"))
OUT_DIR = Path(os.getenv("OUT_DIR", DATA_DIR))

# 1 => considera solo run1/run2/run3... (consigliato per tesi)
# 0 => include anche smoke/test ecc.
FILTER_RUNS = os.getenv("FILTER_RUNS", "1") != "0"

# Per SIG plottiamo e tabelliamo solo un msg_len (default 1024)
SIG_MSG_LEN = int(os.getenv("SIG_MSG_LEN", "1024"))

# Baseline
SIG_BASELINE = os.getenv("SIG_BASELINE", "RSA-PSS-3072")
KEM_BASELINE = os.getenv("KEM_BASELINE", "X25519")


# =========================
# Helpers
# =========================
def _load_csv(path: Path) -> pd.DataFrame | None:
    if not path.exists():
        print(f"[!] Missing CSV: {path}")
        return None
    df = pd.read_csv(path)
    if FILTER_RUNS and "run_id" in df.columns:
        df = df[df["run_id"].astype(str).str.match(r"^run\d+$")]
    return df


def _savefig(name: str):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / name

    # Make sure tick labels / titles are not clipped in the exported PNG.
    # `bbox_inches="tight"` tends to work better than relying on `tight_layout()` alone
    # when labels are rotated or multi-line.
    plt.tight_layout()
    plt.savefig(out, dpi=250, bbox_inches="tight", pad_inches=0.05)
    plt.close()
    print(f"[✓] Wrote {out}")


def _ops_per_s(us: float) -> float:
    if pd.isna(us) or us <= 0:
        return float("nan")
    return 1_000_000.0 / us


def _scheme_sort_key(s: str) -> tuple:
    # Ordine “leggibile” nei plot
    if s == "X25519":
        return (0, s)
    if "ML-KEM" in s:
        return (1, s)
    if "HQC" in s:
        return (2, s)

    if "RSA" in s:
        return (0, s)
    if "Falcon" in s:
        return (1, s)
    if "ML-DSA" in s:
        return (2, s)
    if "SPHINCS" in s:
        return (3, s)

    return (9, s)


def _median_group(df: pd.DataFrame, by: list[str], agg_map: dict) -> pd.DataFrame:
    return df.groupby(by, as_index=False).agg(**agg_map)


# =========================
# Summary builders
# =========================
def build_sig_summary(sig: pd.DataFrame) -> pd.DataFrame:
    needed = {
        "scheme", "library", "hash_mode", "msg_len",
        "keygen_mean_us", "sign_mean_us", "verify_mean_us",
        "pk_bytes", "sk_bytes", "sig_bytes",
    }
    miss = needed - set(sig.columns)
    if miss:
        raise ValueError(f"SIG missing columns: {miss}")

    sig = sig[sig["msg_len"] == SIG_MSG_LEN].copy()
    if sig.empty:
        raise ValueError(f"No SIG rows for msg_len={SIG_MSG_LEN}")

    agg_map = dict(
        keygen_us=("keygen_mean_us", "median"),
        sign_us=("sign_mean_us", "median"),
        verify_us=("verify_mean_us", "median"),
        pk_bytes=("pk_bytes", "median"),
        sk_bytes=("sk_bytes", "median"),
        sig_bytes=("sig_bytes", "median"),
    )

    # p95 + rss se presenti
    if "keygen_p95_us" in sig.columns:
        agg_map["keygen_p95"] = ("keygen_p95_us", "median")
    if "sign_p95_us" in sig.columns:
        agg_map["sign_p95"] = ("sign_p95_us", "median")
    if "verify_p95_us" in sig.columns:
        agg_map["verify_p95"] = ("verify_p95_us", "median")
    if "rss_peak_kb" in sig.columns:
        agg_map["rss_peak_kb"] = ("rss_peak_kb", "median")

    out = _median_group(sig, ["scheme", "library", "hash_mode"], agg_map)

    # fallback p95 se mancanti (così le tabelle hanno sempre colonne)
    if "keygen_p95" not in out.columns:
        out["keygen_p95"] = out["keygen_us"]
    if "sign_p95" not in out.columns:
        out["sign_p95"] = out["sign_us"]
    if "verify_p95" not in out.columns:
        out["verify_p95"] = out["verify_us"]
    if "rss_peak_kb" not in out.columns:
        out["rss_peak_kb"] = float("nan")

    # Derived size
    out["pk_plus_sig_bytes"] = out["pk_bytes"] + out["sig_bytes"]

    # Throughput
    out["keygen_per_s"] = out["keygen_us"].apply(_ops_per_s)
    out["sign_per_s"] = out["sign_us"].apply(_ops_per_s)
    out["verify_per_s"] = out["verify_us"].apply(_ops_per_s)

    # Slowdown vs RSA baseline (per hash_mode)
    out["slowdown_keygen_vs_rsa"] = float("nan")
    out["slowdown_sign_vs_rsa"] = float("nan")
    out["slowdown_verify_vs_rsa"] = float("nan")
    out["pk+sig_ratio_vs_rsa"] = float("nan")

    for hm in sorted(out["hash_mode"].unique()):
        base = out[(out["hash_mode"] == hm) & (out["scheme"] == SIG_BASELINE)]
        if base.empty:
            print(f"[!] SIG baseline not found for hash_mode={hm}: {SIG_BASELINE}")
            continue
        # se multiple library, mediana tra righe baseline
        base_row = base.median(numeric_only=True)

        mask = out["hash_mode"] == hm
        out.loc[mask, "slowdown_keygen_vs_rsa"] = out.loc[mask, "keygen_us"] / base_row["keygen_us"]
        out.loc[mask, "slowdown_sign_vs_rsa"] = out.loc[mask, "sign_us"] / base_row["sign_us"]
        out.loc[mask, "slowdown_verify_vs_rsa"] = out.loc[mask, "verify_us"] / base_row["verify_us"]
        out.loc[mask, "pk+sig_ratio_vs_rsa"] = out.loc[mask, "pk_plus_sig_bytes"] / base_row["pk_plus_sig_bytes"]

    out["msg_len"] = SIG_MSG_LEN

    # Ordina
    out["__k"] = out["scheme"].astype(str).map(_scheme_sort_key)
    out = out.sort_values(by=["hash_mode", "__k", "scheme", "library"]).drop(columns="__k")

    return out


def build_kem_summary(kem: pd.DataFrame) -> pd.DataFrame:
    needed = {
        "scheme", "library",
        "keypair_mean_us", "encaps_mean_us", "decaps_mean_us",
        "pk_bytes", "sk_bytes", "ct_bytes", "ss_bytes",
    }
    miss = needed - set(kem.columns)
    if miss:
        raise ValueError(f"KEM missing columns: {miss}")

    agg_map = dict(
        keypair_us=("keypair_mean_us", "median"),
        encaps_us=("encaps_mean_us", "median"),
        decaps_us=("decaps_mean_us", "median"),
        pk_bytes=("pk_bytes", "median"),
        sk_bytes=("sk_bytes", "median"),
        ct_bytes=("ct_bytes", "median"),
        ss_bytes=("ss_bytes", "median"),
    )

    if "keypair_p95_us" in kem.columns:
        agg_map["keypair_p95"] = ("keypair_p95_us", "median")
    if "encaps_p95_us" in kem.columns:
        agg_map["encaps_p95"] = ("encaps_p95_us", "median")
    if "decaps_p95_us" in kem.columns:
        agg_map["decaps_p95"] = ("decaps_p95_us", "median")
    if "rss_peak_kb" in kem.columns:
        agg_map["rss_peak_kb"] = ("rss_peak_kb", "median")

    out = _median_group(kem, ["scheme", "library"], agg_map)

    if "keypair_p95" not in out.columns:
        out["keypair_p95"] = out["keypair_us"]
    if "encaps_p95" not in out.columns:
        out["encaps_p95"] = out["encaps_us"]
    if "decaps_p95" not in out.columns:
        out["decaps_p95"] = out["decaps_us"]
    if "rss_peak_kb" not in out.columns:
        out["rss_peak_kb"] = float("nan")

    out["pk_plus_ct_bytes"] = out["pk_bytes"] + out["ct_bytes"]

    out["keypair_per_s"] = out["keypair_us"].apply(_ops_per_s)
    out["encaps_per_s"] = out["encaps_us"].apply(_ops_per_s)
    out["decaps_per_s"] = out["decaps_us"].apply(_ops_per_s)

    # Slowdown vs X25519 baseline (unico baseline)
    base = out[out["scheme"] == KEM_BASELINE]
    if base.empty:
        print(f"[!] KEM baseline not found: {KEM_BASELINE}")
        out["slowdown_keypair_vs_x25519"] = float("nan")
        out["slowdown_encaps_vs_x25519"] = float("nan")
        out["slowdown_decaps_vs_x25519"] = float("nan")
        out["pk+ct_ratio_vs_x25519"] = float("nan")
    else:
        base_row = base.median(numeric_only=True)
        out["slowdown_keypair_vs_x25519"] = out["keypair_us"] / base_row["keypair_us"]
        out["slowdown_encaps_vs_x25519"] = out["encaps_us"] / base_row["encaps_us"]
        out["slowdown_decaps_vs_x25519"] = out["decaps_us"] / base_row["decaps_us"]
        out["pk+ct_ratio_vs_x25519"] = out["pk_plus_ct_bytes"] / base_row["pk_plus_ct_bytes"]

    out["__k"] = out["scheme"].astype(str).map(_scheme_sort_key)
    out = out.sort_values(by=["__k", "scheme", "library"]).drop(columns="__k")

    return out


# =========================
# Pretty tables (CSV “da tesi”)
# =========================
def export_pretty_sig_tables(sig_sum: pd.DataFrame):
    pretty_map = {
        "scheme": "Algoritmo",
        "library": "Libreria",
        "hash_mode": "Modalità hash",
        "msg_len": "Lunghezza messaggio (B)",

        "keygen_us": "Tempo keygen (µs) [mediana]",
        "sign_us": "Tempo firma (µs) [mediana]",
        "verify_us": "Tempo verifica (µs) [mediana]",

        "keygen_p95": "Tempo keygen (µs) [p95]",
        "sign_p95": "Tempo firma (µs) [p95]",
        "verify_p95": "Tempo verifica (µs) [p95]",

        "keygen_per_s": "Throughput keygen (op/s)",
        "sign_per_s": "Throughput firma (op/s)",
        "verify_per_s": "Throughput verifica (op/s)",

        "pk_bytes": "Chiave pubblica (B)",
        "sk_bytes": "Chiave privata (B)",
        "sig_bytes": "Firma (B)",
        "pk_plus_sig_bytes": "Overhead SIG (pk+sig) (B)",

        "slowdown_keygen_vs_rsa": f"Slowdown keygen vs {SIG_BASELINE} (×)",
        "slowdown_sign_vs_rsa": f"Slowdown firma vs {SIG_BASELINE} (×)",
        "slowdown_verify_vs_rsa": f"Slowdown verifica vs {SIG_BASELINE} (×)",
        "pk+sig_ratio_vs_rsa": f"Ratio (pk+sig) vs {SIG_BASELINE} (×)",

        "rss_peak_kb": "Memoria RSS picco (KB)",
    }

    cols_order = [
        "scheme", "library", "hash_mode", "msg_len",
        "keygen_us", "sign_us", "verify_us",
        "keygen_p95", "sign_p95", "verify_p95",
        "keygen_per_s", "sign_per_s", "verify_per_s",
        "pk_bytes", "sig_bytes", "pk_plus_sig_bytes",
        "slowdown_sign_vs_rsa", "slowdown_verify_vs_rsa", "pk+sig_ratio_vs_rsa",
        "rss_peak_kb",
    ]
    cols_order = [c for c in cols_order if c in sig_sum.columns]

    pretty_all = sig_sum[cols_order].rename(columns=pretty_map)
    out_all = DATA_DIR / f"tabella_SIG_msg{SIG_MSG_LEN}_tutti.csv"
    pretty_all.to_csv(out_all, index=False)
    print(f"[✓] Wrote {out_all}")

    for hm in ["sha256", "none"]:
        sub = sig_sum[sig_sum["hash_mode"] == hm]
        if sub.empty:
            continue
        pretty = sub[cols_order].rename(columns=pretty_map)
        out = DATA_DIR / f"tabella_SIG_msg{SIG_MSG_LEN}_{hm}.csv"
        pretty.to_csv(out, index=False)
        print(f"[✓] Wrote {out}")


def export_pretty_kem_table(kem_sum: pd.DataFrame):
    pretty_map = {
        "scheme": "Algoritmo",
        "library": "Libreria",

        "keypair_us": "Tempo keypair (µs) [mediana]",
        "encaps_us": "Tempo encaps (µs) [mediana]",
        "decaps_us": "Tempo decaps (µs) [mediana]",

        "keypair_p95": "Tempo keypair (µs) [p95]",
        "encaps_p95": "Tempo encaps (µs) [p95]",
        "decaps_p95": "Tempo decaps (µs) [p95]",

        "keypair_per_s": "Throughput keypair (op/s)",
        "encaps_per_s": "Throughput encaps (op/s)",
        "decaps_per_s": "Throughput decaps (op/s)",

        "pk_bytes": "Chiave pubblica (B)",
        "sk_bytes": "Chiave privata (B)",
        "ct_bytes": "Ciphertext (B)",
        "ss_bytes": "Shared secret (B)",
        "pk_plus_ct_bytes": "Overhead KEM (pk+ct) (B)",

        "slowdown_keypair_vs_x25519": f"Slowdown keypair vs {KEM_BASELINE} (×)",
        "slowdown_encaps_vs_x25519": f"Slowdown encaps vs {KEM_BASELINE} (×)",
        "slowdown_decaps_vs_x25519": f"Slowdown decaps vs {KEM_BASELINE} (×)",
        "pk+ct_ratio_vs_x25519": f"Ratio (pk+ct) vs {KEM_BASELINE} (×)",

        "rss_peak_kb": "Memoria RSS picco (KB)",
    }

    cols_order = [
        "scheme", "library",
        "keypair_us", "encaps_us", "decaps_us",
        "keypair_p95", "encaps_p95", "decaps_p95",
        "keypair_per_s", "encaps_per_s", "decaps_per_s",
        "pk_bytes", "ct_bytes", "pk_plus_ct_bytes",
        "slowdown_encaps_vs_x25519", "slowdown_decaps_vs_x25519", "pk+ct_ratio_vs_x25519",
        "rss_peak_kb",
    ]
    cols_order = [c for c in cols_order if c in kem_sum.columns]

    pretty = kem_sum[cols_order].rename(columns=pretty_map)
    out = DATA_DIR / "tabella_KEM.csv"
    pretty.to_csv(out, index=False)
    print(f"[✓] Wrote {out}")


# =========================
# Plotting
# =========================
def plot_kem(kem_sum: pd.DataFrame):
    labels = [_pretty_scheme_label(r.scheme) for r in kem_sum.itertuples()]
    x = list(range(len(labels)))
    w = 0.26

    # Times (log)
    plt.figure(figsize=FIGSIZE)
    plt.title("KEM: tempi (mediana) scala logaritmica")
    plt.ylabel("Tempo (µs, log)")
    plt.yscale("log")
    plt.bar([i - w for i in x], kem_sum["keypair_us"], width=w, label="keypair")
    plt.bar([i for i in x], kem_sum["encaps_us"], width=w, label="encaps")
    plt.bar([i + w for i in x], kem_sum["decaps_us"], width=w, label="decaps")
    plt.xticks(x, labels, rotation=0, fontsize=TICK_FONTSIZE)
    plt.legend()
    _savefig("kem_times_ops_log.png")

    # Throughput (log)
    plt.figure(figsize=FIGSIZE)
    plt.title("KEM: throughput (op/s) scala logaritmica")
    plt.ylabel("Operazioni al secondo (log)")
    plt.yscale("log")
    plt.bar([i - w for i in x], kem_sum["keypair_per_s"], width=w, label="keypair/s")
    plt.bar([i for i in x], kem_sum["encaps_per_s"], width=w, label="encaps/s")
    plt.bar([i + w for i in x], kem_sum["decaps_per_s"], width=w, label="decaps/s")
    plt.xticks(x, labels, rotation=0, fontsize=TICK_FONTSIZE)
    plt.legend()
    _savefig("kem_throughput_log.png")

    # Bandwidth proxy pk+ct (linear + log)
    plt.figure(figsize=FIGSIZE)
    plt.title("KEM: proxy banda (pk + ct) — lineare")
    plt.ylabel("Byte")
    plt.bar(x, kem_sum["pk_plus_ct_bytes"])
    plt.xticks(x, labels, rotation=0, fontsize=TICK_FONTSIZE)
    _savefig("kem_bandwidth_pkct_linear.png")

    plt.figure(figsize=FIGSIZE)
    plt.title("KEM: proxy banda (pk + ct) scala logaritmica")
    plt.ylabel("Byte (log)")
    plt.yscale("log")
    plt.bar(x, kem_sum["pk_plus_ct_bytes"])
    plt.xticks(x, labels, rotation=0, fontsize=TICK_FONTSIZE)
    _savefig("kem_bandwidth_pkct_log.png")

    # Slowdown vs baseline (log) — solo se baseline presente
    if kem_sum["slowdown_encaps_vs_x25519"].notna().any():
        plt.figure(figsize=FIGSIZE)
        plt.title(f"KEM: slowdown vs {KEM_BASELINE} scala logaritmica")
        plt.ylabel("Slowdown (×, log)")
        plt.yscale("log")
        plt.axhline(1.0, linestyle="--", linewidth=1)
        plt.bar([i - w for i in x], kem_sum["slowdown_keypair_vs_x25519"], width=w, label="keypair")
        plt.bar([i for i in x], kem_sum["slowdown_encaps_vs_x25519"], width=w, label="encaps")
        plt.bar([i + w for i in x], kem_sum["slowdown_decaps_vs_x25519"], width=w, label="decaps")
        plt.xticks(x, labels, rotation=0, fontsize=TICK_FONTSIZE)
        plt.legend()
        _savefig("kem_slowdown_vs_baseline_log.png")

        plt.figure(figsize=FIGSIZE)
        plt.title(f"KEM: ratio (pk+ct) vs {KEM_BASELINE} scala logaritmica")
        plt.ylabel("Ratio (×, log)")
        plt.yscale("log")
        plt.axhline(1.0, linestyle="--", linewidth=1)
        plt.bar(x, kem_sum["pk+ct_ratio_vs_x25519"])
        plt.xticks(x, labels, rotation=0, fontsize=TICK_FONTSIZE)
        _savefig("kem_bandwidth_ratio_vs_baseline_log.png")


def plot_sig(sig_sum: pd.DataFrame):
    # Per ogni hash_mode: tempi + throughput + slowdown (log)
    for hm in ["sha256", "none"]:
        sub = sig_sum[sig_sum["hash_mode"] == hm].copy()
        if sub.empty:
            continue

        labels = [_pretty_scheme_label(r.scheme) for r in sub.itertuples()]
        x = list(range(len(labels)))
        w = 0.26

        # Times (log)
        plt.figure(figsize=FIGSIZE)
        plt.title(f"SIG: tempi @ msg_len={SIG_MSG_LEN}, hash={hm} scala logaritmica")
        plt.ylabel("Tempo (µs, log)")
        plt.yscale("log")
        plt.bar([i - w for i in x], sub["keygen_us"], width=w, label="keygen")
        plt.bar([i for i in x], sub["sign_us"], width=w, label="firma")
        plt.bar([i + w for i in x], sub["verify_us"], width=w, label="verifica")
        plt.xticks(x, labels, rotation=0, fontsize=TICK_FONTSIZE)
        plt.legend()
        _savefig(f"sig_times_ops_msg{SIG_MSG_LEN}_{hm}_log.png")

        # Throughput (log)
        plt.figure(figsize=FIGSIZE)
        plt.title(f"SIG: throughput @ msg_len={SIG_MSG_LEN}, hash={hm} scala logaritmica")
        plt.ylabel("Operazioni al secondo (log)")
        plt.yscale("log")
        plt.bar([i - w for i in x], sub["keygen_per_s"], width=w, label="keygen/s")
        plt.bar([i for i in x], sub["sign_per_s"], width=w, label="firma/s")
        plt.bar([i + w for i in x], sub["verify_per_s"], width=w, label="verifica/s")
        plt.xticks(x, labels, rotation=0, fontsize=TICK_FONTSIZE)
        plt.legend()
        _savefig(f"sig_throughput_msg{SIG_MSG_LEN}_{hm}_log.png")

        # Slowdown vs RSA (log) — solo se baseline presente per quel hash_mode
        if sub["slowdown_sign_vs_rsa"].notna().any():
            plt.figure(figsize=FIGSIZE)
            plt.title(f"SIG: slowdown vs {SIG_BASELINE} @ msg_len={SIG_MSG_LEN}, hash={hm} scala logaritmica")
            plt.ylabel("Slowdown (×, log)")
            plt.yscale("log")
            plt.axhline(1.0, linestyle="--", linewidth=1)
            plt.bar([i - w for i in x], sub["slowdown_keygen_vs_rsa"], width=w, label="keygen")
            plt.bar([i for i in x], sub["slowdown_sign_vs_rsa"], width=w, label="firma")
            plt.bar([i + w for i in x], sub["slowdown_verify_vs_rsa"], width=w, label="verifica")
            plt.xticks(x, labels, rotation=0, fontsize=TICK_FONTSIZE)
            plt.legend()
            _savefig(f"sig_slowdown_vs_rsa_msg{SIG_MSG_LEN}_{hm}_log.png")

            plt.figure(figsize=FIGSIZE)
            plt.title(f"SIG: ratio (pk+sig) vs {SIG_BASELINE} @ msg_len={SIG_MSG_LEN}, hash={hm} scala logaritmica")
            plt.ylabel("Ratio (×, log)")
            plt.yscale("log")
            plt.axhline(1.0, linestyle="--", linewidth=1)
            plt.bar(x, sub["pk+sig_ratio_vs_rsa"])
            plt.xticks(x, labels, rotation=0, fontsize=TICK_FONTSIZE)
            _savefig(f"sig_pkplussig_ratio_vs_rsa_msg{SIG_MSG_LEN}_{hm}_log.png")

    # Dimensioni (pk vs sig) — una riga per algoritmo (prendo sha256 se c'è, altrimenti la prima)
    sizes = (
        sig_sum.sort_values(by=["scheme", "hash_mode"], ascending=[True, True])
               .groupby("scheme", as_index=False)
               .first()
    )
    sizes["__k"] = sizes["scheme"].astype(str).map(_scheme_sort_key)
    sizes = sizes.sort_values(by="__k").drop(columns="__k")

    labels = [_pretty_scheme_label(r.scheme) for r in sizes.itertuples()]
    x = list(range(len(labels)))
    w = 0.38

    plt.figure(figsize=FIGSIZE)
    plt.title("SIG: dimensioni (pk vs firma) scala logaritmica")
    plt.ylabel("Byte (log)")
    plt.yscale("log")
    plt.bar([i - w/2 for i in x], sizes["pk_bytes"], width=w, label="pk")
    plt.bar([i + w/2 for i in x], sizes["sig_bytes"], width=w, label="firma")
    plt.xticks(x, labels, rotation=0, fontsize=TICK_FONTSIZE)
    plt.legend()
    _savefig("sig_sizes_pk_sig_log.png")


# =========================
# MAIN
# =========================
def main():
    sig = _load_csv(SIG_CSV)
    kem = _load_csv(KEM_CSV)

    if sig is None or sig.empty:
        print("[!] No SIG data.")
    if kem is None or kem.empty:
        print("[!] No KEM data.")

    # Summary + plots + pretty tables
    if sig is not None and not sig.empty:
        sig_sum = build_sig_summary(sig)

        out_sig = DATA_DIR / f"summary_sig_msg{SIG_MSG_LEN}.csv"
        sig_sum.to_csv(out_sig, index=False)
        print(f"[✓] Wrote {out_sig} (rows={len(sig_sum)})")

        plot_sig(sig_sum)
        export_pretty_sig_tables(sig_sum)

    if kem is not None and not kem.empty:
        kem_sum = build_kem_summary(kem)

        out_kem = DATA_DIR / "summary_kem.csv"
        kem_sum.to_csv(out_kem, index=False)
        print(f"[✓] Wrote {out_kem} (rows={len(kem_sum)})")

        plot_kem(kem_sum)
        export_pretty_kem_table(kem_sum)


if __name__ == "__main__":
    main()