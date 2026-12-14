#!/usr/bin/env python3
"""Wrap a sequence fence with a Mermaid-parity HTML+CSS interactive stage and Mermaid fallback (Spec 001 FR-031)."""

import html
import json
import re

import folding as fl
from render_mermaid import OKABE_ITO, _display_label

REFOLD = '<button type="button" hidden class="seq-refold" aria-label="접기"></button>'
STYLE_SUMMARY = '이 문서에 적용되지 못한 &lt;style&gt; 코드 (<a href="https://github.github.com/gfm/#disallowed-raw-html-extension-">관련 GFM 공식 문서</a>)'


def _safe_id(text):
    return re.sub(r"[^A-Za-z0-9_-]", "_", str(text))


def _descendants(confirmed_tree, root_id):
    children_map = {}
    for n in confirmed_tree:
        if n.get("parent"):
            children_map.setdefault(n["parent"], []).append(n["id"])
    out, stack = [], list(children_map.get(root_id, []))
    seen = set()
    while stack:
        cur = stack.pop(0)
        if cur in seen:
            continue
        seen.add(cur)
        out.append(cur)
        stack.extend(children_map.get(cur, []))
    return out


def _contiguous_group_runs(segments):
    """Merge consecutive segments of the same groupId (across controlPath branches) into toggleable runs."""
    runs_by_group = {}
    cur_gid = None
    cur_refs = None
    for s in segments:
        gid = s["groupId"]
        refs = list(s["occurrenceRefs"])
        if not refs:
            continue
        if gid == cur_gid and cur_refs is not None:
            cur_refs.extend(refs)
        else:
            cur_gid = gid
            cur_refs = list(refs)
            runs_by_group.setdefault(gid, []).append(cur_refs)
    return runs_by_group


PLAIN_CONTROL_LABELS = {
    "alt": "when",
    "opt": "if",
    "loop": "while",
    "par": "parallel",
    "and": "parallel",
}


def _frame_kw_cond(frame, control_labels="plain"):
    kw, _, cond = frame.partition(":")
    kw = "alt" if kw == "if" else kw.strip()
    if control_labels == "plain":
        kw = PLAIN_CONTROL_LABELS.get(kw, kw)
    return kw, cond.strip()


def _alpha_label(idx):
    """Convert 1-based index to Excel-style lowercase letters: 1->a, 26->z, 27->aa."""
    out = []
    n = int(idx)
    while n > 0:
        n, rem = divmod(n - 1, 26)
        out.append(chr(ord("a") + rem))
    return "".join(reversed(out))


def list_control_branches(interactions, control_labels="plain"):
    """Identify branches by occurrence, even when distinct frames repeat a condition."""
    path, branches = [], []
    for pos, it in enumerate(interactions, 1):
        target = it.get("controlPath") or []
        common = 0
        while common < min(len(path), len(target)) and path[common]["key"] == target[common]:
            common += 1
        previous = path[common] if common < len(path) else None
        del path[common:]
        for key in target[common:]:
            kw, cond = _frame_kw_cond(key, control_labels)
            idx = len(branches) + 1
            divider = previous and (previous["key"].partition(":")[0], key.partition(":")[0]) in {
                ("if", "else"), ("alt", "else"), ("else", "else"), ("par", "and"), ("and", "and")
            }
            br = dict(idx=idx, letter=_alpha_label(idx), key=key, kw=kw, cond=cond.replace('`', ""),
                      frame=previous["frame"] if divider else idx, positions=[])
            branches.append(br)
            path.append(br)
            previous = None
        for br in path:
            br["positions"].append(pos)
    return branches


def _jump(key, enabled):
    if not enabled:
        return ""
    return f'<a hidden class="seq-jump" href="#seq-{key}" aria-label="근거로 이동"></a>'


def _build_stage_rows(participants, interactions, color_by_actor, groups, branches, evaluation_md):
    """The DOM follows fold ownership. Grid rows preserve chronology across disjoint runs."""
    p_index = {p["id"]: i for i, p in enumerate(participants)}
    n_p = max(len(participants), 1)
    include_steps = any(it.get("stageSteps") for it in interactions)
    paths = {pos: [] for pos in range(1, len(interactions) + 1)}
    for br in branches:
        for pos in br["positions"]:
            paths[pos].append(br)
    rows = []
    message_row = {}
    frames = {}
    for pos, path in paths.items():
        for depth, br in enumerate(path, 1):
            if br["positions"][0] == pos:
                frames.setdefault(br["frame"], [len(rows) + 1, depth, []])[2].extend(br["positions"])
                rows.append((pos, br, path[:depth]))
        rows.append((pos, None, path))
        message_row[pos] = len(rows)

    # A frame belongs to the deepest fold that contains all of its events.
    content = {None: []}
    content.update({first: [] for first in groups})

    def owner(positions):
        return next((first for first, g in reversed(groups.items())
                     if g["hidden"].issuperset(positions)), None)

    for idx, (start, depth, positions) in frames.items():
        end = message_row[max(positions)] + 1
        content[owner(positions)].append(
            f'<div class="seq-frame seq-cf-{idx}" style="grid-row:{start}/{end};--d:{depth};"></div>'
        )

    show_branches = "### Rationale - Control Flow" in evaluation_md
    show_messages = "### Rationale - Messages" in evaluation_md
    for row, (pos, br, path) in enumerate(rows, 1):
        it = interactions[pos - 1]
        sender_id = it.get("sender") or ""
        c = color_by_actor.get(sender_id, OKABE_ITO[0])
        style = f"grid-row:{row};"
        branch_path = " ".join(b["letter"] for b in path)
        state = f' data-path="{branch_path}" data-owner="{path[-1]["letter"]}"' if path else ""
        if br:
            idx, letter = br["idx"], br["letter"]
            key = f"br-{letter}"
            role = "head" if idx == br["frame"] else "div"
            kw, cond = html.escape(br["kw"]), html.escape(br["cond"])
            cond_span = f'<span class="seq-frame-cond">[{cond}]</span>' if cond else ""
            jump = _jump(key, show_branches)
            content[owner(br["positions"])].append(
                f'<div{state} class="seq-frame-{role} is-toggle" '
                f'data-branch="{letter}" id="seq-diagram-{key}" style="{style}--d:{len(path)};--fc:{c};">'
                f'<button class="seq-set" type="button" tabindex="-1" aria-label="{letter.upper()}. {kw} {cond} 취소선 적용"></button>'
                f'<span class="seq-frame-tag">{letter.upper()}. {kw}</span>{cond_span}'
                f'<button type="button" class="seq-clear" tabindex="-1" aria-label="{letter.upper()}. {kw} {cond} 취소선 해제"></button>{jump}</div>'
            )
            continue

        receiver_id = it.get("receiver") or sender_id
        s_idx = p_index.get(sender_id, 0)
        r_idx = p_index.get(receiver_id, s_idx)
        occ_id = html.escape(str(it.get("occurrenceId") or f"occ-{pos}"), quote=True)
        label_text = html.escape(_display_label(it, include_steps) or "")

        key = f"msg-{occ_id}"
        jump = _jump(key, show_messages)
        toggle = ' is-toggle' if pos in groups else ''
        tri = '<span class="seq-tri" aria-hidden="true"></span>' if toggle else ''
        lbl_html = (f'<div class="seq-caption" id="seq-diagram-{key}">'
                    f'<span class="seq-lbl{toggle}">{tri}<span>{label_text}</span>{REFOLD if toggle else ""}</span>{jump}</div>')
        out = content[owner([pos])]
        if s_idx == r_idx:
            cx_pct = (s_idx + 0.5) / n_p * 100.0
            out.append(
                f'<div class="seq-msg is-self seq-occ-{pos}" data-occ="{occ_id}"{state} style="{style}--c:{c};--cx:{cx_pct:.4f}%;">'
                f'<div class="seq-self-wrap">{lbl_html}<div class="seq-self-loop"></div></div></div>'
            )
        else:
            left_pct = (min(s_idx, r_idx) + 0.5) / n_p * 100.0
            width_pct = abs(r_idx - s_idx) / n_p * 100.0
            dir_cls = "is-ltr" if s_idx < r_idx else "is-rtl"
            reply_cls = " is-reply" if it.get("sort") == "reply" else ""
            out.append(
                f'<div class="seq-msg seq-occ-{pos}" data-occ="{occ_id}"{state} style="{style}--c:{c};--l:{left_pct:.4f}%;--w:{width_pct:.4f}%;">'
                f'<div class="seq-span">{lbl_html}<div class="seq-arrow {dir_cls}{reply_cls}"></div></div></div>'
            )

        if pos in groups:
            groups[pos]["summary"] = out.pop()
            out.append(pos)

    def render(first):
        for item in content[first]:
            if isinstance(item, str):
                yield item
            else:
                group = groups[item]
                opened = " open" if group["open"] else ""
                yield f'<details class="seq-fold" id="{group["cid"]}"{opened}><summary>{group["summary"]}</summary>'
                yield from render(item)
                yield '</details>'

    return "\n".join(render(None))


def render_participants_section(participants, color_by_actor, participant_roles=None):
    """Render a concise ### Sequence legend before the diagram with plain Okabe-Ito background highlights (FR-034)."""
    if not participants:
        return ""
    roles = participant_roles or {}
    lines = ["### Sequence", ""]
    for p in participants:
        c = color_by_actor.get(p["id"], "#888")
        name = html.escape(p["displayName"])
        role = str(roles.get(p["id"]) or p.get("role") or "").strip()
        badge = f'<strong style="background:color-mix(in srgb,{c} 24%,transparent);padding:0 3px;">{name}</strong>'
        lines.append(f"- {badge} — {html.escape(role)}" if role else f"- {badge}")
    return "\n".join(lines)


def wrap_preview_document(fence, renderer, confirmed_tree, participants, interactions, segments,
                          hover_css="", evaluation_md="", participant_roles=None, stage_doc_href=None,
                          control_labels="plain", control_branches=None):
    """Assemble full Markdown with a Mermaid-parity HTML+CSS interactive stage and Mermaid fallback."""
    if renderer not in ("mermaid", "zenuml"):
        raise ValueError(f"지원하지 않는 렌더러: {renderer}")

    occ_index = {it["occurrenceId"]: i + 1 for i, it in enumerate(interactions)}
    runs_by_group = _contiguous_group_runs(segments)
    desc_map = {n["id"]: _descendants(confirmed_tree, n["id"]) for n in confirmed_tree}

    roots = [n for n in confirmed_tree if n.get("depth", 0) == 0]
    synthetic_root_id = None
    if len(roots) == 1:
        r0 = roots[0]
        r0_direct = [r for run in runs_by_group.get(r0["id"], []) for r in run]
        child_groups = [n for n in confirmed_tree if n.get("parent") == r0["id"]]
        if not r0_direct and any(
            bool(desc_map[c["id"]]) or sum(len(run) for run in runs_by_group.get(c["id"], [])) > 1
            for c in child_groups
        ):
            synthetic_root_id = r0["id"]

    color_by_actor = {p["id"]: OKABE_ITO[i % len(OKABE_ITO)] for i, p in enumerate(participants)}

    open_init = fl.initial_open_state(confirmed_tree)
    if synthetic_root_id:
        for n in confirmed_tree:
            if n.get("parent") == synthetic_root_id:
                open_init[n["id"]] = True

    groups = {}
    for n in sorted(confirmed_tree, key=lambda n: n.get("depth", 0)):
        gid = n["id"]
        if gid == synthetic_root_id:
            continue
        runs = runs_by_group.get(gid, [])
        own = {occ_index[r] for run in runs for r in run}
        children = {occ_index[r] for child in desc_map[gid]
                    for run in runs_by_group.get(child, []) for r in run}
        if len(own | children) < 2:
            continue
        first = min(own | children)
        hidden = (children | {occ_index[r] for run in runs for r in run[1:]}) - {first}
        if hidden:
            groups.setdefault(first, dict(cid=f"seq-g-{_safe_id(gid)}", hidden=hidden,
                                          open=open_init.get(gid, True)))

    if control_branches is None:
        control_branches = list_control_branches(interactions, control_labels)
    rows_html = _build_stage_rows(participants, interactions, color_by_actor, groups,
                                  control_branches, evaluation_md)
    n_p = max(len(participants), 1)
    min_canvas_w = max(n_p * 165, 480)

    actor_cells = "\n".join(
        f'<div class="seq-actor-cell seq-col-{i}" style="--c:{color_by_actor[p["id"]]};">'
        f'<div class="seq-actor">{html.escape(p["displayName"])}</div></div>'
        for i, p in enumerate(participants, 1)
    )
    lifeline_cols = "\n".join(
        f'<div class="seq-col seq-col-{i}" style="--c:{color_by_actor[p["id"]]};"><span class="seq-line"></span></div>'
        for i, p in enumerate(participants, 1)
    )

    wrapper_cls = f"seq-{renderer}"
    css = [
        'hr.seq-style-divider, details.seq-preview-style { display: none !important; }',
        '@supports selector(:has(*)) and selector(::details-content) {',
        '@scope (.seq-document) {',
        ':scope .seq-jump { display: inline-grid !important; place-items: center; width: 19px; height: 19px; border-radius: 5px; color: inherit; opacity: .55; text-decoration: none; font: 14px/1 "Segoe UI Symbol", sans-serif; cursor: pointer; position: relative; z-index: 10; }',
        ':scope .seq-jump::after { content: "📄"; }',
        ':scope h4 .seq-jump { margin-inline-start: 5px; vertical-align: middle; }',
        ':scope h4 .seq-jump::after { content: "🗺️"; }',
        ':scope .seq-jump:is(:hover,:focus-visible) { opacity: 1; background: color-mix(in srgb, currentColor 10%, transparent); text-decoration: none; }',
        ':scope [id^="seq-"] { scroll-margin: 48px; }',
        ':scope { display: flex; flex-direction: column; }',
        ':scope li { overflow-wrap: anywhere; }',
        ':scope li > pre { overflow-x: auto; }',
        ':scope li > pre, :scope li > pre code { white-space: pre; word-break: normal; overflow-wrap: normal; }',
        ':scope > .seq-fallback, :scope > details.seq-preview-style > summary { display: none !important; }',
        ':scope > details.seq-preview-style { display: block !important; order: -1; margin: 0; padding: 0; border: none; }',
        ':scope > details.seq-preview-style::details-content { content-visibility: visible !important; display: block !important; }',
        ':scope .seq-preview[hidden] { display: block !important; }',
        '}',
        # VS Code replaces fragment navigation with scrollIntoView(). Keep the
        # revealed state after focus leaves, until native details takes over.
        '@keyframes seq-reveal { to { --refold: block; --reveal: var(--parent-visibility, visible); --arrow: "▼\\fe0e"; } }',
        '@scope (body.vscode-body .seq-document) {',
        ':scope > details:not([open],.seq-preview-style), :scope .seq-fold:not([open]) { animation: seq-reveal 1ms forwards paused; }',
        # A revealed details is still natively closed. The first press clears
        # its visual state without also activating the native summary.
        ':scope details { --refold: none; }',
        ':scope > details > summary, :scope .seq-lbl.is-toggle { position: relative; }',
        ':scope .seq-refold { display: var(--refold) !important; position: absolute; inset: 0; width: 100%; padding: 0; border: 0; background: transparent; cursor: pointer; }',
        ':scope .seq-refold:active { display: block !important; }',
        ':scope details:has(> summary .seq-refold:active) { animation-name: none !important; }',
        ':scope > details:not([open],.seq-preview-style)::details-content { display: block; content-visibility: var(--reveal, hidden); }',
        ':scope > details:not([open],.seq-preview-style) > summary::marker { content: var(--arrow); }',
        ':scope:has(a[href^="#seq-br-"]:focus) > details:has([id^="seq-br-"]),',
        ':scope:has(a[href^="#seq-msg-"]:focus) > details:has([id^="seq-msg-"]) { --reveal: visible; animation-play-state: running; }',
        '}',
        '@keyframes seq-dim { to { --dim: 1; --clear: auto; } }',
        f"@scope (.seq-preview.{wrapper_cls}) {{",
        ":scope [data-path] { animation: seq-dim 1ms forwards paused; }",
        ":scope .seq-set, :scope .seq-clear { position: absolute; inset: 0; border: 0; background: transparent; cursor: pointer; z-index: 1; }",
        ":scope .seq-clear { pointer-events: var(--clear, none); }",

        ":scope { position: relative; color-scheme: light dark; --seq-halo: light-dark(#fff, #1e1e1e); }",
        ".vscode-light :scope { color-scheme: light; }",
        ".vscode-dark :scope { color-scheme: dark; }",
        ":scope .seq-stage { overflow-x: auto; padding: 8px 0; }",
        ":scope .seq-rows { display: grid; row-gap: 4px; grid-template-columns: minmax(0, 1fr); position: relative; z-index: 1; padding: 14px 0; --bd: light-dark(#9aa4b0, #555e68); --dim: 0; }",
        ":scope :is(.seq-msg,.seq-frame,.seq-frame-head,.seq-frame-div) { grid-column: 1; }",
        ":scope .seq-fold, :scope .seq-fold > summary { display: contents; }",
        ":scope .seq-fold::details-content { display: contents; content-visibility: visible; }",
        ":scope .seq-fold:not([open])::details-content { --parent-visibility: var(--reveal); visibility: var(--reveal, hidden); }",
        ":scope .seq-fold > summary { pointer-events: none; }",
        ":scope .seq-fold > summary :is(.seq-lbl,.seq-jump) { pointer-events: auto; }",
        ':scope .seq-fold[open] > summary .seq-tri::before { content: "▼\\fe0e"; }',
        ":scope .seq-caption { display: inline-flex; position: relative; }",
        ":scope .seq-caption > .seq-jump { position: absolute; left: calc(100% + 3px); top: 0; }",
        ":scope :is(.seq-frame-tag,.seq-frame-cond) { opacity: calc(1 - .4 * var(--dim)); text-decoration: line-through color-mix(in srgb, currentColor calc(100% * var(--dim)), transparent); }",
        ":scope :is(.seq-lbl,.seq-arrow,.seq-self-loop) { opacity: calc(1 - .75 * var(--dim)); }",
        f":scope .seq-canvas {{ position: relative; min-width: max(100%, {min_canvas_w}px); font-family: 'trebuchet ms', verdana, arial, sans-serif; color: light-dark(#333, #e6edf3); }}",
        f":scope .seq-actors {{ display: grid; grid-template-columns: repeat({n_p}, 1fr); position: relative; z-index: 2; }}",
        ":scope .seq-actor-cell { display: flex; justify-content: center; padding: 0 8px; }",
        ":scope .seq-actor { width: 100%; max-width: 190px; min-height: 44px; padding: 6px 10px; border: 3px solid var(--c); border-radius: 3px; background: var(--seq-halo); color: light-dark(#333, #e6edf3); font-size: 14px; line-height: 1.25; display: flex; align-items: center; justify-content: center; text-align: center; user-select: text; box-sizing: border-box; }",
        f":scope .seq-lifelines {{ position: absolute; inset: 44px 0 44px 0; display: grid; grid-template-columns: repeat({n_p}, 1fr); pointer-events: none; z-index: 0; }}",
        ":scope .seq-col { display: flex; justify-content: center; }",
        ":scope .seq-line { display: block; width: 2.5px; height: 100%; background: var(--c); }",
        ":scope .seq-msg { position: relative; padding: 10px 0 6px; }",
        ":scope .seq-span { margin-left: var(--l); width: var(--w); display: flex; flex-direction: column; align-items: center; }",
        ":scope .seq-self-wrap { position: relative; left: var(--cx); display: inline-flex; flex-direction: column; align-items: flex-start; }",
        ":scope .seq-self-wrap > .seq-caption { transform: translateX(-50%); }",
        ":scope .seq-lbl { display: inline-flex; align-items: center; gap: 4px; margin-bottom: 6px; padding: 1px 6px; border-radius: 3px; background: color-mix(in srgb, var(--c) 24%, var(--seq-halo)); font-size: 14px; font-weight: 400; line-height: 1.3; color: light-dark(#333, #e6edf3); white-space: nowrap; user-select: text; }",
        ":scope .seq-lbl.is-toggle { cursor: pointer; }",
        ":scope .seq-lbl.is-toggle:hover { text-decoration: underline; }",
        ":scope .seq-fold > summary:focus-visible .seq-lbl.is-toggle { outline: 1.5px solid var(--vscode-focusBorder, currentColor); border-radius: 3px; }",
        ":scope .seq-lbl .seq-tri { flex: none; display: inline-block; line-height: 1; font-family: 'Segoe UI Symbol', 'Apple Symbols', 'DejaVu Sans', sans-serif; }",
        ':scope .seq-lbl .seq-tri::before { content: var(--arrow, "▶\\fe0e"); }',
        ":scope .seq-arrow { position: relative; width: 100%; height: 2.8px; background: var(--c); }",
        ":scope .seq-arrow.is-reply { background: transparent; border-top: 2.8px dashed var(--c); height: 0; }",
        ':scope .seq-arrow::after { content: ""; position: absolute; top: 50%; transform: translateY(-50%); width: 0; height: 0; border: 6px solid transparent; }',
        ":scope .seq-arrow.is-ltr::after { right: -1px; border-left: 11px solid var(--c); border-right: 0; }",
        ":scope .seq-arrow.is-rtl::after { left: -1px; border-right: 11px solid var(--c); border-left: 0; }",
        ":scope .seq-self-loop { position: relative; width: 44px; height: 24px; border: 2.8px solid var(--c); border-left: 0; border-radius: 0 10px 10px 0; box-sizing: border-box; }",
        ':scope .seq-self-loop::after { content: ""; position: absolute; bottom: -7px; left: -1px; width: 0; height: 0; border: 6px solid transparent; border-right: 11px solid var(--c); border-left: 0; }',
        ":scope .seq-frame { position: relative; pointer-events: none; }",
        ':scope .seq-frame::before { content: ""; position: absolute; inset: 0 calc(var(--d, 1) * 16px); border: 1px solid var(--bd); pointer-events: none; box-sizing: border-box; z-index: 2; }',
        ":scope .seq-frame-head { display: flex; align-items: center; gap: 8px; margin: 1px calc(var(--d, 1) * 16px) 4px; padding-left: 1px; min-height: 22px; position: relative; z-index: 1; }",
        ":scope .seq-frame-tag { flex: none; display: inline-block; padding: 2px 14px 2px 8px; font-size: 12px; font-weight: 600; background: color-mix(in srgb, var(--fc, #52687e) 30%, var(--seq-halo)); color: light-dark(#333, #e6edf3); border-right: 1px solid var(--bd); border-bottom: 1px solid var(--bd); clip-path: polygon(0 0, 100% 0, calc(100% - 7px) 100%, 0 100%); }",
        ":scope .seq-frame-cond { font-size: 12.5px; font-weight: 600; color: light-dark(#333, #e6edf3); white-space: nowrap; filter: drop-shadow(1.5px 0 0 var(--seq-halo)) drop-shadow(-1.5px 0 0 var(--seq-halo)) drop-shadow(0 1.5px 0 var(--seq-halo)) drop-shadow(0 -1.5px 0 var(--seq-halo)); }",
        ":scope .seq-frame-div { display: flex; align-items: center; gap: 8px; border-top: 1px solid var(--bd); margin: 8px calc(var(--d, 1) * 16px) 4px; padding-left: 1px; min-height: 22px; position: relative; z-index: 1; }",
        ":scope .seq-frame-head.is-toggle, :scope .seq-frame-div.is-toggle { cursor: pointer; }",
        ":scope :is(.seq-frame-head.is-toggle, .seq-frame-div.is-toggle):hover:not(:has(.seq-jump:hover)) :is(.seq-frame-tag, .seq-frame-cond) { text-decoration: underline; }",
    ]

    def return_focus(keys):
        links = ", ".join(f'[href={json.dumps("#seq-diagram-" + key, ensure_ascii=False)}]' for key in keys)
        return '.seq-document:has(:is(' + links.replace("<", r"\3c ") + '):is(:active,:focus))'

    for br in control_branches:
        letter = br["letter"]
        head = f'[data-branch="{letter}"]'
        subtree = f'[data-path~="{letter}"]'
        # Assign one state to the whole subtree, even if a child was changed independently.
        css.append(f':scope:has({head} > .seq-set:focus) {subtree} {{ animation-play-state: running; }}')
        css.append(f':scope:has({head} > .seq-clear:focus) {subtree} {{ animation-name: none; }}')
        # A return reveals only the branches on that path and their own messages.
        targets = []
        if "### Rationale - Control Flow" in evaluation_md:
            targets.extend(f'br-{b["letter"]}' for b in control_branches
                           if b["idx"] >= br["idx"] and b["positions"][0] in br["positions"])
        if "### Rationale - Messages" in evaluation_md:
            targets.extend(f'msg-{interactions[i - 1]["occurrenceId"]}' for i in br["positions"])
        if targets:
            css.append(f'{return_focus(targets)} :scope [data-owner="{letter}"] {{ animation-name: none; }}')

    for group in groups.values():
        cid, hidden_set = group["cid"], group["hidden"]
        css.append(f":scope #{cid} {{ --reveal: hidden; --arrow: initial; }}")
        vis_when_closed = set()
        for pos, it in enumerate(interactions, 1):
            if pos not in hidden_set:
                if it.get("sender"):
                    vis_when_closed.add(it["sender"])
                if it.get("receiver"):
                    vis_when_closed.add(it["receiver"])
        hidden_cols = [
            f".seq-col-{p_idx}"
            for p_idx, p in enumerate(participants, 1)
            if p["id"] not in vis_when_closed
        ]
        folded = f"#{cid}:not([open])"
        reveal = [f":scope {folded}"]
        if hidden_cols and len(hidden_cols) < len(participants):
            cols = f":has({folded}) :is({', '.join(hidden_cols)})"
            css.append(f":scope{cols} {{ visibility: var(--reveal, hidden); }}")
            css.append(f"body.vscode-body :scope{cols} {{ animation: seq-reveal 1ms forwards paused; }}")
            css.append(f":scope:has(#{cid} > summary .seq-refold:active) :is({', '.join(hidden_cols)}) {{ animation-name: none !important; }}")
            reveal.append(f":scope{cols}")
        targets = []
        if "### Rationale - Messages" in evaluation_md:
            targets.extend(f'msg-{interactions[i - 1]["occurrenceId"]}' for i in sorted(hidden_set))
        if "### Rationale - Control Flow" in evaluation_md:
            targets.extend(f'br-{br["letter"]}' for br in control_branches if hidden_set.issuperset(br["positions"]))
        if targets:
            focus = "body.vscode-body " + return_focus(targets)
            css.append(f'{focus} :is({", ".join(reveal)}) {{ --reveal: visible; animation-play-state: running; }}')

    if hover_css:
        css.extend([
            ':scope > .seq-tip { display: none; overflow-wrap: anywhere; white-space: normal; position: fixed; right: 12px; bottom: 12px; max-width: min(460px, calc(100vw - 46px)); padding: 8px 10px; border-radius: 6px; background: var(--vscode-editorHoverWidget-background, #252526); color: var(--vscode-editorHoverWidget-foreground, #f0f0f0); border: 1px solid var(--vscode-editorHoverWidget-border, #454545); font-size: 12px; line-height: 1.45; z-index: 99; pointer-events: none; }',
            ':scope > .seq-tip::before { display: block; content: var(--tip-code); white-space: pre-wrap; font-family: var(--vscode-editor-font-family, monospace); }',
            ':scope > .seq-tip::after { display: block; content: var(--tip-reason); margin-top: var(--tip-gap, 0); padding-top: var(--tip-gap, 0); border-top: var(--tip-divider, 0) solid var(--vscode-editorHoverWidget-border, currentColor); }',
            hover_css,
        ])
    css.append("}")
    css.append("}")

    stage_html = "\n".join([
        '<div class="seq-stage">',
        '<div class="seq-canvas">',
        '<div class="seq-lifelines">',
        lifeline_cols,
        '</div>',
        '<div class="seq-actors">',
        actor_cells,
        '</div>',
        '<div class="seq-rows">',
        rows_html,
        '</div>',
        '<div class="seq-actors">',
        actor_cells,
        '</div>',
        '</div>',
        '</div>',
    ])

    parts = []
    if stage_doc_href:
        stage_name = stage_doc_href.rsplit("/", 1)[-1]
        parts += [
            f"- 이 문서 제작에 사용한 재료 문서: [{stage_name}]({stage_doc_href}).",
            "- 간선 번호는 위 문서의 '코드 펼치기 단계'의 번호와 동일하며, 클래스·함수 선언이나 다른 단계에 포함된 세부 구현 번호는 생략했습니다.",
            "",
        ]
    participants_md = render_participants_section(participants, color_by_actor, participant_roles)
    if participants_md:
        parts += [participants_md, ""]
    parts += ['<div class="seq-document">', "", '<div class="seq-fallback">', "", fence, "", "</div>", ""]
    if evaluation_md:
        parts += [re.sub(r"(?m)^(<details(?: open)?><summary>Details)</summary>$",
                         rf"\1{REFOLD}</summary>", evaluation_md.rstrip()), ""]
    parts += [
        '<hr class="seq-style-divider">',
        '<details class="seq-preview-style">',
        f"<summary>{STYLE_SUMMARY}</summary>",
        "", "<style>", "\n".join(css), "</style>", "",
        f'<div class="seq-preview {wrapper_cls}" hidden>',
        stage_html,
    ]
    if hover_css:
        parts.append('<div class="seq-tip" aria-hidden="true"></div>')
    parts += ["</div>", "", "</details>", "</div>"]
    return "\n".join(parts) + "\n"
