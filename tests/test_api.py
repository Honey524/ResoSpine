"""
Unit Tests for ResoSpine Backend
Testing authentication, API endpoints, and ML pipeline
"""

import pytest
import json
import sys
import os

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from backend.app_complete import app


@pytest.fixture
def client():
    """Test client for Flask app"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


class TestHealthEndpoint:
    """Test health check endpoint"""
    
    def test_health_check(self, client):
        """Test GET /api/health"""
        response = client.get('/api/health')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['status'] == 'healthy'
        assert data['service'] == 'ResoSpine API'
        assert 'version' in data


class TestAuthenticationEndpoints:
    """Test authentication system"""
    
    def test_signup_patient(self, client):
        """Test patient signup"""
        response = client.post('/api/auth/signup', json={
            'email': 'test_patient@example.com',
            'password': 'TestPass123!',
            'name': 'Test Patient',
            'role': 'patient'
        })
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'user' in data
    
    def test_signup_doctor(self, client):
        """Test doctor signup"""
        response = client.post('/api/auth/signup', json={
            'email': 'test_doctor@example.com',
            'password': 'TestPass123!',
            'name': 'Dr. Test',
            'role': 'doctor',
            'specialization': 'Spine Surgery'
        })
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
    
    def test_login(self, client):
        """Test user login"""
        # First signup
        client.post('/api/auth/signup', json={
            'email': 'login_test@example.com',
            'password': 'TestPass123!',
            'name': 'Login Test',
            'role': 'patient'
        })
        
        # Then login
        response = client.post('/api/auth/login', json={
            'email': 'login_test@example.com',
            'password': 'TestPass123!'
        })
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'token' in data
    
    def test_login_wrong_password(self, client):
        """Test login with wrong password"""
        response = client.post('/api/auth/login', json={
            'email': 'login_test@example.com',
            'password': 'WrongPassword'
        })
        
        assert response.status_code == 401


class TestChatEndpoints:
    """Test AI chat assistants"""
    
    def test_doctor_chat(self, client):
        """Test doctor assistant"""
        response = client.post('/api/doctor/chat', json={
            'message': 'What is cervical stenosis?',
            'patient_id': 'test123'
        })
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'response' in data
        assert len(data['response']) > 0
    
    def test_patient_chat(self, client):
        """Test patient assistant"""
        response = client.post('/api/patient/chat', json={
            'message': 'What exercises help with back pain?',
            'patient_id': 'test123'
        })
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'response' in data


class TestDataManagementEndpoints:
    """Test data management APIs"""
    
    def test_get_appointments(self, client):
        """Test GET /api/appointments"""
        response = client.get('/api/appointments')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert isinstance(data, list)
    
    def test_create_appointment(self, client):
        """Test POST /api/appointments"""
        response = client.post('/api/appointments', json={
            'patient_id': 'test123',
            'doctor_id': 'doc456',
            'date': '2026-01-25',
            'time': '10:00',
            'type': 'Consultation'
        })
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
    
    def test_get_patients(self, client):
        """Test GET /api/patients"""
        response = client.get('/api/patients')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert isinstance(data, list)
    
    def test_get_doctor_stats(self, client):
        """Test GET /api/stats/doctor"""
        response = client.get('/api/stats/doctor')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'total_patients' in data
        assert 'pending_reviews' in data
    
    def test_get_patient_stats(self, client):
        """Test GET /api/stats/patient"""
        response = client.get('/api/stats/patient')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'total_scans' in data


class TestMRIPrediction:
    """Test MRI prediction endpoint"""
    
    def test_predict_without_file(self, client):
        """Test prediction without uploading file"""
        response = client.post('/api/predict')
        assert response.status_code == 400
    
    # Note: Testing with actual file upload requires test MRI images
    # def test_predict_with_file(self, client):
    #     """Test prediction with MRI file"""
    #     # Requires test image file
    #     pass


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
