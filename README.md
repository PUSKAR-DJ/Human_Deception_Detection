![Multimodal Human Deception Detection](./deception_banner.jpg)



# Non-Invasive Multimodal Deception Detection System

A real-time deception detection system that analyzes facial expressions, voice acoustics, and physiological signals to compute a unified deception likelihood score.

---

## 🎯 What Is This?

This project implements a **multimodal approach** to detecting deception using:

- **Facial Expressions** — CNN-based emotion recognition from webcam
- **Voice Acoustics** — OpenSMILE-based feature extraction from microphone
- **Physiological Signals** — Heart rate (BPM) via MAX30102 sensor on ESP32

The system fuses data from all three modalities and displays a **Deception Score (0-100%)** on a web dashboard.

> **Important:** This is a research/prototype system. It is NOT intended for legal, security, or critical decisions. Results are indicative only.

---

## 🚀 Quick Start (5 Minutes)

### Prerequisites

| Component | Version |
|-----------|---------|
| Node.js | v18+ |
| Python | 3.11.9 |
| Arduino IDE | Latest |
| ESP32 + MAX30102 | Hardware |

### Step 1: Start the Dashboard

```powershell
cd D:\GIT\Human_Deception_Detection\dashboard
npm install
npm run dev
```
Server runs at **http://localhost:5000**

### Step 2: Start Voice Module

```powershell
cd D:\GIT\Human_Deception_Detection\voice
.\.venv\Scripts\Activate.ps1
python start.py
```
Voice server runs at **http://localhost:8000**

### Step 3: Run Video Module

```powershell
cd D:\GIT\Human_Deception_Detection\video
.\lie_detection\Scripts\Activate.ps1
jupyter notebook
# Open emotion_detection.ipynb and run cells
```

### Step 4: Setup Pulse Module

1. Wire ESP32 to MAX30102 (see [pulse/README.md](pulse/README.md))
2. Update WiFi credentials in Arduino code
3. Upload to ESP32

### Step 5: View Dashboard

Open **http://localhost:5000** in your browser.

---

## 📂 Project Structure

```
Human_Deception_Detection/
├── dashboard/              # Central server + web UI
│   └── server.js           # Receives data, calculates scores
├── voice/                  # Voice analysis module
│   ├── app/                # FastAPI application
│   ├── .venv/              # Python 3.11.9 environment
│   └── README.md           # Detailed setup guide
├── video/                  # Video emotion detection
│   ├── lie_detection/      # Python 3.11.9 environment
│   ├── emotion_model.h5   # Trained CNN model
│   ├── emotion_detection.ipynb  # Main notebook
│   └── README.md           # Detailed setup guide
├── pulse/                  # ESP32 pulse monitoring
│   └── ESP32_MAX30102_HTTPS/
│       └── ESP32_MAX30102_HTTPS.ino  # Arduino sketch
└── README.md               # This file
```

---

## 🔬 How It Works

### Architecture

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Voice     │    │   Video     │    │   Pulse     │
│  Module     │    │   Module    │    │  Module     │
│ (Python)    │    │ (Python)    │    │  (ESP32)    │
└──────┬──────┘    └──────┬──────┘    └──────┬──────┘
       │                  │                  │
       ▼                  ▼                  ▼
   WebSocket          HTTP POST          HTTP POST
       │                  │                  │
       └──────────────────┼──────────────────┘
                          ▼
               ┌─────────────────────┐
               │   Dashboard Server   │
               │    (Node.js)         │
               │ - Normalizes data    │
               │ - Calculates scores  │
               │ - Serves UI          │
               └──────────┬──────────┘
                          ▼
                   ┌─────────────┐
                   │  Web UI     │
                   │ :5000       │
                   └─────────────┘
```

### Deception Scoring

| Modality | Input | Score Logic |
|----------|-------|-------------|
| **Voice** | Pitch variance, loudness | Stress = (Pitch × 0.5) + (Loudness/5 × 0.5) |
| **Video** | Emotion, confidence | Risk × Confidence × (1 + Instability) |
| **Pulse** | BPM | 100 if BPM > 1.10 × Baseline, else 0 |

**Final Score** = Average of all active sources

- **0-39%**: Neutral / Truthful
- **40-74%**: Suspicious
- **75-100%**: High Deception Likelihood

---

## 📖 Detailed Setup Guides

Each module has its own detailed README:

- [dashboard/README.md](dashboard/README.md) — Node.js server setup
- [voice/README.md](voice/README.md) — Python venv + FastAPI setup
- [video/README.md](video/README.md) — Jupyter kernel + notebook setup
- [pulse/README.md](pulse/README.md) — ESP32 wiring + Arduino code

---

## 🛠️ Hardware

### Pulse Module (ESP32 + MAX30102)

| MAX30102 | ESP32 |
|----------|-------|
| VIN | 3.3V |
| GND | GND |
| SDA | GPIO 21 |
| SCL | GPIO 22 |

### Video Module
- Any webcam (built-in or external)
- Recommended: 720p or higher

### Voice Module
- Any microphone
- Recommended: External USB mic for better quality

---

## ⚙️ Configuration

### Dashboard (server.js)
- Port: 5000 (default)
- Data timeout: 5 seconds
- Risk factors: Edit `EMOTION_RISK` object

### Voice (app/main.py)
- Sample rate: 16000 Hz
- WebSocket: `/api/audio`

### Video (notebook)
- Server URL: Edit `SERVER_URL` variable
- Face detection: Haar Cascade

### Pulse (Arduino)
- WiFi: Update `ssid`, `password`
- Server: Update `serverName` with your ESP32 IP

---

## 🐛 Troubleshooting

| Issue | Fix |
|-------|-----|
| Dashboard won't start | Run `npm install` first |
| Voice module import errors | Activate venv: `.\.venv\Scripts\Activate.ps1` |
| Video kernel not found | Run `python -m ipykernel install --name=lie_detection` |
| Pulse not sending data | Check WiFi credentials + server IP in Arduino code |
| All show "No data" | Ensure all modules are running + check browser console (F12) |

---

## 📚 Research Basis

This system is based on research presented in:

> **"Non-Invasive Multimodal Deception Detection Using CNN-Based Facial Emotion Recognition, Acoustic Feature Extraction, and Physiological Sensing"**

### Key References:
- **FER-2013** — Facial emotion dataset
- **OpenSMILE eGeMAPSv02** — Acoustic feature extraction
- **MAX30102** — Photoplethysmography (PPG) sensor
- **Heuristic fusion** — Rule-based multimodal decision making

---

## ⚠️ Disclaimer

This system is a **research prototype** for academic purposes. It is NOT:
- A certified lie detector
- Legally admissible evidence
- A replacement for professional assessment

Results should be interpreted as one data point among many, not as definitive truth.

---

## 🧑‍💻 Development

| Module | Technology |
|--------|------------|
| Dashboard | Node.js, Express, WebSockets |
| Voice | Python, FastAPI, OpenSMILE, librosa |
| Video | Python, TensorFlow/Keras, OpenCV |
| Pulse | Arduino, ESP32, MAX30102 |

---

## 📄 License

This project is for academic/research purposes.

---

**Questions?** Check the individual module READMEs or open an issue.
