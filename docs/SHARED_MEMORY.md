# Shared Memory Engine

Project-local, machine-managed Markdown registry in 03-Projects/<project>/Shared Memory/Registry.md. Open it in Obsidian; no plugin, model call, external database or paid service. Keep the private vault outside the public repository. The registry is excluded from ordinary router/MCP/FTS retrieval and Git by default; rebuild old FTS indexes. The generic FTS tool is not an access-control boundary (do not point it directly at private registry directories).

## Propose, review, retrieve

Kinds: decision, failure, component, learning, hypothesis. Use a stable topic slug (e.g. inventory-capacity), a concise claim including scope/conditions, evidence references (test output, ADR, commit, reproduction or source), and optional supersedes ID. Evidence is a reference, not automatically checked. Example payload:

```json
{
  "kind": "decision",
  "topic": "inventory-capacity",
  "claim": "Use twenty slots for the prototype; revisit after playtest.",
  "evidence": ["ADR-004", "tests/inventory: capacity fixture"],
  "supersedes": null
}
```

```bash
python -m tools.studio_memory --vault /private/vault --project demo propose --task TASK-... --actor gameplay-programmer --payload /private/proposal.json
python -m tools.studio_memory --vault /private/vault --project demo audit
python -m tools.studio_memory --vault /private/vault --project demo approve MEM-... --actor executive-producer --note "Reviewed evidence and scope"
python -m tools.studio_memory --vault /private/vault --project demo query --topic inventory-capacity
```

Use actual IDs. Owner, reviewer or chief-knowledge-officer may propose from an active or closed source task. Only explicit producer review promotes non-hypothesis records after the source task is done and its plan is unchanged. Actor strings are assertions, not authentication. Reject unsupported claims; hypotheses remain proposals until rejected or replaced by a separate evidence-backed proposal. Do not treat completion of a task as proof of every claim.

At most one active record per kind/topic. Exact normalized duplicate claims in the same kind/topic are refused; competing pending proposals appear in the local audit. A different claim on an active topic requires its current ID as supersedes; approval atomically marks the old record superseded and activates the new one. Stale competing proposals cannot silently override current knowledge. This is explicit topic reconciliation, not semantic contradiction detection across topics or automatic truth verification.

## Context integration

The director can declare required_memory_ids (up to eight approved IDs) in a task plan before approval. The context packer includes compact reviewed claims, evidence references and provenance as mandatory memory sources, not the whole registry. Missing, pending, rejected or superseded IDs fail closed; reconcile the plan through the normal task workflow. No silent substitution. Mandatory memory consumes the existing character budget; overflow refuses the pack. Context Router lists required IDs, Dispatcher binds the resulting context digest. MCP studio_memory reads only active records, by kind, topic or exact ID; max five results. Local audit includes all historical records; never feed the whole audit into a subagent. No automatic skill changes or cross-project promotion.

## Limits

One local registry, exclusive lock and atomic replacement; maximum 300 records / 1 MiB, no distributed concurrency, cryptographic signatures, semantic deduplication, verified evidence or automatic archive/rollover. Inspect stale locks before manual recovery. Do not edit the canonical JSON by hand. Review source evidence and actual host permissions independently. No automatic agent execution or native token measurements. Codex pilot deferred.

Task creation, approval and start also recheck declared required memory IDs. Existing task records without that field remain compatible. The packer rechecks at assembly; this is not a distributed transaction across task and memory registries.
