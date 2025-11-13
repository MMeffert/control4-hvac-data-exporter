#!/usr/bin/env python3
"""Analyze data by sensor - show data points and date ranges per device and variable"""

import csv
import json
from datetime import datetime
from collections import defaultdict

# Load device names
with open('device_variable_list.json', 'r') as f:
    device_vars = json.load(f)

device_names = {}
for key, info in device_vars.items():
    device_id = info['device_id']
    if device_id not in device_names:
        device_names[device_id] = info['device_name']

# Collect data by sensor (device.variable)
data_by_sensor = defaultdict(list)

with open('hvac_data_export.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        sensor_id = row['sensor_id']
        data_by_sensor[sensor_id].append(int(row['timestamp']))

print(f"Total sensors with data: {len(data_by_sensor)}")
print(f"\nData by sensor:")
print("-" * 120)
print(f"{'Sensor ID':<15} {'Device Name':<30} {'Variable':<20} {'Points':>8} {'Date Range':<30} {'Days':>6}")
print("-" * 120)

sensor_stats = []
for sensor_id in sorted(data_by_sensor.keys()):
    timestamps = data_by_sensor[sensor_id]
    if timestamps:
        min_ts = min(timestamps)
        max_ts = max(timestamps)
        min_date = datetime.fromtimestamp(min_ts)
        max_date = datetime.fromtimestamp(max_ts)
        days = (max_ts - min_ts) / 86400
        
        # Get device and variable info
        device_id, variable_id = sensor_id.split('.')
        device_name = device_names.get(device_id, 'Unknown')
        
        # Get variable name from device_vars
        key = f"{device_id},{variable_id}"
        variable_name = device_vars.get(key, {}).get('variable_name', 'Unknown')
        
        sensor_stats.append((sensor_id, device_name, variable_name, len(timestamps), min_date, max_date, days))

# Sort by number of data points (descending)
sensor_stats.sort(key=lambda x: x[3], reverse=True)

for sensor_id, device_name, variable_name, count, min_date, max_date, days in sensor_stats:
    date_range = f"{min_date.date()} to {max_date.date()}"
    print(f"{sensor_id:<15} {device_name:<30} {variable_name:<20} {count:>8} {date_range:<30} {days:>6.0f}")

print("-" * 120)
total_points = sum(len(timestamps) for timestamps in data_by_sensor.values())
print(f"Total data points: {total_points:,}")
