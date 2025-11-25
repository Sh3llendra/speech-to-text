from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import whisper
import torch
import numpy as np
import asyncio
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the frontend origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load Whisper model
logger.info("Loading Whisper model...")
model = whisper.load_model("base")
logger.info("Whisper model loaded.")

@app.websocket("/ws/transcribe")
async def websocket_endpoint(websocket: WebSocket, language: str = None):
    await websocket.accept()
    logger.info(f"WebSocket connection accepted. Language: {language}")
    
    # Buffer to hold audio data
    audio_buffer = np.array([], dtype=np.float32)
    # Transcribe every 2 seconds of audio (32000 samples at 16kHz)
    BUFFER_THRESHOLD = 32000 
    
    try:
        while True:
            # Receive audio data from client (blob)
            data = await websocket.receive_bytes()
            
            # Convert bytes to numpy array
            chunk_np = np.frombuffer(data, dtype=np.float32)
            
            # Append to buffer
            audio_buffer = np.concatenate((audio_buffer, chunk_np))
            
            # Check if buffer is large enough
            if len(audio_buffer) >= BUFFER_THRESHOLD:
                # Transcribe the accumulated buffer
                # Pass language if provided, otherwise Whisper auto-detects
                options = {"fp16": torch.cuda.is_available()}
                if language and language != "auto":
                    options["language"] = language
                
                result = model.transcribe(audio_buffer, **options)
                text = result.get('text', '').strip()
                
                if text:
                    logger.info(f"Transcribed: {text}")
                    await websocket.send_text(text)
                
                # Clear buffer (or keep some overlap if needed, but simple clear for now)
                # For better continuity, we might want to keep the last 0.5s, but let's start simple.
                audio_buffer = np.array([], dtype=np.float32)
                    
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
    except Exception as e:
        logger.error(f"Error in websocket: {e}")
        try:
            await websocket.close()
        except:
            pass
