# Non-Invasive Multimodal Deception Detection System

A complete real-time deception detection system that integrates facial emotion recognition, voice acoustic analysis, and physiological monitoring to compute a unified deception likelihood score.

## 🎯 Overview

This system implements a multimodal approach to deception detection by analyzing:
- **Facial Expressions**: CNN-based emotion recognition from webcam feed
- **Voice Acoustics**: OpenSMILE-based feature extraction from microphone input  
- **Physiological Signals**: Heart rate monitoring via MAX30102 sensor on ESP32

The system computes a deception score (0-100) by fusing indicators from all three modalities in real-time, with visualization provided through a web-based dashboard.

## 🏗️ System Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌────────────────────┐
│   Voice Module  │    │  Video Module    │    │  Pulse Module      │
│  (Python/FastAPI)│    │ (Python/OpenCV)  │    │ (ESP32/Arduino)    │
└─────────┬───────┘    └─────────┬────────┘    └─────────┬──────────┘
          │                      │                       │
          │ WebSocket            │ HTTP POST             │ HTTP POST
          ▼                      ▼                       ▼
┌─────────────────────────────────────────────────────────────┐
│              Central Dashboard Server (Node.js)             │
│  - Receives data from all modalities                        │
│  - Implement deception scoring algorithms                   │
│  - Provides REST API & WebSocket endpoints                  │
│  - Serves real-time dashboard visualization                 │
└─────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
                               ┌──────────────┐
                               │  Web UI      │
                               │ (localhost:5000) │
                               └──────────────┘
```

## 📁 Project Structure

```
Project 40/
├── dashboard/              # Node.js server & web dashboard
│   ├── public/             # Static assets (HTML, images)
│   ├── server.js           # Main server logic
│   ├── package.json        # Node.js dependencies
│   └── README.md           # Dashboard-specific instructions
├── voice/                  # Voice analysis module
│   ├── app/                # FastAPI application
│   ├── client/             # WebSocket client for visualization
│   ├── opensmile/          # OpenSMILE binaries & configs
│   ├── requirements.txt    # Python dependencies
│   ├── start.py            # Entry point script
│   └── README.md           # Voice module instructions
├── video/                  # Video emotion detection
│   ├── emotion_model.h5    # Pre-trained CNN model
│   ├── emotion_detection.ipynb  # Detection & transmission script
│   └── emotion_detection_cleaned.ipynb  # Cleaned version
└── pulse/                  # Pulse monitoring (ESP32)
    └── ESP32_MAX30102_HTTPS/
        └── ESP32_MAX30102_HTTPS.ino  # Arduino sketch
```

## 🚀 Quick Start Guide

Follow these steps to get the entire system running:

### 1. Start the Dashboard Server (Backend)
```bash
cd dashboard
npm install
npm run dev
```
The server will start on http://localhost:5000

### 2. Start the Voice Analysis Module
```bash
cd voice
pip install -r requirements.txt
python start.py
```
The voice module will:
- Start a FastAPI server on port 8000
- Begin capturing audio from your microphone
- Stream processed data via WebSocket to ws://localhost:8000/api/audio
- Provide a client interface at client/index.html

### 3. Run the Video Emotion Detection
```bash
cd video
# Use the cleaned version for essential functionality only
python emotion_detection_cleaned.ipynb
```
This will:
- Access your webcam for facial emotion detection
- Send emotion/confidence data to http://localhost:5000/api/emotion
- Display real-time detection results

### 4. Deploy the Pulse Monitoring Firmware
1. Open `pulse/ESP32_MAX30102_HTTPS/ESP32_MAX30102_HTTPS.ino` in Arduino IDE
2. Update WiFi credentials (SSID and password)
3. Update server IP address in `serverName` variable
4. Upload to your ESP32 device connected to MAX30102 sensor
5. The device will send BPM data to http://[YOUR_SERVER_IP]:5000/api/pulse

### 5. Access the System
- **Main Dashboard**: http://localhost:5000
- **Voice Client**: Open `voice/client/index.html` in browser (connects to ws://localhost:8000/api/audio)

## 📊 Understanding the Deception Score

The system calculates a deception likelihood score (0-100) based on:

### Audio/Voice Score
- Based on pitch variance and loudness
- Higher values indicate vocal stress
- Formula: `Stress = (PitchVariance × 0.5) + (Loudness / 5.0 × 0.5)`
- Final score: `min(Stress × 100, 100)`

### Emotion/Video Score
- Based on detected emotion and confidence
- High-risk emotions: Fear (0.9), Anger (0.8), Disgust (0.85)
- Factors in emotional instability (rapid changes)
- Formula: `FinalScore = RiskFactor × Confidence × (1 + Instability) × 100`

### Pulse/Physiological Score
- Based on heart rate deviation from baseline
- Baseline: Running average of recent BPM readings
- Threshold: Current BPM > 1.10 × Baseline (10% spike)
- Score: 100 if threshold exceeded (deception indicated), 0 otherwise

### Final Score
- Average of all active modality scores
- Sources silent for >5 seconds are excluded from calculation
- Score interpretation:
  - 0-39: Neutral / Truthful
  - 40-74: Suspicious / Elevated Stress
  - 75-100: High Deception Likelihood

## 🔧 Configuration

### Dashboard Server (`dashboard/server.js`)
- Port: Modifiable via `PORT` constant or environment variable
- Data timeout: 5 seconds (modifiable via `DATA_TIMEOUT_MS`)
- Emotion risk factors: Configurable in `EMOTION_RISK` object
- Baseline samples: Adjustable via `BASELINE_SAMPLES` and `MIN_SAMPLES_TO_START`

### Voice Module (`voice/app/main.py`)
- Audio sample rate: 16000 Hz
- Frame size: 30ms blocks
- WebSocket endpoint: `/api/audio`
- CORS: Enabled for all origins

### Video Detection (`video/emotion_detection_cleaned.ipynb`)
- Server URL: Modify `SERVER_URL` variable
- Face detection: Uses Haar Cascade classifier
- Emotion model: Loads `emotion_model.h5`
- Transmission rate: Every 5 frames (~6 Hz)

### Pulse Firmware (`pulse/ESP32_MAX30102_HTTPS/ESP32_MAX30102_HTTPS.ino`)
- WiFi credentials: Update `ssid` and `password`
- Server address: Update `serverName` variable
- Sensor pins: Uses I2C communication (default ESP32 pins)
- Heart rate calculation: 4-sample moving average
- Baseline: 40-sample moving average for stability

## 🐛 Troubleshooting

### Common Issues

1. **Voice module not connecting to dashboard**
   - Ensure dashboard server is running on port 5000
   - Check WebSocket URL in voice module client
   - Verify firewall allows localhost connections

2. **Video module not sending data**
   - Verify dashboard server is accessible at http://localhost:5000/api/emotion
   - Check webcam permissions and availability
   - Ensure emotion_model.h5 is in the video directory

3. **Pulse data not appearing**
   - Confirm ESP32 is connected to WiFi
   - Verify server IP address in firmware is correct
   - Check that MAX30102 sensor is properly connected
   - Ensure fingertip is properly placed on sensor

4. **Dashboard shows no data**
   - Open browser developer tools (F12) to check for console errors
   - Verify all modules are running and sending data
   - Check Network tab for failed API requests

## 📝 Notes

- All modules are designed to run simultaneously for full multimodal analysis
- The system works best in controlled lighting and audio conditions
- Individual baselines are established during initial operation (first 15-40 samples)
- For best results, allow each module to stabilize for 10-15 seconds before assessment
- The voice module processes audio in real-time but does not store or transcribe recordings
- Video processing occurs locally; no facial data is stored or transmitted beyond emotion labels

## 🔬 Research Foundation

This implementation is based on the research framework:
"Non-Invasive Multimodal Deception Detection Using CNN-Based Facial Emotion Recognition, Acoustic Feature Extraction, and Physiological Sensing"

Key references:
- FER-2013 dataset for facial emotion recognition
- OpenSMILE with eGeMAPSv02 for acoustic feature extraction  
- MAX30102 optical pulse sensor for photoplethysmography (PPG)
- Heuristic-based fusion of multimodal deception indicators

---

**Ready to begin**: Start with the dashboard server, then launch each module in sequence. Access the dashboard at http://localhost:5000 to view real-time deception analysis from all three modalities.