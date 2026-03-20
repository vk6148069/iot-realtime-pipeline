"""
src/processor.py
----------------
Processes raw sensor readings:
  - Validates value ranges
  - Flags anomalies against thresholds
  - Adds status label per reading
  - Returns clean processed records
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config.settings import SENSOR_CONFIG


def _get_status(metric: str, value: float) -> str:
    """Return NORMAL / WARNING / ANOMALY for a metric value."""
    cfg      = SENSOR_CONFIG[metric]
    warn_hi  = cfg["max"] * 0.9 + cfg["anomaly_threshold"] * 0.1   # 90% of max
    if value >= cfg["anomaly_threshold"]:
        return "ANOMALY"
    elif value >= warn_hi or value < cfg["min"]:
        return "WARNING"
    return "NORMAL"


def process_readings(raw_readings: list) -> tuple:
    """
    Process a list of raw sensor readings.

    Returns:
        processed (list): all readings with status columns added
        anomalies (list): only the anomalous readings
    """
    processed = []
    anomalies = []

    for r in raw_readings:
        record    = dict(r)
        statuses  = []

        for metric in SENSOR_CONFIG:
            status = _get_status(metric, r[metric])
            record[f"{metric}_status"] = status
            statuses.append(status)

        # Overall record status = worst individual status
        if "ANOMALY" in statuses:
            record["overall_status"] = "ANOMALY"
            anomalies.append(record)
        elif "WARNING" in statuses:
            record["overall_status"] = "WARNING"
        else:
            record["overall_status"] = "NORMAL"

        processed.append(record)

    return processed, anomalies


def get_summary(processed: list) -> dict:
    """Return summary statistics across all processed readings."""
    total    = len(processed)
    anomaly  = sum(1 for r in processed if r["overall_status"] == "ANOMALY")
    warning  = sum(1 for r in processed if r["overall_status"] == "WARNING")
    normal   = total - anomaly - warning

    # Per-metric averages
    averages = {}
    for metric in SENSOR_CONFIG:
        vals = [r[metric] for r in processed]
        averages[metric] = round(sum(vals) / len(vals), 2) if vals else 0

    return {
        "total_readings": total,
        "normal_count":   normal,
        "warning_count":  warning,
        "anomaly_count":  anomaly,
        "anomaly_rate":   round(anomaly / total * 100, 2) if total else 0,
        "averages":       averages,
    }
