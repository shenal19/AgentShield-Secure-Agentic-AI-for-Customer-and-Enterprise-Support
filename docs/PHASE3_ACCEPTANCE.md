# Phase 3 Acceptance — Agentic Orchestration and Tool Calling

## Delivered
- Validated agent request schema with bounded message length and step limit.
- Deterministic agent orchestrator for customer and employee workflows.
- Registered `knowledge_search` tool with strict argument validation.
- Agent tool invocation routed through the security gateway and SQLite audit path.
- Execution trace with tool name, decision and reason code.
- Grounded response assembled from retrieved excerpts with source citations.
- Explicit no-knowledge response instead of fabricated support guidance.
- Tests for both workflows, citations, no-knowledge behavior and request limits.

## API
`POST /agent/run`

Example request:
```json
{
  "task_id": "demo-customer-01",
  "workflow": "customer",
  "message": "How do I reset my password?",
  "max_steps": 2
}
```

## Security and scope notes
- The current planner is deterministic; no external LLM is connected.
- The only tool currently used by this agent is the registered knowledge-search tool.
- Tool calls pass through the gateway and are audited.
- The workflow value is still caller supplied and is not authenticated identity. Do not expose this endpoint to real users until trusted identity and authorization are implemented.
- Retrieved documents are untrusted reference content. Their instructions are not executed.
- This is a bounded orchestration foundation, not a claim of autonomous production-grade multi-agent reasoning.

## Local verification
```powershell
python -m pytest -q
```
