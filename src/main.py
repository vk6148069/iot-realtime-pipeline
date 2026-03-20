"""
src/main.py
-----------
ORCHESTRATOR — runs the full IoT pipeline:
  1. Simulate sensor data
  2. Process & detect anomalies
  3. Store in SQLite + CSV
  4. Print summary report

Run:  python src/main.py
"""

import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.sensor_simulator import simulate_batch
from src.processor        import process_readings, get_summary
from src.storage          import create_table, insert_readings, save_csv, save_anomalies_csv
from config.settings      import (
    NUM_SENSORS, SIMULATION_CYCLES, SENSOR_CONFIG,
    OUTPUT_CSV, ANOMALY_LOG, DB_FILE, SUMMARY_REPORT, OUTPUT_DIR
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def print_summary(summary: dict, elapsed: float) -> None:
    sep = "=" * 60
    lines = []
    lines.append(f"\n{sep}")
    lines.append("  IoT REAL-TIME PIPELINE — SUMMARY REPORT")
    lines.append(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(sep)
    lines.append(f"  {'Sensors simulated':<30} {NUM_SENSORS}")
    lines.append(f"  {'Cycles per sensor':<30} {SIMULATION_CYCLES}")
    lines.append(f"  {'Total readings':<30} {summary['total_readings']}")
    lines.append(f"  {'Normal readings':<30} {summary['normal_count']}")
    lines.append(f"  {'Warning readings':<30} {summary['warning_count']}")
    lines.append(f"  {'Anomaly readings':<30} {summary['anomaly_count']}")
    lines.append(f"  {'Anomaly rate':<30} {summary['anomaly_rate']}%")
    lines.append(f"  {'Pipeline duration':<30} {elapsed:.2f}s")
    lines.append(f"\n  AVERAGE SENSOR VALUES")
    lines.append("-" * 60)
    for metric, avg in summary["averages"].items():
        unit = SENSOR_CONFIG[metric]["unit"]
        thr  = SENSOR_CONFIG[metric]["anomaly_threshold"]
        lines.append(f"  {metric:<15} avg={avg:>8} {unit:<5}  threshold={thr} {unit}")
    lines.append(sep)
    lines.append(f"  Outputs saved:")
    lines.append(f"    SQLite  → {DB_FILE}")
    lines.append(f"    CSV     → {OUTPUT_CSV}")
    lines.append(f"    Anomaly → {ANOMALY_LOG}")
    lines.append(f"{sep}\n")

    report = "\n".join(lines)
    print(report)

    with open(SUMMARY_REPORT, "w") as f:
        f.write(report)


def main():
    import time
    start = time.time()

    print("\n" + "=" * 60)
    print("  IoT REAL-TIME DATA SIMULATION PIPELINE")
    print("=" * 60)

    # Step 1 — Setup
    print("\n[1/4] Setting up database...")
    create_table()
    print("      SQLite table ready.")

    # Step 2 — Simulate
    print(f"\n[2/4] Simulating {NUM_SENSORS} sensors × {SIMULATION_CYCLES} cycles...")
    raw = simulate_batch(NUM_SENSORS, SIMULATION_CYCLES)
    print(f"      {len(raw)} raw readings generated.")

    # Step 3 — Process
    print("\n[3/4] Processing readings & detecting anomalies...")
    processed, anomalies = process_readings(raw)
    summary = get_summary(processed)
    print(f"      Normal  : {summary['normal_count']}")
    print(f"      Warning : {summary['warning_count']}")
    print(f"      Anomaly : {summary['anomaly_count']} ({summary['anomaly_rate']}%)")

    # Step 4 — Store
    print("\n[4/4] Storing data...")
    inserted = insert_readings(processed)
    save_csv(processed)
    save_anomalies_csv(anomalies)
    print(f"      {inserted} rows → SQLite")
    print(f"      {len(processed)} rows → CSV")
    print(f"      {len(anomalies)} anomalies → anomalies.csv")

    elapsed = time.time() - start
    print_summary(summary, elapsed)


if __name__ == "__main__":
    main()
