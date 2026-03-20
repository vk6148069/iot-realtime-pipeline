"""
src/sensor_simulator.py
-----------------------
Simulates 5 IoT sensors generating real-time data streams.
Each sensor produces temperature, humidity, pressure,
vibration, and CO2 readings with realistic noise and
occasional anomalies.
"""

import sys
import random
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config.settings import NUM_SENSORS, SENSOR_CONFIG


def _sensor_id(index: int) -> str:
    return f"SENSOR_{index+1:02d}"


def generate_reading(sensor_index: int, cycle: int) -> dict:
    """
    Generate one reading from one sensor.
    Occasionally injects anomalies (5% chance per reading).

    Returns:
        dict with sensor_id, cycle, timestamp, and all metric values
    """
    sensor_id  = _sensor_id(sensor_index)
    timestamp  = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    reading    = {
        "sensor_id": sensor_id,
        "cycle":     cycle,
        "timestamp": timestamp,
    }

    for metric, cfg in SENSOR_CONFIG.items():
        is_anomaly = random.random() < 0.05   # 5% anomaly chance
        if is_anomaly:
            # Push value above anomaly threshold
            value = round(cfg["anomaly_threshold"] + random.uniform(0.5, 5.0), 2)
        else:
            # Normal reading with small Gaussian noise
            mid   = (cfg["min"] + cfg["max"]) / 2
            sigma = (cfg["max"] - cfg["min"]) / 6
            value = round(max(cfg["min"], min(cfg["max"],
                          random.gauss(mid, sigma))), 2)
        reading[metric] = value

    return reading


def simulate_batch(num_sensors: int = NUM_SENSORS,
                   cycles: int = 60) -> list:
    """
    Simulate all sensors for a given number of cycles.

    Returns:
        list of reading dicts (num_sensors × cycles rows)
    """
    readings = []
    for cycle in range(1, cycles + 1):
        for sensor_idx in range(num_sensors):
            readings.append(generate_reading(sensor_idx, cycle))
    return readings
