import sqlite3
import json
from datetime import datetime
from typing import Optional, List, Dict, Any

DB_PATH = "database.sqlite"

def init_db():
    # SQLite is used here as a single-worker-only assumption for this prototype.
    # If ai-service is ever run with multiple workers, chat_messages writes need a real DB (Postgres) or a write-serializing layer.
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS reports (
        id TEXT PRIMARY KEY,
        owner_id TEXT NOT NULL,
        data TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS chat_messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        report_id TEXT NOT NULL,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (report_id) REFERENCES reports (id)
    )
    ''')
    
    conn.commit()
    conn.close()

def save_report(report_id: str, owner_id: str, data: dict):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR REPLACE INTO reports (id, owner_id, data) VALUES (?, ?, ?)",
        (report_id, owner_id, json.dumps(data))
    )
    conn.commit()
    conn.close()

def get_report(report_id: str) -> Optional[dict]:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT owner_id, data FROM reports WHERE id = ?", (report_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {"owner_id": row[0], "data": json.loads(row[1])}
    return None

def save_chat_message(report_id: str, role: str, content: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO chat_messages (report_id, role, content) VALUES (?, ?, ?)",
        (report_id, role, content)
    )
    conn.commit()
    conn.close()

def get_chat_history(report_id: str) -> List[Dict[str, Any]]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(
        "SELECT role, content, created_at FROM chat_messages WHERE report_id = ? ORDER BY id ASC",
        (report_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    
    return [{"role": row["role"], "content": row["content"], "created_at": row["created_at"]} for row in rows]
