import React, { useState, useRef, useEffect } from 'react';
import { Mic, MicOff, Volume2, VolumeX, User, Stethoscope } from 'lucide-react';

const VoiceChat = ({ medicalContext = null, onModeChange = null }) => {
  // State management
  const [mode, setMode] = useState('patient'); // 'patient' or 'doctor'
  const [isRecording, setIsRecording] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [conversation, setConversation] = useState([]);
  const [currentAudio, setCurrentAudio] = useState(null);
  
  // Refs
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const audioRef = useRef(new Audio());
  
  // Medical context from prediction
  const context = medicalContext || {
    region: 'spine',
    diagnosis: 'Unknown',
    confidence: 0.0
  };

  // Start recording audio
  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mediaRecorder = new MediaRecorder(stream, {
        mimeType: 'audio/webm'
      });
      
      audioChunksRef.current = [];
      
      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };
      
      mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' });
        await sendAudioToBackend(audioBlob);
        stream.getTracks().forEach(track => track.stop());
      };
      
      mediaRecorderRef.current = mediaRecorder;
      mediaRecorder.start();
      setIsRecording(true);
    } catch (error) {
      console.error('Error accessing microphone:', error);
      alert('Could not access microphone. Please check permissions.');
    }
  };

  // Stop recording
  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
    }
  };

  // Send audio to backend for processing
  const sendAudioToBackend = async (audioBlob) => {
    setIsProcessing(true);
    
    try {
      const formData = new FormData();
      formData.append('audio', audioBlob, 'recording.webm');
      formData.append('mode', mode);
      formData.append('region', context.region);
      formData.append('diagnosis', context.diagnosis);
      formData.append('confidence', context.confidence.toString());
      
      // Send conversation history
      const conversationHistory = conversation.map(msg => ({
        role: msg.role,
        content: msg.text
      }));
      formData.append('conversation', JSON.stringify(conversationHistory));
      
      const response = await fetch('http://localhost:5000/api/voice/chat', {
        method: 'POST',
        body: formData
      });
      
      if (!response.ok) {
        throw new Error('Voice processing failed');
      }
      
      const data = await response.json();
      
      // Add user message to conversation
      setConversation(prev => [...prev, {
        role: 'user',
        text: data.user_query,
        timestamp: new Date().toISOString()
      }]);
      
      // Add assistant response to conversation
      setConversation(prev => [...prev, {
        role: 'assistant',
        text: data.response,
        timestamp: new Date().toISOString()
      }]);
      
      // Play assistant's voice response
      if (data.audio_url) {
        await playAudioResponse(data.audio_url);
      }
      
    } catch (error) {
      console.error('Error processing voice:', error);
      alert('Failed to process voice. Please try again.');
    } finally {
      setIsProcessing(false);
    }
  };

  // Play audio response from assistant
  const playAudioResponse = async (audioUrl) => {
    setIsSpeaking(true);
    
    return new Promise((resolve, reject) => {
      audioRef.current.src = audioUrl;
      audioRef.current.onended = () => {
        setIsSpeaking(false);
        resolve();
      };
      audioRef.current.onerror = (error) => {
        setIsSpeaking(false);
        reject(error);
      };
      audioRef.current.play().catch(reject);
    });
  };

  // Toggle mode
  const toggleMode = (newMode) => {
    setMode(newMode);
    if (onModeChange) {
      onModeChange(newMode);
    }
  };

  // Clear conversation
  const clearConversation = () => {
    setConversation([]);
  };

  return (
    <div className="voice-chat-container">
      {/* Header with mode selector */}
      <div className="voice-chat-header">
        <h2>🎙️ Voice Assistant</h2>
        <div className="mode-selector">
          <button
            className={`mode-btn ${mode === 'patient' ? 'active' : ''}`}
            onClick={() => toggleMode('patient')}
          >
            <User size={18} />
            Patient Mode
          </button>
          <button
            className={`mode-btn ${mode === 'doctor' ? 'active' : ''}`}
            onClick={() => toggleMode('doctor')}
          >
            <Stethoscope size={18} />
            Doctor Mode
          </button>
        </div>
      </div>

      {/* Medical Context Display */}
      {medicalContext && (
        <div className="medical-context">
          <div className="context-item">
            <strong>Region:</strong> {context.region}
          </div>
          <div className="context-item">
            <strong>Diagnosis:</strong> {context.diagnosis}
          </div>
          <div className="context-item">
            <strong>Confidence:</strong> {(context.confidence * 100).toFixed(1)}%
          </div>
        </div>
      )}

      {/* Conversation Display */}
      <div className="conversation-container">
        {conversation.length === 0 ? (
          <div className="empty-state">
            <p>👋 Hi! I'm your {mode} assistant.</p>
            <p>Click the microphone and ask me anything about your MRI results.</p>
          </div>
        ) : (
          <div className="messages">
            {conversation.map((msg, idx) => (
              <div key={idx} className={`message ${msg.role}`}>
                <div className="message-icon">
                  {msg.role === 'user' ? '👤' : '🤖'}
                </div>
                <div className="message-content">
                  <div className="message-text">{msg.text}</div>
                  <div className="message-time">
                    {new Date(msg.timestamp).toLocaleTimeString()}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Voice Controls */}
      <div className="voice-controls">
        {/* Status indicators */}
        <div className="status-bar">
          {isRecording && (
            <div className="status-indicator recording">
              🔴 Recording...
            </div>
          )}
          {isProcessing && (
            <div className="status-indicator processing">
              ⏳ Processing...
            </div>
          )}
          {isSpeaking && (
            <div className="status-indicator speaking">
              🗣️ Speaking...
            </div>
          )}
        </div>

        {/* Mic button */}
        <div className="mic-control">
          <button
            className={`mic-button ${isRecording ? 'recording' : ''}`}
            onMouseDown={startRecording}
            onMouseUp={stopRecording}
            onTouchStart={startRecording}
            onTouchEnd={stopRecording}
            disabled={isProcessing || isSpeaking}
          >
            {isRecording ? <Mic size={32} /> : <MicOff size={32} />}
          </button>
          <div className="mic-hint">
            {isRecording ? 'Release to send' : 'Hold to speak'}
          </div>
        </div>

        {/* Action buttons */}
        <div className="action-buttons">
          <button
            className="clear-btn"
            onClick={clearConversation}
            disabled={conversation.length === 0}
          >
            Clear Chat
          </button>
        </div>
      </div>

      <style jsx>{`
        .voice-chat-container {
          display: flex;
          flex-direction: column;
          height: 600px;
          max-width: 800px;
          margin: 0 auto;
          border: 1px solid #e0e0e0;
          border-radius: 12px;
          overflow: hidden;
          background: white;
          box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }

        .voice-chat-header {
          padding: 20px;
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: white;
          display: flex;
          justify-content: space-between;
          align-items: center;
        }

        .voice-chat-header h2 {
          margin: 0;
          font-size: 24px;
        }

        .mode-selector {
          display: flex;
          gap: 10px;
        }

        .mode-btn {
          display: flex;
          align-items: center;
          gap: 6px;
          padding: 8px 16px;
          border: 2px solid rgba(255, 255, 255, 0.3);
          border-radius: 20px;
          background: rgba(255, 255, 255, 0.1);
          color: white;
          cursor: pointer;
          transition: all 0.3s;
          font-size: 14px;
        }

        .mode-btn:hover {
          background: rgba(255, 255, 255, 0.2);
        }

        .mode-btn.active {
          background: white;
          color: #667eea;
          border-color: white;
        }

        .medical-context {
          padding: 15px 20px;
          background: #f8f9fa;
          border-bottom: 1px solid #e0e0e0;
          display: flex;
          gap: 20px;
        }

        .context-item {
          font-size: 14px;
        }

        .context-item strong {
          color: #667eea;
        }

        .conversation-container {
          flex: 1;
          overflow-y: auto;
          padding: 20px;
          background: #fafafa;
        }

        .empty-state {
          text-align: center;
          padding: 60px 20px;
          color: #666;
        }

        .empty-state p {
          margin: 10px 0;
          font-size: 16px;
        }

        .messages {
          display: flex;
          flex-direction: column;
          gap: 16px;
        }

        .message {
          display: flex;
          gap: 12px;
          animation: fadeIn 0.3s ease-in;
        }

        @keyframes fadeIn {
          from {
            opacity: 0;
            transform: translateY(10px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }

        .message.user {
          flex-direction: row-reverse;
        }

        .message-icon {
          font-size: 24px;
          width: 40px;
          height: 40px;
          display: flex;
          align-items: center;
          justify-content: center;
          border-radius: 50%;
          background: white;
        }

        .message-content {
          max-width: 70%;
          background: white;
          padding: 12px 16px;
          border-radius: 12px;
          box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        }

        .message.user .message-content {
          background: #667eea;
          color: white;
        }

        .message-text {
          line-height: 1.5;
          margin-bottom: 6px;
        }

        .message-time {
          font-size: 11px;
          opacity: 0.6;
        }

        .voice-controls {
          padding: 20px;
          background: white;
          border-top: 1px solid #e0e0e0;
        }

        .status-bar {
          min-height: 30px;
          margin-bottom: 15px;
          display: flex;
          justify-content: center;
        }

        .status-indicator {
          padding: 6px 12px;
          border-radius: 16px;
          font-size: 14px;
          font-weight: 500;
        }

        .status-indicator.recording {
          background: #fee;
          color: #c00;
        }

        .status-indicator.processing {
          background: #fef3cd;
          color: #856404;
        }

        .status-indicator.speaking {
          background: #d1ecf1;
          color: #0c5460;
        }

        .mic-control {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 10px;
        }

        .mic-button {
          width: 80px;
          height: 80px;
          border-radius: 50%;
          border: none;
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: white;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: all 0.3s;
          box-shadow: 0 4px 6px rgba(0, 0, 0, 0.2);
        }

        .mic-button:hover:not(:disabled) {
          transform: scale(1.05);
          box-shadow: 0 6px 10px rgba(0, 0, 0, 0.3);
        }

        .mic-button:active:not(:disabled) {
          transform: scale(0.95);
        }

        .mic-button.recording {
          background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
          animation: pulse 1.5s infinite;
        }

        @keyframes pulse {
          0%, 100% {
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.2), 0 0 0 0 rgba(245, 87, 108, 0.7);
          }
          50% {
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.2), 0 0 0 10px rgba(245, 87, 108, 0);
          }
        }

        .mic-button:disabled {
          opacity: 0.5;
          cursor: not-allowed;
        }

        .mic-hint {
          font-size: 14px;
          color: #666;
        }

        .action-buttons {
          margin-top: 15px;
          display: flex;
          justify-content: center;
        }

        .clear-btn {
          padding: 8px 20px;
          border: 1px solid #e0e0e0;
          border-radius: 20px;
          background: white;
          color: #666;
          cursor: pointer;
          font-size: 14px;
          transition: all 0.3s;
        }

        .clear-btn:hover:not(:disabled) {
          background: #f5f5f5;
          border-color: #999;
        }

        .clear-btn:disabled {
          opacity: 0.5;
          cursor: not-allowed;
        }
      `}</style>
    </div>
  );
};

export default VoiceChat;
