"""
Supabase MLOps Integration
Logs predictions, stores images, tracks model versions, monitors performance
"""

import os
from supabase import create_client, Client
from datetime import datetime
from typing import Dict, List, Optional
import json

class SupabaseMLOps:
    """Handle all Supabase operations for MLOps tracking"""
    
    def __init__(self):
        self.url = os.environ.get("SUPABASE_URL", "")
        self.key = os.environ.get("SUPABASE_KEY", "")
        
        if self.url and self.key:
            self.client: Client = create_client(self.url, self.key)
            self.enabled = True
            print("✓ Supabase MLOps enabled")
        else:
            self.client = None
            self.enabled = False
            print("⚠ Supabase credentials not found - MLOps disabled")
    
    def log_prediction(self, prediction_data: Dict) -> Optional[str]:
        """
        Log a prediction to Supabase
        
        Args:
            prediction_data: dict with image_id, region, diagnosis, confidence, etc.
            
        Returns:
            Prediction ID if successful, None otherwise
        """
        if not self.enabled:
            return None
        
        try:
            data = {
                "timestamp": datetime.now().isoformat(),
                "image_id": prediction_data.get("image_id"),
                "region": prediction_data.get("region"),
                "region_confidence": prediction_data.get("region_confidence"),
                "diagnosis": prediction_data.get("diagnosis"),
                "diagnosis_confidence": prediction_data.get("diagnosis_confidence"),
                "model_version": prediction_data.get("model_version", "1.0.0"),
                "heatmap_path": prediction_data.get("heatmap_path"),
                "user_id": prediction_data.get("user_id"),
                "patient_id": prediction_data.get("patient_id")
            }
            
            result = self.client.table("predictions").insert(data).execute()
            return result.data[0]['id'] if result.data else None
            
        except Exception as e:
            print(f"Error logging prediction to Supabase: {e}")
            return None
    
    def get_patient_history(self, patient_id: str, limit: int = 10) -> List[Dict]:
        """
        Retrieve patient's MRI history
        
        Args:
            patient_id: Patient identifier
            limit: Maximum number of records to return
            
        Returns:
            List of past MRI predictions
        """
        if not self.enabled:
            return []
        
        try:
            result = self.client.table("predictions")\
                .select("*")\
                .eq("patient_id", patient_id)\
                .order("timestamp", desc=True)\
                .limit(limit)\
                .execute()
            
            return result.data if result.data else []
            
        except Exception as e:
            print(f"Error retrieving patient history: {e}")
            return []
    
    def get_model_performance(self, model_name: str, days: int = 30) -> Dict:
        """
        Get model performance metrics over specified period
        
        Args:
            model_name: 'region_detector', 'cervical_model', or 'lumbar_model'
            days: Number of days to analyze
            
        Returns:
            Dict with accuracy, confidence stats, prediction counts
        """
        if not self.enabled:
            return {}
        
        try:
            # Get predictions from last N days
            from_date = (datetime.now() - timedelta(days=days)).isoformat()
            
            result = self.client.table("predictions")\
                .select("*")\
                .gte("timestamp", from_date)\
                .execute()
            
            if not result.data:
                return {"total_predictions": 0}
            
            predictions = result.data
            
            # Calculate metrics
            total = len(predictions)
            avg_region_conf = sum(p['region_confidence'] for p in predictions) / total
            avg_diagnosis_conf = sum(p['diagnosis_confidence'] for p in predictions) / total
            
            region_counts = {}
            diagnosis_counts = {}
            
            for p in predictions:
                region_counts[p['region']] = region_counts.get(p['region'], 0) + 1
                diagnosis_counts[p['diagnosis']] = diagnosis_counts.get(p['diagnosis'], 0) + 1
            
            return {
                "total_predictions": total,
                "avg_region_confidence": avg_region_conf,
                "avg_diagnosis_confidence": avg_diagnosis_conf,
                "region_distribution": region_counts,
                "diagnosis_distribution": diagnosis_counts,
                "period_days": days
            }
            
        except Exception as e:
            print(f"Error calculating model performance: {e}")
            return {}
    
    def store_model_version(self, model_data: Dict) -> Optional[str]:
        """
        Store model version info for tracking
        
        Args:
            model_data: dict with model_name, version, accuracy, training_date, etc.
            
        Returns:
            Model version ID if successful
        """
        if not self.enabled:
            return None
        
        try:
            data = {
                "model_name": model_data.get("model_name"),
                "version": model_data.get("version"),
                "accuracy": model_data.get("accuracy"),
                "training_date": model_data.get("training_date", datetime.now().isoformat()),
                "dataset_size": model_data.get("dataset_size"),
                "hyperparameters": json.dumps(model_data.get("hyperparameters", {})),
                "notes": model_data.get("notes", "")
            }
            
            result = self.client.table("model_versions").insert(data).execute()
            return result.data[0]['id'] if result.data else None
            
        except Exception as e:
            print(f"Error storing model version: {e}")
            return None
    
    def upload_image(self, file_path: str, bucket: str = "mri-images") -> Optional[str]:
        """
        Upload MRI image to Supabase storage
        
        Args:
            file_path: Local path to image file
            bucket: Storage bucket name
            
        Returns:
            Public URL if successful
        """
        if not self.enabled:
            return None
        
        try:
            with open(file_path, 'rb') as f:
                filename = os.path.basename(file_path)
                self.client.storage.from_(bucket).upload(
                    filename,
                    f.read()
                )
            
            # Get public URL
            url = self.client.storage.from_(bucket).get_public_url(filename)
            return url
            
        except Exception as e:
            print(f"Error uploading image: {e}")
            return None
    
    def get_analytics_dashboard(self) -> Dict:
        """
        Get comprehensive analytics for dashboard display
        
        Returns:
            Dict with various analytics metrics
        """
        if not self.enabled:
            return {"enabled": False}
        
        try:
            # Get today's predictions
            today = datetime.now().date().isoformat()
            today_result = self.client.table("predictions")\
                .select("*")\
                .gte("timestamp", today)\
                .execute()
            
            # Get total predictions
            total_result = self.client.table("predictions")\
                .select("id", count="exact")\
                .execute()
            
            # Get model performance for last 30 days
            performance = self.get_model_performance("all", 30)
            
            return {
                "enabled": True,
                "today_predictions": len(today_result.data) if today_result.data else 0,
                "total_predictions": total_result.count,
                "performance_30d": performance
            }
            
        except Exception as e:
            print(f"Error getting analytics: {e}")
            return {"enabled": True, "error": str(e)}


# Global instance
mlops = SupabaseMLOps()


# Example Supabase Schema (SQL)
"""
-- Predictions table
CREATE TABLE predictions (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    image_id TEXT NOT NULL,
    region TEXT NOT NULL,
    region_confidence FLOAT,
    diagnosis TEXT NOT NULL,
    diagnosis_confidence FLOAT,
    model_version TEXT,
    heatmap_path TEXT,
    user_id TEXT,
    patient_id TEXT
);

-- Model versions table
CREATE TABLE model_versions (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    model_name TEXT NOT NULL,
    version TEXT NOT NULL,
    accuracy FLOAT,
    training_date TIMESTAMP WITH TIME ZONE,
    dataset_size INTEGER,
    hyperparameters JSONB,
    notes TEXT
);

-- Create indexes
CREATE INDEX idx_predictions_timestamp ON predictions(timestamp DESC);
CREATE INDEX idx_predictions_patient ON predictions(patient_id);
CREATE INDEX idx_predictions_region ON predictions(region);

-- Enable Row Level Security (RLS)
ALTER TABLE predictions ENABLE ROW LEVEL SECURITY;
ALTER TABLE model_versions ENABLE ROW LEVEL SECURITY;
"""
