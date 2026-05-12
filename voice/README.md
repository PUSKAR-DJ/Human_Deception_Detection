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

- **Language**: Python 3.11.9
- **Web Framework**: FastAPI (High-performance ASGI framework)
- **Audio Capture**: `sounddevice` (Cross-platform audio I/O)
- **Feature Extraction**: `opensmile` (SOTA speech feature extraction)
- **Communication**: WebSockets (Real-time broadcast)

## File Structure

```
voice/
├── app/
│   ├── main.py          # FastAPI application & server-side audio capture logic
│   ├── models.py        # Pydantic data models for analysis results
│   ├── processor.py     # Core audio processing (VAD, OpenSMILE)
├── client/
│   ├── index.html       # Passive dashboard for visualizing metrics
│   ├── recorder.js     # WebSocket client logic (display only)
├── opensmile/           # OpenSMILE binaries and config
├── .venv/               # Python virtual environment (you create this)
├── requirements.txt     # Python dependencies
├── start.py             # Entry point script
└── README.md            # Project documentation
```

---

## Setup Guide (Windows)

### Step 1: Install Python 3.11.9

If you don't have Python 3.11.9 installed:

1. Download Python 3.11.9 from [python.org](https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe)
2. Run the installer
3. **Important**: Check "Add Python to PATH" during installation
4. Click "Install Now"

To verify installation:
```powershell
py -3.11 --version
```
Should output: `Python 3.11.9`

---

### Step 2: Create Virtual Environment

Open PowerShell in the project folder (`D:\GIT\Human_Deception_Detection\voice`) and run:

```powershell
py -3.11 -m venv .venv
```

This creates a Python 3.11.9 virtual environment in the `.venv` folder.

---

### Step 3: Activate the Virtual Environment

```powershell
# PowerShell
.\venv\Scripts\Activate.ps1

# CMD
venv\Scripts\activate.bat
```

When activated, you'll see `(.venv)` at the start of your prompt.

---

### Step 4: Install Dependencies

With the venv activated, run:

```powershell
pip install --only-binary=:all: -r requirements.txt
```

> **Note:** The `--only-binary=:all:` flag forces pip to use pre-built wheels, avoiding compilation errors on Windows. This is required for packages like `webrtcvad-wheels`.

You should see `Successfully installed ...` when complete.

---

### Step 5: Verify Installation

```powershell
python --version
python -c "import fastapi, uvicorn, websockets, numpy, scipy, webrtcvad, librosa, sounddevice; print('All imports OK')"
```

Expected output:
```
Python 3.11.9
All imports OK
```

---

### Step 6: Run the Server

```powershell
python start.py
```

You should see output like:
```
Starting Voice Analysis Module Server...
Access the test client at http://127.0.0.1:8000/static/index.html
INFO:     Started server process [PID]
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000
```

---

### Step 7: View the Dashboard

1. Open your web browser
2. Go to `http://127.0.0.1:8000/static/index.html`
3. You should see "Connected" status
4. Speak into the server's microphone to see real-time metrics

---

## Troubleshooting

### "pip is not recognized" or "python is not recognized"

- Make sure you activated the venv: `.\.venv\Scripts\Activate.ps1`
- Or use full path: `D:\GIT\Human_Deception_Detection\voice\.venv\Scripts\python.exe`

### "No matching distribution found for webrtcvad"

- Use the `webrtcvad-wheels` package instead (already updated in requirements.txt)
- Always use `--only-binary=:all:` flag

### Microphone not working

- Check Windows Privacy Settings → Microphone permissions
- Ensure default microphone is set correctly in Windows sound settings

### Port 8000 in use

- Change port in `start.py` or kill the process using port 8000

---

## Quick Commands Reference

```powershell
# Create venv
py -3.11 -m venv .venv

# Activate (PowerShell)
.\.venv\Scripts\Activate.ps1

# Activate (CMD)
venv\Scripts\activate.bat

# Install dependencies
pip install --only-binary=:all: -r requirements.txt

# Run server
python start.py

# Deactivate venv
deactivate
```

---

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