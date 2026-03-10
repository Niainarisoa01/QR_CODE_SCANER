import sqlite3
import os
import datetime

class DatabaseManager:
    def __init__(self, db_name="scans.db"):
        # Put DB in appropriate directory for Android
        self.db_path = self._get_db_path(db_name)
        self.init_db()

    def _get_db_path(self, db_name):
        # On Android, we should save to an accessible location
        try:
            from android.storage import app_storage_path
            path = app_storage_path()
            return os.path.join(path, db_name)
        except ImportError:
            # Desktop fallback
            return db_name

    def init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                scan_type TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        ''')
        conn.commit()
        conn.close()

    def add_scan(self, content):
        scan_type = "URL" if content.startswith("http://") or content.startswith("https://") else "TEXT"
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('INSERT INTO scans (content, scan_type, timestamp) VALUES (?, ?, ?)',
                       (content, scan_type, timestamp))
        conn.commit()
        conn.close()

    def get_all_scans(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT id, content, scan_type, timestamp FROM scans ORDER BY id DESC')
        rows = cursor.fetchall()
        conn.close()
        
        results = []
        for row in rows:
            results.append({
                "id": row[0],
                "content": row[1],
                "type": row[2],
                "timestamp": row[3]
            })
        return results

    def delete_scan(self, scan_id):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM scans WHERE id=?', (scan_id,))
        conn.commit()
        conn.close()

    def clear_history(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM scans')
        conn.commit()
        conn.close()
