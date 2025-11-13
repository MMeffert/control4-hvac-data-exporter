#!/usr/bin/env python3
"""
Check Export Data

Analyzes the exported HVAC data to show:
- Total sensors with data
- Date range for each sensor
- Number of data points per sensor
"""

import csv
from datetime import datetime
from collections import defaultdict

INPUT_FILE = "hvac_data_export.csv"

data_by_sensor = defaultdict(list)

with open(INPUT_FILE, 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        data_by_sensor[row['sensor_id']].append(int(row['timestamp']))

print(f"Total sensors with data: {len(data_by_sensor)}")
print(f"\nData range by sensor:")
print("-" * 100)

for sensor_id in sorted(data_by_sensor.keys()):
    timestamps = data_by_sensor[sensor_id]
    if timestamps:
        min_ts = min(timestamps)
        max_ts = max(timestamps)
        min_date = datetime.fromtimestamp(min_ts)
        max_date = datetime.fromtimestamp(max_ts)
        days = (max_ts - min_ts) / 86400
        print(f"{sensor_id:20} {len(timestamps):8} points  {min_date.date()} to {max_date.date()}  ({days:.0f} days)")

all_timestamps = [ts for timestamps in data_by_sensor.values() for ts in timestamps]
if all_timestamps:
    overall_min = datetime.fromtimestamp(min(all_timestamps))
    overall_max = datetime.fromtimestamp(max(all_timestamps))
    overall_days = (max(all_timestamps) - min(all_timestamps)) / 86400
    print("-" * 100)
    print(f"Overall range: {overall_min.date()} to {overall_max.date()} ({overall_days:.0f} days)")
    print(f"Total data points: {len(all_timestamps):,}")
