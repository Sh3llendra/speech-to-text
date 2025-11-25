import speech_recognition as sr
import whisper
import queue
import tempfile
import os
import threading
import torch
import numpy as np

def main():
    # Load Whisper model
    print("Loading Whisper model...")
    model = whisper.load_model("base")
    print("Model loaded.")

    # Initialize recognizer
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 1000
    recognizer.dynamic_energy_threshold = False

    # Queue for audio data
    audio_queue = queue.Queue()

    def record_callback(_, audio):
        """
        Threaded callback function to receive audio data when recordings finish.
        audio: An AudioData object containing the recorded bytes.
        """
        # Push the audio data to the queue
        data = audio.get_raw_data()
        audio_queue.put(data)

    # Use the default microphone as the source
    source = sr.Microphone(sample_rate=16000)
    
    with source:
        print("Adjusting for ambient noise... Please wait.")
        recognizer.adjust_for_ambient_noise(source)
        print("Listening... Press Ctrl+C to stop.")

    # Start background listening
    # phrase_time_limit=None means we don't stop automatically after some time
    stop_listening = recognizer.listen_in_background(source, record_callback, phrase_time_limit=None)

    try:
        while True:
            # Pull raw recorded audio from the queue.
            if not audio_queue.empty():
                audio_data = audio_queue.get()
                
                # Convert raw bytes to numpy array
                # 16-bit PCM data is signed short (int16)
                audio_np = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32) / 32768.0

                # Transcribe
                result = model.transcribe(audio_np, fp16=torch.cuda.is_available())
                text = result['text'].strip()

                if text:
                    print(f"Transcribed: {text}")

    except KeyboardInterrupt:
        print("\nStopping...")
        stop_listening(wait_for_stop=False)
        print("Stopped.")

if __name__ == "__main__":
    main()
