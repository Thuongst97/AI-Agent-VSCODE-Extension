## Token Guard v0.3.3

VS Code chat participant `@lean` that cuts Copilot token usage while keeping quality.

### Install
Download `token-guard-0.3.3.vsix` → VS Code `Extensions` → `…` → `Install from VSIX…`
(or `code --install-extension token-guard-0.3.3.vsix`).

### What's new
- New Token Guard icon for the `@lean` chat participant and the Extensions view.
- All hints, menus and settings in English.
- Helper fallback: when the company model is unavailable, Token Guard switches to a cheap Copilot model (5-min cooldown, then retries the company model).
- Model picker in Settings (`Token Guard: Select Helper Model` / `Select Lean Model`).
- **Auto** = cheapest Copilot model: GPT-6 Luna → Claude Haiku 5.5 → GPT-5.4 nano → flash/mini models.

### Benchmark (5 tasks, helper tokens counted)
- Tokens: 134.8k → 27.3k (**−80%**); cost estimate $0.42 → $0.084.
- Quality: 58/58 hidden tests, 20/20 turns correct on first try.
- Heavy tasks: logcat bugfix −92%, large file −90%, 8-turn session −69%.
- Details: `benchmark/RESULTS.md`. Prices from the GitHub Copilot price table (2026-10-26), may change.
