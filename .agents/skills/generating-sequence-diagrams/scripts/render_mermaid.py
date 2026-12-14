#!/usr/bin/env python3
"""Render Stage 3 interactions as a single Mermaid sequenceDiagram fence (Spec 001 T023)."""

OKABE_ITO = ["#E69F00", "#56B4E9", "#009E73", "#0072B2", "#D55E00", "#CC79A7"]

ARROW_BY_SORT = {
    "synchCall": "->>",
    "asynchCall": "-)",
    "asynchSignal": "-)",
    "createMessage": "->>",
    "deleteMessage": "->>",
    "reply": "-->>",
}


def _block_open(frame):
    kind, _, cond = frame.partition(":")
    cond = cond.strip()
    if kind in ("if", "alt", "opt", "loop", "par"):
        kw = "alt" if kind == "if" else kind
        return f"{kw} {cond}".strip()
    return f"opt {frame}".strip()


import interactions as ix


def _display_label(it, include_stage_steps):
    label = it.get("label") or ""
    if not include_stage_steps:
        return label
    prefix = ix.format_step_prefix(it.get("stageSteps"))
    if not prefix or label.startswith(prefix + ".") or label.startswith(prefix + ":"):
        return label
    return f"{prefix}. {label}" if label else f"{prefix}."


def render_mermaid(participants, interactions, include_stage_steps=False):
    """Return a single ```mermaid sequenceDiagram block preserving order and control blocks."""
    lines = ["sequenceDiagram"]
    alias_by_id = {}
    for idx, p in enumerate(participants, 1):
        alias = f"P{idx}" if any(c in p["id"] for c in " :->()") else p["id"]
        alias_by_id[p["id"]] = alias
        lines.append(f"  participant {alias} as {p['displayName']}")

    open_frames = []
    for it in interactions:
        target = list(it.get("controlPath") or [])
        common = 0
        while common < len(open_frames) and common < len(target) and open_frames[common] == target[common]:
            common += 1
        switched = False
        if common < len(open_frames) and common < len(target):
            prev_kw = open_frames[common].partition(":")[0]
            next_kw, _, next_cond = target[common].partition(":")
            if (prev_kw in ("if", "alt") and next_kw == "else") or (prev_kw == "par" and next_kw == "and"):
                while len(open_frames) > common + 1:
                    open_frames.pop()
                    lines.append("  " * (len(open_frames) + 1) + "end")
                lines.append("  " * (common + 1) + f"{next_kw} {next_cond.strip()}".strip())
                open_frames[common] = target[common]
                common += 1
                switched = True
        if not switched:
            while len(open_frames) > common:
                open_frames.pop()
                lines.append("  " * (len(open_frames) + 1) + "end")
        for frame in target[common:]:
            lines.append("  " * (len(open_frames) + 1) + _block_open(frame))
            open_frames.append(frame)

        indent = "  " * (len(open_frames) + 1)
        sender = alias_by_id.get(it["sender"], it["sender"] or "")
        receiver = alias_by_id.get(it["receiver"], it["receiver"] or sender)
        label = _display_label(it, include_stage_steps)
        if it.get("kind") == "state" or it.get("sort") is None:
            who = sender or receiver
            if who:
                lines.append(f"{indent}{who}->>{who}: {label}")
        else:
            arrow = ARROW_BY_SORT.get(it["sort"], "->>")
            lines.append(f"{indent}{sender}{arrow}{receiver}: {label}")

    while open_frames:
        open_frames.pop()
        lines.append("  " * (len(open_frames) + 1) + "end")

    return "```mermaid\n" + "\n".join(lines) + "\n```"
