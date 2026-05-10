// DOM Elements
const statusDiv = document.getElementById('status');

// Metrics UI
const stressScoreEl = document.getElementById('stressScore');
const confidenceScoreEl = document.getElementById('confidenceScore');
const pitchVarEl = document.getElementById('pitchVar');
const pauseDurEl = document.getElementById('pauseDur');
const isSpeakingEl = document.getElementById('isSpeaking');

let websocket;

function connectWebSocket() {
    statusDiv.innerText = "Connecting to Server...";

    const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    // Default to localhost:8000 for standalone client usage
    const host = window.location.protocol === 'file:' ? 'localhost:8000' : window.location.host;

    websocket = new WebSocket(`ws://${host}/api/audio`);

    websocket.onopen = () => {
        statusDiv.innerText = "Connected. Waiting for analysis data...";
    };

    websocket.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            updateUI(data);
        } catch (e) {
            console.error("Error parsing data", e);
        }
    };

    websocket.onclose = () => {
        statusDiv.innerText = "Disconnected from Server. Reconnecting in 3s...";
        setTimeout(connectWebSocket, 3000);
    };

    websocket.onerror = (err) => {
        console.error("WebSocket error", err);
        statusDiv.innerText = "Connection Error";
        websocket.close();
    };
}

function updateUI(data) {
    // Calculate derived metrics on client side if needed, or use server provided
    // Formula: stress = (pitch_var * 0.5 + (loudness / 5.0) * 0.5)
    // Formula: confidence = 1.0 - stress

    const pitchBox = data.pitch_variance || 0;
    const loudness = data.loudness || 0;

    // Heuristic calculation (same as before)
    let stressScore = (pitchBox * 0.5 + (loudness / 5.0) * 0.5);
    stressScore = Math.min(Math.max(stressScore, 0), 1.0);
    const confidenceScore = 1.0 - stressScore;

    stressScoreEl.innerText = stressScore.toFixed(2);
    confidenceScoreEl.innerText = confidenceScore.toFixed(2);
    pitchVarEl.innerText = pitchBox.toFixed(2);
    pauseDurEl.innerText = data.pause_duration ? data.pause_duration.toFixed(2) : "0.00";
    isSpeakingEl.innerText = data.is_speaking;

    if (data.is_speaking) {
        statusDiv.innerText = "Receiving Data (Speaking)";
        isSpeakingEl.style.color = "green";
    } else {
        statusDiv.innerText = "Receiving Data (Silence)";
        isSpeakingEl.style.color = "black";
    }
}

// Start connection on load
window.onload = connectWebSocket;
