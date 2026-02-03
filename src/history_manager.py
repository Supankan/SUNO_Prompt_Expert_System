import sqlite3
import pandas as pd
from datetime import datetime
import os

DB_PATH = os.path.join("data", "history.db")

class HistoryManager:
    def __init__(self):
        self._init_db()

    def _init_db(self):
        """Initialize the SQLite database and table."""
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                prompt TEXT,
                rating INTEGER DEFAULT 0,
                notes TEXT DEFAULT ""
            )
        ''')
        conn.commit()
        conn.close()

    def add_entry(self, prompt: str):
        """Add a new prompt to history."""
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.execute('INSERT INTO history (timestamp, prompt) VALUES (?, ?)', (timestamp, prompt))
        conn.commit()
        conn.close()

    def get_history(self) -> pd.DataFrame:
        """Retrieve history as a Pandas DataFrame."""
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query("SELECT * FROM history ORDER BY id DESC", conn)
        conn.close()
        return df

    def update_entry(self, entry_id: int, rating: int, notes: str):
        """Update rating and notes for an entry."""
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('UPDATE history SET rating = ?, notes = ? WHERE id = ?', (rating, notes, entry_id))
        conn.commit()
        conn.close()

    def clear_history(self):
        """Delete all history."""
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('DELETE FROM history')
        conn.commit()
        conn.close()
