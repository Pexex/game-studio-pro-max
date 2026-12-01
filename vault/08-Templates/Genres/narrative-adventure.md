---
id: narrative-adventure
type: genre-template
status: reference
version: 1
---
# Narrative Adventure

## Experience hypothesis
Player agency, coherent characters and meaningful consequences. Confirm or replace this with the producer's approved pillars.

## Suggested team
- `studio-director`
- `narrative-designer`
- `quest-designer`
- `character-designer`
- `ui-ux-designer`
- `gameplay-programmer`
- `narrative-director`
- `art-director`
- `qa-engineer`
- `qa-director`

Roles are available on demand, not simultaneous workers. Use a single parent session where adequate. Inspect installation before adding --apply; change codex to claude or antigravity as needed.

```bash
python -m tools.studio_install install --host codex --target ../my-game --profile custom --role studio-director --role narrative-designer --role quest-designer --role character-designer --role ui-ux-designer --role gameplay-programmer --role narrative-director --role art-director --role qa-engineer --role qa-director --skill narrative-design --skill experience-pillars --skill quest-design --skill game-art-pipeline --skill game-ux --skill accessibility-design --skill 2d-gameplay --skill game-feel --skill game-development-routing --skill scope-prioritization --skill playtesting
```

## Optional mechanics
- [dialogue-choice](../../04-Patterns/Mechanics/dialogue-choice.md)
- [quest-state](../../04-Patterns/Mechanics/quest-state.md)
- [relationship](../../04-Patterns/Mechanics/relationship.md)
- [save-checkpoint](../../04-Patterns/Mechanics/save-checkpoint.md)
- [tutorial-feedback](../../04-Patterns/Mechanics/tutorial-feedback.md)

Optional mechanic adoption may require additional roles not in the initial team: `technical-director`. Add only needed roles via --role and inspect the installation first.

## Suggested skills and domains
- [narrative-design](../../../.agents/skills/narrative-design/SKILL.md)
- [experience-pillars](../../../.agents/skills/experience-pillars/SKILL.md)
- [quest-design](../../../.agents/skills/quest-design/SKILL.md)
- [game-art-pipeline](../../../.agents/skills/game-art-pipeline/SKILL.md)
- [game-ux](../../../.agents/skills/game-ux/SKILL.md)
- [accessibility-design](../../../.agents/skills/accessibility-design/SKILL.md)
- [2d-gameplay](../../../.agents/skills/2d-gameplay/SKILL.md)
- [game-feel](../../../.agents/skills/game-feel/SKILL.md)
- [game-development-routing](../../../.agents/skills/game-development-routing/SKILL.md)
- [scope-prioritization](../../../.agents/skills/scope-prioritization/SKILL.md)
- [playtesting](../../../.agents/skills/playtesting/SKILL.md)

- `narrative`: narrative-designer
- `quest`: quest-designer
- `character-designer`: character-designer
- `ui`: ui-ux-designer
- `2d`: gameplay-programmer

## Vertical-slice workflow (proposal)
1. Prototype one scene with two distinct choices and one consequence.
2. Connect one quest and one persisted relationship flag.
3. Test branch continuity, reload, dialogue navigation and cultural context.

## Minimum acceptance gates
- Every reachable choice has a valid outcome or explicit convergence.
- Approved canon, source provenance and branch budget are documented.
- Independent review records actual tests; untested claims remain explicit.

## Private vault setup
Create project notes for PROJECT_STATE.md, VISION.md, GDD.md, DECISIONS.md and BACKLOG.md; add only relevant art, technical or narrative notes. Copy chosen mechanic patterns to ordinary notes inside the project directory (e.g. Mechanics/). Use the existing context pack or MCP with project-relative paths. Do not publish private project information.

## Out of scope by default
Unapproved additional mechanics, online services, paid inference, content expansion before the slice and automatic release.
