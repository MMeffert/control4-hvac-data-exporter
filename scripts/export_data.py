#!/usr/bin/env python3
"""
HVAC BMS Data Exporter

Exports historical data from Control4 HVAC BMS Monitor via WebSocket.
Connects to the controller, requests all available historical data,
and saves it to a CSV file with device and variable names.
"""

import websocket
import json
import csv
import time
from datetime import datetime
import uuid

# Configuration
WS_URL = "ws://YOUR_CONTROLLER_IP:13005/"  # Replace with your controller's IP address
OUTPUT_FILE = "hvac_data_export.csv"
DEVICE_LIST_FILE = "device_variable_list.json"

# Load all sensors from device_variable_list.json
with open(DEVICE_LIST_FILE, 'r') as f:
    device_vars = json.load(f)

sensors = []
sensor_info = {}
for key, info in device_vars.items():
    sensor_id = f"{info['device_id']}.{info['variable_id']}"
    sensors.append(sensor_id)
    sensor_info[sensor_id] = f"{info['device_name']} - {info['variable_name']}"

print(f"Loaded {len(sensors)} sensor definitions")

received_data = []

def on_message(ws, message):
    """Handle incoming WebSocket messages"""
    data = json.loads(message)
    msg_type = data.get('type')
    print(f"Received message type: {msg_type}")
    
    if msg_type == 'DEVICE_DATA':
        values = data.get('values', {})
        for sensor_id, sensor_data in values.items():
            if 'values' in sensor_data:
                name = sensor_info.get(sensor_id, 'Unknown')
                for timestamp, value in sensor_data['values']:
                    dt = datetime.fromtimestamp(timestamp)
                    received_data.append([sensor_id, name, timestamp, dt.isoformat(), value])
        print(f"Received {len(received_data)} data points total")
        ws.close()

def on_open(ws):
    """Send data request when WebSocket connection opens"""
    # Request 2 years of data (730 days)
    end_time = int(time.time() * 1000)
    start_time = end_time - (730 * 24 * 60 * 60 * 1000)
    
    request = {
        "method": "GET_DATA",
        "from": start_time,
        "to": end_time,
        "utcOffset": -21600,  # Central Time
        "windowSize": "NONE",  # No aggregation - get all raw data points
        "scale": "MS",
        "vars": ",".join(sensors),
        "maximumElements": 100000,
        "uuid": str(uuid.uuid4())
    }
    
    print(f"Requesting data for {len(sensors)} sensors")
    print(f"Date range: {datetime.fromtimestamp(start_time/1000)} to {datetime.fromtimestamp(end_time/1000)}")
    ws.send(json.dumps(request))

# Connect and run
ws = websocket.WebSocketApp(WS_URL, on_message=on_message, on_open=on_open)
ws.run_forever()

# Write to CSV
with open(OUTPUT_FILE, 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['sensor_id', 'sensor_name', 'timestamp', 'datetime', 'value'])
    writer.writerows(received_data)

print(f"\nExported {len(received_data)} data points to {OUTPUT_FILE}")
print(f"Unique sensors in export: {len(set(row[0] for row in received_data))}")
