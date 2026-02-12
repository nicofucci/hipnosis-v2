"""
Capabilities Core Module (Super Antigravity)
--------------------------------------------
Unifies access to:
1. DevOps (Docker, Git, DBs)
2. Intelligence (Ollama, Vector DBs, Perplexity)
3. Productivity (Notion)
"""

import os
import subprocess
import logging
from typing import Optional, List, Dict, Any, Union
from src.core.secrets_manager import secrets

# Optional Imports
try: 
    import docker 
except ImportError: docker = None

try: 
    import psycopg2 
except ImportError: psycopg2 = None

try: 
    import ollama 
except ImportError: ollama = None

try: 
    from qdrant_client import QdrantClient 
except ImportError: QdrantClient = None

try:
    from supabase import create_client, Client as SupabaseClientLib
except ImportError:
    create_client, SupabaseClientLib = None, None

try:
    from pinecone import Pinecone
except ImportError:
    Pinecone = None

try:
    from notion_client import Client as NotionClientLib
except ImportError:
    NotionClientLib = None

try:
    import httpx
except ImportError:
    httpx = None


class SystemCapability:
    def __init__(self, name: str):
        self.name = name
        self.logger = logging.getLogger(f"capability.{name}")
        self.available = False
        self._check_availability()
    def _check_availability(self): self.available = True
    def is_ready(self) -> bool: return self.available


# --- 1. DevOps & Database ---

class DatabaseClient(SystemCapability):
    """Unified client for SQLite, PostgreSQL, and Supabase."""
    def __init__(self, connection_string: Optional[str] = None):
        self.conn_str = connection_string or secrets.get("DATABASE_URL")
        self.supabase_url = secrets.supabase_creds["url"]
        self.supabase_key = secrets.supabase_creds["key"]
        
        self.engine_type = "sqlite"
        if self.supabase_url and self.supabase_key:
            self.engine_type = "supabase"
        elif self.conn_str and "postgresql" in self.conn_str:
            self.engine_type = "postgres"
            
        super().__init__("database")
    
    def _check_availability(self):
        if self.engine_type == "postgres": self.available = psycopg2 is not None
        elif self.engine_type == "supabase": self.available = create_client is not None
        else: self.available = True

    def execute_query(self, query: str, params: tuple = ()) -> List[tuple]:
        if not self.available: return []
        # Implementation details would go here
        return []

    def get_supabase_client(self):
        if self.engine_type == "supabase" and self.available:
            return create_client(self.supabase_url, self.supabase_key)
        return None


class DockerClient(SystemCapability):
    def __init__(self): super().__init__("docker")
    def _check_availability(self):
        if docker is None: return
        try:
            self.client = docker.from_env()
            self.client.ping()
            self.available = True
        except Exception: self.available = False


class GitClient(SystemCapability):
    def __init__(self): super().__init__("git")
    def _check_availability(self):
        try:
            subprocess.run(["git", "--version"], stdout=subprocess.DEVNULL, check=True)
            self.available = True
        except Exception: self.available = False


# --- 2. Intelligence ---

class OllamaClient(SystemCapability):
    def __init__(self): super().__init__("ollama")
    def _check_availability(self):
        if ollama is None: return
        try: ollama.list(); self.available = True
        except Exception: self.available = False


class PineconeClient(SystemCapability):
    def __init__(self): super().__init__("pinecone")
    def _check_availability(self):
        api_key = secrets.pinecone_key
        if Pinecone is None or not api_key: return
        try:
            self.pc = Pinecone(api_key=api_key)
            self.pc.list_indexes() # Test connection
            self.available = True
        except Exception: self.available = False


class PerplexityClient(SystemCapability):
    def __init__(self): 
        super().__init__("perplexity")
        self.api_key = secrets.get("PERPLEXITY_API_KEY")
        
    def _check_availability(self):
        self.available = httpx is not None and self.api_key is not None

    def search(self, query: str) -> str:
        if not self.available: return "Perplexity not available."
        url = "https://api.perplexity.ai/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "sonar-medium-online",
            "messages": [{"role": "user", "content": query}]
        }
        try:
            response = httpx.post(url, json=payload, headers=headers)
            return response.json()['choices'][0]['message']['content']
        except Exception as e:
            return f"Error: {e}"


# --- 3. Productivity ---

class NotionClient(SystemCapability):
    def __init__(self): super().__init__("notion")
    def _check_availability(self):
        token = secrets.notion_token
        if NotionClientLib is None or not token: return
        try:
            self.client = NotionClientLib(auth=token)
            self.client.users.me() # Test auth
            self.available = True
        except Exception: self.available = False


# --- Registry ---

class CapabilitiesRegistry:
    def __init__(self):
        self.db = DatabaseClient()
        self.docker = DockerClient()
        self.git = GitClient()
        self.ollama = OllamaClient()
        self.pinecone = PineconeClient()
        self.perplexity = PerplexityClient()
        self.notion = NotionClient()
        
    def report_status(self) -> Dict[str, bool]:
        return {
            "database": self.db.is_ready(),
            "docker": self.docker.is_ready(),
            "git": self.git.is_ready(),
            "ollama": self.ollama.is_ready(),
            "pinecone": self.pinecone.is_ready(),
            "perplexity": self.perplexity.is_ready(),
            "notion": self.notion.is_ready(),
        }

invincible = CapabilitiesRegistry()

if __name__ == "__main__":
    print("--- Super Antigravity Status ---")
    status = invincible.report_status()
    for cap, ready in status.items():
        icon = "✅" if ready else "❌"
        # Determine why it might be missing
        msg = ""
        if not ready:
            if cap == "pinecone" and not secrets.pinecone_key: msg = "(Missing API Key)"
            if cap == "notion" and not secrets.notion_token: msg = "(Missing Token)"
        print(f"{icon} {cap.upper()} {msg}")
