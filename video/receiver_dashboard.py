from flask import Flask, request, render_template
from flask_socketio import SocketIO

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

latest_data = {}
emotion_history = []

@app.route('/api/emotion', methods=['POST'])
def receive_emotion():
    global latest_data
    latest_data = request.json
    # compute deception score for this incoming emotion payload
    emotion = latest_data.get("emotion")
    confidence = latest_data.get("confidence", 0)
    deception_score = compute_deception(emotion, confidence)

    # map score to qualitative level and color
    if deception_score < 30:
        level = "Low"
        color = "green"
    elif deception_score < 60:
        level = "Moderate"
        color = "yellow"
    elif deception_score < 80:
        level = "High"
        color = "orange"
    else:
        level = "Very High"
        color = "red"

    latest_data["deception_score"] = round(deception_score, 1)
    latest_data["deception_level"] = level
    latest_data["deception_color"] = color

    socketio.emit("new_data", latest_data)
    return {"status": "ok"}, 200

@app.route('/api/deception', methods=['POST'])
def receive_deception():
    global latest_data
    emotion = latest_data.get("emotion")
    confidence = latest_data.get("confidence")
    deception_score = compute_deception(emotion, confidence)
    socketio.emit("deception_score", deception_score)
    return {"deception_score": deception_score}, 200

def compute_deception(emotion, confidence):
    emotion_risk = {
        "Fear": 0.9,
        "Angry": 0.8,
        "Disgust": 0.85,
        "Surprise": 0.7,
        "Sad": 0.6,
        "Neutral": 0.2,
        "Happy": 0.1
    }

    global emotion_history

    emotion_history.append(emotion)
    if len(emotion_history) > 10:
        emotion_history.pop(0)

    changes = sum(
        1 for i in range(1, len(emotion_history))
        if emotion_history[i] != emotion_history[i-1]
    )

    instability = changes / max(1, len(emotion_history))
    base = emotion_risk.get(emotion, 0.3) * confidence

    score = base * (1 + instability) * 100
    return min(score, 100)

@app.route('/')
def dashboard():
    return render_template("dashboard.html")

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000)
