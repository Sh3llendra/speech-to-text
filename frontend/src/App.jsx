import { useState, useRef, useEffect } from 'react';
import { Mic, Square, Loader2, Globe } from 'lucide-react';

function App() {
  const [isRecording, setIsRecording] = useState(false);
  const [transcription, setTranscription] = useState("");
  const [isConnected, setIsConnected] = useState(false);
  const [language, setLanguage] = useState("auto");
  const socketRef = useRef(null);
  const audioContextRef = useRef(null);
  const processorRef = useRef(null);
  const streamRef = useRef(null);

  useEffect(() => {
    return () => {
      stopRecording();
    };
  }, []);

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      streamRef.current = stream;

      // Connect to WebSocket with language param
      const socket = new WebSocket(`ws://localhost:8000/ws/transcribe?language=${language}`);
      socketRef.current = socket;

      socket.onopen = () => {
        setIsConnected(true);
        console.log('WebSocket Connected');

        // Initialize AudioContext
        const audioContext = new (window.AudioContext || window.webkitAudioContext)({
          sampleRate: 16000, // Whisper expects 16kHz
        });
        audioContextRef.current = audioContext;

        const source = audioContext.createMediaStreamSource(stream);

        // Create ScriptProcessor (bufferSize, inputChannels, outputChannels)
        // bufferSize: 4096 is a good balance between latency and performance
        const processor = audioContext.createScriptProcessor(4096, 1, 1);
        processorRef.current = processor;

        processor.onaudioprocess = (e) => {
          if (socket.readyState === WebSocket.OPEN) {
            const inputData = e.inputBuffer.getChannelData(0);
            // Convert to Float32Array (already is, but ensuring copy)
            // We send raw float32 PCM data
            socket.send(inputData.buffer);
          }
        };

        source.connect(processor);
        processor.connect(audioContext.destination); // Necessary for the processor to run

        setIsRecording(true);
      };

      socket.onmessage = (event) => {
        // Append new text. Whisper might return the whole segment or partials.
        // For this simple demo, we just append.
        // A more advanced UI would handle "partial" vs "final" results.
        const text = event.data;
        if (text) {
          setTranscription((prev) => prev + " " + text);
        }
      };

      socket.onclose = () => {
        setIsConnected(false);
        setIsRecording(false);
        console.log('WebSocket Disconnected');
        stopAudioProcessing();
      };

      socket.onerror = (error) => {
        console.error('WebSocket Error:', error);
      };

    } catch (error) {
      console.error('Error accessing microphone:', error);
      alert('Error accessing microphone. Please ensure you have granted permission.');
    }
  };

  const stopAudioProcessing = () => {
    if (processorRef.current) {
      processorRef.current.disconnect();
      processorRef.current = null;
    }
    if (audioContextRef.current) {
      audioContextRef.current.close();
      audioContextRef.current = null;
    }
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop());
      streamRef.current = null;
    }
  };

  const stopRecording = () => {
    stopAudioProcessing();
    if (socketRef.current) {
      socketRef.current.close();
      socketRef.current = null;
    }
    setIsRecording(false);
  };

  return (
    <div className="min-h-screen bg-gray-900 text-white flex flex-col items-center justify-center p-4">
      <div className="w-full max-w-2xl bg-gray-800 rounded-xl shadow-2xl overflow-hidden">
        <div className="p-6 border-b border-gray-700 flex justify-between items-center">
          <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
            Whisper Real-time
          </h1>
          <div className={`flex items-center gap-2 px-3 py-1 rounded-full text-sm ${isConnected ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'}`}>
            <div className={`w-2 h-2 rounded-full ${isConnected ? 'bg-green-400' : 'bg-red-400'}`} />
            {isConnected ? 'Connected' : 'Disconnected'}
          </div>
        </div>

        <div className="p-4 bg-gray-800/50 flex justify-center border-b border-gray-700">
          <div className="flex items-center gap-2 bg-gray-700 px-4 py-2 rounded-lg">
            <Globe className="w-4 h-4 text-gray-400" />
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              disabled={isRecording}
              className="bg-transparent text-white outline-none cursor-pointer"
            >
              <option value="auto">Auto Detect</option>
              <option value="en">English</option>
              <option value="hi">Hindi</option>
              <option value="pa">Punjabi</option>
            </select>
          </div>
        </div>

        <div className="p-6 h-[400px] overflow-y-auto bg-gray-900/50 font-mono text-gray-300 leading-relaxed whitespace-pre-wrap scrollbar-thin scrollbar-thumb-gray-700 scrollbar-track-transparent">
          {transcription || <span className="text-gray-600 italic">Start recording and speak...</span>}
        </div>

        <div className="p-6 border-t border-gray-700 flex justify-center">
          {!isRecording ? (
            <button
              onClick={startRecording}
              className="flex items-center gap-2 px-6 py-3 bg-blue-600 hover:bg-blue-500 rounded-full font-semibold transition-all hover:scale-105 active:scale-95 shadow-lg shadow-blue-500/25"
            >
              <Mic className="w-5 h-5" />
              Start Recording
            </button>
          ) : (
            <button
              onClick={stopRecording}
              className="flex items-center gap-2 px-6 py-3 bg-red-600 hover:bg-red-500 rounded-full font-semibold transition-all hover:scale-105 active:scale-95 shadow-lg shadow-red-500/25 animate-pulse"
            >
              <Square className="w-5 h-5" />
              Stop Recording
            </button>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
