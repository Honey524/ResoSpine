"""
Appointments API Blueprint
Real-time appointment management
"""

from flask import Blueprint, request, jsonify
from datetime import datetime
from backend.database.db import SessionLocal
from backend.database.models import Appointment, User

appointments_bp = Blueprint('appointments', __name__)


@appointments_bp.route('/api/appointments', methods=['GET'])
def get_appointments():
    """Get appointments for a user
    ---
    tags:
      - Appointments
    parameters:
      - name: user_id
        in: query
        type: integer
        required: true
        description: User ID
      - name: role
        in: query
        type: string
        enum: [patient, doctor]
        default: patient
        description: User role
    responses:
      200:
        description: List of appointments
        schema:
          type: object
          properties:
            success:
              type: boolean
            appointments:
              type: array
              items:
                type: object
      400:
        description: Missing user_id
    """
    try:
        user_id = request.args.get('user_id')
        role = request.args.get('role', 'patient')
        
        if not user_id:
            return jsonify({'error': 'User ID required'}), 400
        
        db = SessionLocal()
        try:
            if role == 'patient':
                appointments = db.query(Appointment).filter_by(patient_id=user_id).order_by(Appointment.appointment_date.desc()).all()
            else:  # doctor
                appointments = db.query(Appointment).filter_by(doctor_id=user_id).order_by(Appointment.appointment_date.desc()).all()
            
            result = []
            for apt in appointments:
                doctor = db.query(User).filter_by(id=apt.doctor_id).first()
                patient = db.query(User).filter_by(id=apt.patient_id).first()
                
                result.append({
                    'id': apt.id,
                    'patient_id': apt.patient_id,
                    'patient_name': patient.name if patient else 'Unknown',
                    'doctor_id': apt.doctor_id,
                    'doctor_name': doctor.name if doctor else 'Unknown',
                    'doctor_specialization': doctor.specialization if doctor else '',
                    'date': apt.appointment_date.strftime('%Y-%m-%d') if apt.appointment_date else '',
                    'time': apt.appointment_date.strftime('%I:%M %p') if apt.appointment_date else '',
                    'type': apt.appointment_type,
                    'status': apt.status,
                    'notes': apt.notes,
                    'created_at': apt.created_at.isoformat() if apt.created_at else None
                })
            
            return jsonify({
                'success': True,
                'appointments': result
            }), 200
            
        finally:
            db.close()
            
    except Exception as e:
        print(f"Error fetching appointments: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@appointments_bp.route('/api/appointments', methods=['POST'])
def create_appointment():
    """Create a new appointment
    ---
    tags:
      - Appointments
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - patient_id
            - doctor_id
            - date
            - time
          properties:
            patient_id:
              type: integer
              example: 1
            doctor_id:
              type: integer
              example: 2
            date:
              type: string
              format: date
              example: "2026-01-25"
            time:
              type: string
              example: "14:30"
            type:
              type: string
              default: Consultation
              example: Consultation
            notes:
              type: string
              example: Lower back pain for 2 weeks
    responses:
      200:
        description: Appointment created successfully
        schema:
          type: object
          properties:
            success:
              type: boolean
            appointment:
              type: object
      400:
        description: Missing required fields
      404:
        description: Doctor not found
    """
    try:
        data = request.json
        
        patient_id = data.get('patient_id')
        doctor_id = data.get('doctor_id')
        appointment_date = data.get('date')
        appointment_time = data.get('time')
        appointment_type = data.get('type', 'Consultation')
        notes = data.get('notes', '')
        
        if not all([patient_id, doctor_id, appointment_date, appointment_time]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Combine date and time
        datetime_str = f"{appointment_date} {appointment_time}"
        appointment_datetime = datetime.strptime(datetime_str, '%Y-%m-%d %H:%M')
        
        db = SessionLocal()
        try:
            # Verify doctor exists
            doctor = db.query(User).filter_by(id=doctor_id).first()
            if not doctor:
                return jsonify({'error': 'Doctor not found'}), 404

            # Create appointment
            appointment = Appointment(
                patient_id=patient_id,
                doctor_id=doctor_id,
                appointment_date=appointment_datetime,
                appointment_type=appointment_type,
                status='pending',
                notes=notes
            )

            # Handle optional payment info
            payment_info = data.get('payment') or {}
            amount = float(payment_info.get('amount', 0)) if payment_info else 0.0

            # Commit appointment first to get ID
            db.add(appointment)
            db.commit()
            db.refresh(appointment)

            # If amount is zero, mark as free
            if amount == 0:
                appointment.payment_status = 'free'
                appointment.payment_amount = 0.0
                appointment.payment_id = f'FREE_{appointment.id}'
                db.commit()
            
            patient = db.query(User).filter_by(id=patient_id).first()
            
            result = {
                'id': appointment.id,
                'patient_id': appointment.patient_id,
                'patient_name': patient.name if patient else 'Unknown',
                'doctor_id': appointment.doctor_id,
                'doctor_name': doctor.name,
                'doctor_specialization': doctor.specialization or '',
                'date': appointment.appointment_date.strftime('%Y-%m-%d'),
                'time': appointment.appointment_date.strftime('%I:%M %p'),
                'type': appointment.appointment_type,
                'status': appointment.status,
                'notes': appointment.notes,
                'created_at': appointment.created_at.isoformat()
            }
            
            print(f"✓ Appointment created: {appointment.id} - {patient.name} with {doctor.name}")
            
            return jsonify({
                'success': True,
                'appointment': result
            }), 201
            
        finally:
            db.close()
            
    except Exception as e:
        print(f"Error creating appointment: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@appointments_bp.route('/api/appointments/<int:appointment_id>', methods=['PUT'])
def update_appointment(appointment_id):
    """Update appointment status"""
    db = None
    try:
        data = request.json or {}

        # allowed updates: status OR reschedule via date/time
        status = data.get('status')
        new_date = data.get('date')
        new_time = data.get('time')

        if not any([status, new_date, new_time]):
            return jsonify({'error': 'No fields to update provided'}), 400

        db = SessionLocal()
        appointment = db.query(Appointment).filter_by(id=appointment_id).first()

        if not appointment:
            return jsonify({'error': 'Appointment not found'}), 404

        # Update status if provided
        if status:
            appointment.status = status

        # Handle reschedule: update appointment_date if date/time provided
        if new_date or new_time:
            existing_dt = appointment.appointment_date
            date_part = new_date or existing_dt.strftime('%Y-%m-%d')
            time_part = new_time or existing_dt.strftime('%H:%M')

            combined = f"{date_part} {time_part}"
            # Try parsing common formats
            try:
                new_dt = datetime.strptime(combined, '%Y-%m-%d %H:%M')
            except Exception:
                try:
                    new_dt = datetime.strptime(combined, '%Y-%m-%d %I:%M %p')
                except Exception:
                    return jsonify({'error': 'Invalid date/time format'}), 400

            appointment.appointment_date = new_dt

            # create a notification/chat message for the patient about reschedule
            doctor = db.query(User).filter_by(id=appointment.doctor_id).first()
            patient = db.query(User).filter_by(id=appointment.patient_id).first()
            if patient:
                new_date_str = appointment.appointment_date.strftime('%Y-%m-%d')
                new_time_str = appointment.appointment_date.strftime('%I:%M %p')
                notify_text = f"Your appointment with Dr. {doctor.name if doctor else 'Doctor'} has been rescheduled to {new_date_str} at {new_time_str}."
                from backend.database.models import ChatMessage
                msg = ChatMessage(user_id=patient.id, message=notify_text, response='', assistant_type='doctor')
                db.add(msg)

        try:
            db.commit()
        except Exception as commit_err:
            err_str = str(commit_err)
            print(f"Commit failed: {err_str}")
            # If failure due to missing is_read column, try raw INSERT for notification (avoid ALTER)
            if 'is_read' in err_str or 'column "is_read"' in err_str:
                try:
                    # rollback the failed transaction
                    db.rollback()
                    # perform raw insert without is_read column
                    from sqlalchemy import text
                    insert_sql = text(
                        "INSERT INTO chat_messages (user_id, message, response, assistant_type, created_at) VALUES (:user_id, :message, :response, :assistant_type, :created_at)"
                    )
                    db.execute(insert_sql, {
                        'user_id': patient.id,
                        'message': notify_text,
                        'response': '',
                        'assistant_type': 'doctor',
                        'created_at': appointment.appointment_date
                    })
                    db.commit()
                    print('Fallback: inserted notification without is_read column')
                except Exception as raw_err:
                    print(f"Fallback insert failed: {raw_err}")
                    db.rollback()
                    return jsonify({'error': 'Failed to save appointment update (notification insert failed)'}), 500
            else:
                db.rollback()
                raise

        return jsonify({
          'success': True,
          'appointment': appointment.to_dict()
        }), 200

    except Exception as e:
        print(f"Error updating appointment: {e}")
        return jsonify({'error': str(e)}), 500

    finally:
        if db:
            try:
                db.close()
            except Exception:
                pass


@appointments_bp.route('/api/doctors', methods=['GET'])
def get_doctors():
    """Get list of available doctors"""
    try:
        db = SessionLocal()
        try:
            from backend.database.models import UserRole
            doctors = db.query(User).filter_by(role=UserRole.DOCTOR).all()
            
            result = [{
                'id': doc.id,
                'name': doc.name,
                'specialization': doc.specialization or 'General',
                'email': doc.email
            } for doc in doctors]
            
            return jsonify({
                'success': True,
                'doctors': result
            }), 200
            
        finally:
            db.close()
            
    except Exception as e:
        print(f"Error fetching doctors: {e}")
        return jsonify({'error': str(e)}), 500
