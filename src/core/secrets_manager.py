"""
Secrets Manager
---------------
Handles secure loading of API keys and configuration for Super Antigravity.
Loads from .env file or environment variables.
"""

import os
import logging
from typing import Optional, Dict
from dotenv import load_dotenv

# Load .env file immediately upon module import
load_dotenv()

class SecretsManager:
    """Central vault for all external service credentials."""
    
    def __init__(self):
        self.logger = logging.getLogger("secrets_manager")
        self._validate_critical_keys()

    def get(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Get a secret by key."""
        return os.getenv(key, default)

    def _validate_critical_keys(self):
        """Log warnings for missing keys (does not raise error to allow partial functionality)."""
        critical_keys = [
            "OPENAI_API_KEY", 
            "SUPABASE_URL", "SUPABASE_KEY",
            "PINECONE_API_KEY",
            "NOTION_TOKEN"
        ]
        
        missing = [k for k in critical_keys if not os.getenv(k)]
        if missing:
            self.logger.warning(f"Missing configuration keys: {', '.join(missing)}")
            self.logger.info("Some Super Antigravity capabilities may be unavailable.")

    @property
    def supabase_creds(self) -> Dict[str, str]:
        return {
            "url": self.get("SUPABASE_URL"),
            "key": self.get("SUPABASE_KEY")
        }

    @property
    def pinecone_key(self) -> Optional[str]:
        return self.get("PINECONE_API_KEY")

    @property
    def notion_token(self) -> Optional[str]:
        return self.get("NOTION_TOKEN")
        
    @property
    def openai_key(self) -> Optional[str]:
        return self.get("OPENAI_API_KEY")

# Global Instance
secrets = SecretsManager()
