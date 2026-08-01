#!/usr/bin/env python3
"""
2_analyze_anomalies.py -- Anomaly detection & visualisation
Loads network_log.csv, runs IsolationForest per target to flag latency
anomalies, produces a chart and a summary CSV.
"""

import os
import sys

import matplotlib
matplotlib.use("Agg")  # headless backend -- no GUI needed
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
from sklearn.ensemble import IsolationForest


# ----------------------------------------------
# Configuration
# ----------------------------------------------
INPUT_CSV = "network_log.csv"
CHART_FILE = "network_health_chart.png"
SUMMARY_CSV = "anomaly_summary.csv"
CONTAMINATION = 0.15


# ----------------------------------------------
# Helpers
# ----------------------------------------------
def _base_dir() -> str:
    return os.path.dirname(os.path.abspath(__file__))


def load_data(path: str) -> pd.DataFrame:
    """Load and validate network_log.csv."""
    if not os.path.isfile(path):
        print(f"[ERROR] '{path}' not found. Run 1_ping_collector.py first.")
        sys.exit(1)

    df = pd.read_csv(path)

    if df.empty:
        print("[ERROR] network_log.csv is empty -- nothing to analyse.")
        sys.exit(1)

    required = {"timestamp", "target", "latency_ms", "status"}
    if not required.issubset(df.columns):
        print(f"[ERROR] CSV is missing required columns: {required - set(df.columns)}")
        sys.exit(1)

    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df["latency_ms"] = pd.to_numeric(df["latency_ms"], errors="coerce")
    return df


# ----------------------------------------------
# Anomaly detection
# ----------------------------------------------
def detect_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """Run IsolationForest per target; adds an 'anomaly' boolean column."""
    df = df.copy()
    df["anomaly"] = False

    for target, group in df.groupby("target"):
        valid = group["latency_ms"].notna()
        valid_idx = group.index[valid]

        if valid_idx.empty:
            print(f"  [SKIP] {target}: no valid latency data")
            continue

        X = group.loc[valid_idx, ["latency_ms"]].values

        if len(X) < 5:
            print(f"  [SKIP] {target}: too few samples ({len(X)})")
            continue

        iso = IsolationForest(contamination=CONTAMINATION, random_state=42)
        preds = iso.fit_predict(X)  # -1 = anomaly, 1 = normal
        df.loc[valid_idx, "anomaly"] = preds == -1

        n_anom = (preds == -1).sum()
        print(f"  [OK]   {target}: {n_anom}/{len(X)} anomalies flagged")

    return df


# ----------------------------------------------
# Charting
# ----------------------------------------------
def plot_chart(df: pd.DataFrame, out_path: str) -> None:
    """One subplot per target -- latency over time, anomalies in red."""
    targets = df["target"].unique()
    n = len(targets)
    if n == 0:
        print("[WARN] No targets to plot.")
        return

    fig, axes = plt.subplots(n, 1, figsize=(14, 4 * n), sharex=False)
    if n == 1:
        axes = [axes]

    fig.suptitle("Network Health -- Latency Over Time", fontsize=16, fontweight="bold", y=1.01)

    for ax, target in zip(axes, targets):
        grp = df[df["target"] == target].copy()

        normal = grp[~grp["anomaly"] & grp["latency_ms"].notna()]
        anomal = grp[grp["anomaly"] & grp["latency_ms"].notna()]
        down   = grp[grp["status"] == "DOWN"]

        ax.plot(
            normal["timestamp"], normal["latency_ms"],
            marker="o", markersize=3, linewidth=1, color="#2196F3", label="Normal",
        )
        ax.scatter(
            anomal["timestamp"], anomal["latency_ms"],
            color="red", s=40, zorder=5, label="Anomaly",
        )
        if not down.empty:
            ax.scatter(
                down["timestamp"], [0] * len(down),
                color="gray", marker="x", s=30, zorder=4, label="Timeout/DOWN",
            )

        ax.set_ylabel("Latency (ms)")
        ax.set_title(target, fontsize=12)
        ax.legend(loc="upper right", fontsize=8)
        ax.grid(True, alpha=0.3)
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M:%S"))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=30, ha="right")

    plt.tight_layout()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"\n[SAVED] Chart -> {out_path}")


# ----------------------------------------------
# Summary CSV
# ----------------------------------------------
def build_summary(df: pd.DataFrame, out_path: str) -> None:
    """Per-target summary: avg latency, max latency, anomaly count, packet loss %."""
    rows = []
    for target, grp in df.groupby("target"):
        total = len(grp)
        down_count = (grp["status"] == "DOWN").sum()
        valid_lat = grp["latency_ms"].dropna()

        rows.append({
            "target": target,
            "avg_latency_ms": round(valid_lat.mean(), 2) if not valid_lat.empty else None,
            "max_latency_ms": round(valid_lat.max(), 2) if not valid_lat.empty else None,
            "anomaly_count": int(grp["anomaly"].sum()),
            "packet_loss_pct": round(100 * down_count / total, 2) if total > 0 else 0.0,
        })

    summary = pd.DataFrame(rows)
    summary.to_csv(out_path, index=False)
    print(f"[SAVED] Summary -> {out_path}")
    print()
    print(summary.to_string(index=False))


# ----------------------------------------------
# Main
# ----------------------------------------------
def main() -> None:
    base = _base_dir()
    csv_path = os.path.join(base, INPUT_CSV)
    chart_path = os.path.join(base, CHART_FILE)
    summary_path = os.path.join(base, SUMMARY_CSV)

    print("=" * 60)
    print("  Network Anomaly Analysis")
    print("=" * 60)

    df = load_data(csv_path)
    print(f"\n[INFO] Loaded {len(df)} rows from {INPUT_CSV}")
    print(f"[INFO] Targets found: {df['target'].unique().tolist()}")
    print(f"[INFO] IsolationForest contamination = {CONTAMINATION}\n")

    df = detect_anomalies(df)
    plot_chart(df, chart_path)
    build_summary(df, summary_path)

    print("\n[DONE] Analysis complete.")


if __name__ == "__main__":
    main()
