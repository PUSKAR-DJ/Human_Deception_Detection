# Pulse Monitor - ESP32 + MAX30102

This module reads heart rate data from a MAX30102 pulse sensor and sends it to the dashboard server.

---

## Hardware

### Components Needed
- ESP32 (any compatible board)
- MAX30102 pulse sensor
- Jumper wires
- USB cable for programming

---

## Wiring (ESP32 → MAX30102)

Connect the sensor to ESP32 using I2C:

| MAX30102 Pin | ESP32 Pin |
|--------------|-----------|
| VIN (VCC)    | 3.3V      |
| GND          | GND       |
| SDA          | GPIO 21   |
| SCL          | GPIO 22   |

**Visual Guide:**

```
ESP32 Board              MAX30102 Sensor
===========              ================
                             ┌─────────┐
   3.3V  ──────────────────►│ VCC     │
   GND   ──────────────────►│ GND     │
                             │         │
   GPIO 21 (SDA) ──────────►│ SDA     │
   GPIO 22 (SCL) ──────────►│ SCL     │
                             └─────────┘
```

> **Note:** Some MAX30102 modules have built-in level shifters and can run on 5V. Check your module's specs. If in doubt, use 3.3V.

---

## Code Configuration

### Step 1: Edit the Arduino Code

Open `ESP32_MAX30102_HTTPS.ino` and update these lines:

```cpp
const char* ssid = "YOUR_WIFI_SSID";           // Your WiFi name
const char* password = "YOUR_WIFI_PASSWORD";   // Your WiFi password
const char* serverName = "http://192.168.X.X:5000/api/pulse";  // Your ESP32 IP
```

### Step 2: Find Your ESP32 IP Address

After uploading the code, open **Arduino IDE Serial Monitor** (baud 115200). You'll see:

```
✅ WiFi Connected!
ESP32 IP: 192.168.X.X
```

Or use **ipconfig** on your computer (make sure you're on the same WiFi network):

```powershell
ipconfig
```

Look for your local network adapter. The IP will be something like:
- `192.168.1.X` — most common
- `192.168.43.X` — mobile hotspot

### Step 3: Update the Dashboard IP

Replace the IP in the code:

```cpp
// Before
const char* serverName = "http://<ipconfigIP>:5000/api/pulse";

// After (example)
const char* serverName = "http://192.168.1.105:5000/api/pulse";
```

---

## Arduino IDE Setup

### Step 1: Install ESP32 Board Support

1. Open Arduino IDE
2. Go to **File → Preferences**
3. In "Additional Board Manager URLs", add:
   ```
   https://raw.githubusercontent.com/espressif/arduino-esp32/ghluetooth/package_esp32_index.json
   ```
4. Click **OK**
5. Go to **Tools → Board → Board Manager**
6. Search for "ESP32" and install **esp32 by Espressif Systems**

### Step 2: Install Required Libraries

Go to **Sketch → Include Library → Manage Libraries** and install:

- **MAX30105** by SparkFun
- **WiFi** (built-in)
- **HTTPClient** (built-in)
- **Wire** (built-in)

### Step 3: Upload Code

1. Connect ESP32 to PC via USB
2. Select your board: **Tools → Board → ESP32 Dev Module**
3. Select the correct port: **Tools → Port → COMX**
4. Click **Upload** (or Ctrl+U)

---

## Running the Module

### Step 1: Start the Dashboard First

Make sure the dashboard is running:
```powershell
cd D:\GIT\Human_Deception_Detection\dashboard
npm run dev
```

### Step 2: Power the ESP32

Power the ESP32 via USB or battery. The sensor will:
1. Connect to WiFi
2. Initialize the MAX30102 sensor
3. Start reading heart rate

### Step 3: Monitor via Serial

Open **Arduino IDE → Tools → Serial Monitor** (baud 115200):

```
✅ WiFi Connected!
ESP32 IP: 192.168.1.105
Place finger on sensor with steady pressure.
IR=80000, Avg BPM=72
✅ Finger detected → Sending AVG BPM: 72
HTTP Response Code: 200
```

---

## Usage

### Placing Your Finger

1. Place your fingertip on the sensor **gently** (too much pressure blocks blood flow)
2. Keep still for a few seconds
3. The sensor needs to "see" the pulse — wait for IR value to stabilize above 50000

### No Finger Detected

If you see:
```
⚠️ No finger detected → Sending BPM = 0
```

Means:
- Finger not placed correctly
- Too much pressure
- Poor contact

---

## Troubleshooting

### "MAX30105 not found"

- Check wiring (SDA → GPIO 21, SCL → GPIO 22)
- Ensure sensor is getting power (3.3V)
- Try a different sensor

### "WiFi connection failed"

- Double-check SSID and password
- Make sure you're on a 2.4GHz network (ESP32 doesn't support 5GHz)
- Check if network has captive portal (public WiFi won't work)

### "HTTP Error -1"

- Dashboard server not running
- Wrong IP address
- Wrong port (should be 5000)

### "BPM = 0 always"

- Finger not properly placed
- Sensor dirty or faulty
- Try adjusting finger position

---

## Quick Reference

| Item | Value |
|------|-------|
| WiFi | 2.4GHz only |
| Baud Rate | 115200 |
| I2C SDA | GPIO 21 |
| I2C SCL | GPIO 22 |
| Dashboard Port | 5000 |
| Endpoint | `/api/pulse` |

---

## Files

```
pulse/
└── ESP32_MAX30102_HTTPS/
    └── ESP32_MAX30102_HTTPS.ino   # Main Arduino code
```

---

## Next Steps

Once the pulse module is sending data:
1. Ensure dashboard is running (`npm run dev`)
2. Open dashboard at `http://localhost:5000`
3. You should see the BPM data updating in real-time