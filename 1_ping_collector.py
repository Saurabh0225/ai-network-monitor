#!/usr/bin/env python3
"""
1_ping_collector.py -- Cross-platform ping collector
Pings a configurable list of targets every 5 seconds for 5 minutes,
logs results to network_log.csv, and prints live output.
"""

import csv
import os
import platform
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta


# ----------------------------------------------
# Configuration
# ----------------------------------------------
PING_INTERVAL_SEC = 5        # seconds between ping rounds
TOTAL_DURATION_SEC = 5 * 60  # total collection window (5 minutes)
OUTPUT_CSV = "network_log.csv"

# Default targets (gateway is auto-detected and prepended)
DEFAULT_TARGETS = ["8.8.8.8", "1.1.1.1", "google.com"]


# ----------------------------------------------
# Gateway detection
# ----------------------------------------------
def detect_default_gateway() -> str | None:
    """Auto-detect the default gateway IP based on the current OS."""
    system = platform.system().lower()
    try:
        if system == "windows":
            # Try 'ipconfig' first
            output = subprocess.check_output(
                ["ipconfig"], text=True, timeout=10, stderr=subprocess.DEVNULL
            )
            for line in output.splitlines():
                if "default gateway" in line.lower():
                    match = re.search(r"(\d{1,3}(?:\.\d{1,3}){3})", line)
                    if match:
                        return match.group(1)

            # Fallback: 'route print 0.0.0.0' -- more reliable when ipconfig
            # only shows IPv6 gateways or blanks.
            try:
                output = subprocess.check_output(
                    ["route", "print", "0.0.0.0"],
                    text=True, timeout=10, stderr=subprocess.DEVNULL,
                )
                for line in output.splitlines():
                    # Lines like:  0.0.0.0  0.0.0.0  10.172.127.29  10.172.127.155  55
                    parts = line.split()
                    if len(parts) >= 3 and parts[0] == "0.0.0.0" and parts[1] == "0.0.0.0":
                        gw = parts[2]
                        if re.match(r"\d{1,3}(?:\.\d{1,3}){3}$", gw):
                            return gw
            except (subprocess.SubprocessError, FileNotFoundError):
                pass

        elif system == "darwin":
            # macOS: 'route -n get default'
            output = subprocess.check_output(
                ["route", "-n", "get", "default"],
                text=True, timeout=10, stderr=subprocess.DEVNULL,
            )
            for line in output.splitlines():
                if "gateway" in line.lower():
                    match = re.search(r"(\d{1,3}(?:\.\d{1,3}){3})", line)
                    if match:
                        return match.group(1)

        else:
            # Linux: 'ip route'
            output = subprocess.check_output(
                ["ip", "route"], text=True, timeout=10, stderr=subprocess.DEVNULL
            )
            for line in output.splitlines():
                if line.startswith("default"):
                    match = re.search(r"via\s+(\d{1,3}(?:\.\d{1,3}){3})", line)
                    if match:
                        return match.group(1)

    except (subprocess.SubprocessError, FileNotFoundError) as exc:
        print(f"[WARN] Could not auto-detect gateway: {exc}")

    return None


# ----------------------------------------------
# Ping helpers
# ----------------------------------------------
def ping_target(target: str) -> tuple[float | None, str]:
    """
    Ping *target* once using the system ping command.
    Returns (latency_ms | None, status) where status is 'UP' or 'DOWN'.
    """
    system = platform.system().lower()

    # Build the command: -n 1 on Windows, -c 1 elsewhere
    if system == "windows":
        cmd = ["ping", "-n", "1", "-w", "3000", target]
    else:
        cmd = ["ping", "-c", "1", "-W", "3", target]

    try:
        output = subprocess.check_output(
            cmd, text=True, timeout=10, stderr=subprocess.DEVNULL
        )
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError):
        return None, "DOWN"

    # Try to extract latency from the output
    latency = _parse_latency(output, system)
    if latency is not None:
        return latency, "UP"
    return None, "DOWN"


def _parse_latency(output: str, system: str) -> float | None:
    """Extract the round-trip latency in ms from ping output."""
    if system == "windows":
        # e.g. "Reply from 8.8.8.8: bytes=32 time=12ms TTL=117"
        #       or "time<1ms"
        match = re.search(r"time[=<](\d+(?:\.\d+)?)\s*ms", output, re.IGNORECASE)
    else:
        # e.g. "time=12.3 ms"
        match = re.search(r"time[=](\d+(?:\.\d+)?)\s*ms", output, re.IGNORECASE)

    if match:
        return float(match.group(1))
    return None


# ----------------------------------------------
# Main collection loop
# ----------------------------------------------
def main() -> None:
    # Build target list
    targets = list(DEFAULT_TARGETS)
    gateway = detect_default_gateway()
    if gateway:
        targets.insert(0, gateway)
        print(f"[INFO] Detected default gateway: {gateway}")
    else:
        print("[WARN] Could not detect default gateway -- skipping gateway target.")

    if not targets:
        print("[ERROR] No targets to ping. Exiting.")
        sys.exit(1)

    print(f"[INFO] Targets: {targets}")
    print(f"[INFO] Interval: {PING_INTERVAL_SEC}s | Duration: {TOTAL_DURATION_SEC}s")
    print(f"[INFO] Output:   {OUTPUT_CSV}")
    print("=" * 72)

    # Prepare CSV
    csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), OUTPUT_CSV)
    file_exists = os.path.isfile(csv_path)
    csvfile = open(csv_path, "a", newline="", encoding="utf-8")
    writer = csv.writer(csvfile)
    if not file_exists or os.path.getsize(csv_path) == 0:
        writer.writerow(["timestamp", "target", "latency_ms", "status"])

    start = datetime.now()
    end_time = start + timedelta(seconds=TOTAL_DURATION_SEC)
    round_num = 0

    try:
        while datetime.now() < end_time:
            round_num += 1
            round_start = time.time()
            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            for target in targets:
                latency, status = ping_target(target)
                latency_str = f"{latency:.2f}" if latency is not None else ""
                writer.writerow([ts, target, latency_str, status])

                # Live console output (ASCII symbols for Windows cp1252 compat)
                lat_display = f"{latency:.2f} ms" if latency is not None else "timeout"
                symbol = "+" if status == "UP" else "-"
                print(f"  [{symbol}] {ts}  {target:<20s}  {lat_display:<12s}  {status}")

            csvfile.flush()

            # Sleep for remainder of the interval
            elapsed = time.time() - round_start
            sleep_time = max(0, PING_INTERVAL_SEC - elapsed)
            if datetime.now() + timedelta(seconds=sleep_time) < end_time:
                time.sleep(sleep_time)
            else:
                break

    except KeyboardInterrupt:
        print("\n[INFO] Interrupted by user -- saving collected data.")
    finally:
        csvfile.close()

    total_rows = round_num * len(targets)
    print("=" * 72)
    print(f"[DONE] Collected ~{total_rows} pings -> {csv_path}")


if __name__ == "__main__":
    main()
