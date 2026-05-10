# Pulse Module - Heart Rate Monitoring for Deception Detection

This module uses an ESP32 microcontroller with a MAX30102 pulse oximeter sensor to measure heart rate (BPM) and send it to the final dashboard for physiological deception analysis.

## Key Capabilities

- **Real-Time BPM**: Measures heart rate using photoplethysmography (PPG)
- **WiFi Connectivity**: Sends data via HTTP POST to the dashboard
- **Signal Quality Detection**: Detects finger placement validity
- **Averaging**: Smooths BPM readings over multiple beats

## Hardware

| Component | Details |
|-----------|---------|
| Microcontroller | ESP32 |
| Sensor | MAX30102 (Pulse Oximeter) |
| Communication | WiFi (HTTP) |

### Wiring (ESP32 + MAX30102)

```
ESP32          MAX30102
--------       ---------
3.3V    ----   VIN
GND     ----   GND
SCL(22) ----   SCL
SDA(21) ----   SDA
```

*Note: Check your specific ESP32 board's I2C pins - they may vary.*

## File Structure

```
pulse/
├── ESP32_MAX30102_HTTPS.ino   # Arduino sketch for ESP32
├── viewer.html                # Optional: Standalone BPM viewer
└── README.md                  # This file
```

## Setup & Running

### 1. Hardware Setup
1. Connect MAX30102 to ESP32 via I2C
2. Power ESP32 via USB

### 2. Arduino IDE Setup
1. Install ESP32 board support
2. Install required libraries:
   - WiFi
   - HTTPClient
   - Wire
   - MAX30105 (from SparkFun)
   - heartRate (from SparkFun)

### 3. Configure WiFi
Edit these lines in the `.ino` file:
```cpp
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";
const char* serverName = "http://YOUR_SERVER_IP:5000/api/pulse";
```

### 4. Upload Code
1. Select ESP32 board and port
2. Upload the sketch
3. Open Serial Monitor (115200 baud)

### 5. Operation
1. Place finger on sensor with steady pressure
2. Wait for stable readings
3. BPM is automatically sent to dashboard

## Data Format

### POST /api/pulse
```json
{
  "bpm": 75
}
```

If no finger is detected (IR value < 50000):
```json
{
  "bpm": 0
}
```

## Deception Formula (Server-Side)

The final dashboard calculates deception based on heart rate spikes:

```
Baseline = Running average of last 15 samples
Threshold = Baseline × 1.10 (10% spike)

if (CurrentBPM > Threshold) {
    PulseScore = 100  // DECEPTION INDICATED
} else {
    PulseScore = 0    // TRUTHFUL
}
```

A heart rate spike >10% above the person's baseline is considered a physiological indicator of stress/deception.

## Troubleshooting

### No Finger Detected
- Ensure finger covers the sensor completely
- Apply steady, gentle pressure
- Avoid moving finger while measuring

### MAX30102 Not Found
- Check I2C wiring (SDA, SCL)
- Verify 3.3V power connection
- Try scanning I2C addresses

### WiFi Connection Failed
- Verify SSID and password
- Check signal strength
- Ensure server is running

### BPM Reads 0 or Erratic
- Re-position finger
- Ensure sensor is not exposed to bright light
- Clean finger and sensor surface