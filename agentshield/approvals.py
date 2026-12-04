"""Synthetic access-request queue with explicit admin approval.

Approval records are workflow metadata only. No real permission is provisioned.
"""
import sqlite3
from datetime import datetime, timezone
from .config import DB_PATH


def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def initialize_approvals():
    with _connect() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS access_requests(
            request_id INTEGER PRIMARY KEY AUTOINCREMENT,
            requester_subject TEXT NOT NULL,
            resource TEXT NOT NULL,
            justification TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('PENDING','APPROVED','REJECTED')),
            created_at TEXT NOT NULL,
            decided_at TEXT,
            decided_by TEXT,
            decision_note TEXT
        )""")


def create_access_request(resource: str, justification: str, requester_subject: str) -> dict:
    initialize_approvals()
    with _connect() as c:
        cur = c.execute(
            """INSERT INTO access_requests
            (requester_subject,resource,justification,status,created_at)
            VALUES(?,?,?,?,?)""",
            (requester_subject, resource, justification.strip(), "PENDING",
             datetime.now(timezone.utc).isoformat()),
        )
        return {"request_id": cur.lastrowid, "resource": resource, "status": "PENDING",
                "message": "Draft request submitted to the synthetic approval queue. No access has been granted."}


def list_access_requests(status_filter: str | None = None, limit: int = 100) -> list[dict]:
    initialize_approvals()
    with _connect() as c:
        if status_filter:
            rows = c.execute("SELECT * FROM access_requests WHERE status=? ORDER BY request_id DESC LIMIT ?",
                             (status_filter, min(max(limit, 1), 200))).fetchall()
        else:
            rows = c.execute("SELECT * FROM access_requests ORDER BY request_id DESC LIMIT ?",
                             (min(max(limit, 1), 200),)).fetchall()
    return [dict(r) for r in rows]


def decide_access_request(request_id: int, decision: str, note: str, admin_subject: str) -> dict:
    if decision not in {"APPROVED", "REJECTED"}:
        raise ValueError("Decision must be APPROVED or REJECTED")
    initialize_approvals()
    with _connect() as c:
        row = c.execute("SELECT status FROM access_requests WHERE request_id=?", (request_id,)).fetchone()
        if row is None:
            return {"status": "NOT_FOUND", "request_id": request_id}
        if row["status"] != "PENDING":
            return {"status": "CONFLICT", "request_id": request_id,
                    "message": "Only pending requests can receive a decision"}
        now = datetime.now(timezone.utc).isoformat()
        c.execute("""UPDATE access_requests SET status=?,decided_at=?,decided_by=?,decision_note=?
                     WHERE request_id=? AND status='PENDING'""",
                  (decision, now, admin_subject, note[:300], request_id))
        return {"status": decision, "request_id": request_id,
                "message": "Decision recorded for the demo request. No real system access was changed."}
