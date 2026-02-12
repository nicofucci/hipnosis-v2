import sqlite3
import json
import os
from datetime import datetime
from uuid import uuid4

class DatabaseManager:
    """
    Abstraction layer for Reality Engine Database.
    Phase 0: Standard SQLite (for compatibility).
    Future: SQLCipher (drop-in replacement via this class).
    """
    
    def __init__(self, db_path=r"c:\Hipnosis\storage\reality.db"):
        self.db_path = db_path
        self._conn = None

    def connect(self, key: str = "dummy_phase0_key"):
        """
        Connects to the DB. 
        'key' parameter is architectural placeholder for SQLCipher.
        """
        # Ensure dir exists
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        self._conn = sqlite3.connect(self.db_path)
        # In SQLCipher, we would do: self._conn.execute(f"PRAGMA key = '{key}'")
        
        self._init_schema()

    def _init_schema(self):
        cursor = self._conn.cursor()
        
        # 1. Users Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                created_at TEXT,
                clinical_flags_json TEXT,
                preferences_json TEXT
            )
        ''')
        
        # 2. Sessions Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                user_id TEXT,
                created_at TEXT,
                file_path TEXT,
                metadata_json TEXT,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        ''')
        
        self._conn.commit()

    def create_user(self, name: str, clinical_flags: list):
        user_id = str(uuid4())
        created_at = datetime.now().isoformat()
        flags_json = json.dumps(clinical_flags)
        
        cursor = self._conn.cursor()
        cursor.execute(
            "INSERT INTO users (id, name, created_at, clinical_flags_json) VALUES (?, ?, ?, ?)",
            (user_id, name, created_at, flags_json)
        )
        self._conn.commit()
        return user_id

    def get_user(self, user_id: str):
        cursor = self._conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        if row:
            return {
                "id": row[0],
                "name": row[1],
                "created_at": row[2],
                "clinical_flags": json.loads(row[3]) if row[3] else []
            }
        return None

    def log_session(self, user_id: str, file_path: str, metadata: dict):
        session_id = str(uuid4())
        created_at = datetime.now().isoformat()
        meta_json = json.dumps(metadata)
        
        cursor = self._conn.cursor()
        cursor.execute(
            "INSERT INTO sessions (id, user_id, created_at, file_path, metadata_json) VALUES (?, ?, ?, ?, ?)",
            (session_id, user_id, created_at, file_path, meta_json)
        )
        self._conn.commit()
        return session_id

    def close(self):
        if self._conn:
            self._conn.close()
