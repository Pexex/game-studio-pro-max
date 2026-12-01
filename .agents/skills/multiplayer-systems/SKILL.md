---
name: multiplayer-systems
description: Design authoritative and resilient multiplayer interactions. Use only for relevant game studio tasks.
---
# multiplayer-systems

## Trigger
Design authoritative and resilient multiplayer interactions.

## Procedure
1. Choose server/P2P architecture.
2. identify trust boundaries.
3. test reconciliation, latency, packet loss, duplication and reconnect.

## Deliverable
Protocol risks, synchronization tests and authority rules. State actual evidence, assumptions and unresolved risks. Report files changed and verified tests.

## Quality gate
Never trust client-side inventory grants. Require producer approval for consequential modifications and independent QA for integrated work.

## Context rules
Read project state and task-specific snippets first. Open related skills only when requested by the task. Never preload the whole vault. Prefer free, local deterministic tools.

## Reference provenance
Adapted independently from ideas in sickn33/agentic-awesome-skills/skills/game-development (MIT); see docs/UPSTREAM_SKILLS.md.
