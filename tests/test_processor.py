"""
tests/test_processor.py
-----------------------
Unit tests for sensor processor.
Run: python -m pytest tests/ -v
"""

import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.sensor_simulator import generate_reading, simulate_batch
from src.processor        import process_readings, get_summary, _get_status


def test_reading_has_all_metrics():
    r = generate_reading(0, 1)
    for key in ["sensor_id","cycle","timestamp","temperature",
                "humidity","pressure","vibration","co2"]:
        assert key in r

def test_sensor_id_format():
    r = generate_reading(0, 1)
    assert r["sensor_id"] == "SENSOR_01"
    r2 = generate_reading(4, 1)
    assert r2["sensor_id"] == "SENSOR_05"

def test_batch_size():
    batch = simulate_batch(num_sensors=3, cycles=10)
    assert len(batch) == 30

def test_normal_status():
    assert _get_status("temperature", 25.0) == "NORMAL"

def test_anomaly_status():
    assert _get_status("temperature", 45.0) == "ANOMALY"

def test_process_adds_status_columns():
    batch = simulate_batch(num_sensors=1, cycles=5)
    processed, _ = process_readings(batch)
    assert "overall_status" in processed[0]
    assert "temperature_status" in processed[0]

def test_anomaly_detected():
    # Force an anomalous reading
    fake = [{
        "sensor_id": "SENSOR_01", "cycle": 1,
        "timestamp": "2024-01-01 10:00:00",
        "temperature": 99.0,   # way above threshold
        "humidity":    50.0,
        "pressure":    1000.0,
        "vibration":   2.0,
        "co2":         600.0,
    }]
    processed, anomalies = process_readings(fake)
    assert len(anomalies) == 1
    assert processed[0]["overall_status"] == "ANOMALY"

def test_summary_keys():
    batch = simulate_batch(num_sensors=2, cycles=5)
    processed, _ = process_readings(batch)
    summary = get_summary(processed)
    for key in ["total_readings","normal_count","anomaly_count","anomaly_rate","averages"]:
        assert key in summary

def test_summary_total_correct():
    batch = simulate_batch(num_sensors=2, cycles=10)
    processed, _ = process_readings(batch)
    summary = get_summary(processed)
    assert summary["total_readings"] == 20
