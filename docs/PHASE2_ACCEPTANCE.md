# Phase 2 Acceptance — Knowledge Base and Retrieval

## Delivered
- Separate local customer and employee knowledge collections.
- Deterministic document chunking with configurable overlap.
- Lexical retrieval with bounded result count.
- Stable citations containing workflow, source file and chunk identifier.
- API endpoint for scoped knowledge search.
- Tests for chunking, citations, workflow separation and invalid workflow rejection.

## Important security boundary
The workflow selector currently chooses a knowledge collection; it is not proof of user identity and is not an authorization control. The caller-supplied workflow must not be treated as trusted identity. Trusted identity, roles and resource authorization are a later security phase. Documents and retrieved excerpts are untrusted content and must never be treated as policy instructions.

## Local verification
```powershell
python -m pytest -q
```

## Limitations
This phase uses deterministic lexical retrieval rather than embeddings or a hosted vector database. It is deliberately dependency-light and reproducible. Semantic embeddings and richer retrieval evaluation can be considered after the access-control boundary is in place.
