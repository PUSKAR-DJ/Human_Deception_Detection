# Lie Detection Dashboard

## 📂 Project Structure
This project is a centralized dashboard that aggregates real-time data from three independent modules to compute a "Deception Likelihood" score.

```
backend/
├── public/
│   ├── index.html       # The main dashboard interface
│   └── image.png        # Favicon
├── server.js            # Main Node.js server (Logic, API, WebSocket Client)
├── package.json         # Dependencies
└── README.md            # This documentation
```

---

## 🚀 System Pipeline & Data Flow

1.  **Data Ingestion**: three separate analysis modules send data to this server.
    *   **Audio Module**: Streaming raw acoustic metrics via WebSocket.
    *   **Video Module**: Sending processed Emotion/Confidence pairs via HTTP POST.
    *   **Pulse (ESP32)**: Sending raw Heart Rate (BPM) via HTTP POST.
2.  **Processing (Server-Side)**:
    *   The server normalizes inputs and calculates a **Deception Score (0-100%)** for each modality individually.
    *   It maintains a short history (10 samples) for trend analysis.
    *   It handles **Data Timeouts**: If a source stops sending data for >5 seconds, it is marked as inactive and excluded from the calculation.
3.  **Aggregation**:
    *   The final score is an average of all *active* component scores.
4.  **Visualization**:
    *   The frontend polls the server every second to update the real-time graphs and meters.

---

## 🧮 Deception Formulas

### 1. Audio (Voice) Deception Score
**Input**: `pitch_variance`, `loudness`
**Logic**: High pitch fluctuation and intensity are correlated with stress.
```javascript
Stress = (PitchVariance * 0.5) + (Loudness / 5.0 * 0.5)
AudioScore = min(Stress * 100, 100)
```

### 2. Emotion (Video) Deception Score
**Input**: `emotion` (String), `confidence` (0.0 - 1.0)
**Logic**: Certain emotions (Fear, Anger) are higher risk. Rapid emotional shifts (Instability) amplify the score.
*   **Risk Factors**: Fear(0.9), Anger(0.8), Disgust(0.85), Surprise(0.7), Sad(0.6), Neutral(0.2), Happy(0.1)
*   **Instability**: Percentage of emotion changes in the last 10 frames.

```javascript
BaseScore = RiskFactor * Confidence
FinalScore = BaseScore * (1 + Instability) * 100
```

### 3. Pulse (Physiological) Deception Score
**Input**: `bpm` (Beats Per Minute)
**Logic**: A strict trigger based on physiological spikes relative to a rolling baseline.
*   **Baseline**: Running average of last 15 valid samples.
*   **Threshold**: Current BPM > 1.10 * Baseline (10% spike).
*   **Latency**: Starts scoring after 5 seconds of data.

```javascript
if (CurrentBPM > Baseline * 1.10) {
    PulseScore = 100; // DECEPTION INDICATED
} else {
    PulseScore = 0;   // TRUTHFUL
}
```

### 4. Total Aggregated Score
The final score is the average of all active sources.
```javascript
TotalScore = (AudioScore + EmotionScore + PulseScore) / ActiveSourceCount
```
*If a source is silent for >5s, it is removed from the equation.*

---

## 📡 API Specification

### 1. Audio Data (Voice Module)
*   **Protocol**: WebSocket Client
*   **Connection**: Server auto-connects to `ws://localhost:8000/api/audio`
*   **Expected Payload**:
    ```json
    {
      "pitch_variance": 0.5,
      "loudness": 2.0,
      "is_speaking": true
    }
    ```

### 2. Emotion Data (Video Module)
*   **Endpoint**: `POST /api/emotion`
*   **Payload**:
    ```json
    {
      "emotion": "Fear",
      "confidence": 0.95,
      "timestamp": "ISO-8601-String" (Optional)
    }
    ```

### 3. Pulse Data (ESP32)
*   **Endpoint**: `POST /api/pulse`
*   **Payload**:
    ```json
    {
      "bpm": 75
    }
    ```

### 4. Dashboard Data (Frontend)
*   **Endpoint**: `GET /data`
*   **Returns**: Consolidated state of all metrics, scores, and history.

---

## 🛠️ Setup & Run

1.  **Install Dependencies**:
    ```bash
    npm install
    ```
2.  **Start Server**:
    ```bash
    npm run dev
    ```
3.  **Access Dashboard**:
    Open `http://localhost:5000` in your browser.
