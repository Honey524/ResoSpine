"""
Voice Chat Implementation
Handles audio recording, transcription, TTS, and AI responses
"""

import os
import openai
from gtts import gTTS
import speech_recognition as sr
from pydub import AudioSegment
import tempfile
from datetime import datetime

# Configure OpenAI (if using Whisper API for transcription)
openai.api_key = os.getenv('OPENAI_API_KEY', '')


class VoiceChatHandler:
    """Handle voice chat operations"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.temp_dir = tempfile.gettempdir()
    
    def transcribe_audio_local(self, audio_file_path: str) -> dict:
        """
        Transcribe audio using speech_recognition library (offline/free)
        Supports multiple engines: Google, Sphinx, etc.
        """
        try:
            # Load audio file
            with sr.AudioFile(audio_file_path) as source:
                audio_data = self.recognizer.record(source)
            
            # Try multiple recognition methods
            text = None
            method_used = None
            
            # Method 1: Google Speech Recognition (requires internet)
            try:
                text = self.recognizer.recognize_google(audio_data)
                method_used = 'google'
            except sr.UnknownValueError:
                pass
            except sr.RequestError:
                # Google API unavailable, try offline
                pass
            
            # Method 2: Sphinx (offline, less accurate)
            if not text:
                try:
                    text = self.recognizer.recognize_sphinx(audio_data)
                    method_used = 'sphinx'
                except sr.UnknownValueError:
                    pass
                except sr.RequestError:
                    pass
            
            if text:
                return {
                    'success': True,
                    'text': text,
                    'method': method_used
                }
            else:
                return {
                    'success': False,
                    'error': 'Could not understand audio'
                }
        
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def transcribe_audio_whisper(self, audio_file_path: str) -> dict:
        """
        Transcribe audio using OpenAI Whisper API (more accurate, requires API key)
        """
        try:
            with open(audio_file_path, 'rb') as audio_file:
                transcript = openai.Audio.transcribe(
                    model="whisper-1",
                    file=audio_file,
                    language="en"
                )
            
            return {
                'success': True,
                'text': transcript['text'],
                'method': 'whisper'
            }
        
        except Exception as e:
            # Fallback to local transcription
            return self.transcribe_audio_local(audio_file_path)
    
    def text_to_speech(self, text: str, language='en') -> dict:
        """
        Convert text to speech using gTTS
        Returns path to generated audio file
        """
        try:
            # Generate unique filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_path = os.path.join(self.temp_dir, f'tts_{timestamp}.mp3')
            
            # Generate speech
            tts = gTTS(text=text, lang=language, slow=False)
            tts.save(output_path)
            
            return {
                'success': True,
                'audio_path': output_path,
                'format': 'mp3'
            }
        
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def convert_audio_format(self, input_path: str, output_format='wav') -> str:
        """Convert audio to different format using pydub"""
        try:
            audio = AudioSegment.from_file(input_path)
            
            # Generate output path
            base_name = os.path.splitext(os.path.basename(input_path))[0]
            output_path = os.path.join(self.temp_dir, f'{base_name}.{output_format}')
            
            # Export in desired format
            audio.export(output_path, format=output_format)
            
            return output_path
        
        except Exception as e:
            raise Exception(f"Audio conversion failed: {str(e)}")
    
    def process_voice_message(self, audio_file_path: str, assistant_type='patient') -> dict:
        """
        Complete voice chat pipeline:
        1. Transcribe audio to text
        2. Get AI response
        3. Convert response to speech
        """
        try:
            # Step 1: Transcribe audio
            transcription = self.transcribe_audio_whisper(audio_file_path)
            
            if not transcription['success']:
                return transcription
            
            user_message = transcription['text']
            
            # Step 2: Get AI response (import from existing assistants)
            if assistant_type == 'doctor':
                from llm.doctor_assistant import doctor_assistant
                ai_response = doctor_assistant(user_message, patient_id='voice_user')
            else:
                from llm.patient_assistant import patient_assistant
                ai_response = patient_assistant(user_message, patient_id='voice_user')
            
            # Step 3: Convert response to speech
            tts_result = self.text_to_speech(ai_response)
            
            if not tts_result['success']:
                return {
                    'success': True,
                    'transcription': user_message,
                    'response_text': ai_response,
                    'response_audio': None,
                    'error': 'TTS generation failed'
                }
            
            return {
                'success': True,
                'transcription': user_message,
                'response_text': ai_response,
                'response_audio_path': tts_result['audio_path'],
                'transcription_method': transcription['method']
            }
        
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def cleanup_temp_files(self):
        """Clean up temporary audio files"""
        try:
            # Remove old TTS files (older than 1 hour)
            import glob
            import time
            
            pattern = os.path.join(self.temp_dir, 'tts_*.mp3')
            current_time = time.time()
            
            for filepath in glob.glob(pattern):
                if os.path.getmtime(filepath) < current_time - 3600:
                    os.remove(filepath)
        
        except Exception as e:
            print(f"Cleanup error: {e}")


# Singleton instance
_voice_handler = None


def get_voice_handler() -> VoiceChatHandler:
    """Get or create voice chat handler instance"""
    global _voice_handler
    if _voice_handler is None:
        _voice_handler = VoiceChatHandler()
    return _voice_handler
