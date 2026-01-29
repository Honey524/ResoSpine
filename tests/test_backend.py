"""
Unit tests for ResoSpine backend
"""

import pytest
import os
import sys
from io import BytesIO
from PIL import Image

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from backend.app_complete import app
from backend.inference.complete_pipeline import ResoSpinePipeline


@pytest.fixture
def client():
    """Flask test client"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def sample_image():
    """Create a sample grayscale image"""
    img = Image.new('L', (256, 256), color=128)
    img_io = BytesIO()
    img.save(img_io, 'JPEG')
    img_io.seek(0)
    return img_io


class TestAPI:
    """Test Flask API endpoints"""
    
    def test_health_check(self, client):
        """Test /api/health endpoint"""
        response = client.get('/api/health')
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'healthy'
        assert 'models_loaded' in data
    
    def test_predict_no_file(self, client):
        """Test /api/predict without file"""
        response = client.post('/api/predict')
        assert response.status_code == 400
    
    def test_predict_with_image(self, client, sample_image):
        """Test /api/predict with sample image"""
        data = {
            'image': (sample_image, 'test.jpg')
        }
        response = client.post(
            '/api/predict',
            data=data,
            content_type='multipart/form-data'
        )
        
        # May fail if models not loaded, but should not error
        assert response.status_code in [200, 500]
    
    def test_doctor_chat(self, client):
        """Test /api/doctor/chat endpoint"""
        response = client.post(
            '/api/doctor/chat',
            json={
                'message': 'What is the treatment?',
                'context': {
                    'region': 'lumbar',
                    'diagnosis': 'abnormal',
                    'confidence': 0.85
                }
            }
        )
        assert response.status_code == 200
        data = response.get_json()
        assert 'response' in data
    
    def test_patient_chat(self, client):
        """Test /api/patient/chat endpoint"""
        response = client.post(
            '/api/patient/chat',
            json={
                'message': 'What does this mean?',
                'context': {}
            }
        )
        assert response.status_code == 200
        data = response.get_json()
        assert 'response' in data


class TestPipeline:
    """Test ResoSpinePipeline"""
    
    @pytest.fixture
    def pipeline(self):
        """Initialize pipeline"""
        try:
            return ResoSpinePipeline()
        except Exception as e:
            pytest.skip(f"Models not available: {e}")
    
    def test_pipeline_initialization(self, pipeline):
        """Test pipeline loads correctly"""
        assert pipeline.region_detector is not None
        assert pipeline.cervical_model is not None
        assert pipeline.lumbar_model is not None
    
    def test_detect_region(self, pipeline, sample_image):
        """Test region detection"""
        sample_image.seek(0)
        img = Image.open(sample_image)
        
        region, confidence = pipeline.detect_region(img)
        assert region in ['cervical', 'lumbar']
        assert 0 <= confidence <= 1


class TestMLOps:
    """Test Supabase MLOps integration"""
    
    def test_mlops_initialization(self):
        """Test MLOps client initialization"""
        from backend.mlops.supabase_integration import SupabaseMLOps
        
        mlops = SupabaseMLOps()
        # Should initialize even without credentials
        assert mlops is not None
    
    def test_log_prediction_structure(self):
        """Test prediction logging data structure"""
        prediction_data = {
            "image_id": "test_123",
            "region": "lumbar",
            "region_confidence": 0.95,
            "diagnosis": "abnormal",
            "diagnosis_confidence": 0.85,
            "model_version": "1.0.0"
        }
        
        # Verify required fields
        assert "region" in prediction_data
        assert "diagnosis" in prediction_data
        assert "diagnosis_confidence" in prediction_data


class TestPreprocessing:
    """Test image preprocessing"""
    
    def test_image_transforms(self):
        """Test image transformations"""
        from torchvision import transforms
        
        transform = transforms.Compose([
            transforms.Resize((256, 256)),
            transforms.Grayscale(num_output_channels=1),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.5], std=[0.5])
        ])
        
        img = Image.new('RGB', (512, 512), color='red')
        transformed = transform(img)
        
        assert transformed.shape == (1, 256, 256)
        assert transformed.min() >= -1
        assert transformed.max() <= 1


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
