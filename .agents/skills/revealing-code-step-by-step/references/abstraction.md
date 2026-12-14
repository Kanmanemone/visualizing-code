# Common Scope Abstraction (`outline.json`)

Shared rules for deciding `s`, `with`, and `sep` in both architecture-view (`prepare`) and direct-source (`prepare-source`) workflows, as well as description event trees.

- Walk scopes innermost first (post-order), ending at the root. A folded `⟨#k⟩` refers to the `s` already written for scope `#k`.
- **`s`** (every scope except root): one Korean purpose sentence ending in `~한다.`, at most 45 characters. State *why* the scope exists, never a comma/conjunction (`~하고`, `~며`) list of children. No unshown identifiers, no `⟨⟩`, and never copy the node's responsibility line.
- **`with`** (optional, never on root): short, obvious children (pass-through args, trivial one-line calls) that open together with the parent scope. Never put a child in `with` if it depends on a name declared inside a folded `sep` group.
- **`sep`**: purpose-grouped children kept as `⟨n. s⟩` and unfolded later. There is **no fixed upper bound** on group count per scope—group by shared purpose, including non-adjacent siblings that belong to one story. Omit `s` only when a group holds a single child scope and reuses its `s`.
- Every child index `1..k` must appear **exactly once** across `with` and `sep` with no gaps, duplicates, or cycles. One-line `=` attached declarations are never grouped.
- Do not re-query already-confirmed reference facts printed with the scope listing; keep unresolved targets marked unresolved rather than guessing outside the allowed range.
