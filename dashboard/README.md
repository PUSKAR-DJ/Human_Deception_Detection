# Lie Detection Dashboard

A centralized dashboard that aggregates real-time data from voice, video, and pulse modules to compute a "Deception Likelihood" score.

---

## Prerequisites

- **Node.js** (v18 or higher)
- **npm** (comes with Node.js)

Check versions:
```powershell
node --version
npm --version
```

---

## Setup Guide (Windows)

### Step 1: Open Terminal

Open PowerShell in the project folder:
```powershell
cd D:\GIT\Human_Deception_Detection\dashboard
```

### Step 2: Install Dependencies

```powershell
npm install
```

This installs all packages from `package.json`:
- `express` — Web server
- `ws` — WebSocket
- `cors` — Cross-origin support
- `body-parser` — Request parsing
- `nodemon` — Auto-restart on changes (dev)

You should see:
```
added X packages in Xs
```

### Step 3: Start the Server

```powershell
npm run dev
```

Expected output:
```
[nodemon] X.X.X
[nodemon] to restart at any time, enter 'rs'
[nodemon] watching path(s): *.*
[nodemon] starting `node server.js`
Server running on http://localhost:5000
```

### Step 4: Access Dashboard

Open your browser and go to:
```
http://localhost:5000
```

---

## Quick Commands

```powershell
# Navigate to project
cd D:\GIT\Human_Deception_Detection\dashboard

# Install dependencies
npm install

# Start in development mode (with auto-reload)
npm run dev

# Start in production mode
npm start
```

---

## Project Structure

```
dashboard/
├── public/
│   ├── index.html       # Dashboard UI
│   └── image.png        # Favicon
├── server.js            # Main server (API, WebSocket, logic)
├── package.json         # Dependencies
├── package-lock.json    # Locked versions
└── README.md            # This file
```

---

## Data Flow

```
Voice Module (ws://localhost:8000) ──┐
                                     │
Video Module (HTTP POST) ───────────►│──► Dashboard
                                     │     (localhost:5000)
ESP32 Pulse (HTTP POST) ─────────────┘
```

The dashboard receives data from all three modules and calculates a combined deception score.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/data` | Get all metrics & scores |
| POST | `/api/emotion` | Receive video emotion data |
| POST | `/api/pulse` | Receive pulse/BPM data |

**WebSocket**: Server auto-connects to voice module at `ws://localhost:8000/api/audio`

---

## Troubleshooting

### "npm is not recognized"

- Install Node.js from [nodejs.org](https://nodejs.org/)
- Restart terminal after installation

### Port 5000 in use

- Change port in `server.js`
- Or kill the process using port 5000

### WebSocket connection failed

- Make sure voice module is running on port 8000

### Dashboard not loading

- Check that `public/index.html` exists
- Verify server.js is serving static files

---

## Deception Score Formula

The server calculates three individual scores:

1. **Audio Score** — Based on pitch variance + loudness
2. **Emotion Score** — Based on emotion type + confidence + instability
3. **Pulse Score** — Based on BPM spikes vs baseline

**Total Score** = Average of all active sources (0-100%)

If a source stops sending data for >5 seconds, it's marked inactive and excluded from the calculation.