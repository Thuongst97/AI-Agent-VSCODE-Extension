# aict-bench

- `tasks/` — 5 tasks (prompts in Vietnamese, starter files), `hidden_x9/` — hidden pytest suites, `ref/` — reference solutions (pass 58/58)
- `harness.py step` — ingests replies, runs tests, writes next payloads to `run/jobs/*.payload.md`; a model must write `*.reply.md`
- `harness.py report` — JSON summary; `harness.py rewind <task:mode>` — redo last step after a harness fix
- `helper.js` — uses the real Token Guard build (`../token-guard/out`) for log trimming, prompts and o200k token counts
- `run/` — full record of this run (every payload, reply, state.json)
- Requires: python3 + pytest, node, token-guard built (`npm install && npm run compile`) next to this folder
