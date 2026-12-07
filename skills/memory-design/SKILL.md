---
name: memory-design
description: >-
  Architects tiered AI agent memory systems separating ephemeral session state,
  transactional structured facts, provenance-tracked semantic memories, and raw
  artifacts, along with async extraction, TTL, and user inspection/deletion
  controls. Use when designing or auditing agent memory, personalization, or
  cross-session persistence. Don't use for stateless single-turn prompts,
  ordinary application database schema migrations unrelated to agent memory, or
  document RAG indexing only.
---

# Memory Design

Separate agent memory by access pattern and correctness requirements—never dump ephemeral state, exact transactional facts, semantic preferences, and raw files into a single vector store.

## Activation Criteria
- Designing cross-session memory, user preference retention, or agent state persistence.
- Auditing an existing memory system that suffers from hallucinated recall, stale facts, or vector-store overload.
- Defining memory schemas, provenance metadata, TTL/expiration, deduplication, or user deletion controls.

## When Not to Use
- Stateless single-turn tasks that require no cross-session memory.
- General application CRUD or database migrations unrelated to agent memory lifecycle.
- Purely static knowledge-base search (classic RAG over immutable corporate docs).

## Required Inputs
- Types of information to persist (session goals, exact user/entity facts, durable preferences, raw files/media).
- Latency constraints for session start and live turns.
- Privacy, sensitivity, retention/TTL, and compliance requirements (inspect/correct/delete).

## Procedure
1. **Partition data into the four memory tiers** (see [references/memory-tiers.md](./references/memory-tiers.md)):
   - **Session state**: Current goal, working scratchpad, recent tool results -> runtime/session store (exact read).
   - **Structured facts**: Orders, dates, subscriptions, IDs -> SQL/transactional DB (key-based exact query).
   - **Semantic understanding**: Durable preferences, working style, recurring patterns -> semantic store/memory bank (similarity retrieval).
   - **Raw artifacts**: Audio, video, PDFs, large files -> object storage (explicit reference, never auto-ingested as memory).
2. **Enforce write discipline**:
   - Persist confirmed structured facts synchronously when verified.
   - Extract semantic memories asynchronously off the latency-critical path, only from strong repeated or explicitly confirmed signals.
3. **Attach mandatory provenance and lifecycle metadata**: Every stored memory must record `memory_id`, `owner`/`user_id`, `source_session_ids`, `created_at`, `last_confirmed_at`, `confidence`, `sensitivity`, and `expires_at` (TTL).
4. **Design deduplication, conflict resolution, and decay**: Define merge/supersede rules at session end so newer confirmed facts override stale beliefs instead of accumulating contradictory embeddings.
5. **Expose user governance controls**: Provide explicit inspect, correct, and delete interfaces (including cascading cleanup across derived indexes).
6. **Bound retrieval into context**: Cap injected memories by relevance, confidence threshold, and token budget at session start.

## Constraints and Guardrails
- Never store exact identifiers, financial balances, or hard policy facts solely in a probabilistic vector store.
- Never ingest raw untrusted media or unverified model guesses directly into long-term memory.
- Never persist secrets, credentials, or high-sensitivity fields without explicit authorization and sensitivity tagging.

## Acceptance Criteria
- All four memory tiers have distinct storage, retrieval, and retention policies (or explicit justification when a tier is unused).
- Every semantic memory record carries provenance, confidence, sensitivity, and expiration fields.
- Live turns are not blocked by semantic extraction, and users can inspect, correct, and delete their memories.

## Validation
- Test exact fact retrieval (must return 100% deterministic values, not fuzzy matches).
- Test contradiction handling (new confirmed fact supersedes old memory).
- Test TTL expiration and user deletion (deleted memory cannot be retrieved from any store or index).
- Measure session-start context injection size to verify it stays bounded.

## Stopping Conditions
- Stop when memory tier boundaries, schemas, async extraction lifecycle, and governance tests are specified and verified.
- Stop and escalate if data retention, privacy classification, or deletion SLAs are undefined.

## Common Failure Modes
- **Single-vector-store anti-pattern**: Using similarity search for exact dates, IDs, or balances and getting plausible-sounding wrong answers.
- **Unbounded memory drift**: Writing every conversational aside without confidence thresholds, deduplication, or expiration.
- **Latency tax on live turns**: Running heavy LLM memory extraction synchronously before replying to the user.
- **Opaque un-deletable memories**: No provenance or user controls, causing persistent hallucinations users cannot fix.

## Supporting References
- [Memory Tiers, Lifecycle & Record Schema](./references/memory-tiers.md)
