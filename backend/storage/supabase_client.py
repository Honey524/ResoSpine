"""
Supabase Client Integration
Handles file storage and database operations with Supabase
"""

import os
from supabase import create_client, Client
from typing import Optional, Dict, Any
import mimetypes

class SupabaseManager:
    """Manages Supabase client for storage and database operations"""
    
    def __init__(self):
        """Initialize Supabase client"""
        self.url = os.getenv('SUPABASE_URL')
        self.key = os.getenv('SUPABASE_KEY')
        
        if not self.url or not self.key:
            print("⚠️  Supabase credentials not configured")
            self.client = None
        else:
            try:
                self.client: Client = create_client(self.url, self.key)
                print("✓ Supabase client initialized")
            except Exception as e:
                print(f"⚠️  Supabase initialization error: {e}")
                self.client = None
    
    def is_configured(self) -> bool:
        """Check if Supabase is properly configured"""
        return self.client is not None
    
    def upload_file(self, bucket_name: str, file_path: str, file_data: bytes, content_type: str = None) -> Optional[str]:
        """
        Upload file to Supabase Storage
        
        Args:
            bucket_name: Name of the storage bucket (e.g., 'mri-scans')
            file_path: Path within the bucket (e.g., 'patient_123/scan_456.png')
            file_data: Binary file data
            content_type: MIME type (optional, auto-detected if not provided)
        
        Returns:
            Public URL of the uploaded file, or None if failed
        """
        if not self.is_configured():
            print("⚠️  Supabase not configured, skipping upload")
            return None
        
        try:
            # Auto-detect content type if not provided
            if not content_type:
                content_type, _ = mimetypes.guess_type(file_path)
                content_type = content_type or 'application/octet-stream'
            
            # Upload to storage
            response = self.client.storage.from_(bucket_name).upload(
                path=file_path,
                file=file_data,
                file_options={"content-type": content_type}
            )
            
            # Get public URL
            public_url = self.client.storage.from_(bucket_name).get_public_url(file_path)
            
            print(f"✓ File uploaded to Supabase: {file_path}")
            return public_url
            
        except Exception as e:
            print(f"⚠️  Supabase upload error: {e}")
            return None
    
    def download_file(self, bucket_name: str, file_path: str) -> Optional[bytes]:
        """
        Download file from Supabase Storage
        
        Args:
            bucket_name: Name of the storage bucket
            file_path: Path within the bucket
        
        Returns:
            Binary file data, or None if failed
        """
        if not self.is_configured():
            return None
        
        try:
            response = self.client.storage.from_(bucket_name).download(file_path)
            return response
        except Exception as e:
            print(f"⚠️  Supabase download error: {e}")
            return None
    
    def delete_file(self, bucket_name: str, file_path: str) -> bool:
        """
        Delete file from Supabase Storage
        
        Args:
            bucket_name: Name of the storage bucket
            file_path: Path within the bucket
        
        Returns:
            True if successful, False otherwise
        """
        if not self.is_configured():
            return False
        
        try:
            self.client.storage.from_(bucket_name).remove([file_path])
            print(f"✓ File deleted from Supabase: {file_path}")
            return True
        except Exception as e:
            print(f"⚠️  Supabase delete error: {e}")
            return False
    
    def get_public_url(self, bucket_name: str, file_path: str) -> Optional[str]:
        """
        Get public URL for a file in Supabase Storage
        
        Args:
            bucket_name: Name of the storage bucket
            file_path: Path within the bucket
        
        Returns:
            Public URL or None
        """
        if not self.is_configured():
            return None
        
        try:
            url = self.client.storage.from_(bucket_name).get_public_url(file_path)
            return url
        except Exception as e:
            print(f"⚠️  Error getting public URL: {e}")
            return None
    
    def create_bucket(self, bucket_name: str, public: bool = False) -> bool:
        """
        Create a new storage bucket
        
        Args:
            bucket_name: Name for the new bucket
            public: Whether the bucket should be publicly accessible
        
        Returns:
            True if successful, False otherwise
        """
        if not self.is_configured():
            return False
        
        try:
            self.client.storage.create_bucket(bucket_name, {"public": public})
            print(f"✓ Bucket created: {bucket_name}")
            return True
        except Exception as e:
            print(f"⚠️  Error creating bucket: {e}")
            return False
    
    def list_buckets(self) -> list:
        """List all storage buckets"""
        if not self.is_configured():
            return []
        
        try:
            buckets = self.client.storage.list_buckets()
            return buckets
        except Exception as e:
            print(f"⚠️  Error listing buckets: {e}")
            return []
    
    def query_table(self, table_name: str, filters: Dict[str, Any] = None) -> list:
        """
        Query data from Supabase database table
        
        Args:
            table_name: Name of the table
            filters: Dictionary of column:value filters
        
        Returns:
            List of matching records
        """
        if not self.is_configured():
            return []
        
        try:
            query = self.client.table(table_name).select("*")
            
            # Apply filters
            if filters:
                for column, value in filters.items():
                    query = query.eq(column, value)
            
            response = query.execute()
            return response.data
        except Exception as e:
            print(f"⚠️  Error querying table: {e}")
            return []
    
    def insert_record(self, table_name: str, data: Dict[str, Any]) -> Optional[Dict]:
        """
        Insert record into Supabase database table
        
        Args:
            table_name: Name of the table
            data: Dictionary of column:value pairs
        
        Returns:
            Inserted record or None
        """
        if not self.is_configured():
            return None
        
        try:
            response = self.client.table(table_name).insert(data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"⚠️  Error inserting record: {e}")
            return None


# Global Supabase instance
supabase_manager = SupabaseManager()
