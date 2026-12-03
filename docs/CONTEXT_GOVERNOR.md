# Context Governor — opt-in framework limits

The existing Context Router selects approved sources; the Governor bounds the actual framework-generated material. It does not replace role selection, independent review, source evidence or native host controls. No tokenizer or inference required.

## Per-dispatch limits

Add this object as context_limits to an individual task specification in the existing runtime plan request. All four fields are required. Values below are illustrative, not universal defaults.

```json
{
  "max_pack_chars": 10000,
  "max_brief_bytes": 18000,
  "max_sources": 12,
  "max_result_bytes": 6000
}
```

Alternatively pass a private JSON file containing just this object to dispatch prepare --context-limits. Ranges: pack 1000–200000 characters, brief 1000–524288 UTF-8 bytes, included sources 1–128, result 512–524288 compact JSON UTF-8 bytes. The effective pack cap is the smaller of the profile cap and the requested cap. Optional notes may be omitted under the existing character budget; required sources are never silently truncated or deduplicated. If mandatory text cannot fit, or the full brief or source count exceeds the chosen limit, preparation stops. Revise the approved scope or limits rather than remove essential evidence. No automatic model upgrade.

The plan includes a compact report: selected text characters/bytes, complete brief characters/bytes and digest, mandatory/optional source counts, omitted optional sources and exact-body redundancy count. The same renderer is used before reservation and at export. Limits are bound to the dispatch digest and the runtime's approved wave; checks repeat at reservation and handoff. Legacy requests without limits remain supported. The result inspector flags an oversized compact JSON result and disallows normal completed settlement through the runtime, rather than truncating the result. This is post-execution inspection; failed/abandoned attempts can still be accounted for.

The full worker brief excludes controller envelopes but includes instructions, scope, context and the result template. It does not count extra host system instructions, injected role definitions, tools, subsequent tool responses or repeated requests. Native overhead and native tokens are unknown. No claim of native hard caps, actual token savings, or host permission enforcement. Use approved scoped reads, compact T0 outputs and telemetry for further evaluation.

## Controller prompt

"Set explicit context_limits for the proposed task based on its required evidence and profile. Preview the plan and show the compact governor report; stop if mandatory evidence cannot fit or limits are exceeded. Review before reserving, export only the compact brief, verify its digest/size, and inspect the untruncated result. Keep full operational envelopes private. Distinguish framework size from native overhead and measured tokens. Do not increase limits or remove required evidence automatically."
