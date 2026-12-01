"""Deterministic, offline task routing. Does not execute agents."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROUTES = {
    "combat": ("combat-designer", "combat-design", "encounter-design", "game-feel"),
    "balance": ("systems-designer", "balance-math", "playtesting"),
    "loot": ("economy-designer", "loot-design", "randomness"),
    "ui": ("ui-ux-designer", "game-ux", "accessibility-design"),
    "narrative": ("narrative-designer", "narrative-design", "experience-pillars"),
    "quest": ("quest-designer", "quest-design", "narrative-design"),
    "engine": ("engine-specialist", "engine-selection", "game-development-routing"),
    "2d": ("gameplay-programmer", "2d-gameplay", "game-feel"),
    "3d": ("gameplay-programmer", "3d-gameplay", "game-feel"),
    "audio": ("audio-implementer", "game-audio-systems"),
    "multiplayer": ("software-architect", "multiplayer-systems"),
    "performance": ("performance-engineer", "game-development-routing"),
    "art": ("concept-artist", "game-art-pipeline"),
    "playtest": ("playtest-analyst", "playtesting"),
    "context": ("context-architect", "context-engineering"),
    "knowledge": ("chief-knowledge-officer", "knowledge-management"),
    "scope": ("game-producer", "scope-prioritization"),
    "core-loop": ("systems-designer", "core-loop-design", "game-feel"),
    "progression": ("systems-designer", "progression-design", "balance-math"),
    "level": ("level-designer", "level-design", "encounter-design"),
    "emergent": ("systems-designer", "emergent-gameplay", "prototype-workflow"),
    "economy": ("economy-designer", "economy-simulation", "progression-design"),
    "accessibility": ("accessibility-specialist", "accessibility-design", "game-ux"),
    "telemetry": ("telemetry-analyst", "game-telemetry", "playtesting"),
    "player-psychology": ("player-psychology-specialist", "player-psychology", "playtesting"),
    "ux-research": ("ux-researcher", "game-ux", "playtesting"),
}
def plan(task, domain, acceptance, material=False):
    if not task.strip() or not acceptance.strip():
        raise ValueError("Task and acceptance criteria required")
    registry = json.loads((ROOT / "core/agents/registry.json").read_text(encoding="utf-8"))
    roles = {r["id"]: r for r in registry["roles"]}
    owner, *skills = ROUTES[domain]
    reviewer = ("qa-director" if roles[owner]["department"] == "qa" else "qa-engineer") if material else None
    paths = [f"core/agents/{owner}.md"] + [f".agents/skills/{s}/SKILL.md" for s in skills]
    if reviewer:
        paths.append(f"core/agents/{reviewer}.md")
    for path in paths:
        if not (ROOT / path).is_file():
            raise ValueError(f"Missing contract: {path}")
    return {"schema_version": 1, "task": task, "acceptance": acceptance,
            "director": "studio-director", "owner": owner, "reports_to": roles[owner]["reports_to"],
            "reviewer": reviewer, "context_paths": paths, "cost_policy": "free-only",
            "status": "proposed", "execution": "manual-handoff", "approval_required": True}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("task"); p.add_argument("--domain", choices=sorted(ROUTES), required=True)
    p.add_argument("--acceptance", required=True); p.add_argument("--material", action="store_true")
    a = p.parse_args()
    print(json.dumps(plan(a.task, a.domain, a.acceptance, a.material), ensure_ascii=False, indent=2))
if __name__ == "__main__":
    main()
