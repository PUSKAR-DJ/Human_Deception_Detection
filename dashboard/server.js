import express from "express";
import bodyParser from "body-parser";
import cors from "cors";
import path from "path";
import { fileURLToPath } from "url";
import { WebSocket } from "ws";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();
const PORT = process.env.PORT || 5000;

app.use(cors());
app.use(bodyParser.json());
app.use(express.static(path.join(__dirname, "public")));

// --- GLOBAL VARIABLES & STATE ---
let latestAudio = { score: 0, timestamp: null };
let latestEmotion = { score: 0, timestamp: null };
let latestPulse = { bpm: 0, timestamp: null };

// Deception Logic State
let bpmBaseline = { sum: 0, count: 0, avg: 0 };
let deceptionHistory = []; // Stores last 10 { timestamp, score } objects

// --- HELPER FUNCTIONS ---

const DATA_TIMEOUT_MS = 5000; // Data older than 5s is considered "signal lost"

// Emotion Logic State
let emotionHistory = [];
const MAX_EMOTION_HISTORY = 10;
const EMOTION_RISK = {
    "Fear": 0.9,
    "Angry": 0.8,
    "Disgust": 0.85,
    "Surprise": 0.7,
    "Sad": 0.6,
    "Neutral": 0.2,
    "Happy": 0.1
};

// 🆕 Formula for Emotion Deception
function calculateEmotionScore(emotion, confidence) {
    // 1. Update History
    emotionHistory.push(emotion);
    if (emotionHistory.length > MAX_EMOTION_HISTORY) {
        emotionHistory.shift();
    }

    // 2. Calculate Instability
    let changes = 0;
    for (let i = 1; i < emotionHistory.length; i++) {
        if (emotionHistory[i] !== emotionHistory[i - 1]) {
            changes++;
        }
    }
    const instability = changes / Math.max(1, emotionHistory.length);

    // 3. Base Score
    const riskFactor = EMOTION_RISK[emotion] || 0.3;
    const base = riskFactor * confidence;

    // 4. Final Score
    let score = base * (1 + instability) * 100;
    return Math.min(score, 100);
}

// 🆕 WebSocket Logic for Audio Module (Voice Analysis)
let audioWs;
const AUDIO_WS_URL = "ws://localhost:8000/api/audio";

function connectToAudioSource() {
    console.log(`Connecting to Audio Module at ${AUDIO_WS_URL}...`);
    try {
        audioWs = new WebSocket(AUDIO_WS_URL);

        audioWs.on('open', () => {
            console.log('✅ Connected to Voice Analysis Module');
        });

        audioWs.on('message', (data) => {
            try {
                const message = JSON.parse(data);

                // Logic from recorder.js
                // stress = (pitch_var * 0.5 + (loudness / 5.0) * 0.5)
                const pitchVar = message.pitch_variance || 0;
                const loudness = message.loudness || 0;

                let stressScore = (pitchVar * 0.5 + (loudness / 5.0) * 0.5);
                stressScore = Math.min(Math.max(stressScore, 0), 1.0);

                // Convert Stress (0-1) to Deception Score (0-100)
                const deceptionScore = stressScore * 100;

                // Update global state
                latestAudio = {
                    score: parseFloat(deceptionScore.toFixed(1)),
                    timestamp: new Date().toISOString()
                };

                // Trigger recalculation on update
                calculateDeception();

            } catch (e) {
                console.error("Error parsing audio message:", e);
            }
        });

        audioWs.on('close', () => {
            console.log('❌ Disconnected from Audio Module. Retrying in 3s...');
            setTimeout(connectToAudioSource, 3000);
        });

        audioWs.on('error', (err) => {
            console.error('Audio WS Error:', err.message);
            audioWs.close();
        });

    } catch (err) {
        console.error("Failed to connect to Audio Module:", err);
        setTimeout(connectToAudioSource, 3000);
    }
}

// Start connection attempt
connectToAudioSource();

// Reduced baseline samples for faster startup (was 40)
const BASELINE_SAMPLES = 15;
const MIN_SAMPLES_TO_START = 5;

function updateBPMBaseline(currentBPM) {
    if (currentBPM < 30) return; // Ignore invalid readings

    if (bpmBaseline.count < BASELINE_SAMPLES) {
        bpmBaseline.sum += currentBPM;
        bpmBaseline.count++;
        bpmBaseline.avg = bpmBaseline.sum / bpmBaseline.count;
    } else {
        // Rolling average update
        const newSum = (bpmBaseline.avg * BASELINE_SAMPLES) - bpmBaseline.avg + currentBPM;
        bpmBaseline.avg = newSum / BASELINE_SAMPLES;
    }
}

function isDataFresh(timestamp) {
    if (!timestamp) return false;
    const now = new Date();
    const dataTime = new Date(timestamp);
    return (now - dataTime) < DATA_TIMEOUT_MS;
}

function calculateDeception() {
    let components = [];

    // 1. Audio Component
    if (latestAudio.timestamp && isDataFresh(latestAudio.timestamp)) {
        components.push(latestAudio.score);
    }

    // 2. Emotion Component
    if (latestEmotion.timestamp && isDataFresh(latestEmotion.timestamp)) {
        components.push(latestEmotion.score);
    }

    // 3. Physiological Component
    if (latestPulse.timestamp && isDataFresh(latestPulse.timestamp)) {
        // Allow scoring if we have at least MIN_SAMPLES_TO_START, even if full baseline isn't ready
        if (latestPulse.bpm > 0 && bpmBaseline.count >= MIN_SAMPLES_TO_START) {
            if (latestPulse.bpm > bpmBaseline.avg * 1.10) {
                components.push(100); // High probability indicator
            } else {
                // If BPM is normal, it contributes 0 to deception (truthful)
                // This balances out high scores from other modalities if pulse is calm
                components.push(0);
            }
        }
    }

    // 4. Compute Final Score
    let finalScore = 0;
    if (components.length > 0) {
        const sum = components.reduce((a, b) => a + b, 0);
        finalScore = sum / components.length;
    } else {
        finalScore = 0; // Reset to 0 if no fresh data
    }

    // 5. Update History
    const timestamp = new Date().toLocaleTimeString();
    deceptionHistory.push({ timestamp, score: Math.round(finalScore) });
    if (deceptionHistory.length > 10) {
        deceptionHistory.shift();
    }

    return Math.round(finalScore);
}

// --- API ROUTES ---

// 1. Audio Data Endpoint
app.post("/api/audio", (req, res) => {
    const { score, timestamp } = req.body;
    if (score !== undefined) {
        // Use provided timestamp or current server time
        const ts = timestamp ? timestamp : new Date().toISOString();
        latestAudio = { score: parseFloat(score), timestamp: ts };
        console.log(`🎤 Audio Data: Score=${score}`);
    }
    calculateDeception();
    res.json({ status: "OK" });
});

// 2. Emotion Data Endpoint (Replaces /api/video)
app.post("/api/emotion", (req, res) => {
    const { timestamp, emotion, confidence } = req.body;
    if (emotion !== undefined && confidence !== undefined) {
        const ts = timestamp ? timestamp : new Date().toISOString();

        // Calculate score using formula
        const score = calculateEmotionScore(emotion, parseFloat(confidence));

        // Store as latestEmotion
        latestEmotion = { score: score, timestamp: ts };
        console.log(`📷 Emotion: ${emotion} (${confidence}) -> Score: ${score.toFixed(1)}`);
    }
    calculateDeception();
    res.json({ status: "OK" });
});

// 3. ESP32 Pulse Endpoint
app.post("/api/pulse", (req, res) => {
    const { bpm } = req.body;
    if (bpm !== undefined) {
        const currentBPM = parseInt(bpm);
        latestPulse = { bpm: currentBPM, timestamp: new Date().toISOString() };
        updateBPMBaseline(currentBPM);
        console.log(`❤️ BPM Data: ${currentBPM} (Baseline: ${bpmBaseline.avg.toFixed(1)})`);
    }
    calculateDeception();
    res.json({ status: "OK" });
});

// 4. Dashboard Data Endpoint
app.get("/data", (req, res) => {
    // Re-calculate explicitly on GET to ensure timeouts are processed even if no new POSTs come in
    const currentScore = calculateDeception();

    // Determine Status
    let status = "Neutral / Truth";
    if (currentScore >= 75) status = "HIGH DECEPTION LIKELIHOOD";
    else if (currentScore >= 40) status = "Suspicious / Stress";

    // Prepare response, marking stale data as null for the frontend
    const responseData = {
        latest: {
            audio: isDataFresh(latestAudio.timestamp) ? latestAudio : { score: null, timestamp: null },
            emotion: isDataFresh(latestEmotion.timestamp) ? latestEmotion : { score: null, timestamp: null },
            pulse: isDataFresh(latestPulse.timestamp) ? latestPulse : { bpm: null, timestamp: null },
            bpmBaseline: bpmBaseline.avg
        },
        deception: {
            score: currentScore,
            status: status,
            history: deceptionHistory
        }
    };

    res.json(responseData);
});


app.listen(PORT, "0.0.0.0", () => {
    console.log(`🚀 Server running on http://0.0.0.0:${PORT}`);
    console.log(`🔗 Dashboard URL: http://localhost:${PORT}`);
});
