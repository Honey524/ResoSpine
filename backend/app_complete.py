"""
Complete ResoSpine Flask API
All endpoints for MRI prediction, LLM assistants, voice chat, and MLOps
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flasgger import Swagger
import os
import sys
from werkzeug.utils import secure_filename
import uuid
from datetime import datetime
import json
from dotenv import load_dotenv
from io import BytesIO

# ======================================================
# PROJECT PATH SETUP
# ======================================================
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(PROJECT_ROOT)

# Load environment variables from project root
env_path = os.path.join(PROJECT_ROOT, '.env')
load_dotenv(dotenv_path=env_path)
print(f"✓ Loaded .env from: {env_path}")
print(f"✓ Database: {'Supabase (PostgreSQL)' if 'postgresql' in os.getenv('DATABASE_URL', '') else 'SQLite'}")


# ======================================================
# IMPORTS
# ======================================================
from inference.pipeline import run_full_pipeline
from llm.doctor_assistant import doctor_assistant
from llm.patient_assistant import patient_assistant
from backend.auth.jwt_handler import token_required, role_required
from backend.api.auth_db import auth_bp
from backend.api.endpoints import api_bp
from backend.api.appointments import appointments_bp
from backend.api.scans import scans_bp
from backend.api.patient_context import patient_context_bp
from backend.api.notifications import notifications_bp
from backend.database.db import init_db

# ======================================================
# PIPELINE CLASS  (🔥 MUST COME BEFORE USAGE 🔥)
# ======================================================
class ResoSpinePipeline:
    """
    Wrapper around run_full_pipeline
    """

    def __init__(self):
        print("✓ ResoSpinePipeline initialized")

    def predict(self, image_path, generate_heatmap=True):
        return run_full_pipeline(
            image_path=image_path,
            generate_heatmap=generate_heatmap
        )

# ======================================================
# FLASK APP
# ======================================================
app = Flask(__name__)
CORS(app)

# ======================================================
# CONFIG
# ======================================================
app.config['SECRET_KEY'] = os.getenv(
    'SECRET_KEY', 'dev-secret-key-change-in-production'
)

# ======================================================
# SWAGGER UI CONFIGURATION
# ======================================================
swagger_config = {
    "headers": [],
    "specs": [
        {
            "endpoint": 'apispec',
            "route": '/apispec.json',
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True,
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/api/docs"
}

swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "ResoSpine API",
        "description": "Comprehensive API for spine MRI analysis, AI assistants, and patient management",
        "version": "1.0.0",
        "contact": {
            "name": "ResoSpine Team",
            "email": "support@resospine.com"
        }
    },
    "host": "localhost:5000",
    "basePath": "/",
    "schemes": ["http"],
    "tags": [
        {"name": "Authentication", "description": "User authentication and registration"},
        {"name": "Predictions", "description": "MRI scan prediction and analysis"},
        {"name": "Appointments", "description": "Appointment management"},
        {"name": "Doctors", "description": "Doctor management"},
        {"name": "AI Chat", "description": "LLM-powered chat assistants"},
        {"name": "Scans", "description": "MRI scan management"}
    ]
}

swagger = Swagger(app, config=swagger_config, template=swagger_template)

# ======================================================
# REGISTER BLUEPRINTS
# ======================================================
# BLUEPRINTS
# ======================================================
app.register_blueprint(auth_bp)
app.register_blueprint(api_bp)
app.register_blueprint(appointments_bp)
app.register_blueprint(scans_bp)
app.register_blueprint(patient_context_bp)
app.register_blueprint(notifications_bp)

# ======================================================
# PATHS
# ======================================================
UPLOAD_FOLDER = os.path.join(PROJECT_ROOT, 'backend', 'uploads')
HEATMAP_FOLDER = os.path.join(PROJECT_ROOT, 'backend', 'static', 'heatmaps')
LOGS_FOLDER = os.path.join(PROJECT_ROOT, 'backend', 'logs')

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'dcm'}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(HEATMAP_FOLDER, exist_ok=True)
os.makedirs(LOGS_FOLDER, exist_ok=True)

# ======================================================
# INITIALIZE DATABASE & PIPELINE  (SAFE NOW)
# ======================================================
init_db()
pipeline = ResoSpinePipeline()

# ======================================================
# HELPERS
# ======================================================
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ======================================================
# ROUTES
# ======================================================
@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint
    ---
    tags:
      - System
    responses:
      200:
        description: API health status
        schema:
          type: object
          properties:
            status:
              type: string
            service:
              type: string
            version:
              type: string
    """
    return jsonify({
        'status': 'healthy',
        'service': 'ResoSpine API',
        'version': '1.0.0'
    })


@app.route('/api/users/<int:user_id>', methods=['GET', 'PUT'])
@token_required
def user_profile(current_user, user_id):
    """Get or update user profile (self only unless admin)
    GET: return user profile
    PUT: update allowed fields: name, phone, specialization, date_of_birth
    """
    try:
        db = __import__('backend.database.db', fromlist=['SessionLocal']).SessionLocal()
        User = __import__('backend.database.models', fromlist=['User']).User
        from datetime import datetime

        try:
            user = db.query(User).filter_by(id=user_id).first()
            if not user:
                return jsonify({'error': 'User not found'}), 404

            # Authorization: allow self or admin
            requester_role = current_user.get('role')
            requester_id = current_user.get('user_id')
            if requester_role != 'admin' and requester_id != user_id:
                return jsonify({'error': 'Forbidden'}), 403

            if request.method == 'GET':
                return jsonify({'success': True, 'user': user.to_dict()}), 200

            # PUT - update profile
            data = request.get_json() or {}
            allowed = ['name', 'phone', 'specialization', 'date_of_birth']
            changed = False
            for k in allowed:
                if k in data:
                    if k == 'date_of_birth' and data.get(k):
                        try:
                            # accept ISO date
                            user.date_of_birth = datetime.fromisoformat(data.get(k))
                        except Exception:
                            # try YYYY-MM-DD
                            user.date_of_birth = datetime.strptime(data.get(k), '%Y-%m-%d')
                    else:
                        setattr(user, k, data.get(k))
                    changed = True

            if changed:
                db.add(user)
                db.commit()
                db.refresh(user)

            return jsonify({'success': True, 'user': user.to_dict()}), 200
        finally:
            db.close()
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/predict', methods=['POST'])
def predict():
    """Predict spine abnormality from MRI scan
    ---
    tags:
      - Predictions
    consumes:
      - multipart/form-data
    parameters:
      - name: file
        in: formData
        type: file
        required: true
        description: MRI scan image (PNG, JPG, JPEG, or DICOM)
    responses:
      200:
        description: Prediction results with confidence and heatmap
        schema:
          type: object
          properties:
            prediction:
              type: string
              enum: [normal, abnormal]
            confidence:
              type: number
            heatmap_url:
              type: string
            region:
              type: string
            scan_id:
              type: string
      400:
        description: Invalid file or format
    """
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'Empty filename'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type'}), 400

    try:
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        filepath = os.path.join(UPLOAD_FOLDER, unique_filename)
        file.save(filepath)

        results = pipeline.predict(filepath)

        log_prediction(results, unique_filename)

        return jsonify({
            'prediction': results['diagnosis'],
            'confidence': int(results['diagnosis_confidence'] * 100),
            'region': results['region'],
            'heatmap_url': (
                f"/api/heatmap/{os.path.basename(results['heatmap_path'])}"
                if results.get('heatmap_path') else None
            ),
            'timestamp': datetime.now().isoformat()
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/heatmap/<filename>', methods=['GET'])
def get_heatmap(filename):
    path = os.path.join(HEATMAP_FOLDER, filename)
    if not os.path.exists(path):
        return jsonify({'error': 'Heatmap not found'}), 404
    return send_file(path, mimetype='image/png')


# ======================================================
# DOCTORS ENDPOINT
# ======================================================
@app.route('/api/doctors', methods=['GET'])
def get_doctors():
    """Get list of available doctors
    ---
    tags:
      - Doctors
    responses:
      200:
        description: List of available doctors
        schema:
          type: object
          properties:
            success:
              type: boolean
            doctors:
              type: array
              items:
                type: object
                properties:
                  id:
                    type: integer
                  name:
                    type: string
                  email:
                    type: string
                  specialization:
                    type: string
                  phone:
                    type: string
    """
    try:
        from backend.database.db import SessionLocal
        from backend.database.models import User
        
        db = SessionLocal()
        try:
            # Get all users with role 'doctor'
            doctors = db.query(User).filter_by(role='doctor').all()
            
            result = [{
                'id': doc.id,
                'name': doc.name,
                'email': doc.email,
                'specialization': doc.specialization if hasattr(doc, 'specialization') else 'Spine Specialist',
                'phone': doc.phone if hasattr(doc, 'phone') else ''
            } for doc in doctors]
            
            # If no doctors in DB, return sample doctors
            if not result:
                result = [
                    {'id': 1, 'name': 'Dr. Sarah Johnson', 'specialization': 'Orthopedic Spine Surgeon', 'email': 'sarah.johnson@resospine.com', 'phone': '+1-555-0101'},
                    {'id': 2, 'name': 'Dr. Michael Chen', 'specialization': 'Neurosurgeon', 'email': 'michael.chen@resospine.com', 'phone': '+1-555-0102'},
                    {'id': 3, 'name': 'Dr. Emily Rodriguez', 'specialization': 'Physical Medicine & Rehabilitation', 'email': 'emily.rodriguez@resospine.com', 'phone': '+1-555-0103'},
                    {'id': 4, 'name': 'Dr. James Williams', 'specialization': 'Pain Management Specialist', 'email': 'james.williams@resospine.com', 'phone': '+1-555-0104'},
                    {'id': 5, 'name': 'Dr. Lisa Anderson', 'specialization': 'Orthopedic Surgeon', 'email': 'lisa.anderson@resospine.com', 'phone': '+1-555-0105'}
                ]
            
            return jsonify({
                'success': True,
                'doctors': result
            })
        finally:
            db.close()
            
    except Exception as e:
        print(f"Error fetching doctors: {e}")
        # Fallback to sample data
        return jsonify({
            'success': True,
            'doctors': [
                {'id': 1, 'name': 'Dr. Sarah Johnson', 'specialization': 'Orthopedic Spine Surgeon', 'email': 'sarah.johnson@resospine.com', 'phone': '+1-555-0101'},
                {'id': 2, 'name': 'Dr. Michael Chen', 'specialization': 'Neurosurgeon', 'email': 'michael.chen@resospine.com', 'phone': '+1-555-0102'},
                {'id': 3, 'name': 'Dr. Emily Rodriguez', 'specialization': 'Physical Medicine & Rehabilitation', 'email': 'emily.rodriguez@resospine.com', 'phone': '+1-555-0103'},
                {'id': 4, 'name': 'Dr. James Williams', 'specialization': 'Pain Management Specialist', 'email': 'james.williams@resospine.com', 'phone': '+1-555-0104'},
                {'id': 5, 'name': 'Dr. Lisa Anderson', 'specialization': 'Orthopedic Surgeon', 'email': 'lisa.anderson@resospine.com', 'phone': '+1-555-0105'}
            ]
        })


# ======================================================
# CHAT ENDPOINTS
# ======================================================
@app.route('/api/doctor/ai-chat', methods=['POST'])
def doctor_ai_chat():
    """Handle chat messages from doctor AI assistant using real LLM
    ---
    tags:
      - AI Chat
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            message:
              type: string
              description: Doctor's message/query
    responses:
      200:
        description: AI assistant response for clinical queries
        schema:
          type: object
          properties:
            success:
              type: boolean
            response:
              type: string
      400:
        description: Missing message
    """
    try:
        data = request.get_json()
        message = data.get('message', '')
        user_id = data.get('user_id')
        
        if not message:
            return jsonify({'error': 'Message is required'}), 400
        
        # Get AI response using LLM with doctor mode
        response_text = get_llm_response(message, mode='doctor')
        
        return jsonify({
            'response': response_text,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        print(f"Doctor chat error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/chat/message', methods=['POST'])
@token_required
def chat_message(current_user):
    """Handle chat messages from AI assistant using real LLM with RAG support
    ---
    tags:
      - AI Chat
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            message:
              type: string
              description: User's message
            role:
              type: string
              description: User role (patient/doctor)
              enum: [patient, doctor]
            patient_id:
              type: integer
              description: Patient ID for RAG context retrieval (doctor mode)
    responses:
      200:
        description: AI assistant response
        schema:
          type: object
          properties:
            success:
              type: boolean
            response:
              type: string
      400:
        description: Missing message
    """
    try:
        data = request.get_json()
        message = data.get('message', '')
        # requester info from token
        requester = current_user
        requester_id = requester.get('user_id')
        requester_role = requester.get('role')

        # Allow optional mode, default patient
        mode = data.get('mode', 'patient')
        # patient_id param optionally provided
        patient_id = data.get('patient_id')  # For RAG in doctor mode
        
        if not message:
            return jsonify({'error': 'Message is required'}), 400
        
        # RAG: Check if doctor is asking about a specific patient
        patient_context = None
        if mode == 'doctor':
            # Only doctors may use doctor mode
            if requester_role != 'doctor':
                return jsonify({'error': 'Doctor role required for doctor mode'}), 403
            # Try to extract patient name or ID from message
            message_lower = message.lower()

            # Direct question: how many patients / list patients
            if any(phrase in message_lower for phrase in ['how many patients', 'number of patients', 'how many patients are there', 'how many patients do i have', 'list my patients', 'show my patients']):
                # Use authenticated requester id
                user_id = requester_id

                # Use the existing appointments endpoint to get appointments for this doctor
                try:
                    import requests as _req
                    resp = _req.get('http://127.0.0.1:5000/api/appointments', params={'user_id': user_id, 'role': 'doctor'}, timeout=3)
                    if resp.status_code == 200:
                        data = resp.json()
                        appts = data.get('appointments', [])
                    else:
                        appts = []
                except Exception:
                    appts = []

                # Build unique patient list and last appointment info
                patients_map = {}
                for a in appts:
                    pid = a.get('patient_id')
                    if not pid:
                        continue
                    if pid not in patients_map:
                        patients_map[pid] = {
                            'patient_id': pid,
                            'name': a.get('patient_name', 'Unknown'),
                            'appointments': []
                        }
                    patients_map[pid]['appointments'].append({
                        'id': a.get('id'),
                        'date': a.get('date'),
                        'time': a.get('time'),
                        'type': a.get('type'),
                        'status': a.get('status'),
                        'notes': a.get('notes')
                    })

                patient_items = []
                lines = [f"You have {len(patients_map)} unique patient(s) with appointments in the system."]
                for pid, p in patients_map.items():
                    # sort appointments by date (newest first)
                    appts_sorted = sorted(p['appointments'], key=lambda x: x.get('date') or '', reverse=True)
                    last = appts_sorted[0] if appts_sorted else {}
                    lines.append(f"- {p['name']} (ID: {pid}) — Last: {last.get('date','N/A')} {last.get('time','')} | {last.get('type','N/A')} | {last.get('status','N/A')}")
                    patient_items.append({
                        'patient_id': pid,
                        'name': p['name'],
                        'last_appointment': last,
                        'appointments': appts_sorted
                    })

                return jsonify({
                    'response': "\n".join(lines),
                    'patients': patient_items,
                    'count': len(patients_map),
                    'timestamp': datetime.now().isoformat(),
                    'has_patient_context': True
                }), 200
            
            # If doctor asks about schedule/appointments, return a summary directly
            if any(k in message_lower for k in ['appointment', 'appointments', 'schedule', 'today', 'booked', 'upcoming']):
                try:
                    from backend.database.db import SessionLocal
                    from backend.database.models import Appointment, User
                    from sqlalchemy import asc

                    if not user_id:
                        return jsonify({'error': 'Doctor user_id required to fetch appointments'}), 400

                    db = SessionLocal()
                    try:
                        now = datetime.utcnow()
                        upcoming = db.query(Appointment).filter(
                            Appointment.doctor_id == user_id,
                            Appointment.appointment_date >= now
                        ).order_by(asc(Appointment.appointment_date)).limit(12).all()

                        if not upcoming:
                            return jsonify({'response': 'No upcoming appointments found.'}), 200

                        summary_lines = []
                        for apt in upcoming:
                            patient = db.query(User).filter_by(id=apt.patient_id).first()
                            pname = patient.name if patient else f'Patient {apt.patient_id}'
                            dt_str = apt.appointment_date.strftime('%Y-%m-%d %I:%M %p') if apt.appointment_date else 'TBD'
                            summary_lines.append(f"- {dt_str}: {pname} — {apt.appointment_type} ({apt.status})")

                        summary = "Here are your upcoming appointments:\n" + "\n".join(summary_lines)
                        return jsonify({
                            'response': summary,
                            'timestamp': datetime.now().isoformat(),
                            'has_patient_context': False
                        }), 200
                    finally:
                        db.close()
                except Exception as e:
                    print(f"Error fetching appointments summary: {e}")
                    import traceback
                    traceback.print_exc()
                    # Fall through to normal processing

            # If patient_id provided, fetch context
            if patient_id:
                patient_context = fetch_patient_context(patient_id)
            # If doctor asks about "my patients" or similar, fetch all patients under doctor
            elif any(k in message_lower for k in ['my patients', "my patient", 'list my patients', 'patients list', 'who has booked', 'patients booked', 'patients under me']):
                if user_id:
                    patients_ctx = fetch_doctor_patients_context(user_id, days_window=90)
                    # If the doctor asked to "summarize patients" or similar, create an aggregated summary
                    if patients_ctx:
                        # Build a short aggregated summary
                        lines = []
                        lines.append(f"You have {len(patients_ctx)} unique patients in the past 90 days who booked with you.")
                        for p in patients_ctx[:10]:
                            name = p.get('patient', {}).get('name', 'Unknown')
                            scans = p.get('summary', {}).get('total_scans', 0)
                            upcoming = p.get('summary', {}).get('upcoming_appointments', 0)
                            last_appt = p.get('last_appointment', {}).get('date') if p.get('last_appointment') else 'N/A'
                            lines.append(f"- {name}: {scans} scans, {upcoming} upcoming appts, last appt {last_appt}")

                        # Return directly without calling LLM (quick answer)
                        return jsonify({
                            'response': "\n".join(lines),
                            'timestamp': datetime.now().isoformat(),
                            'has_patient_context': True
                        }), 200
            # Or search for patient by name in message
            elif any(word in message_lower for word in ['patient', 'tell me about', 'who is', 'summarize']):
                # Try to find patient from message
                from backend.database.db import SessionLocal
                from backend.database.models import User, Appointment
                
                db = SessionLocal()
                try:
                    # Simple name extraction (can be improved with NER)
                    words = message.split()
                    for i, word in enumerate(words):
                        if word.lower() in ['patient', 'about'] and i + 1 < len(words):
                            potential_name = ' '.join(words[i+1:i+3])  # Get next 1-2 words
                            # Search for patient
                            patients = db.query(User).filter(
                                User.name.ilike(f'%{potential_name}%')
                            ).limit(1).all()
                            
                            if patients:
                                patient_context = fetch_patient_context(patients[0].id)
                                break
                finally:
                    db.close()

            # Fallback: if still no patient_context, try searching doctor's booked patients by name tokens
            if not patient_context and user_id:
                try:
                    import re
                    from backend.database.db import SessionLocal
                    from backend.database.models import User, Appointment

                    # Try regex capture after the word 'patient'
                    m = re.search(r'patient\s+([A-Za-z\-\'" ]{2,40})', message, flags=re.IGNORECASE)
                    candidate = None
                    if m:
                        candidate = m.group(1).strip()

                    db = SessionLocal()
                    try:
                        found = None
                        # If we have a candidate name, search that first
                        if candidate:
                            q = db.query(User).join(Appointment, Appointment.patient_id == User.id).filter(
                                Appointment.doctor_id == user_id,
                                User.name.ilike(f"%{candidate}%")
                            ).limit(1).all()
                            if q:
                                found = q[0]

                        # Otherwise try tokens as fallback
                        if not found:
                            tokens = [t.strip().strip(',') for t in message.split() if len(t) > 2]
                            for tok in tokens:
                                q = db.query(User).join(Appointment, Appointment.patient_id == User.id).filter(
                                    Appointment.doctor_id == user_id,
                                    User.name.ilike(f"%{tok}%")
                                ).limit(1).all()
                                if q:
                                    found = q[0]
                                    break

                        if found:
                            patient_context = fetch_patient_context(found.id)
                    finally:
                        db.close()
                except Exception:
                    # ignore fallback failures and continue
                    pass
        
        # Get AI response using LLM with RAG context
        # If we still don't have patient context, try the appointments search endpoint (message as query)
        if mode == 'doctor' and not patient_context and user_id:
            try:
                import requests as _req
                resp = _req.get('http://127.0.0.1:5000/api/appointments/search', params={'query': message, 'doctor_id': user_id}, timeout=2)
                if resp.status_code == 200:
                    data = resp.json()
                    if data.get('success') and data.get('results'):
                        pid = data['results'][0].get('patient_id')
                        if pid:
                            patient_context = fetch_patient_context(pid)
            except Exception:
                pass

        response_text = get_llm_response(message, mode, patient_context)
        
        return jsonify({
            'response': response_text,
            'timestamp': datetime.now().isoformat(),
            'has_patient_context': patient_context is not None
        })
    
    except Exception as e:
        print(f"Chat error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


def fetch_patient_context(patient_id):
    """Fetch patient context for RAG"""
    try:
        from backend.database.db import SessionLocal
        from backend.database.models import User, Appointment, MRIScan
        from sqlalchemy import desc
        
        db = SessionLocal()
        try:
            patient = db.query(User).filter_by(id=patient_id).first()
            if not patient:
                return None
            
            # Get appointments
            appointments = db.query(Appointment).filter_by(
                patient_id=patient_id
            ).order_by(desc(Appointment.appointment_date)).limit(10).all()
            
            # Get scans
            scans = db.query(MRIScan).filter_by(
                patient_id=patient_id
            ).order_by(desc(MRIScan.created_at)).limit(5).all()
            
            # Calculate age
            age = None
            if patient.date_of_birth:
                from datetime import datetime
                today = datetime.today()
                age = today.year - patient.date_of_birth.year - (
                    (today.month, today.day) < (patient.date_of_birth.month, patient.date_of_birth.day)
                )
            
            context = {
                'patient': {
                    'id': patient.id,
                    'name': patient.name,
                    'email': patient.email,
                    'phone': patient.phone,
                    'age': age
                },
                'scans': [],
                'appointments': [],
                'summary': {
                    'total_scans': len(scans),
                    'total_appointments': len(appointments),
                    'upcoming_appointments': sum(1 for apt in appointments if apt.appointment_date > datetime.utcnow()),
                    'recent_diagnoses': []
                }
            }
            
            # Process scans
            for scan in scans:
                context['scans'].append({
                    'date': scan.created_at.strftime('%Y-%m-%d'),
                    'region': scan.region,
                    'prediction': scan.prediction,
                    'confidence': round(scan.confidence * 100, 1) if scan.confidence else None,
                    'diagnosis': scan.diagnosis
                })
                
                if scan.prediction and scan.prediction != 'Normal':
                    context['summary']['recent_diagnoses'].append({
                        'date': scan.created_at.strftime('%Y-%m-%d'),
                        'region': scan.region,
                        'finding': scan.prediction
                    })
            
            # Process appointments
            for apt in appointments:
                doctor = db.query(User).filter_by(id=apt.doctor_id).first()
                context['appointments'].append({
                    'date': apt.appointment_date.strftime('%Y-%m-%d'),
                    'time': apt.appointment_date.strftime('%I:%M %p'),
                    'type': apt.appointment_type,
                    'status': apt.status,
                    'doctor_name': doctor.name if doctor else 'Unknown',
                    'notes': apt.notes,
                    'is_upcoming': apt.appointment_date > datetime.utcnow()
                })
            
            return context
            
        finally:
            db.close()
            
    except Exception as e:
        print(f"Error fetching patient context: {e}")
        import traceback
        traceback.print_exc()
        return None


def fetch_doctor_patients_context(doctor_id, days_window: int = 30):
    """Fetch contexts for all patients who have booked under a doctor in the past/next days_window days.
    If days_window is None, fetch across all time.
    """
    try:
        from backend.database.db import SessionLocal
        from backend.database.models import User, Appointment, MRIScan
        from sqlalchemy import desc
        from datetime import timedelta

        db = SessionLocal()
        try:
            if days_window is None:
                appts = db.query(Appointment).filter(
                    Appointment.doctor_id == doctor_id
                ).order_by(desc(Appointment.appointment_date)).all()
            else:
                cutoff = datetime.utcnow() - timedelta(days=days_window)
                # appointments where doctor is assigned within window
                appts = db.query(Appointment).filter(
                    Appointment.doctor_id == doctor_id,
                    Appointment.appointment_date >= cutoff
                ).order_by(desc(Appointment.appointment_date)).all()

            patient_ids = []
            for a in appts:
                if a.patient_id not in patient_ids:
                    patient_ids.append(a.patient_id)

            patients_context = []
            for pid in patient_ids:
                pctx = fetch_patient_context(pid)
                if pctx:
                    # include last appointment details for context
                    last_appt = next((x for x in appts if x.patient_id == pid), None)
                    if last_appt:
                        pctx['last_appointment'] = {
                            'date': last_appt.appointment_date.strftime('%Y-%m-%d %I:%M %p'),
                            'type': last_appt.appointment_type,
                            'status': last_appt.status,
                            'notes': last_appt.notes
                        }
                    patients_context.append(pctx)

            return patients_context
        finally:
            db.close()
    except Exception as e:
        print(f"Error fetching doctor patients context: {e}")
        import traceback
        traceback.print_exc()
        return []


def get_llm_response(message: str, mode: str = 'patient', patient_context = None) -> str:
    """Generate response using OpenAI or Groq API with RAG support"""
    try:
        import requests
        
        # Try Groq API (free and fast)
        groq_api_key = os.getenv('GROQ_API_KEY')
        openai_api_key = os.getenv('OPENAI_API_KEY')
        
        # System prompts for different modes
        if mode == 'doctor':
            system_prompt = """You are an expert clinical AI assistant for spine specialists with RAG (Retrieval Augmented Generation) capabilities. You help doctors with:
- Patient summaries from appointment and MRI scan history
- Differential diagnosis of spine conditions based on MRI findings
- Treatment recommendations and clinical guidelines
- Latest research and best practices in spine medicine
- Patient management strategies
- Surgical vs conservative treatment decisions
- Medication protocols and pain management
- Follow-up care and monitoring recommendations

When patient context is provided, use it to give comprehensive, personalized responses. Provide evidence-based, clinically relevant information. Use medical terminology appropriately. Always emphasize the doctor's clinical judgment in final decisions. Keep responses professional and concise."""
            
            # Add patient context to message if available
            if patient_context:
                patient_info = patient_context.get('patient', {})
                scans = patient_context.get('scans', [])
                summary = patient_context.get('summary', {})
                
                context_summary = f"\n\n[PATIENT CONTEXT - RAG DATA]\n"
                context_summary += f"Patient: {patient_info.get('name', 'Unknown')} (ID: {patient_info.get('id', 'N/A')})\n"
                context_summary += f"Age: {patient_info.get('age', 'N/A')} years\n"
                context_summary += f"Total Scans: {summary.get('total_scans', 0)}\n"
                context_summary += f"Total Appointments: {summary.get('total_appointments', 0)}\n"
                
                if scans:
                    context_summary += f"\nRecent MRI Scans:\n"
                    for scan in scans[:3]:
                        context_summary += f"- {scan.get('date', 'N/A')}: {scan.get('region', 'Unknown')} spine - {scan.get('prediction', 'Pending')}"
                        if scan.get('confidence'):
                            context_summary += f" ({scan.get('confidence')}% confidence)"
                        context_summary += "\n"
                
                message = message + context_summary
        else:
            # Patient mode (default)
            system_prompt = """You are an expert AI spine health assistant. You help patients understand:
- MRI scan results and spine anatomy
- Common spine conditions (herniated discs, spinal stenosis, scoliosis, etc.)
- Treatment options (physical therapy, medications, surgery)
- Prevention and lifestyle modifications
- When to see a doctor

Provide clear, empathetic, medically accurate information. Always recommend consulting healthcare providers for diagnosis and treatment decisions. Keep responses concise but informative."""

        # Try Groq first (faster and free)
        if groq_api_key:
            response = requests.post(
                'https://api.groq.com/openai/v1/chat/completions',
                headers={
                    'Authorization': f'Bearer {groq_api_key}',
                    'Content-Type': 'application/json'
                },
                json={
                    'model': 'llama-3.1-8b-instant',
                    'messages': [
                        {'role': 'system', 'content': system_prompt},
                        {'role': 'user', 'content': message}
                    ],
                    'temperature': 0.7,
                    'max_tokens': 300,  # Shorter responses for faster voice
                    'top_p': 0.9,
                    'stream': False
                },
                timeout=8  # Reduced timeout for faster failure/fallback
            )
            
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content']
        
        # Fallback to OpenAI
        if openai_api_key:
            response = requests.post(
                'https://api.openai.com/v1/chat/completions',
                headers={
                    'Authorization': f'Bearer {openai_api_key}',
                    'Content-Type': 'application/json'
                },
                json={
                    'model': 'gpt-3.5-turbo',
                    'messages': [
                        {'role': 'system', 'content': system_prompt},
                        {'role': 'user', 'content': message}
                    ],
                    'temperature': 0.7,
                    'max_tokens': 500
                },
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content']
        
        # If no API keys, use basic responses
        return get_basic_response(message)
        
    except Exception as e:
        print(f"LLM API error: {e}")
        return get_basic_response(message)


@app.route('/api/doctor/patients', methods=['GET'])
def api_doctor_patients():
    """Return doctor patients contexts (convenience/debug endpoint)."""
    try:
        doctor_id = request.args.get('doctor_id')
        if not doctor_id:
            return jsonify({'error': 'doctor_id required'}), 400

        ctx = fetch_doctor_patients_context(int(doctor_id), days_window=None)
        return jsonify({'count': len(ctx), 'patients': ctx, 'success': True}), 200
    except Exception as e:
        print(f"Error in api_doctor_patients: {e}")
        return jsonify({'error': str(e)}), 500


def get_basic_response(message: str) -> str:
    """Fallback response when LLM API is unavailable"""
    message_lower = message.lower()
    
    if any(word in message_lower for word in ['hello', 'hi', 'hey']):
        return "Hello! I'm your AI spine health assistant. To enable advanced AI responses, please add your GROQ_API_KEY or OPENAI_API_KEY to the .env file. For now, I can provide basic information about spine health. What would you like to know?"
    
    return "I'm currently running in basic mode. To enable full AI-powered responses with internet knowledge, please configure your LLM API key (GROQ_API_KEY or OPENAI_API_KEY) in the .env file. This will allow me to provide detailed, accurate medical information about spine health."


@app.route('/api/voice/chat', methods=['POST'])
def voice_chat():
    """Handle voice audio for transcription and response"""
    try:
        # For now, return a simple response
        # In production, integrate with speech-to-text service
        return jsonify({
            'transcript': 'Voice transcription not yet implemented',
            'response': 'Voice responses are coming soon!',
            'audio_url': None
        })
    
    except Exception as e:
        print(f"Voice chat error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/tts', methods=['POST'])
def server_tts():
    """Server-side TTS fallback using gTTS (returns MP3 audio bytes)
    POST JSON: {"text": "..."}
    """
    try:
        data = request.get_json(force=True)
        text = data.get('text') if isinstance(data, dict) else None
        if not text:
            return jsonify({'error': 'Text is required'}), 400

        try:
            from gtts import gTTS
        except Exception as e:
            return jsonify({'error': 'gTTS not available. Install gTTS (pip install gTTS).', 'detail': str(e)}), 501

        mp3_fp = BytesIO()
        tts = gTTS(text=text, lang='en')
        tts.write_to_fp(mp3_fp)
        mp3_fp.seek(0)

        return send_file(mp3_fp, mimetype='audio/mpeg', as_attachment=False, download_name='response.mp3')

    except Exception as e:
        print('Server TTS error:', e)
        return jsonify({'error': str(e)}), 500


# ======================================================
# LOGGING
# ======================================================
def log_prediction(results, filename):
    try:
        entry = {
            'timestamp': datetime.now().isoformat(),
            'image_id': filename,
            'region': results['region'],
            'diagnosis': results['diagnosis'],
            'confidence': results['diagnosis_confidence']
        }
        with open(os.path.join(LOGS_FOLDER, 'predictions.jsonl'), 'a') as f:
            f.write(json.dumps(entry) + '\n')
    except Exception as e:
        print("Log error:", e)


# ======================================================
# MAIN
# ======================================================
if __name__ == '__main__':
    print("=" * 60)
    print("ResoSpine API Server")
    print("Running on http://localhost:5000")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)
