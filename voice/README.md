# Voice Analysis Module - Real-time Deception Detection

This module provides real-time voice analysis capabilities designed for deception detection scenarios. Unlike traditional systems that analyze *what* is said (transcription), this module analyzes *how* it is said (acoustic features).

It captures live audio directly from the server's microphone, processes it using advanced acoustic feature extraction (OpenSMILE) and Voice Activity Detection (VAD), and broadcasts psychological indicators such as stress levels and confidence scores to connected clients.

## Key Capabilities

- **Real-Time Audio Capture**: Automatically captures audio from the server's default microphone input using `sounddevice`.
- **Acoustic Analysis**: Uses `opensmile` to extract features like pitch, jitter, and shimmer.
- **Deception Indicators**: Computes derived metrics (Stress, Confidence, Pause Duration) to assist in detecting deception.
- **Passive Visualization**: The client interface is a passive display that connects automatically via WebSocket to visualize the streaming data.

> [!NOTE]
> **This module does NOT transcribe audio (Speech-to-Text).** It analyzes the physics of the voice signal to detect emotional states.
> **This module does NOT save audio files.** Audio is processed in memory in real-time and then discarded.

## Infrastructure

- **Language**: Python 3.8+
- **Web Framework**: FastAPI (High-performance ASGI framework)
- **Audio Capture**: `sounddevice` (Cross-platform audio I/O)
- **Feature Extraction**: `opensmile` (SOTA speech feature extraction)
- **Communication**: WebSockets (Real-time broadcast)

## File Structure

```
voice/
├── main.py          # FastAPI application & server-side audio capture logic
├── models.py        # Pydantic data models for analysis results
├── processor.py     # Core audio processing (VAD, OpenSMILE)
├── index.html       # Passive dashboard for visualizing metrics
├── recorder.js      # WebSocket client logic (display only)
├── start.py         # Entry point script
├── requirements.txt # Python dependencies
└── README.md       # This documentation
```

## Setup & Running

### 1. Prerequisites
- Python 3.8 or higher.
- A working microphone connected to the machine running the server.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

*Note: `sounddevice` requires PortAudio, which is usually installed automatically with the wheel on Windows/macOS/Linux.*

### 3. Start the Server
```bash
python start.py
```

You should see output indicating the server has started and the microphone is recording:
```
INFO:app.main:Server microphone recording started successfully.
INFO:app.main:Starting audio processing and broadcast loop...
```

### 4. View the Dashboard
Open `index.html` in your web browser.
- It will automatically connect to `ws://localhost:8000/api/audio`.
- You will see "Connected" status.
- Speak into the server's microphone to see the metrics update in real-time.

## Metrics Explained

The system provides several indicators to help assess the speaker's state.

### Stress Score
- **Range**: 0.00 to 1.00
- **Meaning**: An estimated measure of physiological or emotional stress based on voice tension and intensity.
- **Interpretation**:
  - **Low (< 0.3)**: Calm, relaxed, possible monotone.
  - **High (> 0.6)**: Stressed, anxious, or highly emotional.

### Confidence Score
- **Range**: 0.00 to 1.00
- **Meaning**: The inverse of the Stress Score.
- **Interpretation**: High confidence implies a steady, controlled voice.

### Pitch Variance
- **Unit**: Hz (normalized)
- **Meaning**: How much the pitch (fundamental frequency) fluctuates during speech.
- **Interpretation**:
  - **Very Low (e.g., 0.01)**: Monotone, robotic, or "flat" affect. Often associated with boredom or controlled deception.
  - **High**: Expressive, dynamic, or shaky voice.

### Inter-Response Time (Pause Duration)
- **Unit**: Seconds
- **Meaning**: The duration of silence between speech segments.
- **Interpretation**: Unusually long pauses can indicate cognitive load (thinking hard) or hesitation, often associated with deception construction.

## Connecting to Final Dashboard

This module sends data via WebSocket to `ws://localhost:8000/api/audio`. The final dashboard automatically connects to this stream.

```json
{
  "pitch_variance": 0.5,
  "loudness": 2.0,
  "is_speaking": true
}
```