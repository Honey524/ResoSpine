import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import './VoiceRecorder.css';

const VoiceRecorder = ({ mode }) => {
  const [isRecording, setIsRecording] = useState(false);
  const [isPlaying, setIsPlaying] = useState(false);
  const [audioBlob, setAudioBlob] = useState(null);
  const [transcript, setTranscript] = useState('');
  const [response, setResponse] = useState('');
  const [status, setStatus] = useState('');
  
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const audioRef = useRef(null);
  
  const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';
  
  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      
      mediaRecorderRef.current = new MediaRecorder(stream);
      audioChunksRef.current = [];
      
      mediaRecorderRef.current.ondataavailable = (event) => {
        audioChunksRef.current.push(event.data);
      };
      
      mediaRecorderRef.current.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
        setAudioBlob(audioBlob);
        
        // Send to backend
        await sendAudioToBackend(audioBlob);
        
        // Stop all tracks
        stream.getTracks().forEach(track => track.stop());
      };
      
      mediaRecorderRef.current.start();
      setIsRecording(true);
      setStatus('Listening...');
      
    } catch (error) {
      console.error('Error accessing microphone:', error);
      setStatus('Microphone access denied');
    }
  };
  
  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      setStatus('Processing...');
    }
  };
  
  const sendAudioToBackend = async (blob) => {
    try {
      const formData = new FormData();
      formData.append('audio', blob, 'recording.wav');
      formData.append('mode', mode);
      
      const response = await axios.post(`${API_URL}/api/voice/chat`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });
      
      const { transcript: userText, response: assistantText, audio_url } = response.data;
      
      setTranscript(userText);
      setResponse(assistantText);
      setStatus('Playing response...');
      
      // Play assistant's voice response
      if (audio_url) {
        playAudioResponse(`${API_URL}${audio_url}`);
      }
      
    } catch (error) {
      console.error('Error sending audio:', error);
      setStatus('Error processing audio');
    }
  };
  
  const playAudioResponse = (audioUrl) => {
    const audio = new Audio(audioUrl);
    audioRef.current = audio;
    
    audio.onplay = () => setIsPlaying(true);
    audio.onended = () => {
      setIsPlaying(false);
      setStatus('Ready');
    };
    audio.onerror = () => {
      setIsPlaying(false);
      setStatus('Error playing audio');
    };
    
    audio.play();
  };
  
  const toggleRecording = () => {
    if (isRecording) {
      stopRecording();
    } else {
      startRecording();
    }
  };
  
  return (
    <div className="voice-recorder">
      <div className="voice-controls">
        <button
          className={`voice-button ${isRecording ? 'recording' : ''} ${isPlaying ? 'playing' : ''}`}
          onClick={toggleRecording}
          disabled={isPlaying}
        >
          {isRecording ? (
            <>
              <span className="pulse"></span>
              🎙️ Recording...
            </>
          ) : isPlaying ? (
            <>
              🔊 Playing...
            </>
          ) : (
            <>
              🎤 Tap to Speak
            </>
          )}
        </button>
        
        <div className="status">{status}</div>
      </div>
      
      {transcript && (
        <div className="conversation">
          <div className="message user-message">
            <strong>You:</strong> {transcript}
          </div>
          
          {response && (
            <div className="message assistant-message">
              <strong>{mode === 'doctor' ? 'Clinical Assistant' : 'Health Assistant'}:</strong> {response}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default VoiceRecorder;
