"""Deterministic scoped retrieval for Phase 2.

This is a lightweight local RAG foundation: documents are chunked at ingestion,
ranked by token overlap, and returned with stable source citations. Workflow
filtering is data separation, not identity authorization; trusted access control
is implemented in a later phase.
"""
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from .config import KNOWLEDGE_ROOT

TOKEN_RE = re.compile(r"[a-z0-9]+")


@dataclass(frozen=True)
class Chunk:
    workflow: str
    source: str
    chunk_id: str
    text: str
    tokens: frozenset[str]


def tokenize(text: str) -> set[str]:
    return set(TOKEN_RE.findall(text.lower()))


def chunk_text(text: str, max_words: int = 90, overlap: int = 15) -> list[str]:
    if max_words < 1 or overlap < 0 or overlap >= max_words:
        raise ValueError("Require max_words >= 1 and 0 <= overlap < max_words")
    words = text.split()
    if not words:
        return []
    step = max_words - overlap
    return [" ".join(words[i:i + max_words]) for i in range(0, len(words), step)]


def load_collection(workflow: str, root: Path = KNOWLEDGE_ROOT) -> list[Chunk]:
    if workflow not in {"customer", "employee"}:
        raise ValueError("workflow must be customer or employee")
    folder = root / workflow
    chunks: list[Chunk] = []
    if not folder.exists():
        return chunks
    for path in sorted(folder.glob("*.txt")):
        content = path.read_text(encoding="utf-8")
        for index, body in enumerate(chunk_text(content)):
            chunks.append(Chunk(workflow, path.name, f"{path.stem}#{index + 1}", body, frozenset(tokenize(body))))
    return chunks


def search_knowledge(query: str, workflow: str, limit: int = 3) -> dict:
    if not isinstance(query, str) or not query.strip() or len(query) > 300:
        raise ValueError("query must be a non-empty string up to 300 characters")
    if workflow not in {"customer", "employee"}:
        raise ValueError("workflow must be customer or employee")
    if not isinstance(limit, int) or not 1 <= limit <= 10:
        raise ValueError("limit must be an integer from 1 to 10")

    query_tokens = tokenize(query)
    if not query_tokens:
        return {"workflow": workflow, "matches": []}

    ranked = []
    for chunk in load_collection(workflow):
        overlap = query_tokens & chunk.tokens
        if overlap:
            # Simple deterministic lexical relevance score; no external model/API.
            score = len(overlap) / (len(query_tokens) ** 0.5 * len(chunk.tokens) ** 0.5)
            ranked.append((score, chunk))

    ranked.sort(key=lambda item: (-item[0], item[1].source, item[1].chunk_id))
    matches = [{
        "source": chunk.source,
        "citation": f"{workflow}:{chunk.source}:{chunk.chunk_id}",
        "score": round(score, 4),
        "excerpt": chunk.text,
        "workflow": chunk.workflow,
    } for score, chunk in ranked[:limit]]
    return {"workflow": workflow, "matches": matches}
