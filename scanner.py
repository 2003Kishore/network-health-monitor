"""
scanner.py
Scans a list of network devices (from devices.csv), checks their live
status (up/down) and latency, and writes results to a SQLite database
and a CSV log for historical tracking.

Usage:
    python scanner.py
"""

import csv
import sqlite3
import time
from datetime import datetime
from ping3 import ping

DB_PATH = "network_health.db"
DEVICES_CSV = "devices.csv"
LOG_CSV = "logs/scan_history.csv"


def init_db():
    """Create the results table if it doesn't exist."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS scan_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_name TEXT,
            ip TEXT,
            role TEXT,
            status TEXT,
            latency_ms REAL,
            timestamp TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def load_devices(path=DEVICES_CSV):
    """Load the device inventory from CSV."""
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def scan_device(ip, timeout=2):
    """
    Ping a single device. Returns (status, latency_ms).
    status is 'UP' or 'DOWN'.
    """
    try:
        result = ping(ip, timeout=timeout, unit="ms")
        if result is None or result is False:
            return "DOWN", None
        return "UP", round(result, 2)
    except Exception:
        return "DOWN", None


def run_scan():
    """Scan all devices, store results in DB + CSV, return results list."""
    devices = load_devices()
    results = []
    timestamp = datetime.now().isoformat(timespec="seconds")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    for device in devices:
        status, latency = scan_device(device["ip"])
        row = {
            "device_name": device["device_name"],
            "ip": device["ip"],
            "role": device["role"],
            "status": status,
            "latency_ms": latency,
            "timestamp": timestamp,
        }
        results.append(row)

        cur.execute(
            """INSERT INTO scan_results
               (device_name, ip, role, status, latency_ms, timestamp)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (row["device_name"], row["ip"], row["role"],
             row["status"], row["latency_ms"], row["timestamp"]),
        )

    conn.commit()
    conn.close()

    # Also append to a flat CSV log for easy viewing / Excel import
    write_header = True
    try:
        with open(LOG_CSV, "r"):
            write_header = False
    except FileNotFoundError:
        pass

    with open(LOG_CSV, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        if write_header:
            writer.writeheader()
        writer.writerows(results)

    return results


def print_summary(results):
    """Pretty console summary of the latest scan."""
    from tabulate import tabulate

    table = [
        [r["device_name"], r["ip"], r["role"], r["status"],
         f'{r["latency_ms"]} ms' if r["latency_ms"] else "-"]
        for r in results
    ]
    print(f"\nScan completed at {results[0]['timestamp']}")
    print(tabulate(table, headers=["Device", "IP", "Role", "Status", "Latency"]))

    up = sum(1 for r in results if r["status"] == "UP")
    print(f"\n{up}/{len(results)} devices UP")


if __name__ == "__main__":
    init_db()
    results = run_scan()
    print_summary(results)
