# Mermaid sequenceDiagram

Start the Mermaid fence with `sequenceDiagram`. Use simple unique participant
IDs and `participant API as Display Name` for labels that need spaces or
punctuation. Declare actors with `actor` when supported by the request.

- Write calls as `A->>B: method(args)`, asynchronous sends as `A-)B: event`
  and explicit returns as `B-->>A: result`. Preserve call order and direction.
- Use `alt condition` / `else other` / `end` for alternatives, `opt` for a
  single optional branch, `loop` for repetition and `par` / `and` for
  parallel work. Close each block with `end`. Keep exceptions on the
  evidenced path. Use balanced activate/deactivate pairs only if needed.
- Show a state change with `Note right of B: state` or `Note over A,B: state`
  at the relevant step, including inside state-only branches. Use `<br/>`
  for a break in a note. A `%%` source comment is invisible.
- Keep one statement per line. Escape literal semicolons in text as `#59;`.
  No ZenUML annotations, braces, styling or postprocessing.

```mermaid
sequenceDiagram
    Client->>API: lookup(id)
    API->>DB: find(id)
    DB-->>API: result
    alt found
        Note right of API: cache updated
        API-->>Client: success
    else missing
        API-->>Client: failure
    end
```
