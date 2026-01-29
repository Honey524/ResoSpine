"""
JWT Token Handler
Manages access tokens and refresh tokens
"""

import jwt
import os
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify

# JWT Configuration
JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'your-secret-key-change-in-production')
JWT_ALGORITHM = 'HS256'
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7


def create_access_token(user_id: int, email: str, role: str) -> str:
    """Create JWT access token"""
    payload = {
        'user_id': user_id,
        'email': email,
        'role': role,
        'type': 'access',
        'exp': datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
        'iat': datetime.utcnow()
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def create_refresh_token(user_id: int) -> str:
    """Create JWT refresh token"""
    payload = {
        'user_id': user_id,
        'type': 'refresh',
        'exp': datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
        'iat': datetime.utcnow()
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def decode_token(token: str) -> dict:
    """
    Decode and validate JWT token
    Returns payload if valid, raises exception if invalid
    """
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise Exception("Token has expired")
    except jwt.InvalidTokenError:
        raise Exception("Invalid token")


def token_required(f):
    """
    Decorator to protect routes that require authentication
    Usage:
        @app.route('/api/protected')
        @token_required
        def protected_route(current_user):
            return jsonify({'message': f'Hello {current_user["email"]}'})
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Check for token in Authorization header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]  # Bearer <token>
            except IndexError:
                return jsonify({'error': 'Invalid authorization header format'}), 401
        
        # Check for token in query parameter (alternative)
        if not token and 'token' in request.args:
            token = request.args.get('token')
        
        if not token:
            return jsonify({'error': 'Authentication token is missing'}), 401
        
        try:
            # Decode token
            payload = decode_token(token)
            
            # Verify it's an access token
            if payload.get('type') != 'access':
                return jsonify({'error': 'Invalid token type'}), 401
            
            # Pass user info to the route
            current_user = {
                'user_id': payload['user_id'],
                'email': payload['email'],
                'role': payload['role']
            }
            
        except Exception as e:
            return jsonify({'error': str(e)}), 401
        
        return f(current_user, *args, **kwargs)
    
    return decorated


def role_required(allowed_roles: list):
    """
    Decorator to restrict access based on user role
    Usage:
        @app.route('/api/doctor-only')
        @role_required(['doctor', 'admin'])
        def doctor_route(current_user):
            return jsonify({'message': 'Doctor access granted'})
    """
    def decorator(f):
        @wraps(f)
        @token_required
        def decorated(current_user, *args, **kwargs):
            if current_user['role'] not in allowed_roles:
                return jsonify({
                    'error': 'Insufficient permissions',
                    'required_roles': allowed_roles,
                    'your_role': current_user['role']
                }), 403
            
            return f(current_user, *args, **kwargs)
        
        return decorated
    return decorator


def refresh_access_token(refresh_token: str) -> dict:
    """
    Generate new access token from refresh token
    Returns: {'access_token': ..., 'token_type': 'bearer'}
    """
    try:
        # Decode refresh token
        payload = decode_token(refresh_token)
        
        # Verify it's a refresh token
        if payload.get('type') != 'refresh':
            raise Exception("Invalid token type")
        
        # Get user info (in production, fetch from database)
        user_id = payload['user_id']
        
        # Create new access token (need to fetch user role from DB)
        # For now, return placeholder - integrate with database later
        return {
            'error': 'Please integrate with database to fetch user role'
        }
        
    except Exception as e:
        raise Exception(f"Failed to refresh token: {str(e)}")
