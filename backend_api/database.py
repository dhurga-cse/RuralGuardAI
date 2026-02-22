"""
RuralGuard AI - Database Module
SQLite database setup and models
"""
import sqlite3
from datetime import datetime
from typing import List, Dict, Optional
import json

class Database:
    def __init__(self, db_path: str = "ruralguard.db"):
        self.db_path = db_path
        self.init_db()
    
    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_db(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                full_name TEXT,
                email TEXT,
                phone TEXT,
                language TEXT DEFAULT 'english',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Alerts table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TIMESTAMP NOT NULL,
                animal_type TEXT NOT NULL,
                confidence REAL NOT NULL,
                severity TEXT NOT NULL,
                location TEXT,
                evidence_image_path TEXT,
                language_used TEXT,
                triggered_actions TEXT,
                bbox TEXT,
                user_id INTEGER,
                status TEXT DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        
        # Audit logs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                action TEXT NOT NULL,
                details TEXT,
                ip_address TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        
        conn.commit()
        conn.close()
        print("✅ Database initialized")
    
    def create_user(self, username: str, password_hash: str, role: str, 
                   full_name: str = None, email: str = None) -> int:
        """Create new user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO users (username, password_hash, role, full_name, email)
            VALUES (?, ?, ?, ?, ?)
        """, (username, password_hash, role, full_name, email))
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return user_id
    
    def get_user_by_username(self, username: str) -> Optional[Dict]:
        """Get user by username"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    
    def create_alert(self, alert_data: Dict) -> int:
        """Create new alert"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO alerts (timestamp, animal_type, confidence, severity, 
                              location, evidence_image_path, language_used, 
                              triggered_actions, bbox)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            alert_data.get('timestamp'),
            alert_data.get('animal_type'),
            alert_data.get('confidence'),
            alert_data.get('severity'),
            alert_data.get('location'),
            alert_data.get('evidence_image_path'),
            alert_data.get('language_used'),
            json.dumps(alert_data.get('triggered_actions', [])),
            json.dumps(alert_data.get('bbox', []))
        ))
        alert_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return alert_id
    
    def get_alerts(self, limit: int = 100, severity: str = None) -> List[Dict]:
        """Get alerts with optional filtering"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM alerts"
        params = []
        
        if severity:
            query += " WHERE severity = ?"
            params.append(severity)
        
        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        alerts = []
        for row in rows:
            alert = dict(row)
            alert['triggered_actions'] = json.loads(alert['triggered_actions'])
            alert['bbox'] = json.loads(alert['bbox'])
            alerts.append(alert)
        
        return alerts
    
    def get_alert_stats(self) -> Dict:
        """Get alert statistics for analytics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Total alerts
        cursor.execute("SELECT COUNT(*) as total FROM alerts")
        total = cursor.fetchone()['total']
        
        # By animal type
        cursor.execute("""
            SELECT animal_type, COUNT(*) as count 
            FROM alerts 
            GROUP BY animal_type
        """)
        by_animal = [dict(row) for row in cursor.fetchall()]
        
        # By severity
        cursor.execute("""
            SELECT severity, COUNT(*) as count 
            FROM alerts 
            GROUP BY severity
        """)
        by_severity = [dict(row) for row in cursor.fetchall()]
        
        # By day (last 7 days)
        cursor.execute("""
            SELECT DATE(timestamp) as date, COUNT(*) as count 
            FROM alerts 
            WHERE timestamp >= datetime('now', '-7 days')
            GROUP BY DATE(timestamp)
            ORDER BY date
        """)
        by_day = [dict(row) for row in cursor.fetchall()]
        
        # By hour
        cursor.execute("""
            SELECT strftime('%H', timestamp) as hour, COUNT(*) as count 
            FROM alerts 
            GROUP BY hour
            ORDER BY hour
        """)
        by_hour = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        
        return {
            'total': total,
            'by_animal': by_animal,
            'by_severity': by_severity,
            'by_day': by_day,
            'by_hour': by_hour
        }
    
    def log_audit(self, user_id: int, action: str, details: str = None):
        """Log audit trail"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO audit_logs (user_id, action, details)
            VALUES (?, ?, ?)
        """, (user_id, action, details))
        conn.commit()
        conn.close()
