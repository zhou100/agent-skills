# Memory Tiers, Lifecycle & Record Schema

## Four-Tier Memory Architecture

| Memory Tier | Examples | Storage | Retrieval | Write Timing |
| --- | --- | --- | --- | --- |
| **Session state** | Active goal, plan, recent tool outputs | Runtime / session store | Exact read | Synchronous |
| **Structured facts** | Orders, dates, IDs, subscriptions | SQL / transactional DB | Key-based exact query | Synchronous upon confirmation |
| **Semantic understanding** | Stable user preferences, recurring patterns | Semantic store / memory bank | Bounded similarity + metadata filter | Asynchronous (off critical path) |
| **Raw artifacts** | Audio, video, large documents, binaries | Object storage | Explicit reference/URI | On upload; never auto-promoted |

## Session Lifecycle

```text
Session Start
  |-- Load exact structured facts (SQL / key query)
  |-- Retrieve bounded relevant semantic memories (confidence & sensitivity filtered)
  +-- Assemble bounded initial context

During Session
  |-- Write confirmed structured facts synchronously
  +-- Queue candidate semantic observations asynchronously

Session End (Background Worker)
  |-- Extract durable understanding from strong signals
  |-- Deduplicate, merge, or supersede conflicting records
  |-- Apply TTL / expiration policies
  +-- Persist with provenance, confidence, and sensitivity tags
```

## Canonical Semantic Memory Record

```json
{
  "memory_id": "mem-123",
  "user_id": "user-42",
  "statement": "Prefers concise technical answers with code examples.",
  "confidence": 0.86,
  "source_session_ids": ["session-7", "session-12"],
  "created_at": "2026-11-01T10:00:00Z",
  "last_confirmed_at": "2026-12-01T14:30:00Z",
  "expires_at": null,
  "sensitivity": "low"
}
```
