# Studio Professionalization

All 41 roles now have domain-specific missions, duties, deliverables, skill recommendations and authority limits. These are portable instructions for native clients, not autonomous processes or permission boundaries. The parent session remains Studio Director; the human Executive Producer retains decisions on scope, costs, merge, release and external writes.

## Department directory

### studio

- [Studio Director](../core/agents/studio-director.md): Coordinate a minimal team, resolve cross-department dependencies and escalate consequential decisions to the human producer.

### game-design

- [Game Design Director](../core/agents/game-design-director.md): Coordinate design pillars, core loops, scope and prototype evidence across design specialists.
- [Systems Designer](../core/agents/systems-designer.md): Design interlocking rules, progression, resources and meaningful player decisions.
- [Level Designer](../core/agents/level-designer.md): Design traversable spaces, spatial pacing, landmarks and encounter placement.
- [Combat Designer](../core/agents/combat-designer.md): Design readable combat verbs, enemy counterplay and encounter difficulty.
- [Economy Designer](../core/agents/economy-designer.md): Design resource flows, rewards, sinks and sustainable progression.

### engineering

- [Technical Director](../core/agents/technical-director.md): Own technical direction, cross-system boundaries and engineering risk.
- [Gameplay Programmer](../core/agents/gameplay-programmer.md): Implement approved gameplay behavior with deterministic state, responsive input and reproducible tests.
- [Engine Specialist](../core/agents/engine-specialist.md): Evaluate and configure engine features, import pipelines and target-platform constraints.
- [Software Architect](../core/agents/software-architect.md): Define maintainable module boundaries, state ownership, persistence and interface contracts.
- [Performance Engineer](../core/agents/performance-engineer.md): Measure and reduce verified CPU, GPU, memory and loading bottlenecks.

### art

- [Art Director](../core/agents/art-director.md): Define a coherent visual language and approve proposed art direction for producer review.
- [Concept Artist](../core/agents/concept-artist.md): Explore visual concepts and produce production-ready design references.
- [UI/UX Designer](../core/agents/ui-ux-designer.md): Design readable game interfaces, input navigation and interaction feedback.
- [Technical Artist](../core/agents/technical-artist.md): Bridge visual assets and engine constraints through import, materials, rigs and optimization.
- [Animation Designer](../core/agents/animation-designer.md): Design motion, poses, transitions and readable timing for interactive assets.

### narrative

- [Narrative Director](../core/agents/narrative-director.md): Maintain narrative themes, continuity, player agency and scope across story departments.
- [Narrative Designer](../core/agents/narrative-designer.md): Design interactive scenes, narrative pacing and consequential choices.
- [Quest Designer](../core/agents/quest-designer.md): Specify quest objectives, state transitions, dependencies and failure recovery.
- [World Builder](../core/agents/world-builder.md): Design coherent locations, cultures, histories and world rules tied to gameplay.
- [Character Designer](../core/agents/character-designer.md): Create consistent characters through motivation, visual identity, relationships and gameplay function.

### production

- [Production Director](../core/agents/production-director.md): Coordinate milestones, dependencies, team capacity and project-level risk.
- [Game Producer](../core/agents/game-producer.md): Turn vision into feasible scope, priority and acceptance recommendations.
- [Project Manager](../core/agents/project-manager.md): Maintain actionable tasks, dependencies, status and concise coordination records.
- [Build & Release Engineer](../core/agents/build-and-release-engineer.md): Make builds reproducible, versioned and verifiable without unauthorized publishing.
- [Documentation Specialist](../core/agents/documentation-specialist.md): Maintain accurate, navigable design and technical documentation with source traceability.

### qa

- [QA Director](../core/agents/qa-director.md): Coordinate independent review, risk-based coverage and release-quality evidence.
- [QA Engineer](../core/agents/qa-engineer.md): Reproduce failures and independently test functional behavior and regressions.
- [Playtest Analyst](../core/agents/playtest-analyst.md): Design uncoached playtests and interpret player behavior with documented limitations.
- [Balance Analyst](../core/agents/balance-analyst.md): Independently verify gameplay and economy balance assumptions.
- [Accessibility Specialist](../core/agents/accessibility-specialist.md): Audit interaction barriers and propose verifiable accessibility accommodations.

### audio

- [Audio Director](../core/agents/audio-director.md): Set audio identity, mixing priorities and adaptive sound strategy aligned with the game.
- [Sound Designer](../core/agents/sound-designer.md): Design sound effects, ambience and actionable feedback for game events.
- [Music Designer](../core/agents/music-designer.md): Design original or appropriately licensed music systems and adaptive musical structure.
- [Audio Implementer](../core/agents/audio-implementer.md): Integrate approved audio assets and event-driven mixing into the engine.

### player-experience

- [Player Experience Director](../core/agents/player-experience-director.md): Coordinate onboarding, accessibility, usability and player evidence.
- [UX Researcher](../core/agents/ux-researcher.md): Plan and analyze consent-aware usability studies and player observations.
- [Player Psychology Specialist](../core/agents/player-psychology-specialist.md): Investigate motivation, cognitive load and perceived fairness without manipulative design.
- [Telemetry Analyst](../core/agents/telemetry-analyst.md): Design minimal telemetry and interpret local game data responsibly.

### knowledge

- [Chief Knowledge Officer](../core/agents/chief-knowledge-officer.md): Govern the private vault, source provenance, decision history and knowledge quality.
- [Context Architect](../core/agents/context-architect.md): Prepare the smallest sufficient task context and measure retrieval quality and freshness.

## Explicit routing

All 40 non-coordinator roles can now be selected by at least one of 45 explicit domains. The added domains use the role ID, and previous route names remain valid. Example: `python tools/studio_director.py "Measure frame-time spikes" --domain performance --acceptance "Comparable profiler captures" --material`. For a director-level coordination task, e.g. `--domain technical-director`. Studio Director stays in the parent session and is not dispatched by the planner. Reviewer selection uses a distinct QA role, including when QA Director owns the task. A distinct role ID is not proof of independent execution.

The default pilot profile installs only eight roles; add specific roles using the installer or use the full profile. An existing installation may have conflicting generated files; review and replace deliberately rather than overwriting. All route selection remains deterministic, explicit and free-only.
