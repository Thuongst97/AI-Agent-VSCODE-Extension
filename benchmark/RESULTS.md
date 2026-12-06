# AICT token benchmark — raw vs @lean (proxy run, 2026-12-06)

Proxy models: Claude Sonnet = "Copilot" (coder), Claude Haiku = "company model" (spec / summaries).
1 run per branch. Tokens counted with o200k_base on the exact payload sent / reply received.
Quality = hidden pytest suites (58 tests), cumulative after every turn; max 1 fix turn per turn.

| Task | Raw tokens (in+out) | Lean tokens | Saving | Company-model tokens | Final tests raw / lean | First-try turns raw / lean |
|---|---:|---:|---:|---:|---|---|
| T1 CAN parser, 4 turns | 16,880 | 6,170 | 63% | 1,363 | 15/15 · 15/15 | 4/4 · 4/4 |
| T2 bugfix + 560-line logcat, 2 turns | 49,920 | 4,182 | 92% | 515 | 8/8 · 8/8 | 2/2 · 2/2 |
| T3 596-line file, 3 turns | 21,506 | 4,013 | 81% | 865 | 9/9 · 9/9 | 3/3 · 2/3 (+1 fix) |
| T4 SOME/IP, 3 turns | 7,218 | 3,438 | 52% | 1,054 | 14/14 · 14/14 | 3/3 · 3/3 |
| T5 8-turn session | 39,277 | 12,560 | 68% | 3,961 | 12/12 · 12/12 | 8/8 · 8/8 |
| **Total** | **134,801** | **30,363** | **77%** | 7,758 | 58/58 · 58/58 | 20/20 · 19/20 |

Input 115,758 → 25,854 (−78%); output 19,043 → 4,509 (−76%).

Only quality regression: T3 turn 1 — the company-model proxy added an invented line to the spec
("eco_mode=False → output same as before"), coder skipped the clamp; fixed after 1 fix turn.
Spec prompt hardened in Token Guard v0.1.3; re-test of that prompt no longer adds the clause (n=1).

Harness bugs found & fixed during the run (all branches re-replayed identically afterwards):
self-import from usage examples, new module constants not merged, bare/new methods not merged into class.

Limitations: proxy models ≠ Copilot / company model; n=1 per branch; raw emulates Copilot attaching the
full current file every turn and excludes Copilot's own system prompt + tool definitions (real raw cost is higher);
subagents were instructed not to read other files but this could not be enforced.

## v0.2 re-run (lean branch only, same raw baseline)

| Task | Raw | Lean v0.1 | Lean v0.2 | Saving v0.2 | First-try turns raw / v0.1 / v0.2 | Final v0.2 |
|---|---:|---:|---:|---:|---|---|
| T1 CAN parser | 16,880 | 6,170 | 5,602 | 67% | 4/4 · 4/4 · 4/4 | 15/15 |
| T2 bugfix + logcat | 49,920 | 4,182 | 4,153 | 92% | 2/2 · 2/2 · 2/2 | 8/8 |
| T3 596-line file | 21,506 | 4,013 | 2,124 | 90% | 3/3 · 2/3 · 3/3 | 9/9 |
| T4 SOME/IP | 7,218 | 3,438 | 3,898 | 46% | 3/3 · 3/3 · 3/3 | 14/14 |
| T5 8-turn session | 39,277 | 12,560 | 9,789 | 75% | 8/8 · 8/8 · 8/8 | 12/12 |
| **Total** | **134,801** | **30,363 (−77%)** | **25,566 (−81%)** | | 20/20 · 19/20 · 20/20 | 58/58 |

Company-model tokens: v0.1 7,758 → v0.2 3,323 (spec rewrite only for prompts ≥150 tokens).
T4 is slightly worse than v0.1 (longer first answer); with n=1 per branch this is within run-to-run noise.

## v0.3 — company model down, helper = cheapest Copilot model (helper tokens counted)

Scenario: the company endpoint is unavailable, so Token Guard falls back to the cheapest Copilot model
(auto ranking: GPT-6 Luna → Claude Haiku 5.5, $0.10 in / $0.50 out per 1M). Only `summary` runs on Copilot
(default `copilotTasks`); spec rewrite and router are off. Main model priced as Claude Sonnet 5.5 ($2 / $10 per 1M).

| Task | Raw tokens | v0.3 main | v0.3 helper (Copilot) | v0.3 total | Saving | Tests | First-try | Cost raw → v0.3 |
|---|---|---|---|---|---|---|---|---|
| T1 CAN parser (4 turns) | 16,880 | 5,542 | 0 | 5,542 | −67% | 15/15 | 4/4 | $0.074 → $0.019 |
| **T2 logcat bugfix (560-line log)** | 49,920 | 4,153 | 0 | 4,153 | **−92%** | 8/8 | 2/2 | $0.108 → $0.010 |
| **T3 large file (596 lines)** | 21,506 | 2,119 | 0 | 2,119 | **−90%** | 9/9 | 3/3 | $0.055 → $0.007 |
| T4 SOME/IP (3 turns) | 7,218 | 3,360 | 0 | 3,360 | −53% | 14/14 | 3/3 | $0.034 → $0.013 |
| **T5 long session (8 turns)** | 39,277 | 9,810 | 2,307 (1,339 in / 968 out) | 12,117 | **−69%** | 12/12 | 8/8 | $0.152 → $0.035 |
| **Total** | **134,801** | 24,984 | 2,307 | **27,291 (−80%)** | | **58/58** | **20/20** | **$0.422 → $0.084 (−80%)** |

Notes
- Helper cost is ~$0.0006 for the whole run (0.7% of v0.3 cost): in money, the cheap Copilot helper is almost free.
- In raw token count (AICT style) the summary adds 2.3k tokens to T5: v0.2 (free company helper) was −81%, v0.3 is −80%.
  If a contest counts helper tokens 1:1, set `tokenGuard.helper.provider = off` for short sessions.
- Most of the saving is deterministic (log trimming, masking old code, current code from disk) and needs no helper at all.
- n=1 per branch; prices from the GitHub Copilot model price table (copy dated 2026-10-26), may change.
