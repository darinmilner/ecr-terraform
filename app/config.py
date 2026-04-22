# app/config.py
import os
import json
import boto3
from functools import lru_cache
from typing import Optional, Dict, Any
from dotenv import load_dotenv

# Load .env file for local development
load_dotenv()

class Config:
    """Base configuration"""
    # Environment
    ENVIRONMENT = os.getenv("ENVIRONMENT", "local")  # local, dev, prod
    
    # JWT Settings
    JWT_ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
    
    # MongoDB Settings
    MONGODB_DATABASE = os.getenv("MONGODB_DATABASE", "resume_matcher")
    
    # AWS Settings (for dev/prod)
    AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
    FASTAPI_SECRETS_ARN = os.getenv("FASTAPI_SECRETS_ARN", "")
    
    @property
    def JWT_SECRET_KEY(self) -> str:
        """Get JWT secret based on environment"""
        if self.ENVIRONMENT == "local":
            return os.getenv("JWT_SECRET_KEY", "local-dev-secret-change-me")
        else:
            return self._get_secret_from_aws()
    
    @property
    def MONGODB_URI(self) -> str:
        """Get MongoDB URI based on environment"""
        if self.ENVIRONMENT == "local":
            return os.getenv("MONGODB_URI", "mongodb://localhost:27017")
        else:
            return self._get_secret_from_aws("MONGODB_URI")
    
    def _get_secret_from_aws(self, key: str = None) -> str:
        """Retrieve secret from AWS Secrets Manager"""
        if not self.FASTAPI_SECRETS_ARN:
            raise ValueError("FASTAPI_SECRETS_ARN not set in environment")
        
        try:
            session = boto3.session.Session()
            client = session.client(
                service_name='secretsmanager',
                region_name=self.AWS_REGION
            )
            
            response = client.get_secret_value(SecretId=self.FASTAPI_SECRETS_ARN)
            secret = json.loads(response['SecretString'])
            
            if key:
                return secret.get(key)
            return secret.get("JWT_SECRET_KEY")
            
        except Exception as e:
            raise RuntimeError(f"Failed to retrieve secret from AWS: {e}")

# Global config instance
config = Config()

# For easy imports
def get_config() -> Config:
    return config
