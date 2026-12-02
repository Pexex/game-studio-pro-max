# Adaptive Intelligence Router — candidate

Choose intelligence per task, not permanently per agent. The 41 role defaults are advisory starting points for standard design, implementation and review; routine work may use a lower profile. Complexity and consequence are separate inputs. The parent director classifies the task; the router is deterministic, not a model-based classifier.

| Profile | Requested capability | Context target (characters) | Output target (characters) |
|---|---|---:|---:|
| T0 | Reviewed deterministic tool | 0 | 0 |
| T1 | Fast / low reasoning | 6000 | 2000 |
| T2 | General / medium reasoning | 10000 | 4000 |
| T3 | Strong / high reasoning | 14000 | 6000 |
| T4 | Strongest authorized / maximum reasoning | 16000 | 8000 |

These are character targets, not actual tokens or enforceable host limits. Preserve mandatory evidence; split work or ask for a larger context if needed. Do not truncate acceptance criteria. Cross-domain work or uncertainty raises the floor to T3; material changes and reviews to T2; high consequences to T3; critical consequences to T4. One failed attempt raises the profile one level, but only after inspecting evidence; two failed attempts stop automatic retry. A deterministic tool may still need independent review.

## Native hosts

Codex, Claude Code and Antigravity are separate native environments. The router does not assume that any named model, effort parameter, subscription entitlement, or cross-provider delegation is available. It returns model=null until a host-specific authorized capability mapping is established. The parent chooses a suitable available model and effort using the host's actual controls, or uses a manual handoff. No direct inference APIs, model downloads, extra paid subscriptions or silent fallback to a weaker model. If a required capability is unavailable, stop and ask. Host-specific model mapping and enforcement are future work.

## Example

```bash
python -m tools.studio_intelligence --role gameplay-programmer --host codex --operation implement --complexity routine --risk low
python -m tools.studio_intelligence --role gameplay-programmer --host codex --operation implement --complexity complex --risk high --material
```

Equivalent MCP tool: studio_intelligence, with the same fields in JSON (cross_domain, uncertain, material, failures optional). All outputs are advisory and authorization=none.

## Cost-aware handoff

1. Use local search, calculations, checks and metadata before invoking an agent.
2. Choose one owner; use additional agents only for distinct work or independent review.
3. Load only selected role, skill, task and necessary project evidence.
4. Record requested profile, actual model/effort if observable, context characters, actual tokens if exposed, attempts and acceptance evidence. Unknown values stay unknown.
5. Escalate on unresolved evidence, not simply on response length. Avoid repeated full-context calls.

No runtime execution or native host validation performed for this candidate; tests deferred. No measured token savings yet.
