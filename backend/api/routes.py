from flask import Blueprint, request, jsonify, send_from_directory
import os
import sys
import json
import time
from inference.pipeline import run_full_pipeline

# Add llm directory to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(os.path.join(PROJECT_ROOT, 'llm'))

from llm.doctor_assistant import doctor_assistant
from llm.patient_assistant import patient_assistant

api = Blueprint("api", __name__)

UPLOAD_DIR = "backend/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@api.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ResoSpine backend running"})

@api.route("/predict", methods=["POST"])
def predict():
    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    file = request.files["image"]
    save_path = os.path.join(UPLOAD_DIR, file.filename)
    file.save(save_path)

    result = run_full_pipeline(save_path)
    return jsonify(result)

@api.route("/doctor_assistant", methods=["POST"])
def doctor_mode():
    data = request.json

    required_keys = ["region", "diagnosis", "confidence"]
    if not all(k in data for k in required_keys):
        return jsonify({"error": "Missing required fields"}), 400

    response = doctor_assistant(data)
    return jsonify({"doctor_summary": response})

@api.route("/api/voice/chat", methods=["POST"])
def voice_chat():
    """
    Handle voice chat with speech recognition and TTS response
    Supports both audio upload and returns audio response
    """
    import tempfile
    import speech_recognition as sr
    import asyncio
    import edge_tts
    
    try:
        # Get mode and context
        mode = request.form.get("mode", "patient")
        region = request.form.get("region", "spine")
        diagnosis = request.form.get("diagnosis", "Unknown")
        confidence = float(request.form.get("confidence", 0.0))
        
        # Get conversation history
        conversation_json = request.form.get("conversation", "[]")
        conversation = json.loads(conversation_json) if conversation_json else []
        
        # Process audio file
        if "audio" not in request.files:
            return jsonify({"error": "No audio file provided"}), 400
        
        audio_file = request.files["audio"]
        
        # Save audio temporarily
        temp_audio = tempfile.NamedTemporaryFile(delete=False, suffix=".webm")
        audio_file.save(temp_audio.name)
        temp_audio.close()
        
        # Convert webm to wav for speech recognition
        wav_path = temp_audio.name.replace(".webm", ".wav")
        os.system(f"ffmpeg -i {temp_audio.name} -ar 16000 -ac 1 {wav_path} -y -loglevel quiet")
        
        # Speech recognition
        recognizer = sr.Recognizer()
        try:
            with sr.AudioFile(wav_path) as source:
                audio_data = recognizer.record(source)
                user_text = recognizer.recognize_google(audio_data)
        except sr.UnknownValueError:
            return jsonify({"error": "Could not understand audio"}), 400
        except sr.RequestError as e:
            return jsonify({"error": f"Speech recognition error: {e}"}), 500
        
        # Build context
        context = {
            "region": region,
            "diagnosis": diagnosis,
            "confidence": confidence,
            "conversation": conversation
        }
        
        # Add user message
        context["conversation"].append({
            "role": "user",
            "content": user_text
        })
        
        # Get response from appropriate assistant
        if mode == "doctor":
            response_text = doctor_assistant(context)
        else:
            response_text = patient_assistant(context)
        
        # Add assistant response
        context["conversation"].append({
            "role": "assistant",
            "content": response_text
        })
        
        # Generate voice response using Edge TTS
        async def generate_tts(text, output_path):
            # Clean text for better speech
            clean_text = text.replace('*', '').replace('•', '').replace('#', '')
            # Limit length
            sentences = clean_text.split('.')[:5]  # First 5 sentences
            speech_text = '. '.join(sentences)
            
            communicate = edge_tts.Communicate(speech_text, "en-US-AriaNeural")
            await communicate.save(output_path)
        
        # Create audio response
        audio_response_path = os.path.join(UPLOAD_DIR, f"response_{int(time.time())}.mp3")
        asyncio.run(generate_tts(response_text, audio_response_path))
        
        # Clean up temp files
        os.remove(temp_audio.name)
        os.remove(wav_path)
        
        return jsonify({
            "user_query": user_text,
            "response": response_text,
            "audio_url": f"/uploads/{os.path.basename(audio_response_path)}",
            "conversation": context["conversation"]
        })
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@api.route("/uploads/<filename>")
def serve_upload(filename):
    """Serve uploaded files and generated audio"""
    return send_from_directory(UPLOAD_DIR, filename)
def patient_mode():
    """Text-based patient assistant endpoint"""
    data = request.json

    required_keys = ["region", "diagnosis", "confidence"]
    if not all(k in data for k in required_keys):
        return jsonify({"error": "Missing required fields"}), 400

    response = patient_assistant(data)
    return jsonify({"patient_response": response})


@api.route("/start_voice_session", methods=["POST"])
def start_voice_session():
    """
    Start a voice assistant session
    Returns: Session configuration
    """
    data = request.json
    mode = data.get("mode", "patient")  # doctor or patient
    
    # Medical context
    context = {
        "region": data.get("region", "spine"),
        "diagnosis": data.get("diagnosis", "Unknown"),
        "confidence": data.get("confidence", 0.0)
    }
    
    return jsonify({
        "status": "Voice session ready",
        "mode": mode,
        "context": context,
        "instructions": "Use /voice_query endpoint to send audio or text queries"
    })


@api.route("/voice_query", methods=["POST"])
def voice_query():
    """
    Process a voice query (either audio file or text)
    """
    mode = request.form.get("mode", "patient")
    
    # Context
    context = {
        "region": request.form.get("region", "spine"),
        "diagnosis": request.form.get("diagnosis", "Unknown"),
        "confidence": float(request.form.get("confidence", 0.0)),
        "conversation": []
    }
    
    # Check if it's audio or text
    if "audio" in request.files:
        # Handle audio file
        try:
            import speech_recognition as sr
            audio_file = request.files["audio"]
            
            recognizer = sr.Recognizer()
            with sr.AudioFile(audio_file) as source:
                audio_data = recognizer.record(source)
                user_text = recognizer.recognize_google(audio_data)
        except Exception as e:
            return jsonify({"error": f"Speech recognition failed: {str(e)}"}), 400
    else:
        # Handle text query
        data = request.json
        user_text = data.get("query", "")
        if "conversation" in data:
            context["conversation"] = data["conversation"]
    
    if not user_text:
        return jsonify({"error": "No query provided"}), 400
    
    # Add user message to conversation
    context["conversation"].append({
        "role": "user",
        "content": user_text
    })
    
    # Get response from appropriate assistant
    if mode == "doctor":
        response_text = doctor_assistant(context)
    else:
        response_text = patient_assistant(context)
    
    # Add assistant response to conversation
    context["conversation"].append({
        "role": "assistant",
        "content": response_text
    })
    
    return jsonify({
        "user_query": user_text,
        "response": response_text,
        "conversation": context["conversation"]
    })