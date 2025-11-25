import asyncio
import websockets
import os
import subprocess
import time

async def test_transcription():
    uri = "ws://localhost:8000/ws/transcribe"
    audio_file = "scripts/sample.mp3"
    pcm_file = "scripts/sample.pcm"

    # 1. Convert MP3 to raw PCM (16kHz, mono, f32le)
    # Whisper expects 16kHz. The frontend sends float32.
    print(f"Converting {audio_file} to raw PCM...")
    subprocess.run([
        "ffmpeg", "-y", "-i", audio_file,
        "-f", "f32le", "-ac", "1", "-ar", "16000", pcm_file
    ], check=True, stderr=subprocess.DEVNULL)

    print(f"Connecting to {uri}...")
    try:
        async with websockets.connect(uri) as websocket:
            print("Connected.")
            
            # Read PCM data
            with open(pcm_file, "rb") as f:
                audio_data = f.read()
            
            chunk_size = 4096 * 4 # 4096 samples * 4 bytes (float32)
            total_chunks = len(audio_data) // chunk_size
            
            print(f"Sending {len(audio_data)} bytes in {total_chunks} chunks...")

            # Send chunks
            for i in range(0, len(audio_data), chunk_size):
                chunk = audio_data[i:i+chunk_size]
                await websocket.send(chunk)
                # Simulate real-time delay (approx 0.25s for 4096 samples at 16kHz)
                # 4096 / 16000 = 0.256s
                await asyncio.sleep(0.25)
                
                # Try to receive messages without blocking indefinitely
                try:
                    msg = await asyncio.wait_for(websocket.recv(), timeout=0.01)
                    print(f"Received: {msg}")
                except asyncio.TimeoutError:
                    pass
            
            # Wait a bit for final messages
            print("Finished sending. Waiting for final response...")
            try:
                while True:
                    msg = await asyncio.wait_for(websocket.recv(), timeout=2.0)
                    print(f"Received: {msg}")
            except asyncio.TimeoutError:
                print("No more messages.")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        if os.path.exists(pcm_file):
            os.remove(pcm_file)

if __name__ == "__main__":
    asyncio.run(test_transcription())
