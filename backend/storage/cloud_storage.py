"""
Cloud Storage Handler
Supports AWS S3, Google Cloud Storage, and Azure Blob Storage
"""

import os
import boto3
from botocore.exceptions import ClientError
from datetime import datetime, timedelta
import mimetypes
from typing import Optional


class CloudStorage:
    """Abstract cloud storage interface"""
    
    def __init__(self, provider='s3'):
        """
        Initialize cloud storage client
        Args:
            provider: 's3', 'gcs', or 'azure'
        """
        self.provider = provider
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize storage client based on provider"""
        if self.provider == 's3':
            self.client = boto3.client(
                's3',
                aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
                aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
                region_name=os.getenv('AWS_REGION', 'us-east-1')
            )
            self.bucket_name = os.getenv('AWS_S3_BUCKET', 'resospine-mri-scans')
        
        elif self.provider == 'gcs':
            # Google Cloud Storage
            from google.cloud import storage
            self.client = storage.Client()
            self.bucket_name = os.getenv('GCS_BUCKET', 'resospine-mri-scans')
        
        elif self.provider == 'azure':
            # Azure Blob Storage
            from azure.storage.blob import BlobServiceClient
            connection_string = os.getenv('AZURE_STORAGE_CONNECTION_STRING')
            self.client = BlobServiceClient.from_connection_string(connection_string)
            self.bucket_name = os.getenv('AZURE_CONTAINER', 'resospine-mri-scans')
    
    def upload_file(self, file_path: str, object_name: Optional[str] = None, 
                    folder: str = 'mri-scans') -> dict:
        """
        Upload file to cloud storage
        
        Args:
            file_path: Local path to file
            object_name: S3 object name. If not specified, file_path is used
            folder: Folder/prefix in bucket
        
        Returns:
            dict with 'url' and 'key' of uploaded file
        """
        if object_name is None:
            object_name = os.path.basename(file_path)
        
        # Add timestamp to avoid conflicts
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        object_key = f"{folder}/{timestamp}_{object_name}"
        
        try:
            if self.provider == 's3':
                # Determine content type
                content_type, _ = mimetypes.guess_type(file_path)
                
                # Upload to S3
                extra_args = {
                    'ContentType': content_type or 'application/octet-stream',
                    'ACL': 'private'  # Change to 'public-read' if needed
                }
                
                self.client.upload_file(
                    file_path,
                    self.bucket_name,
                    object_key,
                    ExtraArgs=extra_args
                )
                
                # Generate URL
                url = f"https://{self.bucket_name}.s3.amazonaws.com/{object_key}"
                
                return {
                    'success': True,
                    'url': url,
                    'key': object_key,
                    'bucket': self.bucket_name
                }
            
            elif self.provider == 'gcs':
                bucket = self.client.bucket(self.bucket_name)
                blob = bucket.blob(object_key)
                blob.upload_from_filename(file_path)
                
                url = f"https://storage.googleapis.com/{self.bucket_name}/{object_key}"
                
                return {
                    'success': True,
                    'url': url,
                    'key': object_key,
                    'bucket': self.bucket_name
                }
            
            elif self.provider == 'azure':
                blob_client = self.client.get_blob_client(
                    container=self.bucket_name,
                    blob=object_key
                )
                
                with open(file_path, 'rb') as data:
                    blob_client.upload_blob(data, overwrite=True)
                
                url = blob_client.url
                
                return {
                    'success': True,
                    'url': url,
                    'key': object_key,
                    'bucket': self.bucket_name
                }
        
        except ClientError as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def download_file(self, object_key: str, download_path: str) -> bool:
        """Download file from cloud storage"""
        try:
            if self.provider == 's3':
                self.client.download_file(self.bucket_name, object_key, download_path)
            
            elif self.provider == 'gcs':
                bucket = self.client.bucket(self.bucket_name)
                blob = bucket.blob(object_key)
                blob.download_to_filename(download_path)
            
            elif self.provider == 'azure':
                blob_client = self.client.get_blob_client(
                    container=self.bucket_name,
                    blob=object_key
                )
                
                with open(download_path, 'wb') as download_file:
                    download_file.write(blob_client.download_blob().readall())
            
            return True
        
        except ClientError as e:
            print(f"Error downloading file: {e}")
            return False
    
    def generate_presigned_url(self, object_key: str, expiration: int = 3600) -> Optional[str]:
        """
        Generate presigned URL for temporary access
        
        Args:
            object_key: S3 object key
            expiration: URL expiration time in seconds (default: 1 hour)
        
        Returns:
            Presigned URL string or None if error
        """
        try:
            if self.provider == 's3':
                url = self.client.generate_presigned_url(
                    'get_object',
                    Params={'Bucket': self.bucket_name, 'Key': object_key},
                    ExpiresIn=expiration
                )
                return url
            
            elif self.provider == 'gcs':
                bucket = self.client.bucket(self.bucket_name)
                blob = bucket.blob(object_key)
                url = blob.generate_signed_url(
                    expiration=timedelta(seconds=expiration)
                )
                return url
            
            elif self.provider == 'azure':
                # Azure presigned URL implementation
                from azure.storage.blob import generate_blob_sas, BlobSasPermissions
                
                sas_token = generate_blob_sas(
                    account_name=os.getenv('AZURE_ACCOUNT_NAME'),
                    container_name=self.bucket_name,
                    blob_name=object_key,
                    account_key=os.getenv('AZURE_ACCOUNT_KEY'),
                    permission=BlobSasPermissions(read=True),
                    expiry=datetime.utcnow() + timedelta(seconds=expiration)
                )
                
                url = f"https://{os.getenv('AZURE_ACCOUNT_NAME')}.blob.core.windows.net/{self.bucket_name}/{object_key}?{sas_token}"
                return url
        
        except ClientError as e:
            print(f"Error generating presigned URL: {e}")
            return None
    
    def delete_file(self, object_key: str) -> bool:
        """Delete file from cloud storage"""
        try:
            if self.provider == 's3':
                self.client.delete_object(Bucket=self.bucket_name, Key=object_key)
            
            elif self.provider == 'gcs':
                bucket = self.client.bucket(self.bucket_name)
                blob = bucket.blob(object_key)
                blob.delete()
            
            elif self.provider == 'azure':
                blob_client = self.client.get_blob_client(
                    container=self.bucket_name,
                    blob=object_key
                )
                blob_client.delete_blob()
            
            return True
        
        except ClientError as e:
            print(f"Error deleting file: {e}")
            return False
    
    def list_files(self, prefix: str = '') -> list:
        """List files in bucket with optional prefix"""
        try:
            if self.provider == 's3':
                response = self.client.list_objects_v2(
                    Bucket=self.bucket_name,
                    Prefix=prefix
                )
                return [obj['Key'] for obj in response.get('Contents', [])]
            
            elif self.provider == 'gcs':
                bucket = self.client.bucket(self.bucket_name)
                blobs = bucket.list_blobs(prefix=prefix)
                return [blob.name for blob in blobs]
            
            elif self.provider == 'azure':
                container_client = self.client.get_container_client(self.bucket_name)
                blobs = container_client.list_blobs(name_starts_with=prefix)
                return [blob.name for blob in blobs]
        
        except ClientError as e:
            print(f"Error listing files: {e}")
            return []


# Singleton instance
_storage_instance = None


def get_storage(provider='s3') -> CloudStorage:
    """Get or create cloud storage instance"""
    global _storage_instance
    if _storage_instance is None:
        _storage_instance = CloudStorage(provider=provider)
    return _storage_instance
