---
name: generating-sequence-diagrams
description: Generate sequence diagrams from a process description or code using Mermaid sequenceDiagram or ZenUML. Use for runtime calls, branches, loops and returns. For structural dependencies use generating-architecture-views.
---

# Generating sequence diagrams

## Settings

Run scripts from the project root by full path. Find Python 3.9+ once: on Windows
try `python`, `py -3`, `python3`; elsewhere try `python3`, `python`, `py -3`.
Run `scripts/read_settings.py` fresh every time. Do not edit settings or parse
settings.jsonc yourself. A value in the current request overrides settings for that request.

If the script cannot run, read the defaults from settings.schema.json and add:
`⚙️ 설정 안내: settings.jsonc 설정 스크립트를 실행하지 못해 모든 값을 기본값으로 사용`.
Append the script's notice lines unchanged to the chat response.

## Request classification

- A follow-up or an explicit update to an existing sequence is regeneration and keeps its slug.
- A self-contained process request is new.
- An unrelated new request whose sequence filename exists uses `-2`, `-3`, etc.
- If conversation context cannot distinguish these, ask before touching a file.

## Analyze the flow once

For a codebase request, inspect the code first and ground each step in source
evidence. Establish participants, caller and receiver, ordered calls and
returns, state changes and control flow before choosing output syntax.
Keep the same facts and order across renderers. No intermediate file is needed.

- Use only stated or clearly implied participants, messages, returns, branches,
  loops, and exception handling. Never invent scaffolding to complete the story.
- Preserve real identifiers exactly. Write invented actor/behavior names and
  comments in the user's language; for scripts without letter case, use
  `snake_case` for invented multi-word names.
- Keep explanations and state changes separate from short message labels.
  Only draw self-calls for real calls to the same participant.
- Generate a faithfully large flow when requested. Do not truncate it, warn about
  length, or propose splitting it.
- If caller direction or a structural condition is ambiguous, ask one targeted
  question. Do not ask about cosmetic naming or ordering.

## Render and check

Resolve `diagram.renderer` from this request first, then the resolved settings.
A request for native Mermaid selects `mermaid`, a request for ZenUML
selects `zenuml`. Do not persist overrides. Read only the selected reference.

- `mermaid` — [Mermaid sequence syntax](references/mermaid.md). Begin with
  `sequenceDiagram`. Ignore `diagram.style`. Skip all ZenUML finishing scripts,
  comment checks and CSS.
- `zenuml` — [ZenUML syntax](references/syntax.md). Begin with `zenuml`.
  Follow its nesting and comment rules and run its finishing steps after saving.

Check that every event is supported, directions and nesting match the flow,
and the selected syntax is valid. Correct omissions and invented details.
Write exactly one fenced `mermaid` block with the selected first line.
With no filesystem, return only that block and skip logging.

## Save and log

1. Save new diagrams as `.visualizing-code/<slug>.sequence.md` using a short
   English kebab-case slug. For collisions use `<slug>-2.sequence.md`, etc.
   Ensure `.visualizing-code/` is ignored once in the project .gitignore.
   Regeneration replaces the entire target at its original path, including
   legacy `.zenuml/<slug>.md` files, even when changing renderer. Never move
   unrelated files or carry a previous style block into a fresh fence.
2. Complete any finishing steps for the selected syntax before logging.
3. Write only the relevant-turn request summary to a temporary UTF-8 text file.
4. Resolve the log as `<log.directory>/<output filename>`, then run
   `append_feedback.py <output> <resolved log path> <request file>
   --mode=<new|append>`. Use `new` for initial/colliding requests and `append`
   for regeneration. The helper consumes the request file and copies the saved
   output verbatim; do not reproduce it yourself on success.
5. If the helper fails, read
   [references/feedback-log.md](references/feedback-log.md) and preserve the
   existing append-only contract manually.
6. Reply with only the relative file link and any required notices.

The request summary gathers every turn since the previous round that shaped the
diagram, including clarification, and omits unrelated talk. Changing
`log.directory` never moves old logs; regeneration starts Round 1 when no log
exists at the current location.

## Out of scope

- Non-sequence diagrams.
- Converting unrelated diagram formats. Switching sequence renderers is supported.
- Rendering an image; the saved Markdown is the primary DSL output.
