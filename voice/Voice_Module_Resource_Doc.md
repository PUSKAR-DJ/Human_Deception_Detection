# Voice Module Resource Document

This document provides a comprehensive overview of how the Voice Analysis Module works, its architecture, the technology stack, built-in packages, and the detailed models and modules used to put it together. 

## 1. How the Application Works (Workflow & Architecture)

The application functions as a real-time voice analysis server that captures local audio, processes it to detect emotional and psychological indicators (like stress, confidence), and broadcasts the results to connected clients via WebSockets. 

### Server-Side Data Flow
1. **Audio Capture**: 
   - When the FastAPI server starts, it initializes a `sounddevice` input stream. 
   - A background thread captures live, continuous audio directly from the server's default microphone using a callback function (`audio_callback`).
   - The microphone records in 16-bit mono at a 16kHz sampling rate, processing audio in 30ms block sizes.
   - The raw audio PCM bytes are pushed into a thread-safe `asyncio.Queue`.

2. **Broadcasting & Processing Loop**:
   - An asynchronous task (`broadcast_loop`) continuously consumes the audio blocks from the queue.
   - Every audio block is passed to the `AudioProcessor.process_chunk()`.
   - The `AudioProcessor` buffers the audio. It uses `webrtcvad` to check if the chunk contains human speech, and updates variables tracking speech vs silence (pauses).
   - Approximately every 300ms (10 frames), the `AudioProcessor.analyze()` method is called. This triggers `opensmile` to perform high-level acoustic feature extraction (e.g., extracting pitch and loudness) on the short audio buffer using the `eGeMAPSv02` feature set.
   - A `VoiceAnalysisResult` object is constructed containing the processed metrics (pitch variance, loudness, speech rate, pause duration).

3. **WebSocket Broadcast**:
   - The backend serializes the `VoiceAnalysisResult` into JSON format.
   - The JSON data is broadcasted asynchronously to all actively connected WebSocket clients.

### Client-Side Data Flow
1. **Connection**: The client (served statically or standalone) runs `recorder.js`, opening a WebSocket connection to `ws://[host]:8000/api/audio`.
2. **Receiving Data & Heuristics**: 
   - Upon receiving the JSON string, the client parses the data.
   - It computes derived psychological metrics on the frontend. Specifically, it computes:
     - **Stress Score**: Calculated using a heuristic formula based on pitch variance and loudness `(pitch_variance * 0.5 + (loudness / 5.0) * 0.5)`. Value is clamped between 0 and 1.
     - **Confidence Score**: Inverse of the stress score `(1.0 - stress_score)`.
3. **UI Update**: The DOM updates in real-time, displaying stress, confidence, pitch variance, pause duration, and whether the user is speaking. The client acts purely as a passive display and does not send any data back to the server.

---

## 2. Technology Stack & Packages

### Core Technologies
- **Backend Language**: Python 3.8+
- **Frontend Language**: HTML5, Vanilla JavaScript, CSS3
- **Communication Protocol**: WebSockets (Bidirectional, real-time data streaming)

### Python Packages (`requirements.txt`)
- **Web Framework**: 
  - `fastapi` (High-performance ASGI framework for web APIs)
  - `uvicorn` (ASGI server to run FastAPI)
  - `websockets` (Library for WebSocket support)
  - `python-multipart` (For handling form data, standard FastAPI accompaniment)
- **Audio Capture**:
  - `sounddevice` (Cross-platform library to play and record audio using PortAudio)
- **Audio Processing & Machine Learning**:
  - `opensmile` (State-of-the-Art speech feature extraction tool, Python wrapper)
  - `webrtcvad` (Google's WebRTC Voice Activity Detection module)
  - `numpy` (Fundamental package for scientific computing with arrays, used for DSP)
  - `scipy` / `librosa` (Dependencies/utilities often used for advanced audio analysis)
- **Utility**:
  - `requests` (Standard HTTP library, though mainly used for external APIs if added later)

---

## 3. Models and Modules

### A. Data Models (`app/models.py`)
Data models are defined using `pydantic` to ensure strict typing and easy JSON serialization for FastAPI.

* **`VoiceAnalysisResult` (BaseModel)**
  - `timestamp` (str): ISO-8601 formatted string indicating when the analysis was generated.
  - `pause_duration` (float): Duration of silence (inter-response time) in seconds.
  - `speech_rate` (float): A proxy metric estimating the speed of speech.
  - `pitch_variance` (float): Standard deviation of the fundamental frequency (pitch). Extracted from OpenSMILE (`F0semitoneFrom27.5Hz_sma3nz_stddevNorm`).
  - `loudness` (float): Mean energy/loudness of the voice. Extracted from OpenSMILE (`Loudness_sma3_mean`).
  - `is_speaking` (bool): Boolean flag indicating whether speech is currently detected based on `webrtcvad`.


### B. Core Modules

#### 1. Core Server & Routing (`app/main.py`)
- **`AudioServerState`**: A global state class managing the `AudioProcessor` instance, active WebSocket clients, the audio queue, and the running asyncio event loop.
- **`audio_callback`**: The native thread callback for `sounddevice`. Triggers when new audio bytes from the microphone are available and safely dumps them into the async `audio_queue`.
- **`broadcast_loop`**: An infinite `asyncio` task. It pulls raw audio bytes from the queue, feeds them into the processor, triggers the extraction task every 10 frames, and blasts the JSON results to all connected sockets.
- **`startup_event` & `shutdown_event`**: FastAPI lifecycle hooks handling the bootstrap and teardown of the audio capture stream and broadcast loop to prevent memory leaks.
- **`websocket_endpoint`**: Handles incoming WS connections, adds clients to the broadcast pool, and safely cleans up disconnected clients.

#### 2. Signal Processing (`app/processor.py`)
- **`AudioProcessor` (Class)**:
  - **Initialization**: Configures VAD aggressiveness to 2 (moderate), allocates sliding `deque` buffers for OpenSMILE signal framing (2.0s window), and initializes the `opensmile.Smile` feature extractor targeting the standard `eGeMAPSv02` feature set at the `Functionals` level.
  - **`process_chunk()`**: Transforms 16-bit PCM bytes into normalized `float32` arrays for OpenSMILE, and passes 30ms byte arrays to `webrtcvad`. Updates state variables matching silence (`pause_frames`) and speech (`speech_frames`).
  - **`analyze()`**: Processes the 2.0-second float buffer through `opensmile`. Safely extracts the specific DataFrame columns for pitch (`pitch_col`) and loudness (`loudness_col`). Packages everything into the `VoiceAnalysisResult` pydantic model for the broadcast loop.

#### 3. Client Frontend (`client/`)
- **`index.html`**: A static dashboard with metric cards visualizing the changing data. Contains layout grids and styling for real-time monitoring.
- **`recorder.js`**: Reinstantiates the `WebSocket` object targeting the backend URL. Defines mathematical heuristics for `stress_score` and `confidence_score` calculations based on the raw `pitch_variance` and `loudness` streaming from the backend. Responsible for live-updating the UI text and reconnection logic on disconnects.
