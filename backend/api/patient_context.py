"""
Patient Context API for RAG (Retrieval Augmented Generation)
Retrieves comprehensive patient information for doctor AI assistant
"""

from flask import Blueprint, request, jsonify
from backend.database.db import SessionLocal
from backend.database.models import User, Appointment, MRIScan, ChatMessage
from backend.auth.jwt_handler import token_required
from datetime import datetime, timedelta
from sqlalchemy import desc

patient_context_bp = Blueprint('patient_context', __name__)


@patient_context_bp.route('/api/patient-context/<int:patient_id>', methods=['GET'])
@token_required
def get_patient_context(current_user, patient_id):
    """
    Get comprehensive patient context for RAG implementation
    Retrieves patient demographics, appointments, MRI scans, and medical history
    
    Parameters:
    - patient_id: ID of the patient
    - doctor_id: (optional) ID of requesting doctor
    """
    try:
        db = SessionLocal()
        
        try:
            # Get patient information
            patient = db.query(User).filter_by(id=patient_id).first()
            if not patient:
                return jsonify({'error': 'Patient not found'}), 404

            # Authorization: patients can view their own data, doctors can view only their patients, admins can view all
            role = current_user.get('role')
            requester_id = current_user.get('user_id')

            if role == 'patient' and requester_id != patient_id:
                return jsonify({'error': 'Forbidden: cannot access other patient data'}), 403

            if role == 'doctor':
                # Ensure this doctor has at least one appointment with the patient
                has_apt = db.query(Appointment).filter_by(doctor_id=requester_id, patient_id=patient_id).first()
                if not has_apt:
                    return jsonify({'error': 'Forbidden: no relationship to this patient'}), 403
            
            # Get patient's appointments (all history)
            appointments = db.query(Appointment).filter_by(
                patient_id=patient_id
            ).order_by(desc(Appointment.appointment_date)).all()
            
            # Get patient's MRI scans
            scans = db.query(MRIScan).filter_by(
                patient_id=patient_id
            ).order_by(desc(MRIScan.created_at)).all()
            
            # Build context response
            context = {
                'patient': {
                    'id': patient.id,
                    'name': patient.name,
                    'email': patient.email,
                    'phone': patient.phone,
                    'date_of_birth': patient.date_of_birth.strftime('%Y-%m-%d') if patient.date_of_birth else None,
                    'age': calculate_age(patient.date_of_birth) if patient.date_of_birth else None
                },
                'appointments': [],
                'scans': [],
                'summary': {
                    'total_appointments': len(appointments),
                    'total_scans': len(scans),
                    'recent_diagnoses': [],
                    'upcoming_appointments': 0
                }
            }
            
            # Process appointments
            upcoming_count = 0
            for apt in appointments:
                doctor = db.query(User).filter_by(id=apt.doctor_id).first()
                appointment_data = {
                    'id': apt.id,
                    'doctor_name': doctor.name if doctor else 'Unknown',
                    'doctor_specialization': doctor.specialization if doctor else '',
                    'date': apt.appointment_date.strftime('%Y-%m-%d'),
                    'time': apt.appointment_date.strftime('%I:%M %p'),
                    'type': apt.appointment_type,
                    'status': apt.status,
                    'notes': apt.notes,
                    'is_upcoming': apt.appointment_date > datetime.utcnow()
                }
                context['appointments'].append(appointment_data)
                if apt.appointment_date > datetime.utcnow():
                    upcoming_count += 1
            
            context['summary']['upcoming_appointments'] = upcoming_count
            
            # Process MRI scans
            recent_diagnoses = []
            for scan in scans:
                scan_data = {
                    'id': scan.id,
                    'date': scan.created_at.strftime('%Y-%m-%d'),
                    'region': scan.region or 'Unknown',
                    'prediction': scan.prediction or 'Pending',
                    'confidence': round(scan.confidence * 100, 1) if scan.confidence else None,
                    'diagnosis': scan.diagnosis,
                    'heatmap_url': scan.heatmap_url,
                    'treatment_suggestions': scan.treatment_suggestions
                }
                context['scans'].append(scan_data)
                
                # Track recent diagnoses
                if scan.prediction and scan.prediction != 'Normal':
                    recent_diagnoses.append({
                        'date': scan.created_at.strftime('%Y-%m-%d'),
                        'region': scan.region,
                        'finding': scan.prediction
                    })
            
            context['summary']['recent_diagnoses'] = recent_diagnoses[:5]  # Last 5
            
            return jsonify({
                'success': True,
                'context': context
            }), 200
            
        finally:
            db.close()
            
    except Exception as e:
        print(f"Error fetching patient context: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@patient_context_bp.route('/api/appointments/search', methods=['GET'])
@token_required
def search_appointments(current_user):
    """
    Search appointments by patient name or other criteria
    Used for RAG when doctor asks about a specific patient
    """
    try:
        query = request.args.get('query', '').strip()
        doctor_id = request.args.get('doctor_id')

        if not query:
            return jsonify({'error': 'Search query required'}), 400

        # Authorization: only doctors (for their own patients) or admins can filter by doctor
        role = current_user.get('role')
        requester_id = current_user.get('user_id')

        if doctor_id:
            try:
                doctor_id_int = int(doctor_id)
            except Exception:
                return jsonify({'error': 'Invalid doctor_id'}), 400

            if role != 'admin' and doctor_id_int != requester_id:
                return jsonify({'error': 'Forbidden: cannot search other doctors patients'}), 403
        else:
            # If no doctor_id provided and user is a doctor, default to their id
            if role == 'doctor':
                doctor_id_int = requester_id
            else:
                doctor_id_int = None

        db = SessionLocal()

        try:
            # Search patients by name (case-insensitive)
            patients = db.query(User).filter(
                User.name.ilike(f'%{query}%')
            ).all()
            
            results = []
            for patient in patients:
                # Get appointments for this patient
                appointments_query = db.query(Appointment).filter_by(patient_id=patient.id)
                
                # If doctor_id provided (or defaulted for doctor), filter by doctor
                if doctor_id_int:
                    appointments_query = appointments_query.filter_by(doctor_id=doctor_id_int)
                
                appointments = appointments_query.order_by(
                    desc(Appointment.appointment_date)
                ).limit(5).all()
                
                if appointments or not doctor_id:  # Show patient even if no appointments
                    # Get scan count
                    scan_count = db.query(MRIScan).filter_by(patient_id=patient.id).count()
                    
                    patient_result = {
                        'patient_id': patient.id,
                        'patient_name': patient.name,
                        'patient_email': patient.email,
                        'patient_phone': patient.phone,
                        'total_appointments': len(appointments),
                        'total_scans': scan_count,
                        'recent_appointments': []
                    }
                    
                    for apt in appointments:
                        doctor = db.query(User).filter_by(id=apt.doctor_id).first()
                        patient_result['recent_appointments'].append({
                            'id': apt.id,
                            'date': apt.appointment_date.strftime('%Y-%m-%d'),
                            'time': apt.appointment_date.strftime('%I:%M %p'),
                            'type': apt.appointment_type,
                            'status': apt.status,
                            'doctor_name': doctor.name if doctor else 'Unknown',
                            'notes': apt.notes
                        })
                    
                    results.append(patient_result)
            
            return jsonify({
                'success': True,
                'results': results,
                'count': len(results)
            }), 200
            
        finally:
            db.close()
            
    except Exception as e:
        print(f"Error searching appointments: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


def calculate_age(birth_date):
    """Calculate age from birth date"""
    if not birth_date:
        return None
    today = datetime.today()
    age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
    return age
