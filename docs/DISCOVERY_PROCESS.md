# Discovery Process

This document details how we reverse-engineered the Control4 HVAC BMS Monitor WebSocket API.

## Initial Challenge

The Control4 HVAC BMS Monitor stores historical temperature and humidity data, but there was no documented way to export this data for migration to other platforms.

## Discovery Steps

### 1. Web Interface Analysis

The system has a web interface accessible at `http://CONTROLLER_IP/driver/hvac_generic_bms_monitor_dc/dist/index.html`

**Key Findings:**
- Interface displays graphs of historical data
- Data must be retrieved from somewhere
- No obvious REST API endpoints

### 2. Chrome DevTools Network Tab

Using Chrome DevTools (F12) → Network tab:

**Discovery:**
- Found WebSocket connection to `ws://CONTROLLER_IP:13005/`
- Web interface uses this to fetch data
- Messages are JSON format (not proprietary binary)

### 3. WebSocket Message Analysis

Captured messages in the Network → WS tab:

**Initial Messages (on connect):**
1. `SETUP_CONFIG` - System configuration
2. `USER_SCREENS` - Device and variable definitions
3. `WATCHED_DEVICES` - List of monitored devices

**Data Request Format:**
```json
{
  "method": "GET_DATA",
  "from": <timestamp_ms>,
  "to": <timestamp_ms>,
  "vars": "device.variable,device.variable"
}
```

**Data Response Format:**
```json
{
  "type": "DEVICE_DATA",
  "values": {
    "device.variable": {
      "values": [[timestamp, value], ...]
    }
  }
}
```

### 4. Parameter Testing

Tested various parameters to understand their effects:

#### windowSize Parameter
Tested: `NONE`, `HOUR_1`, `DAY_1`, `WEEK_1`, `MONTH_1`

**Result:** No difference in data point count for most sensors. Data appears to be stored at relatively low frequency already (~30 min intervals).

#### maximumElements Parameter
- Default: 10000
- Tested: 100000
- **Result:** Higher values allow more data points per sensor

#### Time Range
- Requested: 730 days (2 years)
- Received: ~414 days
- **Result:** System stores approximately 13-14 months of history

### 5. Device Name Decoding

Device names in `USER_SCREENS` message are Base64 encoded:

```python
import base64
encoded = "VGVtcGVyYXR1cmUgKEYp"
decoded = base64.b64decode(encoded).decode('utf-8')
# Result: "Temperature (F)"
```

### 6. Sensor ID Format

Discovered sensor IDs follow pattern: `{device_id}.{variable_id}`

**Examples:**
- `788.1130` = Device 788, Variable 1130 (TEMPERATURE_F)
- `788.1138` = Device 788, Variable 1138 (HUMIDITY)
- `584.1` = Device 584, Variable 1 (TEMPERATURE_OUTDOOR)

### 7. Data Completeness Analysis

**Findings:**
- 168 total sensor combinations defined
- 132 sensors have historical data
- 36 sensors have no data

**Sensors without data:**
- Configuration values (SCALE, HVAC_MODE)
- Setpoints (only logged when changed)
- Newly added devices
- Disabled sensors

## Key Insights

### 1. No Proprietary Encoding
Unlike some Control4 systems, the HVAC BMS Monitor uses standard JSON over WebSocket. No proprietary binary formats to decode.

### 2. Simple Authentication
No authentication required - relies on network-level security (local network access only).

### 3. Historical Data Limits
System automatically manages storage:
- Keeps ~13-14 months of history
- Older data is automatically purged
- No way to retrieve data older than what's stored

### 4. Sampling Rates Vary
Different sensor types have different sampling rates:
- Temperature/Humidity: ~30 minutes
- Outdoor data: ~1 hour  
- Configuration: On change only
- Memory stats: ~15 minutes

### 5. Event-Driven vs Continuous
Some sensors are event-driven (only log on change), others are continuous (regular intervals).

## Tools Used

1. **Chrome DevTools** - Network tab for WebSocket inspection
2. **Python websocket-client** - For programmatic access
3. **CSV analysis** - For data validation and statistics

## Challenges Encountered

### Challenge 1: Finding the API
**Problem:** No documentation on how to access data  
**Solution:** Chrome DevTools Network tab revealed WebSocket connection

### Challenge 2: Understanding Message Format
**Problem:** Multiple message types, unclear structure  
**Solution:** Captured and analyzed all message types during web interface usage

### Challenge 3: Device Name Encoding
**Problem:** Device names appeared as gibberish  
**Solution:** Recognized Base64 encoding pattern

### Challenge 4: Missing Data
**Problem:** Not all sensors returned data  
**Solution:** Analyzed which variable types don't store history (configuration values, setpoints)

### Challenge 5: Data Limits
**Problem:** Couldn't get full 2 years of data  
**Solution:** Discovered system only stores ~14 months, this is a hard limit

## Validation

Validated findings by:

1. **Comparing with web interface** - Exported data matched what web interface showed
2. **Cross-referencing timestamps** - Timestamps aligned with known events
3. **Testing multiple sensors** - Consistent behavior across all sensor types
4. **Analyzing data gaps** - Gaps corresponded to known system downtime

## Future Exploration

Areas not fully explored:

1. **Write capabilities** - Can we send commands via WebSocket?
2. **Real-time updates** - Does WebSocket push live data?
3. **Configuration changes** - Can we modify settings via API?
4. **Alert system** - How are alerts/notifications handled?
5. **Multi-controller** - How to handle multiple controllers?

## Lessons Learned

1. **Start with DevTools** - Browser developer tools are invaluable for reverse engineering web-based systems
2. **Capture everything** - Record all messages before trying to understand them
3. **Test incrementally** - Change one parameter at a time to understand effects
4. **Validate assumptions** - Always verify findings with multiple tests
5. **Document as you go** - Keep notes during discovery process

## Contributing

If you discover additional API capabilities or find errors in this documentation, please contribute:

1. Test your findings thoroughly
2. Document the discovery process
3. Submit a pull request with updates

## Timeline

- **Initial discovery**: Found WebSocket connection
- **Message analysis**: 2-3 hours understanding message formats
- **Parameter testing**: 4-5 hours testing different parameters
- **Data validation**: 2-3 hours verifying exported data
- **Documentation**: Ongoing

Total discovery time: ~10-15 hours
