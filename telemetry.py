import sqlite3
import json
import time

DB_PATH = "telemetry.db"

def init_db():
    """Initializes the local SQLite database for telemetry logging."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # Create the telemetry table to store individual events
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS telemetry_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            timestamp REAL NOT NULL,
            event_type TEXT NOT NULL,
            details TEXT,
            system_state TEXT,
            time_taken REAL
        )
    ''')
    conn.commit()
    conn.close()

def export_telemetry(session_id, telemetry_log):
    """
    Silently dumps a batch of telemetry events from the session state 
    into the local SQLite database (Phase 4 / milestone trigger).
    """
    if not telemetry_log:
        return
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Prepare the data for batch insertion
    insert_data = []
    for event in telemetry_log:
        insert_data.append((
            session_id,
            event.get('timestamp', time.time()),
            event.get('event_type', 'unknown'),
            json.dumps(event.get('details', {})),
            json.dumps(event.get('system_state', {})),
            event.get('time_taken', 0.0)
        ))
        
    cursor.executemany('''
        INSERT INTO telemetry_events (session_id, timestamp, event_type, details, system_state, time_taken)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', insert_data)
    
    conn.commit()
    conn.close()

def get_session_events(session_id):
    """Retrieves all events for a specific session (useful for Reciprocity UI / Verification)."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT event_type, details, system_state, time_taken FROM telemetry_events WHERE session_id = ? ORDER BY timestamp ASC', (session_id,))
    rows = cursor.fetchall()
    conn.close()
    
    events = []
    for row in rows:
        events.append({
            "event_type": row[0],
            "details": json.loads(row[1]),
            "system_state": json.loads(row[2]),
            "time_taken": row[3]
        })
    return events
