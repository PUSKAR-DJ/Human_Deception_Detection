from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import logging
import asyncio
import json
import sounddevice as sd
import numpy as np
from typing import List, Set
from .processor import AudioProcessor
from .models import VoiceAnalysisResult

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

# Allow CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global State Management
class AudioServerState:
    def __init__(self):
        self.processor = AudioProcessor()
        self.clients: Set[WebSocket] = set()
        self.stream = None
        self.loop = None
        # Queue for passing audio blocks from SD thread to AsyncIO loop
        self.audio_queue: asyncio.Queue = asyncio.Queue() 
        self.is_running = False

server_state = AudioServerState()

def audio_callback(indata, frames, time, status):
    """
    SoundDevice callback. Runs in a separate thread.
    """
    if status:
        print(f"Audio Status: {status}", flush=True)
    
    # Bridge to asyncio loop
    if server_state.loop and server_state.is_running:
        # indata is int16 numpy array
        # Create a copy of bytes because indata is reused
        data_bytes = bytes(indata)
        server_state.loop.call_soon_threadsafe(
            server_state.audio_queue.put_nowait, 
            data_bytes
        )

async def broadcast_loop():
    """
    Consumes audio from queue, processes it, and broadcasts results.
    """
    logger.info("Starting audio processing and broadcast loop...")
    
    while server_state.is_running:
        try:
            # 1. Get audio chunk (non-blocking wait)
            data = await server_state.audio_queue.get()
            
            # 2. Process chunk
            server_state.processor.process_chunk(data)
            
            # 3. Analyze frequently (every 10 frames approx 300ms)
            if server_state.processor.total_frames % 10 == 0:
                result = server_state.processor.analyze()
                
                # Check serialization method (pydantic v1 vs v2)
                if hasattr(result, 'model_dump_json'):
                    formatted_msg = result.model_dump_json()
                else:
                    formatted_msg = result.json()
                
                # 4. Broadcast to all clients
                # Use a copy of the set to avoid RuntimeError if clients disconnect during iteration
                current_clients = server_state.clients.copy()
                
                if current_clients:
                    # Create coroutines for sending
                    tasks = []
                    for client in current_clients:
                        tasks.append(client.send_text(formatted_msg))
                    
                    # Send all
                    await asyncio.gather(*tasks, return_exceptions=True)
                        
        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error(f"Error in broadcast loop: {e}")
            await asyncio.sleep(0.1)

@app.on_event("startup")
async def startup_event():
    server_state.loop = asyncio.get_running_loop()
    server_state.is_running = True
    
    try:
        # Start input stream
        server_state.stream = sd.InputStream(
            channels=1,
            samplerate=16000,
            dtype='int16',
            callback=audio_callback,
            blocksize=int(16000 * 0.03) # 30ms blocks
        )
        server_state.stream.start()
        logger.info("Server microphone recording started successfully.")
        
        # Start broadcast task
        asyncio.create_task(broadcast_loop())
        
    except Exception as e:
        logger.error(f"Failed to initialize audio stream: {e}")
        logger.error("Ensure a microphone is connected and accessible.")

@app.on_event("shutdown")
async def shutdown_event():
    server_state.is_running = False
    if server_state.stream:
        server_state.stream.stop()
        server_state.stream.close()
    logger.info("Audio stream stopped.")

@app.websocket("/api/audio")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    server_state.clients.add(websocket)
    logger.info(f"Client connected. Active clients: {len(server_state.clients)}")
    
    try:
        while True:
            # Just keep connection open. We don't expect input.
            # receiving text might raise disconnect if client closes
            await websocket.receive_text()
    except WebSocketDisconnect:
        logger.info("Client disconnected normally.")
    except Exception as e:
        logger.info(f"Client connection dropped: {e}")
    finally:
        if websocket in server_state.clients:
            server_state.clients.remove(websocket)

@app.get("/")
async def root():
    return {"message": "Voice Analysis Module Running. Listening on Server Microphone."}
