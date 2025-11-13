# Control4 HVAC BMS Monitor WebSocket API Documentation

## Overview

The Control4 HVAC Generic BMS Monitor driver exposes a WebSocket API for retrieving historical sensor data. This document details the API structure, message formats, and parameters discovered through reverse engineering.

## Connection

### Endpoint
```
ws://YOUR_CONTROLLER_IP:13005/
```

Replace `YOUR_CONTROLLER_IP` with your Control4 controller's local IP address (e.g., `192.168.1.100`).

### Protocol
- **Transport**: WebSocket (RFC 6455)
- **Port**: 13005
- **Authentication**: None (local network access required)

## Message Types

### 1. SETUP_CONFIG (Received on Connect)

Initial configuration message sent by the server upon connection.

```json
{
  "type": "SETUP_CONFIG",
  "values": {
    "allowAccess": {
      "edit": true,
      "pc": true,
      "t3": true
    },
    "dashboardEnabled": true,
    "language": "en",
    "licenceState": true,
    "startWeek": "MONDAY",
    "timezone": "America/Chicago",
    "utcOffset": -21600
  }
}
```

### 2. USER_SCREENS (Received on Connect)

Contains device and variable definitions with display metadata.

```json
{
  "type": "USER_SCREENS",
  "values": {
    "screen_name": {
      "DEFAULT_VARS": {
        "device_id.variable_id": {
          "DEVICE_ID": 100,
          "DISPLAY_TYPE": "LINE",
          "GRAPH_TYPE": "GRAPH_LINE",
          "NAME": "VGVtcGVyYXR1cmUgKEYp",  // Base64 encoded
          "STYLE_TYPE": "TEMPERATURE",
          "VARIABLE_ID": 1130,
          "VARIABLE_NAME": "TEMPERATURE_F",
          "VAR_TYPE": "VAR_NUMBER"
        }
      }
    }
  }
}
```

**Note**: Device names in `NAME` field are Base64 encoded.

### 3. WATCHED_DEVICES (Received on Connect)

List of devices being monitored.

```json
{
  "type": "WATCHED_DEVICES",
  "values": [
    {
      "deviceId": 100,
      "deviceName": "TGl2aW5nIFJvb20=",  // Base64 encoded "Living Room"
      "proxy": "thermostatV2.c4i",
      "proxyId": 100,
      "vars": [...]
    }
  ]
}
```

### 4. GET_DATA (Request)

Request historical data for specified sensors.

```json
{
  "method": "GET_DATA",
  "from": 1672531200000,
  "to": 1735689600000,
  "utcOffset": -21600,
  "windowSize": "NONE",
  "scale": "MS",
  "vars": "100.1130,100.1138,200.1",
  "maximumElements": 100000,
  "uuid": "550e8400-e29b-41d4-a716-446655440000"
}
```

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `method` | string | Yes | Must be "GET_DATA" |
| `from` | integer | Yes | Start timestamp in milliseconds |
| `to` | integer | Yes | End timestamp in milliseconds |
| `utcOffset` | integer | Yes | UTC offset in seconds (e.g., -21600 for CST) |
| `windowSize` | string | Yes | Data aggregation level (see below) |
| `scale` | string | Yes | Time scale, use "MS" for milliseconds |
| `vars` | string | Yes | Comma-separated list of sensor IDs (device.variable) |
| `maximumElements` | integer | Yes | Maximum data points per sensor |
| `uuid` | string | Yes | Unique request identifier (UUID v4 recommended) |

#### windowSize Options

| Value | Description | Effect |
|-------|-------------|--------|
| `NONE` | No aggregation | Returns all raw data points |
| `HOUR_1` | Hourly | Returns hourly aggregated data |
| `DAY_1` | Daily | Returns daily aggregated data |
| `WEEK_1` | Weekly | Returns weekly aggregated data |
| `MONTH_1` | Monthly | Returns monthly aggregated data |
| `YEAR_1` | Yearly | Returns yearly aggregated data |

**Note**: In testing, `windowSize` did not affect data point count for most sensors, suggesting data is already stored at low frequency.

### 5. DEVICE_DATA (Response)

Historical data response containing time series values.

```json
{
  "type": "DEVICE_DATA",
  "uuid": "550e8400-e29b-41d4-a716-446655440000",
  "values": {
    "100.1130": {
      "values": [
        [1672531200, 72.5],
        [1672534800, 72.3],
        [1672538400, 72.1]
      ]
    },
    "100.1138": {
      "values": [
        [1672531200, 45],
        [1672534800, 46],
        [1672538400, 45]
      ]
    }
  }
}
```

#### Response Structure

- `type`: Always "DEVICE_DATA"
- `uuid`: Matches the request UUID
- `values`: Object keyed by sensor ID
  - Each sensor contains a `values` array
  - Each value is `[timestamp, reading]`
  - Timestamp is Unix epoch in seconds
  - Reading can be numeric or string

## Sensor ID Format

Sensor IDs follow the pattern: `{device_id}.{variable_id}`

### Common Variable IDs

| Variable ID | Name | Type | Description |
|-------------|------|------|-------------|
| 1 | TEMPERATURE_OUTDOOR | number | Outdoor temperature |
| 2 | TEMPERATURE_OUTDOOR_FORECAST | number | Forecasted outdoor temp |
| 3 | HUMIDITY_OUTDOOR | number | Outdoor humidity |
| 1100 | SCALE | string | Temperature scale (FAHRENHEIT/CELSIUS) |
| 1104 | HVAC_MODE | string | HVAC mode setting |
| 1107 | HVAC_STATE | string | Current HVAC state |
| 1130 | TEMPERATURE_F | number | Temperature in Fahrenheit |
| 1131 | TEMPERATURE_C | number | Temperature in Celsius |
| 1132 | HEAT_SETPOINT_F | number | Heating setpoint (°F) |
| 1133 | HEAT_SETPOINT_C | number | Heating setpoint (°C) |
| 1134 | COOL_SETPOINT_F | number | Cooling setpoint (°F) |
| 1135 | COOL_SETPOINT_C | number | Cooling setpoint (°C) |
| 1138 | HUMIDITY | number | Relative humidity (%) |

## Data Storage Limitations

Based on testing:

- **Historical Range**: ~13-14 months (414 days observed)
- **Maximum Points**: System returns up to `maximumElements` per sensor
- **Sampling Rate**: Varies by sensor type
  - Temperature/Humidity: ~30 minutes average
  - Outdoor data: ~1 hour average
  - Configuration values: Only on change

## Error Handling

The API does not return explicit error messages. Common issues:

1. **No response**: Invalid sensor IDs or connection issues
2. **Empty values**: Sensor has no historical data
3. **Partial data**: `maximumElements` limit reached

## Best Practices

1. **Request in batches**: Limit to 50-100 sensors per request
2. **Use NONE windowSize**: Get all available data points
3. **Set high maximumElements**: Use 100000 to avoid truncation
4. **Generate unique UUIDs**: Helps track requests in logs
5. **Handle empty responses**: Not all sensors have historical data

## Example Implementation

```python
import websocket
import json
import uuid
import time

def request_data(sensor_ids, days=365):
    ws_url = "ws://YOUR_CONTROLLER_IP:13005/"  # Replace with your controller IP
    
    def on_message(ws, message):
        data = json.loads(message)
        if data.get('type') == 'DEVICE_DATA':
            print(f"Received data for {len(data['values'])} sensors")
            ws.close()
    
    def on_open(ws):
        end_time = int(time.time() * 1000)
        start_time = end_time - (days * 24 * 60 * 60 * 1000)
        
        request = {
            "method": "GET_DATA",
            "from": start_time,
            "to": end_time,
            "utcOffset": -21600,
            "windowSize": "NONE",
            "scale": "MS",
            "vars": ",".join(sensor_ids),
            "maximumElements": 100000,
            "uuid": str(uuid.uuid4())
        }
        ws.send(json.dumps(request))
    
    ws = websocket.WebSocketApp(ws_url, on_message=on_message, on_open=on_open)
    ws.run_forever()

# Request data for multiple sensors
request_data(["100.1130", "100.1138", "200.1"])
```

## Security Considerations

- **No Authentication**: API has no authentication mechanism
- **Local Network Only**: Should only be accessible on local network
- **No Encryption**: WebSocket connection is not encrypted (ws://, not wss://)
- **No Rate Limiting**: No observed rate limiting on requests

## Version Information

This documentation is based on reverse engineering the Control4 HVAC Generic BMS Monitor driver:
- **Driver**: hvac_generic_bms_monitor_dc
- **Tested Version**: Unknown (2024-2025 timeframe)
- **WebSocket Port**: 13005

## Future Research

Areas for further investigation:

1. Write capabilities (if any)
2. Real-time data streaming
3. Alert/notification mechanisms
4. Additional message types
5. Configuration modification via API
