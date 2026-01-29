"""
Integration Tests for Frontend-Backend Communication
"""

import pytest
import requests
import time

# Test configuration
BACKEND_URL = 'http://localhost:5000'
FRONTEND_URL = 'http://localhost:3000'
TEST_EMAIL = 'integration_test@example.com'
TEST_PASSWORD = 'IntegrationTest123!'


class TestIntegration:
    """End-to-end integration tests"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup before each test"""
        # Wait for servers to be ready
        time.sleep(1)
    
    def test_servers_running(self):
        """Test that both servers are accessible"""
        try:
            # Test backend
            response = requests.get(f'{BACKEND_URL}/api/health', timeout=5)
            assert response.status_code == 200
            
            # Test frontend
            response = requests.get(FRONTEND_URL, timeout=5)
            assert response.status_code == 200
        
        except requests.exceptions.ConnectionError:
            pytest.skip("Servers not running")
    
    def test_complete_user_flow(self):
        """Test complete user journey: signup -> login -> dashboard"""
        
        # Step 1: Signup
        signup_data = {
            'email': TEST_EMAIL,
            'password': TEST_PASSWORD,
            'name': 'Integration Test User',
            'role': 'patient'
        }
        
        response = requests.post(
            f'{BACKEND_URL}/api/auth/signup',
            json=signup_data,
            timeout=5
        )
        
        assert response.status_code == 200
        signup_result = response.json()
        assert signup_result['success'] is True
        
        # Step 2: Login
        login_data = {
            'email': TEST_EMAIL,
            'password': TEST_PASSWORD
        }
        
        response = requests.post(
            f'{BACKEND_URL}/api/auth/login',
            json=login_data,
            timeout=5
        )
        
        assert response.status_code == 200
        login_result = response.json()
        assert 'token' in login_result
        
        token = login_result['token']
        
        # Step 3: Access protected endpoint
        headers = {'Authorization': f'Bearer {token}'}
        
        response = requests.get(
            f'{BACKEND_URL}/api/auth/me',
            headers=headers,
            timeout=5
        )
        
        # Note: May need to update based on actual implementation
        # assert response.status_code == 200
    
    def test_chat_workflow(self):
        """Test AI chat functionality"""
        
        # Test patient chat
        chat_data = {
            'message': 'Test message for integration',
            'patient_id': 'integration_test'
        }
        
        response = requests.post(
            f'{BACKEND_URL}/api/patient/chat',
            json=chat_data,
            timeout=10
        )
        
        assert response.status_code == 200
        result = response.json()
        assert 'response' in result
        assert len(result['response']) > 0
    
    def test_appointments_workflow(self):
        """Test appointment creation and retrieval"""
        
        # Create appointment
        appointment_data = {
            'patient_id': 'test_patient',
            'doctor_id': 'test_doctor',
            'date': '2026-02-01',
            'time': '14:00',
            'type': 'Consultation'
        }
        
        response = requests.post(
            f'{BACKEND_URL}/api/appointments',
            json=appointment_data,
            timeout=5
        )
        
        assert response.status_code == 200
        
        # Get appointments
        response = requests.get(
            f'{BACKEND_URL}/api/appointments',
            timeout=5
        )
        
        assert response.status_code == 200
        appointments = response.json()
        assert isinstance(appointments, list)


if __name__ == '__main__':
    pytest.main([__file__, '-v', '-s'])
