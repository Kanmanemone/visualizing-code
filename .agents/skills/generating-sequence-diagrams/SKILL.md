---
name: generating-sequence-diagrams
description: Generate sequence diagrams from a process description or code using Mermaid sequenceDiagram or ZenUML. Use for runtime calls, branches, loops and returns. For structural dependencies use generating-architecture-views.
---

# Generating sequence diagrams

## Settings

Run scripts from the project root by full path (`python`, `py -3`, `python3` on Windows; `python3`, `python`, `py -3` elsewhere). Run `scripts/read_settings.py` fresh every time; never edit `settings.jsonc`. Per-request overrides apply only to that request. If the script fails, use `settings.schema.json` defaults and add `⚙️ 설정 안내: settings.jsonc 설정 스크립트를 실행하지 못해 모든 값을 기본값으로 사용`. Append all script notices unchanged.

The Control Flow and Messages sections use controlFlow.display and messages.display independently (hidden, plain, collapsed, expanded). The hover.enabled switch affects the popup only. The generator derives links and hover content from the visible sections.

## Request classification

- Follow-up/update to an existing sequence → regeneration (keep slug/path).
- Self-contained request → new; unrelated filename collision → `-2`, `-3`, etc.
- Ask if ambiguous before touching files.

## Analyze the flow once

- **Code / pasted snippet**: stay strictly inside the user-specified scope; ask only for missing scope without reading unrelated files. Prepare and abstract **once** via `revealing-code-step-by-step/scripts/stages.py prepare-source` + `build` to get the confirmed tree and stepwise code doc.
- **Complete description**: skip code prep and never link workspace files. Build an event tree with unique event IDs and sentence refs, validate via `stages.py` (`validate_description_tree`), and pass the confirmed tree to Stage 3 (`scripts/interactions.py`, `references/interactions.md`).

Keep the same confirmed tree and occurrence order across renderers:
- Include only stated or evidenced participants, messages, returns, branches, loops, and exceptions; never invent scaffolding, out-of-scope implementations, or participants from internal state variables.
- Summarize conditions and actions in natural language rather than dumping raw code formulas into labels or notes; preserve real identifiers where needed (`snake_case` for invented names in caseless scripts). Separate state/notes from short labels; draw self-calls only for real self-calls. Never truncate large flows or propose splitting.
- Ask one targeted question only when caller/receiver or ordering is missing (FR-007). If only a concrete implementation is unresolved, proceed and mark that field unresolved.

## Render and check

Resolve `diagram.renderer` from request first, then settings (`mermaid` or `zenuml`). Read only the selected reference:
- `mermaid` — [Mermaid sequence syntax](references/mermaid.md) (`sequenceDiagram`; skip ZenUML-only syntax checks).
- `zenuml` — [ZenUML syntax](references/syntax.md) (`zenuml`).

Verify all events, directions, nesting, and syntax; fix omissions/inventions before saving. Always emit the final document through `scripts/generate.py` using the JSON payload contract in [references/interactions.md](references/interactions.md) so folding controls, hover, and evaluations are included (never hand-write a bare fence when Python can run). Without filesystem access, pass `--no-fs` and return only the output.

## Save and log

1. Save new files as `.visualizing-code/<slug>.sequence.md` (kebab-case; `-2`, `-3` on collision; ensure `.visualizing-code/` is in `.gitignore`). Regeneration replaces the original path (including legacy `.zenuml/<slug>.md`) without carrying old style blocks.
2. Run selected finishing steps, then write the relevant-turn summary to a temp UTF-8 file and run `append_feedback.py <output> <log.directory>/<filename> <request file> --mode=<new|append>` once on success (fallback: [references/feedback-log.md](references/feedback-log.md)).
3. Reply with only the result file link(s) and required notices (code requests: sequence + stepwise code doc; description requests: sequence only).

## Out of scope

- Non-sequence diagrams, unrelated format conversion (switching sequence renderers is supported), and image rendering (Markdown is primary).
