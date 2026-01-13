#!/usr/bin/env python3
import os
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

SIG_CSV = Path(os.getenv("SIG_CSV", DATA / "results_sig.csv"))
KEM_CSV = Path(os.getenv("KEM_CSV", DATA / "results_kem.csv"))

FILTER_RUNS = os.getenv("FILTER_RUNS", "1") != "0"   # 1 => solo run\d+
SIG_MSG_LEN = int(os.getenv("SIG_MSG_LEN", "1024"))

SIG_BASELINE = os.getenv("SIG_BASELINE", "RSA-PSS-3072")
KEM_BASELINE = os.getenv("KEM_BASELINE", "X25519")


def load_csv(p: Path) -> pd.DataFrame:
    if not p.exists():
        raise FileNotFoundError(f"Missing: {p}")
    df = pd.read_csv(p)
    if FILTER_RUNS and "run_id" in df.columns:
        df = df[df["run_id"].astype(str).str.match(r"^run\d+$")]
    return df


def ops_per_sec(us: float) -> float:
    if pd.isna(us) or us <= 0:
        return float("nan")
    return 1_000_000.0 / us


def build_sig_summary(sig: pd.DataFrame) -> pd.DataFrame:
    # focus su msg_len fisso (come stai già plottando)
    sig = sig[sig["msg_len"] == SIG_MSG_LEN].copy()

    agg = (
        sig.groupby(["scheme", "library", "hash_mode"], as_index=False)
           .agg(
               keygen_us=("keygen_mean_us", "median"),
               sign_us=("sign_mean_us", "median"),
               verify_us=("verify_mean_us", "median"),
               pk_bytes=("pk_bytes", "median"),
               sk_bytes=("sk_bytes", "median"),
               sig_bytes=("sig_bytes", "median"),
               rss_peak_kb=("rss_peak_kb", "median"),
           )
    )

    # derived sizes
    agg["pk_plus_sig_bytes"] = agg["pk_bytes"] + agg["sig_bytes"]

    # throughput
    agg["keygen_per_s"] = agg["keygen_us"].apply(ops_per_sec)
    agg["sign_per_s"] = agg["sign_us"].apply(ops_per_sec)
    agg["verify_per_s"] = agg["verify_us"].apply(ops_per_sec)

    # ratios vs RSA baseline (per hash_mode)
    # baseline preso indipendentemente dalla library: scegliamo la prima occorrenza che matcha scheme+hash_mode
    base = agg[agg["scheme"] == SIG_BASELINE][["hash_mode", "keygen_us", "sign_us", "verify_us", "pk_plus_sig_bytes"]].copy()
    base = base.rename(columns={
        "keygen_us": "base_keygen_us",
        "sign_us": "base_sign_us",
        "verify_us": "base_verify_us",
        "pk_plus_sig_bytes": "base_pk_plus_sig_bytes",
    })

    out = agg.merge(base, on="hash_mode", how="left")

    out["slowdown_keygen_vs_rsa"] = out["keygen_us"] / out["base_keygen_us"]
    out["slowdown_sign_vs_rsa"] = out["sign_us"] / out["base_sign_us"]
    out["slowdown_verify_vs_rsa"] = out["verify_us"] / out["base_verify_us"]
    out["pk+sig_ratio_vs_rsa"] = out["pk_plus_sig_bytes"] / out["base_pk_plus_sig_bytes"]

    # colonne utili per ordinare/leggere
    out["msg_len"] = SIG_MSG_LEN
    return out


def build_kem_summary(kem: pd.DataFrame) -> pd.DataFrame:
    agg = (
        kem.groupby(["scheme", "library"], as_index=False)
           .agg(
               keypair_us=("keypair_mean_us", "median"),
               encaps_us=("encaps_mean_us", "median"),
               decaps_us=("decaps_mean_us", "median"),
               pk_bytes=("pk_bytes", "median"),
               sk_bytes=("sk_bytes", "median"),
               ct_bytes=("ct_bytes", "median"),
               ss_bytes=("ss_bytes", "median"),
               rss_peak_kb=("rss_peak_kb", "median"),
           )
    )

    agg["pk_plus_ct_bytes"] = agg["pk_bytes"] + agg["ct_bytes"]

    # throughput
    agg["keypair_per_s"] = agg["keypair_us"].apply(ops_per_sec)
    agg["encaps_per_s"] = agg["encaps_us"].apply(ops_per_sec)
    agg["decaps_per_s"] = agg["decaps_us"].apply(ops_per_sec)

    # ratios vs X25519 baseline
    base = agg[agg["scheme"] == KEM_BASELINE][["keypair_us", "encaps_us", "decaps_us", "pk_plus_ct_bytes"]].copy()
    # se ci sono più righe (es. più library), prendiamo la prima
    if len(base) > 0:
        base = base.iloc[[0]].copy()
    base = base.rename(columns={
        "keypair_us": "base_keypair_us",
        "encaps_us": "base_encaps_us",
        "decaps_us": "base_decaps_us",
        "pk_plus_ct_bytes": "base_pk_plus_ct_bytes",
    })

    # merge “cross join” semplice: aggiungiamo le colonne base a tutte le righe
    for c in base.columns:
        agg[c] = float(base[c].iloc[0]) if len(base) else float("nan")

    agg["slowdown_keypair_vs_x25519"] = agg["keypair_us"] / agg["base_keypair_us"]
    agg["slowdown_encaps_vs_x25519"] = agg["encaps_us"] / agg["base_encaps_us"]
    agg["slowdown_decaps_vs_x25519"] = agg["decaps_us"] / agg["base_decaps_us"]
    agg["pk+ct_ratio_vs_x25519"] = agg["pk_plus_ct_bytes"] / agg["base_pk_plus_ct_bytes"]

    return agg


def main():
    sig = load_csv(SIG_CSV)
    kem = load_csv(KEM_CSV)

    sig_sum = build_sig_summary(sig)
    kem_sum = build_kem_summary(kem)

    out_sig = DATA / f"summary_sig_msg{SIG_MSG_LEN}.csv"
    out_kem = DATA / "summary_kem.csv"

    sig_sum.to_csv(out_sig, index=False)
    kem_sum.to_csv(out_kem, index=False)

    print(f"[✓] Wrote {out_sig}  (rows={len(sig_sum)})")
    print(f"[✓] Wrote {out_kem}  (rows={len(kem_sum)})")

    # mini-report a schermo
    if (sig_sum["scheme"] == SIG_BASELINE).any():
        print(f"[i] SIG baseline: {SIG_BASELINE} @ msg_len={SIG_MSG_LEN}")
    else:
        print(f"[!] SIG baseline not found: {SIG_BASELINE}")

    if (kem_sum["scheme"] == KEM_BASELINE).any():
        print(f"[i] KEM baseline: {KEM_BASELINE}")
    else:
        print(f"[!] KEM baseline not found: {KEM_BASELINE}")


if __name__ == "__main__":
    main()
