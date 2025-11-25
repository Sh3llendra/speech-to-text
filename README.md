# Speech to Text Web App

A real-time speech-to-text application built with **OpenAI Whisper**, **FastAPI**, and **React**.

## Features

- 🎙️ **Real-time Transcription**: Transcribe speech to text on the fly using WebSockets.
- 🌐 **Multi-language Support**: Supports English, Hindi, Punjabi, and auto-detection.
- ⚡ **Fast & Responsive**: Built with Vite and Tailwind CSS for a modern UI.
- 🧠 **OpenAI Whisper**: Uses the robust Whisper model for high-accuracy transcription.

## Prerequisites

Ensure you have the following installed:

- **Python 3.9+**
- **Node.js & npm**
- **FFmpeg** (Required for audio processing)
  ```bash
  brew install ffmpeg
  ```
- **PortAudio** (Required for microphone access)
  ```bash
  brew install portaudio
  ```

## Installation

### 1. Backend Setup

Navigate to the project root and set up the Python environment:

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r backend/requirements.txt
```

### 2. Frontend Setup

Navigate to the frontend directory and install dependencies:

```bash
cd frontend
npm install
```

## Running the Application

### Start the Backend

From the project root (with virtual environment activated):

```bash
uvicorn backend.main:app --reload --port 8000
```
The backend will start at `http://localhost:8000`.

### Start the Frontend

From the `frontend` directory:

```bash
npm run dev
```
The frontend will start at `http://localhost:3000`.

## Usage

1.  Open your browser and go to `http://localhost:3000`.
2.  Select your preferred language from the dropdown (Auto, English, Hindi, Punjabi).
3.  Click **Start Recording**.
4.  Grant microphone permission if prompted.
5.  Speak into your microphone, and watch the transcription appear in real-time!

## Project Structure

- `backend/`: FastAPI application and Whisper logic.
- `frontend/`: React application with Vite and Tailwind CSS.
- `scripts/`: Utility scripts for testing and audio generation.

## Utility Scripts

The `scripts/` directory contains helper scripts:

- **`generate_audio.py`**: Generates a sample MP3 file using Google Text-to-Speech.
  ```bash
  python3 scripts/generate_audio.py
  ```
- **`test_websocket.py`**: Tests the backend WebSocket connection independently.
  ```bash
  python3 scripts/test_websocket.py
  
  ```
- **`realtime_transcribe.py`**: A standalone CLI version of the real-time transcriber.
  ```bash
  python3 scripts/realtime_transcribe.py
  ```

