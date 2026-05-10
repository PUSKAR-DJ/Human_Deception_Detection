# Lie Detection Dashboard - Final Integrated System

This is the final dashboard that aggregates real-time data from all three modules (voice, video, pulse) to compute a composite "Deception Likelihood" score.

## Key Capabilities

- **Multi-Modal Aggregation**: Combines voice, video, and physiological data
- **Real-Time Scoring**: Calculates deception score every second
- **Web Interface**: Clean visualization of all metrics
- **Source Management**: Handles timeouts when any module disconnects

## Infrastructure

- **Runtime**: Node.js
- **Web Framework**: Express.js
- **WebSocket**: Socket.IO
- **Frontend**: Vanilla HTML/CSS/JS

## File Structure

```
dashboard/
├── server.js            # Main Node.js server
├── package.json         # Dependencies
├── public/
│   ├── index.html       # Dashboard UI
│   └── image.png        # Favicon
└── README.md            # This file
```

## Setup & Running

### 1. Install Dependencies
```bash
npm install
```

### 2. Start Server
```bash
npm run dev
```

### 3. Access Dashboard
Open `http://localhost:5000` in your browser.

## System Pipeline & Data Flow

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

## Data Sources

### 1. Audio (Voice) Module
- **Protocol**: WebSocket Client
- **Connection**: Server auto-connects to `ws://localhost:8000/api/audio`
- **Expected Payload**:
```json
{
  "pitch_variance": 0.5,
  "loudness": 2.0,
  "is_speaking": true
}
```

### 2. Emotion (Video) Module
- **Endpoint**: `POST /api/emotion`
- **Payload**:
```json
{
  "emotion": "Fear",
  "confidence": 0.95
}
```

### 3. Pulse (ESP32) Module
- **Endpoint**: `POST /api/pulse`
- **Payload**:
```json
{
  "bpm": 75
}
```

## Deception Formulas

### 1. Audio (Voice) Deception Score
**Input**: `pitch_variance`, `loudness`
```javascript
Stress = (PitchVariance * 0.5) + (Loudness / 5.0 * 0.5)
AudioScore = min(Stress * 100, 100)
```

### 2. Emotion (Video) Deception Score
**Input**: `emotion` (String), `confidence` (0.0 - 1.0)
- **Risk Factors**: Fear(0.9), Angry(0.8), Disgust(0.85), Surprise(0.7), Sad(0.6), Neutral(0.2), Happy(0.1)
- **Instability**: Percentage of emotion changes in last 10 frames
```javascript
BaseScore = RiskFactor * Confidence
FinalScore = BaseScore * (1 + Instability) * 100
```

### 3. Pulse (Physiological) Deception Score
**Input**: `bpm` (Beats Per Minute)
- **Baseline**: Running average of last 15 valid samples
- **Threshold**: Current BPM > 1.10 * Baseline (10% spike)
```javascript
if (CurrentBPM > Baseline * 1.10) {
    PulseScore = 100; // DECEPTION INDICATED
} else {
    PulseScore = 0;   // TRUTHFUL
}
```

### 4. Total Aggregated Score
```javascript
TotalScore = (AudioScore + EmotionScore + PulseScore) / ActiveSourceCount
```

*If a source is silent for >5 seconds, it is removed from the equation.*

## API Endpoints

### GET /data
Returns consolidated state of all metrics, scores, and history.

### POST /api/emotion
Receives emotion data from video module.

### POST /api/pulse
Receives BPM data from ESP32.

## Running the Complete System

1. **Start Final Dashboard first:**
```bash
cd dashboard
npm run dev
```

2. **Start Voice Module:**
```bash
cd ../voice
python start.py
```

3. **Start Video Module:**
```bash
cd ../video
python receiver_dashboard.py
```

4. **Ensure ESP32 is running** with pulse sensor

5. **Open browser** at `http://localhost:5000`

## Troubleshooting

- **Module not connecting**: Check that module is running on correct port
- **Score shows 0**: Verify module is sending data (check console)
- **Module marked as inactive**: Source stopped sending for >5 seconds
- **WebSocket errors**: Ensure no firewall blocking local connections