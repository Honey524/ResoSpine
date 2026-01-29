"""
Authentication endpoints for ResoSpine
Handles user registration, login, and session management with Database integration
"""

from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
import bcrypt
from sqlalchemy.orm import Session
from backend.database.db import engine
from backend.database.models import User, Session as DBSession, UserRole
from backend.auth.jwt_handler import create_access_token, create_refresh_token

auth_bp = Blueprint('auth', __name__)

def hash_password(password):
    """Hash password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password, password_hash):
    """Verify password against hash"""
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))


@auth_bp.route('/api/auth/signup', methods=['POST'])
def signup():
    """
    User registration endpoint
    """
    try:
        data = request.json
        
        email = data.get('email')
        password = data.get('password')
        name = data.get('name')
        user_type = data.get('userType', 'patient')  # 'patient' or 'doctor'
        
        if not all([email, password, name]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Check if user already exists
        if email in users_db['patients'] or email in users_db['doctors']:
            return jsonify({'error': 'User already exists'}), 409
        
        # Create user
        user_data = {
            'email': email,
            'password': hash_password(password),
            'name': name,
            'created_at': datetime.now().isoformat()
        }
        
        if user_type == 'doctor':
            user_data['specialization'] = data.get('specialization', '')
            user_data['license'] = data.get('license', '')
            users_db['doctors'][email] = user_data
        else:
            users_db['patients'][email] = user_data
        
        # Generate session
        token = generate_session_token()
        sessions[token] = {
            'email': email,
            'user_type': user_type,
            'created_at': datetime.now().isoformat()
        }
        
        return jsonify({
            'success': True,
            'message': 'User created successfully',
            'token': token,
            'user': {
                'email': email,
                'name': name,
                'user_type': user_type
            }
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/api/auth/login', methods=['POST'])
def login():
    """
    User login endpoint
    """
    try:
        data = request.json
        
        email = data.get('email')
        password = data.get('password')
        user_type = data.get('userType', 'patient')
        
        if not all([email, password]):
            return jsonify({'error': 'Missing email or password'}), 400
        
        # Check user exists
        user = users_db[f"{user_type}s"].get(email)  # 'patients' or 'doctors'
        
        if not user or user['password'] != hash_password(password):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Generate session
        token = generate_session_token()
        sessions[token] = {
            'email': email,
            'user_type': user_type,
            'created_at': datetime.now().isoformat()
        }
        
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'token': token,
            'user': {
                'email': email,
                'name': user['name'],
                'user_type': user_type
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/api/auth/logout', methods=['POST'])
def logout():
    """
    User logout endpoint
    """
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        if token in sessions:
            del sessions[token]
        
        return jsonify({
            'success': True,
            'message': 'Logged out successfully'
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/api/auth/me', methods=['GET'])
def get_current_user():
    """
    Get current user info from session token
    """
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        if token not in sessions:
            return jsonify({'error': 'Invalid or expired session'}), 401
        
        session_data = sessions[token]
        email = session_data['email']
        user_type = session_data['user_type']
        
        user = users_db[f"{user_type}s"].get(email)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'success': True,
            'user': {
                'email': email,
                'name': user['name'],
                'user_type': user_type,
                'specialization': user.get('specialization') if user_type == 'doctor' else None
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
