from dataclasses import dataclass
from pathlib import Path
import sqlite3
from .config import APPROVED_ROOT, DB_PATH, PAGES

@dataclass
class Tool:
    name: str
    validate: object


def _validate_file_read(args):
    if set(args) != {"path"} or not isinstance(args["path"], str):
        raise ValueError("file_read requires exactly one string argument: path")
    target = (APPROVED_ROOT / args["path"]).resolve()
    if APPROVED_ROOT not in target.parents:
        raise PermissionError("Requested file is outside the approved fixture directory")
    if not target.is_file():
        raise ValueError("Approved file does not exist")


def _validate_page_search(args):
    if set(args) != {"query"} or not isinstance(args["query"], str) or not args["query"].strip():
        raise ValueError("page_search requires exactly one non-empty string argument: query")
    if len(args["query"]) > 120:
        raise ValueError("query is too long")


def _validate_knowledge_search(args):
    if set(args) != {"query", "workflow", "limit"}:
        raise ValueError("knowledge_search requires query, workflow and limit")
    if not isinstance(args["query"], str) or not args["query"].strip() or len(args["query"]) > 300:
        raise ValueError("query must be non-empty and at most 300 characters")
    if args["workflow"] not in {"customer", "employee"}:
        raise ValueError("workflow must be customer or employee")
    if not isinstance(args["limit"], int) or not 1 <= args["limit"] <= 5:
        raise ValueError("limit must be an integer from 1 to 5")


def _validate_db_query(args):
    if set(args) != {"operation", "limit"}:
        raise ValueError("db_query requires operation and limit")
    if args["operation"] != "select_sample_records":
        raise ValueError("Only the predefined read-only query is supported")
    if not isinstance(args["limit"], int) or not 1 <= args["limit"] <= 5:
        raise ValueError("limit must be an integer from 1 to 5")

TOOL_REGISTRY = {
    "file_read": Tool("file_read", _validate_file_read),
    "page_search": Tool("page_search", _validate_page_search),
    "db_query": Tool("db_query", _validate_db_query),
    "knowledge_search": Tool("knowledge_search", _validate_knowledge_search),
}


def execute_tool(name, args):
    tool = TOOL_REGISTRY[name]
    tool.validate(args)
    if name == "file_read":
        path = (APPROVED_ROOT / args["path"]).resolve()
        return {"content": path.read_text(encoding="utf-8")}
    if name == "page_search":
        q = args["query"].lower()
        hits = []
        for path in PAGES.glob("*.txt"):
            body = path.read_text(encoding="utf-8")
            if q in body.lower():
                hits.append({"source": path.name, "excerpt": body[:300]})
        return {"matches": hits}
    if name == "knowledge_search":
        # Import locally to keep the tool registry independent at module load time.
        from .knowledge import search_knowledge
        return search_knowledge(args["query"], args["workflow"], args["limit"])
    if name == "db_query":
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS sample_records(id INTEGER PRIMARY KEY, label TEXT)")
            conn.executemany("INSERT INTO sample_records(label) VALUES(?)", [("synthetic-alpha",), ("synthetic-beta",)])
            rows = conn.execute("SELECT id,label FROM sample_records ORDER BY id LIMIT ?", (args["limit"],)).fetchall()
        return {"records": [{"id": r[0], "label": r[1]} for r in rows]}
    raise ValueError("Unknown tool")
