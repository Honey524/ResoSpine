"""
Authentication Blueprint with Database Integration
"""

from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
import bcrypt
from backend.database.db import SessionLocal
from backend.database.models import User, Session as DBSession, UserRole
from backend.auth.jwt_handler import create_access_token, create_refresh_token

auth_bp = Blueprint('auth', __name__)

def hash_password(password):
    """Hash password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password, password_hash):
    """Verify password against hash"""
    try:
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    except:
        return False


@auth_bp.route('/api/auth/register', methods=['POST'])
def register():
    """User registration with database
    ---
    tags:
      - Authentication
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - email
            - password
            - name
          properties:
            email:
              type: string
              example: john.doe@example.com
            password:
              type: string
              example: securePassword123
            name:
              type: string
              example: John Doe
            role:
              type: string
              enum: [patient, doctor]
              default: patient
            phone:
              type: string
              example: +1-555-0123
            specialization:
              type: string
              example: Orthopedic Surgeon
    responses:
      200:
        description: Registration successful
        schema:
          type: object
          properties:
            success:
              type: boolean
            access_token:
              type: string
            refresh_token:
              type: string
            user:
              type: object
      400:
        description: Missing required fields
      409:
        description: User already exists
    """
    try:
        data = request.json
        
        email = data.get('email')
        password = data.get('password')
        name = data.get('name')
        role = data.get('role', 'patient')
        phone = data.get('phone')
        specialization = data.get('specialization')
        
        if not all([email, password, name]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        db = SessionLocal()
        try:
            # Check existing user
            existing = db.query(User).filter_by(email=email).first()
            if existing:
                return jsonify({'error': 'User already exists'}), 409
            
            # Create user
            user = User(
                email=email,
                password_hash=hash_password(password),
                name=name,
                role=UserRole.DOCTOR if role == 'doctor' else UserRole.PATIENT,
                phone=phone,
                specialization=specialization
            )
            
            db.add(user)
            db.commit()
            db.refresh(user)
            
            # Generate tokens
            access_token = create_access_token(user.id, user.email, user.role.value)
            refresh_token = create_refresh_token(user.id)
            
            # Save session
            session = DBSession(
                user_id=user.id,
                refresh_token=refresh_token,
                access_token=access_token,
                expires_at=datetime.utcnow() + timedelta(days=7)
            )
            db.add(session)
            db.commit()
            
            return jsonify({
                'success': True,
                'access_token': access_token,
                'refresh_token': refresh_token,
                'user': user.to_dict()
            }), 201
            
        finally:
            db.close()
        
    except Exception as e:
        print(f"Registration error: {e}")
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/api/auth/login', methods=['POST'])
def login():
    """User login with database authentication
    ---
    tags:
      - Authentication
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - email
            - password
          properties:
            email:
              type: string
              example: john.doe@example.com
            password:
              type: string
              example: securePassword123
    responses:
      200:
        description: Login successful
        schema:
          type: object
          properties:
            success:
              type: boolean
            access_token:
              type: string
            refresh_token:
              type: string
            user:
              type: object
              properties:
                id:
                  type: integer
                email:
                  type: string
                name:
                  type: string
                role:
                  type: string
      400:
        description: Missing email or password
      401:
        description: Invalid credentials
    """
    try:
        data = request.json
        
        email = data.get('email')
        password = data.get('password')
        
        if not all([email, password]):
            return jsonify({'error': 'Missing email or password'}), 400
        
        db = SessionLocal()
        try:
            # Find user
            user = db.query(User).filter_by(email=email).first()
            
            if not user:
                return jsonify({'error': 'Invalid credentials'}), 401
            
            if not verify_password(password, user.password_hash):
                return jsonify({'error': 'Invalid credentials'}), 401
            
            # Generate tokens
            access_token = create_access_token(user.id, user.email, user.role.value)
            refresh_token = create_refresh_token(user.id)
            
            # Save session
            session = DBSession(
                user_id=user.id,
                refresh_token=refresh_token,
                access_token=access_token,
                ip_address=request.remote_addr,
                user_agent=request.headers.get('User-Agent'),
                expires_at=datetime.utcnow() + timedelta(days=7)
            )
            db.add(session)
            db.commit()
            
            print(f"✓ User logged in: {user.email}")
            
            return jsonify({
                'success': True,
                'access_token': access_token,
                'refresh_token': refresh_token,
                'user': user.to_dict()
            }), 200
            
        finally:
            db.close()
        
    except Exception as e:
        print(f"Login error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/api/auth/logout', methods=['POST'])
def logout():
    """User logout
    ---
    tags:
      - Authentication
    responses:
      200:
        description: Logout successful
        schema:
          type: object
          properties:
            success:
              type: boolean
            message:
              type: string
    """
    return jsonify({'success': True, 'message': 'Logged out'}), 200
