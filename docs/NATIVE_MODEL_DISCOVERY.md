# Native model discovery — candidate

Model selection is inside the active host, never between separate IA clients. Codex may expose a native model catalog through its app-server, including model-specific effort options; Claude Code and Antigravity have native selectors and effort controls. Sources reviewed 2026-12-02: [Codex App Server, model/list](https://developers.openai.com/codex/app-server), [Claude Code model configuration](https://code.claude.com/docs/en/model-config), [Antigravity models](https://antigravity.google/docs/models). Client versions, workspace policies, provider settings and account entitlements differ. Do not assume a ChatGPT UI label is a Codex identifier. Do not equate picker visibility with included usage.

## Acquire once, reuse locally

From an installed, trusted native client environment, explicitly request Codex discovery:

```bash
python -m tools.studio_native_catalog discover-codex
```

Save stdout to a private JSON file outside public repositories (use UTF-8). The command initializes the local Codex app-server, requests model/list pages with hidden entries excluded and closes the child. No thread/start, turn/start, login, inference, key reading, provider override, extra subscription or settings change is requested. The native executable may contact its configured service and may use cached catalog data. It is not a network isolation guarantee. Metadata discovery is opt-in; the MCP process never launches a client. The command requires a locally installed Codex and matching active account. Protocol versions and Windows launch behavior have not been runtime-validated.

For Claude Code or Antigravity, obtain the actual selectable model and effort identifiers from that host's current picker. Record a JSON list of objects with exactly model and effort fields (not descriptions, credentials or quotas), then use:

```bash
python -m tools.studio_native_catalog import-picker --host claude --input /private/picker.json
```

For Antigravity use --host antigravity. This is operator-assisted normalization, not automated live discovery. Do not invent effort settings for a model without explicit effort control; such a model is not represented until an appropriate native mapping is defined. A snapshot is a bounded sorted set of model/effort pairs with source, host and timestamp. Maximum 256 pairs; expiry one hour by default. Refresh on account, workspace, provider, model catalog or entitlement changes. No account fingerprint in this version; explicitly verify the active session. Never fabricate freshness by re-importing stale picker data.

## Separate approval and quality policy

Use a private policy file in the existing inventory format (host and pairs). Each policy row has model, effort, tier (joint capability 1–4), effort_rank (1–4), cost_rank (relative estimated consumption 1–100, lower better), available, authorized and included booleans. Set flags true only after confirming the actual account and local allowed usage; included does not mean unlimited. Unknown or unranked pairs cannot be selected. New models appear through discovery before being eligible, and require a deliberate policy assessment; rank changes are not automatically inferred from names. Policy must be maintained by the producer. The catalog may include models requiring additional purchases; the framework ignores them unless the existing free-only policy genuinely allows usage already included without incremental charges.

```bash
python -m tools.studio_intelligence --role gameplay-programmer --host codex --operation implement --complexity standard --risk low --catalog /private/catalog.json --policy /private/policy.json
```

Selection intersects observed pairs and authorized policy before existing sufficiency/cost ranking. A stale/mismatched catalog or absent adequate pair returns a stop action. No silent downgrade. The result includes catalog provenance and SHA-256, not a new attestation. Caller-supplied legacy inventory remains supported only in unbound mode and has no discovery guarantee.

## MCP reuse

At server startup, the operator can bind two private paths:

```bash
python -m tools.studio_mcp --vault ../private-vault --project demo --native-catalog /private/catalog.json --native-policy /private/policy.json
```

The same studio_intelligence tool reads these bounded local JSON files on each call (no repeated upstream discovery). A client cannot override the configured policy by passing inventory_json. The host argument must match both snapshot and policy. Refresh catalog atomically from the operator side; keep files outside version control and restrict access. No new tool, no model invocation or settings write. Relative ranks are not measured token costs.

## Delegation gate

The director must honor stop/escalate and approval flags, use the selected host-native identifier and effort only through supported controls, verify actual effective model/effort and included usage before executing, and record discrepancies. If native controls cannot set the desired pair for a subagent, use an approved manual handoff rather than claiming it ran as requested. Do not generate a role variant for every model, inject unknown settings into native config or automatically start a second client. Future work: host-specific per-task application, structured handoff and usage ledger.

This is candidate implementation; execution tests and real client checks are deferred. No discovery was run against a user's signed-in client during development.
