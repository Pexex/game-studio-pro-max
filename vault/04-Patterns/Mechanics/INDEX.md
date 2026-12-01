# Mechanics library

Original engine-neutral reference patterns, not drop-in implementations. Load only needed cards.

## control

- [Movement and acceleration](movement.md) — `2d`
- [Camera follow](camera-follow.md) — `3d`
- [Collision and impact response](collision-response.md) — `3d`
- [Aim and charged action](aim-and-charge.md) — `3d`

## combat

- [Health and damage](health-damage.md) — `combat`
- [Cooldown and ability readiness](cooldown.md) — `combat`
- [Stamina and recovery](stamina.md) — `combat`
- [Timed and stacking effects](status-effects.md) — `combat`
- [Enemy state machine](enemy-ai.md) — `combat`
- [Block and parry](parry-block.md) — `combat`
- [Combo chains](combo-chain.md) — `combat`
- [Target lock and switching](target-lock.md) — `3d`
- [Projectile ballistics](projectile-ballistics.md) — `3d`

## economy

- [Inventory and capacity](inventory.md) — `economy`
- [Recipe crafting](crafting.md) — `economy`
- [Gathering and resource nodes](gathering.md) — `economy`
- [Weighted loot and pity](loot-table.md) — `loot`
- [Shop and trade transaction](shop.md) — `economy`
- [Resource sources and sinks](economy-sinks.md) — `economy`

## progression

- [Experience and milestone unlocks](progression.md) — `progression`
- [Skill tree and prerequisites](skill-tree.md) — `progression`
- [Equipment and loadouts](equipment-loadout.md) — `balance`
- [Run reset and meta progression](run-reset.md) — `progression`

## narrative

- [Quest state machine](quest-state.md) — `quest`
- [Branching dialogue and consequences](dialogue-choice.md) — `narrative`
- [Relationship and reputation](relationship.md) — `narrative`
- [Evidence and deduction](evidence-deduction.md) — `quest`
- [Faction reputation](faction-reputation.md) — `narrative`

## simulation

- [Day cycle and schedule](day-night.md) — `emergent`
- [Seeded procedural layout](procedural-layout.md) — `level`
- [Encounter waves and spawning](encounter-waves.md) — `combat`
- [Score and round objectives](objective-score.md) — `core-loop`
- [Path routing and reservations](path-routing.md) — `emergent`

## infrastructure

- [Save and checkpoint recovery](save-checkpoint.md) — `technical-director`

## experience

- [Tutorial and contextual feedback](tutorial-feedback.md) — `ui`
- [Photography and discovery](photo-discovery.md) — `core-loop`

## traversal

- [Jump and platforming](jump-platforming.md) — `2d`
- [Dash and dodge](dash-dodge.md) — `combat`
- [Climbing and grappling](climb-grapple.md) — `3d`
- [Ability-gated exploration](ability-gates.md) — `level`
- [Fast travel and landmarks](fast-travel.md) — `level`

## stealth

- [Stealth detection](stealth-detection.md) — `combat`
- [Alarm and investigation](alarm-investigation.md) — `combat`

## tactics

- [Cover and line of sight](cover-line-of-sight.md) — `level`
- [Turn and initiative order](turn-order.md) — `balance`
- [Action point budget](action-points.md) — `balance`
- [Grid movement and pathfinding](grid-movement.md) — `level`
- [Fog of war](fog-of-war.md) — `level`
- [Unit selection and orders](unit-commands.md) — `core-loop`

## building

- [Grid or freeform construction](construction.md) — `economy`
- [Production chains](production-chain.md) — `economy`
- [Power or utility networks](power-network.md) — `emergent`

## life-sim

- [Crop growth and harvest](crop-growth.md) — `economy`
- [Fishing bite and reel](fishing.md) — `core-loop`
- [Weather and seasonal states](weather.md) — `emergent`

## survival

- [Survival needs](survival-needs.md) — `balance`
- [Equipment durability and repair](durability.md) — `economy`
- [Base defense threats](base-defense.md) — `combat`

## cards

- [Deck, hand and card zones](deck-zones.md) — `core-loop`
- [Card costs and legal plays](card-costs.md) — `balance`
- [Effect queue and resolution](effect-resolution.md) — `emergent`
- [Deck construction and drafting](deck-construction.md) — `progression`

## puzzle

- [Puzzle state and reset](puzzle-state.md) — `core-loop`
- [Tile matching and cascades](match-tiles.md) — `balance`
- [Physics puzzle constraints](physics-puzzle.md) — `3d`

## rhythm

- [Rhythm timing judgment](rhythm-timing.md) — `core-loop`

## vehicle

- [Vehicle handling](vehicle-handling.md) — `3d`
- [Race checkpoints and laps](race-checkpoints.md) — `core-loop`

## horror

- [Fear and tension pacing](fear-pressure.md) — `player-psychology`
- [Limited light and visibility](limited-light.md) — `level`

## multiplayer

- [Cooperative revive](cooperative-revive.md) — `multiplayer`
- [Authoritative state synchronization](network-state-sync.md) — `multiplayer`
- [Team objectives and scoring](team-objectives.md) — `core-loop`
