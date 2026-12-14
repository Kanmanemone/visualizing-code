# Stage 3 Interactions & Contradiction Review

Stage 3 consumes the confirmed Stage 2 abstraction tree read-only (`scripts/interactions.py`).

## What the agent supplements
- Only fields left unresolved by Stage 1/2 facts (e.g. `sort`: `synchCall`, `asynchCall`, `asynchSignal`, `createMessage`, `deleteMessage`, `reply`, or `null` for pure state notes; `replyTo`; `controlPath` branches/loops/parallel paths; `predecessors`).
- Never re-scan files outside the allowed scope or re-query already-confirmed reference facts.
- Keep `sender`, `receiver`, `sort`, and `implementation` statuses independent (`confirmed` vs `unresolved`). For example, a synchronous call to an interface whose concrete class is out of scope has `sort: "confirmed"` and `implementation: "unresolved"`.

## Unresolved vs Contradiction
- **Unresolved (`statusByField[field] == "unresolved"`)**: allowed to publish; keep the declared target and surface the unresolved status in the Messages entry.
- **Contradiction**: an interaction conflicts with the confirmed Stage 2 node or its evidence. Send **only** the affected `nodeId` and its `evidenceRefs` back to Stage 2, refresh only dependent outputs, and halt publishing while any contradiction remains unresolved.

## Natural-language summaries & participants
- Write conditions (`controlPath`) and action labels in concise natural language (the user's language) instead of dumping raw code formulas or multi-line math into `alt`/`opt`/`Note`. Keep real API/method names only where they clarify the call.
- Never promote internal state variables or local values (e.g. `extraTopPx`) to participants; keep only actual collaborating roles/components.
- For code-based requests (`kind` is `code`/`source`/`pasted`), pass `stageSteps` (1-based abstraction step numbers from `*.stage.md`, e.g. `[1]`) on each event (defaults to `confirmedTree[nodeId].revealOrder`). Renderers automatically prefix labels as a single `n. …`.

## Rationale (`evaluations`) verification rules
- Provide one `evaluations` entry per event (`occurrenceRefs: ["eN"]`) so every arrow in `### Sequence` is verifiable in `### Rationale - Messages`.
- For code, pass the existing `codeDocPath` relative to the project root. Keep its generated `work/manifest.json` and `work/confirmed-tree.json` beside the document. The script builds **발췌한 코드** from the final source pane, step ownership and existing evidence links, inserting `...` between noncontiguous runs. Do not re-read code for excerpts, transcribe snippets, choose omission points or add excerpt-only ranges. Use the existing source path and `#Lstart-Lend` or pasted `itemId`. If a message has no links its stage numbers select the lines.
- **`rationale`**: Never paraphrase the arrow label. Cite the concrete code symbol, call expression, condition expression, and ordering fact that proves the diagram's direction, branch, and order are accurate (e.g., `` `alignAboveIme`가 `if (isBottomCardAtBottom(key) && imeBottomPx < imeTargetPx)` 분기에서 `syncBottomCardWithIme`를 호출함 ``).
- **`limitations`**: Leave empty (`""`) for ordinary confirmed calls and standard/framework APIs. Fill it **only** when something affecting diagram accuracy is genuinely unresolved or inferred (e.g., interface/callback target whose concrete implementation is not in scope, indeterminate async completion order, or omitted condition in a natural-language prompt).
- **`controlEvaluations`** (for every `controlPath` branch `A., B., C., ...`): pass `[{"controlKey": "<kw>:<cond>", "rationale": "<why abstracted to this natural-language label>", "links": [{"href": "...#L..."}]}]`. For code, reuse the evidence link starting at the relevant condition. These appear in **Rationale - Control Flow**. Use branchId to distinguish repeated conditions. The script adds the branch letters and links.

## Generating the final document (`scripts/generate.py`)
Always generate the saved `.sequence.md` through `scripts/generate.py` so folding controls, hover CSS, and rationality evaluations are emitted consistently (never hand-write a bare fence when Python can run):

```text
python -B <skill>/scripts/generate.py <payload.json> --root . --renderer <mermaid|zenuml> --mode <new|regenerate> [--existing <path>] [--request-summary "<summary>"]
```

Minimal `<payload.json>` contract:

```json
{
  "kind": "code",
  "slug": "login-flow",
  "codeDocPath": ".visualizing-code/login-flow.stages/login-flow.stage.md",
  "participantRoles": {
    "App": "로그인 요청을 시작하는 진입점",
    "Store": "토큰 발급과 저장을 조율하는 저장소",
    "Cache": "발급된 토큰을 조회하는 캐시"
  },
  "confirmedTree": [
    {"id": "G", "parent": null, "depth": 0, "purpose": "토큰을 발급하고 저장한다.", "with": [], "sep": [], "sourceRefs": [], "revealOrder": 1}
  ],
  "events": [
    {"occurrenceId": "e1", "nodeId": "G", "sender": "App", "receiver": "Store", "label": "토큰 발급 요청", "stageSteps": [1], "sort": "synchCall", "implementationUnresolved": true},
    {"occurrenceId": "e2", "nodeId": "G", "sender": "Store", "receiver": "Cache", "label": "캐시 조회", "stageSteps": [2, 3, 4], "sort": "synchCall"}
  ],
  "evaluations": [
    {"nodeId": "G", "occurrenceRefs": ["e1"], "summary": "토큰 발급 요청", "rationale": "지정 범위 내 인터페이스 호출 확인", "limitations": "실제 구현체는 범위 밖", "links": [{"href": "Login.kt#L3", "label": "Login.kt:3"}]},
    {"nodeId": "G", "occurrenceRefs": ["e2"], "summary": "캐시 조회", "rationale": "발급 전 캐시 조회", "links": [{"href": "Login.kt#L4"}]}
  ]
}
```

For `kind: "description"`, omit `codeDocPath` and leave `links: []`. For pasted code without file paths, set `kind: "pasted"`, pass `anchors` from `stages.py` manifest, and link via `{"itemId": "<item-id>"}`.
