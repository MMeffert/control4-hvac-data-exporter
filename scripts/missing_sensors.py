#!/usr/bin/env python3
"""Find sensors that have no historical data"""

import csv
import json
from collections import defaultdict

# Load all defined sensors
with open('device_variable_list.json', 'r') as f:
    device_vars = json.load(f)

all_sensors = set()
for key, info in device_vars.items():
    sensor_id = f"{info['device_id']}.{info['variable_id']}"
    all_sensors.add(sensor_id)

# Load sensors with data
sensors_with_data = set()
with open('hvac_data_export.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        sensors_with_data.add(row['sensor_id'])

# Find missing sensors
missing_sensors = all_sensors - sensors_with_data

print(f"Total defined sensors: {len(all_sensors)}")
print(f"Sensors with data: {len(sensors_with_data)}")
print(f"Sensors WITHOUT data: {len(missing_sensors)}")
print("\n" + "=" * 100)
print("SENSORS WITHOUT HISTORICAL DATA")
print("=" * 100)
print(f"{'Sensor ID':<15} {'Device Name':<35} {'Variable Name':<30}")
print("-" * 100)

# Group by variable type
missing_by_variable = defaultdict(list)

for sensor_id in sorted(missing_sensors):
    device_id, variable_id = sensor_id.split('.')
    key = f"{device_id},{variable_id}"
    info = device_vars.get(key, {})
    device_name = info.get('device_name', 'Unknown')
    variable_name = info.get('variable_name', 'Unknown')
    
    missing_by_variable[variable_name].append((sensor_id, device_name, variable_name))
    print(f"{sensor_id:<15} {device_name:<35} {variable_name:<30}")

print("\n" + "=" * 100)
print("SUMMARY BY VARIABLE TYPE")
print("=" * 100)
print(f"{'Variable Name':<30} {'Count':<10} {'Reason'}")
print("-" * 100)

# Explain why certain variables might not have data
explanations = {
    'SCALE': 'Configuration value (rarely changes)',
    'HVAC_MODE': 'Configuration value (rarely changes)',
    'HVAC_STATE': 'State value (may not be logged)',
    'COOL_SETPOINT_F': 'Setpoint (only changes when adjusted)',
    'COOL_SETPOINT_C': 'Setpoint (only changes when adjusted)',
    'HEAT_SETPOINT_F': 'Setpoint (only changes when adjusted)',
    'HEAT_SETPOINT_C': 'Setpoint (only changes when adjusted)',
    'TEMPERATURE_C': 'Duplicate of F (if system uses Fahrenheit)',
    'HUMIDITY': 'May not be installed/enabled',
    'TEMPERATURE_F': 'May not be installed/enabled',
}

for variable_name in sorted(missing_by_variable.keys()):
    count = len(missing_by_variable[variable_name])
    reason = explanations.get(variable_name, 'Unknown - may be new device')
    print(f"{variable_name:<30} {count:<10} {reason}")

print("\n" + "=" * 100)
