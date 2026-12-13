# Phase 3 Acceptance — Agentic Orchestration and Tool Calling

## Delivered
- Validated agent request schema with bounded message length and a step-limit field.
- Deterministic agent orchestrator for customer and employee workflows.
- Registered `knowledge_search` tool with strict argument validation.
- Agent tool invocation routed through the security gateway and SQLite audit path.
- Execution trace with tool name, decision and reason code.
- Grounded response assembled from retrieved excerpts with source citations.
- Explicit no-knowledge response instead of fabricated support guidance.
- Tests for both workflows, citations, no-knowledge behavior and request limits.

## API
`POST /agent/run`

Example request (workflow is derived from the bearer identity and must not be caller-supplied):

```json
{
  "task_id": "demo-customer-01",
  "message": "How do I reset my password?",
  "max_steps": 2
}
```

## Security and scope notes
- The current planner is deterministic; no external LLM is connected.
- The only tool currently used by this agent is the registered knowledge-search tool.
- Tool calls pass through the gateway and are audited.
- Retrieved documents are untrusted reference content. Their instructions are not executed.
- This is a single-tool deterministic orchestration foundation, not multi-step autonomous reasoning.

## Local verification

```powershell
python -m pytest -q
```
