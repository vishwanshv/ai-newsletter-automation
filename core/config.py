"""
Configuration and environment variable validation for CreatorPulse
"""
import os
from dotenv import load_dotenv
from typing import Optional
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


class ConfigurationError(Exception):
    """Raised when required configuration is missing"""
    pass


class Config:
    """Centralized configuration management"""
    
    # Required environment variables
    REQUIRED_VARS = [
        'SUPABASE_URL',
        'SUPABASE_KEY',
    ]
    
    # Optional environment variables with defaults
    OPTIONAL_VARS = {
        'GROQ_API_KEY': None,
        'SMTP_HOST': 'smtp.mailersend.net',
        'SMTP_PORT': '587',
        'SMTP_USERNAME': None,
        'SMTP_PASSWORD': None,
        'SENDER_EMAIL': None,
        'CP_USER_ID': 'local_user',
        'CP_USER_STYLE_PROFILE_ID': None,
    }
    
    # Configuration constants
    ARTICLE_FETCH_DAYS_BACK = 7
    MAX_ARTICLES_PER_NEWSLETTER = 5
    MIN_STYLE_DOCUMENTS = 20
    SCHEDULER_CHECK_INTERVAL_SECONDS = 60
    
    def __init__(self):
        self._validate_required()
        self._load_config()
    
    def _validate_required(self):
        """Validate that all required environment variables are set"""
        missing = []
        for var in self.REQUIRED_VARS:
            if not os.getenv(var):
                missing.append(var)
        
        if missing:
            raise ConfigurationError(
                f"Missing required environment variables: {', '.join(missing)}\n"
                f"Please set them in your .env file"
            )
    
    def _load_config(self):
        """Load all configuration values"""
        # Required vars
        self.SUPABASE_URL = os.getenv('SUPABASE_URL')
        self.SUPABASE_KEY = os.getenv('SUPABASE_KEY')
        
        # Optional vars
        for var, default in self.OPTIONAL_VARS.items():
            setattr(self, var, os.getenv(var, default))
        
        # Convert numeric values
        try:
            self.SMTP_PORT = int(self.SMTP_PORT)
        except (ValueError, TypeError):
            self.SMTP_PORT = 587
    
    def validate_email_config(self) -> bool:
        """Check if email configuration is complete"""
        required_email = [
            self.SMTP_USERNAME,
            self.SMTP_PASSWORD,
            self.SENDER_EMAIL
        ]
        return all(required_email)
    
    def validate_groq_config(self) -> bool:
        """Check if Groq API is configured"""
        return bool(self.GROQ_API_KEY)
    
    def get_smtp_config(self) -> dict:
        """Get SMTP configuration as dictionary"""
        if not self.validate_email_config():
            raise ConfigurationError(
                "SMTP configuration incomplete. Please set SMTP_USERNAME, "
                "SMTP_PASSWORD, and SENDER_EMAIL in your .env file"
            )
        
        return {
            'host': self.SMTP_HOST,
            'port': self.SMTP_PORT,
            'username': self.SMTP_USERNAME,
            'password': self.SMTP_PASSWORD,
            'sender_email': self.SENDER_EMAIL
        }


# Global config instance
try:
    config = Config()
    logger.info("Configuration loaded successfully")
except ConfigurationError as e:
    logger.error(f"Configuration error: {e}")
    # Re-raise to prevent application from running with invalid config
    raise


def get_config() -> Config:
    """Get the global configuration instance"""
    return config


if __name__ == "__main__":
    # Test configuration
    try:
        cfg = get_config()
        print("✅ Configuration valid")
        print(f"Supabase URL: {cfg.SUPABASE_URL[:20]}...")
        print(f"Email configured: {cfg.validate_email_config()}")
        print(f"Groq configured: {cfg.validate_groq_config()}")
    except ConfigurationError as e:
        print(f"❌ Configuration error: {e}")
