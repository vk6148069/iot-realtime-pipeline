"""
src/storage.py
--------------
Stores processed IoT sensor readings into:
  - SQLite database  (data/sensor_readings.db)
  - CSV file         (output/sensor_output.csv)
  - Anomaly CSV      (output/anomalies.csv)
"""

import sys
import csv
import sqlite3
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config.settings import (
    DB_FILE, OUTPUT_CSV, ANOMALY_LOG,
    DATA_DIR, OUTPUT_DIR, SENSOR_CONFIG
)

DATA_DIR.mkdir(parents=True,   exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def create_table() -> None:
    conn = sqlite3.connect(DB_FILE)
    cols = ", ".join(
        f"{m} REAL, {m}_status TEXT" for m in SENSOR_CONFIG
    )
    conn.execute(f"""
        CREATE TABLE IF NOT EXISTS sensor_readings (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            sensor_id      TEXT NOT NULL,
            cycle          INTEGER,
            timestamp      TEXT,
            {cols},
            overall_status TEXT,
            ingested_at    TEXT DEFAULT (datetime('now'))
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_sensor   ON sensor_readings(sensor_id)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_status   ON sensor_readings(overall_status)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_cycle    ON sensor_readings(cycle)")
    conn.commit()
    conn.close()


def insert_readings(records: list) -> int:
    if not records:
        return 0

    metrics      = list(SENSOR_CONFIG.keys())
    cols_val     = ", ".join(f"{m}, {m}_status" for m in metrics)
    num_cols     = 3 + len(metrics) * 2 + 1   # sensor_id, cycle, timestamp + metrics*2 + overall_status
    placeholders = ", ".join(["?"] * num_cols)

    conn = sqlite3.connect(DB_FILE)
    rows = []
    for r in records:
        row = [r["sensor_id"], r["cycle"], r["timestamp"]]
        for m in metrics:
            row += [r[m], r[f"{m}_status"]]
        row.append(r["overall_status"])
        rows.append(row)

    conn.executemany(
        f"INSERT INTO sensor_readings "
        f"(sensor_id, cycle, timestamp, {cols_val}, overall_status) "
        f"VALUES ({placeholders})",
        rows
    )
    conn.commit()
    count = conn.total_changes
    conn.close()
    return count


def save_csv(records: list) -> None:
    if not records:
        return
    with open(OUTPUT_CSV, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)


def save_anomalies_csv(anomalies: list) -> None:
    if not anomalies:
        with open(ANOMALY_LOG, "w") as f:
            f.write("No anomalies detected.\n")
        return
    with open(ANOMALY_LOG, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=anomalies[0].keys())
        writer.writeheader()
        writer.writerows(anomalies)
