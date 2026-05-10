# Project 40 - Multimodal Deception Detection

Final Year Project - SNU

A real-time deception detection system that analyzes **voice**, **video**, and **pulse (physiological)** data to compute a composite deception likelihood score.

---

## 📁 Project Structure

```
Project 40/
├── voice/          # Voice analysis module (OpenSMILE)
├── video/          # Video/emotion detection module
├── pulse/          # Heart rate monitoring (ESP32 + MAX30102)
├── dashboard/      # Final integrated dashboard
└── README.md       # This file
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js & npm
- Arduino IDE (for ESP32)
- ESP32 with MAX30102 sensor

### Running All Modules

**1. Voice Module**
```bash
cd voice
pip install -r requirements.txt
python start.py
# Opens on http://localhost:8000
```

**2. Video Module**
```bash
cd video
pip install flask flask-socketio
python receiver_dashboard.py
# Opens on http://localhost:5000
```

**3. Pulse Module**
- Flash `ESP32_MAX30102_HTTPS.ino` to your ESP32
- Configure WiFi credentials in the code
- Sensor automatically sends BPM to dashboard

**4. Final Dashboard**
```bash
cd dashboard
npm install
npm run dev
# Opens on http://localhost:5000
```

---

## 📊 System Pipeline

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Voice     │     │   Video    │     │   Pulse    │
│  Module     │     │  Module    │     │  (ESP32)   │
└──────┬──────┘     └──────┬──────┘     └──────┬──────┘
       │                  │                   │
       ▼                  ▼                   ▼
  WebSocket           HTTP POST           HTTP POST
       │                  │                   │
       └──────────────────┼───────────────────┘
                          ▼
              ┌─────────────────────┐
              │   Final Dashboard   │
              │  Aggregates Scores  │
              │  Shows Deception %  │
              └─────────────────────┘
```

---

## 🔧 Hardware Setup

| Module | Hardware | Connection |
|--------|----------|------------|
| Voice | Laptop microphone | USB/Built-in |
| Video | Webcam | USB |
| Pulse | ESP32 + MAX30102 | I2C |

---

## 📝 Module Documentation

See individual docs for details:
- [Voice Module](./voice/README.md)
- [Video Module](./video/README.md)
- [Pulse Module](./pulse/README.md)
- [Dashboard](./dashboard/README.md)