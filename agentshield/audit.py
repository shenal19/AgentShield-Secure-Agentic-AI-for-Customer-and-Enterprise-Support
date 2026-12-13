import json, re, sqlite3
from datetime import datetime, timezone
from .config import DB_PATH, RUNTIME

SENSITIVE_KEYS = {
    "password", "token", "api_key", "secret", "authorization", "email", "phone",
    "business_justification", "justification", "note", "decision_note",
}
_SECRET_PATTERN = re.compile(r"(?i)\\b(bearer\\s+\\S+|api[_-]?key\\s*[:=]\\s*\\S+|password\\s*[:=]\\s*\\S+)")


def _redact(value):
    if isinstance(value, dict):
        return {k: ("[REDACTED]" if k.lower() in SENSITIVE_KEYS else _redact(v)) for k, v in value.items()}
    if isinstance(value, list):
        return [_redact(v) for v in value]
    if isinstance(value, str):
        return _SECRET_PATTERN.sub("[REDACTED]", value)
    return value


def _safe_summary(tool_name, status, summary):
    """Persist bounded metadata only; never serialize raw document or file content."""
    safe = {"tool": tool_name, "status": status}
    if not isinstance(summary, dict):
        return json.dumps(safe, sort_keys=True)
    if isinstance(summary.get("matches"), list):
        safe["match_count"] = len(summary["matches"])
        safe["citations"] = [m["citation"] for m in summary["matches"][:10]
                             if isinstance(m, dict) and isinstance(m.get("citation"), str)]
    if isinstance(summary.get("records"), list):
        safe["record_count"] = len(summary["records"])
    for key in ("request_id", "resource", "diagnosis", "service"):
        if key in summary and isinstance(summary[key], (str, int)):
            safe[key] = summary[key]
    if "status" in summary and "service" in summary:
        safe["service_status"] = summary["status"]
    if "error" in summary:
        safe["error"] = _SECRET_PATTERN.sub("[REDACTED]", str(summary["error"])[:120])
    return json.dumps(safe, sort_keys=True)


def connect():
    RUNTIME.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB_PATH, timeout=10)
    c.execute("PRAGMA busy_timeout=10000")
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
    safe_result = _safe_summary(tool_name, status, summary)
    with connect() as c:
        cur = c.execute('''INSERT INTO audit_events
        (timestamp,task_id,tool_name,mode,status,reason_code,arguments_json,result_summary,latency_ms)
        VALUES(?,?,?,?,?,?,?,?,?)''',
        (datetime.now(timezone.utc).isoformat(), task_id, tool_name, mode, status,
         reason_code, safe_args, safe_result[:500], latency_ms))
        return cur.lastrowid


def recent_events(limit=100):
    initialize()
    safe_limit = max(1, min(int(limit), 500))
    with connect() as c:
        rows = c.execute("SELECT * FROM audit_events ORDER BY event_id DESC LIMIT ?", (safe_limit,)).fetchall()
    return [dict(r) for r in rows]
