---
name: 3d-gameplay
description: Implement performant 3D movement, rendering and camera systems. Use only for relevant game studio tasks.
---
# 3d-gameplay

## Trigger
Implement performant 3D movement, rendering and camera systems.

## Procedure
1. Establish units and collider proxies.
2. profile CPU/GPU.
3. test LOD, camera collision, lighting and input latency on target hardware.

## Deliverable
Frame-time traces and 3D interaction test. State actual evidence, assumptions and unresolved risks. Report files changed and verified tests.

## Quality gate
Do not optimize shaders before profiling. Require producer approval for consequential modifications and independent QA for integrated work.

## Context rules
Read project state and task-specific snippets first. Open related skills only when requested by the task. Never preload the whole vault. Prefer free, local deterministic tools.

## Reference provenance
Adapted independently from ideas in sickn33/agentic-awesome-skills/skills/game-development (MIT); see docs/UPSTREAM_SKILLS.md.
