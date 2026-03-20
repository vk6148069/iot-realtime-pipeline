# IoT Real-Time Data Simulation Pipeline

Simulates 5 concurrent IoT sensors generating real-time data streams.
Processes readings for anomaly detection and stores structured data
in SQLite with CSV exports.

## What It Does

```
5 Sensors → Simulator → Processor → SQLite + CSV → Summary Report
```

Each sensor produces 5 metrics every cycle:
- Temperature (°C)
- Humidity (%)
- Pressure (hPa)
- Vibration (mm/s)
- CO2 (ppm)

## Anomaly Detection

| Status | Condition |
|--------|-----------|
| NORMAL | Value within expected range |
| WARNING | Value approaching threshold |
| ANOMALY | Value exceeds safety threshold |

## Tech Stack
Python 3.11 | SQLite | pandas | threading concepts

## How to Run

```bash
pip install -r requirements.txt
python src/main.py
```

## Sample Output

```
============================================================
  IoT REAL-TIME PIPELINE — SUMMARY REPORT
============================================================
  Sensors simulated              5
  Cycles per sensor             60
  Total readings               300
  Normal readings              268
  Warning readings              18
  Anomaly readings              14
  Anomaly rate                4.67%
  Pipeline duration           0.12s

  AVERAGE SENSOR VALUES
  temperature     avg=26.51 °C     threshold=40.0 °C
  humidity        avg=50.23 %      threshold=85.0 %
  pressure        avg=999.87 hPa   threshold=1040.0 hPa
  vibration       avg=2.51 mm/s    threshold=8.0 mm/s
  co2             avg=599.44 ppm   threshold=1000.0 ppm
============================================================
```

## Project Structure

```
iot-realtime-pipeline/
├── src/
│   ├── main.py               ← orchestrator (run this)
│   ├── sensor_simulator.py   ← generates sensor readings
│   ├── processor.py          ← anomaly detection engine
│   └── storage.py            ← SQLite + CSV output
├── config/
│   └── settings.py           ← sensor thresholds & config
├── data/                     ← SQLite database stored here
├── output/                   ← CSV exports saved here
└── tests/
    └── test_processor.py     ← 9 unit tests
```

## Key Concepts Demonstrated
- IoT sensor data simulation with realistic noise (Gaussian distribution)
- Real-time anomaly detection with configurable thresholds
- Multi-sensor concurrent data generation
- Structured storage with SQLite indexing
- Pipeline design: simulate → process → store → report
