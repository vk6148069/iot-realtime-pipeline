"""
config/settings.py
------------------
All configuration for the IoT Real-Time Data Simulation Pipeline.
"""

from pathlib import Path

BASE_DIR   = Path(__file__).resolve().parent.parent
DATA_DIR   = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

# ── Sensor configuration ───────────────────────────────────────
NUM_SENSORS       = 5
SENSOR_INTERVAL   = 1.0   # seconds between readings
SIMULATION_CYCLES = 60    # total readings per sensor

# ── Sensor types and their normal ranges ──────────────────────
SENSOR_CONFIG = {
    "temperature": {"unit": "°C",  "min": 18.0, "max": 35.0, "anomaly_threshold": 40.0},
    "humidity":    {"unit": "%",   "min": 30.0, "max": 70.0, "anomaly_threshold": 85.0},
    "pressure":    {"unit": "hPa", "min": 980.0,"max": 1020.0,"anomaly_threshold": 1040.0},
    "vibration":   {"unit": "mm/s","min": 0.0,  "max": 5.0,  "anomaly_threshold": 8.0},
    "co2":         {"unit": "ppm", "min": 400.0,"max": 800.0, "anomaly_threshold": 1000.0},
}

# ── Output files ───────────────────────────────────────────────
DB_FILE         = DATA_DIR / "sensor_readings.db"
OUTPUT_CSV      = OUTPUT_DIR / "sensor_output.csv"
ANOMALY_LOG     = OUTPUT_DIR / "anomalies.csv"
SUMMARY_REPORT  = OUTPUT_DIR / "pipeline_summary.txt"
