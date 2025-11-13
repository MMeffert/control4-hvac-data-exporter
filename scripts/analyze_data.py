#!/usr/bin/env python3
"""Comprehensive data analysis - frequency, gaps, ranges, and correlations"""

import csv
import json
from datetime import datetime, timedelta
from collections import defaultdict
import statistics

# Load device info
with open('device_variable_list.json', 'r') as f:
    device_vars = json.load(f)

# Collect data by sensor
sensor_data = defaultdict(lambda: {'timestamps': [], 'values': []})

print("Loading data...")
with open('hvac_data_export.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        sensor_id = row['sensor_id']
        timestamp = int(row['timestamp'])
        try:
            value = float(row['value'])
            sensor_data[sensor_id]['timestamps'].append(timestamp)
            sensor_data[sensor_id]['values'].append(value)
        except ValueError:
            # Skip non-numeric values
            sensor_data[sensor_id]['timestamps'].append(timestamp)

print(f"Loaded data for {len(sensor_data)} sensors\n")

# === 1. DATA FREQUENCY ANALYSIS ===
print("=" * 100)
print("DATA FREQUENCY ANALYSIS")
print("=" * 100)
print(f"{'Sensor ID':<15} {'Device - Variable':<50} {'Avg Interval':<15} {'Sampling Rate'}")
print("-" * 100)

frequency_stats = []
for sensor_id, data in sensor_data.items():
    timestamps = sorted(data['timestamps'])
    if len(timestamps) > 1:
        intervals = [timestamps[i+1] - timestamps[i] for i in range(len(timestamps)-1)]
        avg_interval = statistics.mean(intervals)
        
        # Get name
        device_id, variable_id = sensor_id.split('.')
        key = f"{device_id},{variable_id}"
        info = device_vars.get(key, {})
        name = f"{info.get('device_name', 'Unknown')} - {info.get('variable_name', 'Unknown')}"
        
        # Determine sampling rate
        if avg_interval < 300:
            rate = "< 5 min (high freq)"
        elif avg_interval < 3600:
            rate = f"~{int(avg_interval/60)} min"
        elif avg_interval < 86400:
            rate = f"~{int(avg_interval/3600)} hours"
        else:
            rate = f"~{int(avg_interval/86400)} days"
        
        frequency_stats.append((sensor_id, name, avg_interval, rate))

frequency_stats.sort(key=lambda x: x[2])
for sensor_id, name, avg_interval, rate in frequency_stats[:20]:
    interval_str = f"{int(avg_interval)}s"
    print(f"{sensor_id:<15} {name:<50} {interval_str:<15} {rate}")

# === 2. DATA GAPS DETECTION ===
print("\n" + "=" * 100)
print("DATA GAPS DETECTION (gaps > 24 hours)")
print("=" * 100)
print(f"{'Sensor ID':<15} {'Device - Variable':<50} {'Gap Duration':<15} {'Gap Start'}")
print("-" * 100)

gaps_found = []
for sensor_id, data in sensor_data.items():
    # Skip SCALE variables (they rarely change)
    device_id, variable_id = sensor_id.split('.')
    key = f"{device_id},{variable_id}"
    info = device_vars.get(key, {})
    variable_name = info.get('variable_name', '')
    
    if 'SCALE' in variable_name:
        continue
    
    timestamps = sorted(data['timestamps'])
    if len(timestamps) > 1:
        for i in range(len(timestamps)-1):
            gap = timestamps[i+1] - timestamps[i]
            if gap > 86400:  # > 24 hours
                name = f"{info.get('device_name', 'Unknown')} - {variable_name}"
                gap_days = gap / 86400
                gap_start = datetime.fromtimestamp(timestamps[i])
                gaps_found.append((sensor_id, name, gap_days, gap_start))

gaps_found.sort(key=lambda x: x[2], reverse=True)
for sensor_id, name, gap_days, gap_start in gaps_found[:20]:
    gap_str = f"{gap_days:.1f} days"
    print(f"{sensor_id:<15} {name:<50} {gap_str:<15} {gap_start.date()}")

if not gaps_found:
    print("No gaps > 24 hours found")

# === 3. VALUE RANGE ANALYSIS ===
print("\n" + "=" * 100)
print("VALUE RANGE ANALYSIS (numeric sensors only)")
print("=" * 100)
print(f"{'Sensor ID':<15} {'Device - Variable':<50} {'Min':<10} {'Max':<10} {'Avg':<10}")
print("-" * 100)

range_stats = []
for sensor_id, data in sensor_data.items():
    if data['values']:
        min_val = min(data['values'])
        max_val = max(data['values'])
        avg_val = statistics.mean(data['values'])
        
        device_id, variable_id = sensor_id.split('.')
        key = f"{device_id},{variable_id}"
        info = device_vars.get(key, {})
        name = f"{info.get('device_name', 'Unknown')} - {info.get('variable_name', 'Unknown')}"
        
        range_stats.append((sensor_id, name, min_val, max_val, avg_val))

range_stats.sort(key=lambda x: x[0])
for sensor_id, name, min_val, max_val, avg_val in range_stats[:30]:
    print(f"{sensor_id:<15} {name:<50} {min_val:<10.1f} {max_val:<10.1f} {avg_val:<10.1f}")

# === 4. TEMPERATURE CORRELATION ANALYSIS ===
print("\n" + "=" * 100)
print("TEMPERATURE SENSOR CORRELATION (rooms that track together)")
print("=" * 100)

# Get all temperature sensors
temp_sensors = {}
for sensor_id, data in sensor_data.items():
    if 'TEMPERATURE_F' in sensor_id or '.1130' in sensor_id:
        if data['values']:
            device_id, variable_id = sensor_id.split('.')
            key = f"{device_id},{variable_id}"
            info = device_vars.get(key, {})
            device_name = info.get('device_name', 'Unknown')
            temp_sensors[device_name] = data['values']

if len(temp_sensors) >= 2:
    print(f"Found {len(temp_sensors)} temperature sensors")
    print("\nAverage temperatures by room:")
    for room, values in sorted(temp_sensors.items()):
        avg_temp = statistics.mean(values)
        print(f"  {room:<40} {avg_temp:.1f}°F")
else:
    print("Not enough temperature sensors for correlation analysis")

# === 5. TIME-OF-DAY PATTERNS ===
print("\n" + "=" * 100)
print("TIME-OF-DAY PATTERNS (when do sensors record data?)")
print("=" * 100)
print(f"{'Sensor ID':<15} {'Device - Variable':<50} {'Pattern':<20}")
print("-" * 100)

time_patterns = []
for sensor_id, data in sensor_data.items():
    timestamps = data['timestamps']
    if len(timestamps) > 10:
        # Count data points by hour of day
        hour_counts = defaultdict(int)
        for ts in timestamps:
            hour = datetime.fromtimestamp(ts).hour
            hour_counts[hour] += 1
        
        # Determine pattern
        total = len(timestamps)
        max_hour_count = max(hour_counts.values())
        min_hour_count = min(hour_counts.values()) if hour_counts else 0
        
        # Calculate variance
        if len(hour_counts) > 0:
            avg_per_hour = total / 24
            variance = sum((count - avg_per_hour) ** 2 for count in hour_counts.values()) / len(hour_counts)
            
            if variance < avg_per_hour * 0.1:
                pattern = "Continuous (uniform)"
            elif max_hour_count > avg_per_hour * 2:
                peak_hours = [h for h, c in hour_counts.items() if c > avg_per_hour * 1.5]
                pattern = f"Event-driven (peaks: {','.join(map(str, sorted(peak_hours)[:3]))}h)"
            else:
                pattern = "Variable"
            
            device_id, variable_id = sensor_id.split('.')
            key = f"{device_id},{variable_id}"
            info = device_vars.get(key, {})
            name = f"{info.get('device_name', 'Unknown')} - {info.get('variable_name', 'Unknown')}"
            
            time_patterns.append((sensor_id, name, pattern, variance))

time_patterns.sort(key=lambda x: x[3], reverse=True)
for sensor_id, name, pattern, variance in time_patterns[:20]:
    print(f"{sensor_id:<15} {name:<50} {pattern:<20}")

# === 6. DATA COMPLETENESS REPORT ===
print("\n" + "=" * 100)
print("DATA COMPLETENESS REPORT")
print("=" * 100)
print(f"{'Sensor ID':<15} {'Device - Variable':<50} {'Expected':<10} {'Actual':<10} {'Complete %':<12}")
print("-" * 100)

completeness_stats = []
for sensor_id, data in sensor_data.items():
    timestamps = sorted(data['timestamps'])
    if len(timestamps) > 1:
        # Calculate expected data points based on average interval
        intervals = [timestamps[i+1] - timestamps[i] for i in range(len(timestamps)-1)]
        avg_interval = statistics.mean(intervals)
        
        # Calculate expected points over the full date range
        date_range = timestamps[-1] - timestamps[0]
        expected_points = int(date_range / avg_interval) + 1
        actual_points = len(timestamps)
        completeness = (actual_points / expected_points) * 100
        
        device_id, variable_id = sensor_id.split('.')
        key = f"{device_id},{variable_id}"
        info = device_vars.get(key, {})
        name = f"{info.get('device_name', 'Unknown')} - {info.get('variable_name', 'Unknown')}"
        
        completeness_stats.append((sensor_id, name, expected_points, actual_points, completeness))

completeness_stats.sort(key=lambda x: x[4])
for sensor_id, name, expected, actual, completeness in completeness_stats[:20]:
    print(f"{sensor_id:<15} {name:<50} {expected:<10} {actual:<10} {completeness:<12.1f}%")

print("\n" + "=" * 100)
print("ANALYSIS COMPLETE")
print("=" * 100)
