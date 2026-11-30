#!/usr/bin/env python3
"""
V.A.N.G.U.A.R.D. 3-Tier SQLite Memory Architecture
- Tier 1: Isolated private SQLite database per persona
- Tier 2: Directed Whispers between agent siblings
- Tier 3: Shared Household & Project Knowledge Graph (WAL-mode SQLite)
"""

import sqlite3
import json
import time
from pathlib import Path
from typing import List, Dict, Any, Optional

DB_DIR = Path("/home/eivind/vanguard/data/memory")
DB_DIR.mkdir(parents=True, exist_ok=True)

class MemoryManager:
    def __init__(self, db_dir: Path = DB_DIR):
        self.db_dir = db_dir
        self.init_databases()

    def _get_connection(self, db_name: str) -> sqlite3.Connection:
        db_path = self.db_dir / db_name
        conn = sqlite3.connect(str(db_path), timeout=10.0)
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        conn.row_factory = sqlite3.Row
        return conn

    def init_databases(self):
        # Tier 1: Private DBs for personas
        for persona in ["jarvis", "friday", "edith", "dume", "u"]:
            with self._get_connection(f"{persona}.db") as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS private_memory (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        key TEXT UNIQUE,
                        value TEXT,
                        category TEXT DEFAULT 'general',
                        updated_at REAL
                    );
                """)
                conn.commit()

        # Tier 2: Whispers
        with self._get_connection("whispers.db") as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS whispers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    from_persona TEXT,
                    to_persona TEXT,
                    message TEXT,
                    context TEXT,
                    timestamp REAL
                );
            """)
            conn.commit()

        # Tier 3: Household Graph
        with self._get_connection("household_graph.db") as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS knowledge_graph (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    subject TEXT,
                    predicate TEXT,
                    object TEXT,
                    confidence REAL DEFAULT 1.0,
                    source TEXT,
                    updated_at REAL,
                    UNIQUE(subject, predicate)
                );
            """)
            conn.commit()

    # --- Tier 1: Private Memory ---
    def set_private(self, persona_id: str, key: str, value: Any, category: str = "general"):
        val_str = json.dumps(value) if not isinstance(value, str) else value
        with self._get_connection(f"{persona_id.lower()}.db") as conn:
            conn.execute("""
                INSERT INTO private_memory (key, value, category, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET value=excluded.value, category=excluded.category, updated_at=excluded.updated_at;
            """, (key, val_str, category, time.time()))
            conn.commit()

    def get_private(self, persona_id: str, key: str) -> Optional[str]:
        with self._get_connection(f"{persona_id.lower()}.db") as conn:
            row = conn.execute("SELECT value FROM private_memory WHERE key = ?", (key,)).fetchone()
            return row["value"] if row else None

    # --- Tier 2: Whispers ---
    def send_whisper(self, from_persona: str, to_persona: str, message: str, context: str = ""):
        with self._get_connection("whispers.db") as conn:
            conn.execute("""
                INSERT INTO whispers (from_persona, to_persona, message, context, timestamp)
                VALUES (?, ?, ?, ?, ?)
            """, (from_persona.lower(), to_persona.lower(), message, context, time.time()))
            conn.commit()

    def get_whispers(self, limit: int = 25) -> List[Dict[str, Any]]:
        with self._get_connection("whispers.db") as conn:
            rows = conn.execute("""
                SELECT from_persona, to_persona, message, context, timestamp
                FROM whispers ORDER BY id DESC LIMIT ?
            """, (limit,)).fetchall()
            return [dict(r) for r in reversed(rows)]

    # --- Tier 3: Shared Household Knowledge ---
    def store_fact(self, subject: str, predicate: str, object_val: str, source: str = "human"):
        with self._get_connection("household_graph.db") as conn:
            conn.execute("""
                INSERT INTO knowledge_graph (subject, predicate, object, source, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(subject, predicate) DO UPDATE SET object=excluded.object, source=excluded.source, updated_at=excluded.updated_at;
            """, (subject, predicate, object_val, source, time.time()))
            conn.commit()

    def get_facts(self, subject: Optional[str] = None) -> List[Dict[str, Any]]:
        with self._get_connection("household_graph.db") as conn:
            if subject:
                rows = conn.execute("SELECT subject, predicate, object, source, updated_at FROM knowledge_graph WHERE subject = ?", (subject,)).fetchall()
            else:
                rows = conn.execute("SELECT subject, predicate, object, source, updated_at FROM knowledge_graph ORDER BY updated_at DESC LIMIT 50").fetchall()
            return [dict(r) for r in rows]

memory_manager = MemoryManager()
