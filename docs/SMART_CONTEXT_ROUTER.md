# Smart Context Router

Offline, deterministic selection of task-relevant context. No model calls, embeddings, new dependencies, persistent index or paid services. The router is a proposal layer over the existing task registry, role catalog, context packer and dispatcher.

## Define the boundaries before approval

A task plan may declare two optional fields before it is created and approved:

```json
{
  "required_context_notes": ["State.md", "Decisions/InventoryRules.md"],
  "context_note_roots": ["Systems", "Decisions"]
}
```

These are paths relative to the task's own project directory inside 03-Projects. Required notes are merged with explicit required inputs (maximum ten unique mandatory notes). They cannot be silently omitted by the dispatcher or MCP context tool. The generic studio_pack CLI remains a low-level packer and requires the caller to supply the mandatory list. No mandatory decision is inferred from lexical relevance. The director must explicitly identify binding decisions and evidence, resolve contradictions and mark outdated notes.

Automatic retrieval is limited to up to eight declared directories. No default whole-vault search. No sibling projects, hidden paths, symlinks, Tasks, Checkpoints, Archive, Private, Secrets or Agent Memory directories. Bounds: 1500 directory entries, 250 candidate Markdown files, six levels below each declared root, 64 KiB per note. Invalid or oversized optional notes are skipped and counted; missing mandatory notes fail. A simple frontmatter status of draft, superseded, archived, rejected or obsolete excludes optional notes. This is not a full YAML parser or an access-control boundary; review private data, links, current decisions and host permissions separately.

## Relevance and skill selection

Normalize case and accents; tokenize task and acceptance text, remove common Portuguese/English stop words. Rank optional notes by three points per matching filename/path term plus one per matching body term. Ties prefer smaller notes, then stable path order. Return up to ten candidate paths with scores, matched terms, sizes and hashes, not note bodies. Explicit optional notes have priority. No semantic or multilingual translation guarantee, no claim that high scores imply authoritative decisions. The scan is bounded and repeated locally; it does not consume inference tokens.

Skill suggestions compare the active role's registered skills with the task and acceptance criteria, using names and short catalog descriptions. Existing approved skills are retained, even when lexical score is zero. Suggestions are not added to an approved task automatically. Review and create/reapprove the plan if additional skills are needed. No role reassignment or silent loss of mandatory instructions.

```bash
python -m tools.studio_context_router --vault /private/vault --project demo --task TASK-00000000000000000000000000000000 --required-note State.md
```

Use the actual task ID. MCP studio_context_route returns the same metadata proposal. Both work with existing plans; plans without declared roots produce no automatic note candidates.

## Dispatcher integration

Opt in with --auto-context on studio_dispatch prepare, or auto_context: true on MCP studio_dispatch. The dispatcher merges mandatory notes, ranks optional notes within the declared directories, then uses the existing character-budgeted packer. Required content is never truncated. Optional duplicates and whole notes that do not fit are skipped. A changed candidate digest during assembly refuses the packet. Only the approved active role and skills enter the pack. The preview reports automatic selection and included optional count. Default remains explicit selection. Review all selected context before native handoff.

## Context reuse

studio_pack delta now separately compares included sources, not just considered sources. A previously skipped note becoming included appears as added in the included view. A matching hash means identical decoded content, not proof that the native session retained it or that the provider will cache it. Never omit required content solely because a hash is unchanged. No actual token measurement or host-cache enforcement.

## Validation

Automated fixtures exercise ranking, Portuguese accent normalization, scope boundaries, inactive metadata, mandatory notes, role-scoped skill suggestions, budget handling, dispatch and included-source delta. Native Codex pilot remains deferred.
