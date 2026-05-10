# Video Module - Emotion Detection for Deception Analysis

This module captures video from a webcam, performs emotion detection using a trained model, and sends emotion data to the final dashboard.

## Key Capabilities

- **Real-Time Video Capture**: Uses OpenCV to capture frames from webcam
- **Emotion Detection**: Pre-trained model to classify facial expressions
- **Deception Scoring**: Computes deception likelihood based on emotion + confidence
- **WebSocket Streaming**: Sends real-time data to connected clients

## Infrastructure

- **Language**: Python 3.8+
- **Web Framework**: Flask + Flask-SocketIO
- **Computer Vision**: OpenCV
- **ML Model**: TensorFlow/Keras (or similar)

## File Structure

```
video/
├── receiver_dashboard.py   # Main Flask server
├── templates/
│   └── dashboard.html      # Web interface
└── README.md              # This file
```

## Setup & Running

### 1. Install Dependencies
```bash
pip install flask flask-socketio opencv-python
```

### 2. Start the Server
```bash
python receiver_dashboard.py
```

### 3. Access Dashboard
Open `http://localhost:5000` in your browser.

## API Endpoints

### POST /api/emotion
Receive emotion data from client (e.g., a separate client running face detection)

**Request:**
```json
{
  "emotion": "Fear",
  "confidence": 0.95
}
```

**Response:**
```json
{
  "status": "ok",
  "deception_score": 75.0,
  "deception_level": "High",
  "deception_color": "orange"
}
```

### POST /api/deception
Get computed deception score

### GET /
Serve the dashboard interface

## Deception Formula

### Emotion Risk Factors
| Emotion | Risk Score |
|---------|------------|
| Fear | 0.9 |
| Angry | 0.8 |
| Disgust | 0.85 |
| Surprise | 0.7 |
| Sad | 0.6 |
| Neutral | 0.2 |
| Happy | 0.1 |

### Calculation
```
BaseScore = RiskFactor × Confidence
Instability = Emotion changes in last 10 frames
DeceptionScore = BaseScore × (1 + Instability) × 100
```

## Connecting to Final Dashboard

This module sends data to the final dashboard via HTTP POST requests to `http://localhost:5000/api/emotion`.

```json
{
  "emotion": "Fear",
  "confidence": 0.95
}
```

## Integration with Final Dashboard

The video module runs on port 5000 and the final dashboard also uses port 5000. For the final integrated system, they share the same port - the emotion data is sent directly to the backend server.js which aggregates all three modalities.

## Troubleshooting

- **No webcam detected**: Ensure camera is connected and not in use by another app
- **Emotion not detected**: Ensure good lighting on face
- **Socket connection failed**: Make sure Flask-SocketIO is properly installed