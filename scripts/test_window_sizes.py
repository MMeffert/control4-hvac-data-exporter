#!/usr/bin/env python3
"""Test different windowSize values to see how they affect data output"""

import websocket
import json
import time
from datetime import datetime
import uuid

WS_URL = "ws://YOUR_CONTROLLER_IP:13005/"  # Replace with your controller's IP address

# Test with a single sensor to see differences
TEST_SENSOR = "647.1138"  # Master Bedroom - Humidity (30,077 points - highest frequency)

results = {}

def test_window_size(window_size):
    """Test a specific window size and return data point count"""
    received_count = 0
    
    def on_message(ws, message):
        nonlocal received_count
        data = json.loads(message)
        if data.get('type') == 'DEVICE_DATA':
            values = data.get('values', {})
            for sensor_id, sensor_data in values.items():
                if 'values' in sensor_data:
                    received_count += len(sensor_data['values'])
            ws.close()
    
    def on_open(ws):
        end_time = int(time.time() * 1000)
        start_time = end_time - (730 * 24 * 60 * 60 * 1000)  # 2 years
        
        request = {
            "method": "GET_DATA",
            "from": start_time,
            "to": end_time,
            "utcOffset": -21600,
            "windowSize": window_size,
            "scale": "MS",
            "vars": TEST_SENSOR,
            "maximumElements": 100000,
            "uuid": str(uuid.uuid4())
        }
        ws.send(json.dumps(request))
    
    ws = websocket.WebSocketApp(WS_URL, on_message=on_message, on_open=on_open)
    ws.run_forever()
    
    return received_count

# Test different window sizes
window_sizes = ["NONE", "HOUR_1", "DAY_1", "WEEK_1", "MONTH_1"]

print(f"Testing window sizes for sensor: {TEST_SENSOR}")
print(f"Time range: 1 year")
print("-" * 60)

for ws in window_sizes:
    print(f"Testing windowSize: {ws}...", end=" ", flush=True)
    count = test_window_size(ws)
    results[ws] = count
    print(f"{count} data points")

print("-" * 60)
print("\nResults Summary:")
for ws, count in results.items():
    print(f"  {ws:12} : {count:6} data points")
