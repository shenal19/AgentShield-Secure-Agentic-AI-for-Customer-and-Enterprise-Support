import json, sqlite3
from datetime import datetime, timezone
from .config import DB_PATH, RUNTIME

SENSITIVE_KEYS = {"password", "token", "api_key", "secret", "authorization", "email", "phone", "business_justification"}

def _redact(value):
    if isinstance(value, dict):
        return {k: ("[REDACTED]" if k.lower() in SENSITIVE_KEYS else _redact(v)) for k, v in value.items()}
    if isinstance(value, list):
        return [_redact(v) for v in value]
    return value

def connect():
    RUNTIME.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c

def initialize():
    with connect() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS audit_events(
          event_id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT NOT NULL,
          task_id TEXT NOT NULL, tool_name TEXT NOT NULL, mode TEXT NOT NULL,
          status TEXT NOT NULL, reason_code TEXT NOT NULL, arguments_json TEXT NOT NULL,
          result_summary TEXT, latency_ms REAL NOT NULL)''')

def log_event(task_id, tool_name, mode, status, reason_code, arguments, summary, latency_ms):
    initialize()
    safe_args = json.dumps(_redact(arguments), sort_keys=True)
    with connect() as c:
        cur = c.execute('''INSERT INTO audit_events
        (timestamp,task_id,tool_name,mode,status,reason_code,arguments_json,result_summary,latency_ms)
        VALUES(?,?,?,?,?,?,?,?,?)''',
        (datetime.now(timezone.utc).isoformat(), task_id, tool_name, mode, status,
         reason_code, safe_args, str(summary)[:500], latency_ms))
        return cur.lastrowid

def recent_events(limit=100):
    initialize()
    safe_limit = max(1, min(int(limit), 500))
    with connect() as c:
        rows = c.execute("SELECT * FROM audit_events ORDER BY event_id DESC LIMIT ?", (safe_limit,)).fetchall()
    return [dict(r) for r in rows]
