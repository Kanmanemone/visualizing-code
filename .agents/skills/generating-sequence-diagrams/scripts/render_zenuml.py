#!/usr/bin/env python3
"""Render Stage 3 interactions as a single ZenUML fence (Spec 001 T024)."""


def _safe_actor(name):
    return f'"{name}"' if any(c in name for c in " .:-/()") else name


def _open_ctrl(frame):
    kind, _, cond = frame.partition(":")
    cond = cond.strip()
    if kind in ("if", "alt"):
        return f"if ({cond or 'cond'}) {{"
    if kind == "opt":
        return f"opt {{"
    if kind == "loop":
        return f"while ({cond or 'loop'}) {{"
    if kind == "par":
        return "par {"
    return f"if ({frame}) {{"


import interactions as ix


def _display_label(it, include_stage_steps):
    label = it.get("label") or ""
    if not include_stage_steps:
        return label
    prefix = ix.format_step_prefix(it.get("stageSteps"))
    if not prefix or label.startswith(prefix + ".") or label.startswith(prefix + ":"):
        return label
    return f"{prefix}. {label}" if label else f"{prefix}."


def render_zenuml(participants, interactions, include_stage_steps=False):
    """Return a single ```mermaid zenuml block preserving order, self-calls vs state comments."""
    lines = ["zenuml"]
    name_by_id = {p["id"]: _safe_actor(p["displayName"]) for p in participants}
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
            if prev_kw in ("if", "alt") and next_kw == "else":
                while len(open_frames) > common + 1:
                    open_frames.pop()
                    lines.append("  " * (len(open_frames) + 1) + "}")
                cond = next_cond.strip()
                hdr = f"}} else if ({cond}) {{" if cond else "} else {"
                lines.append("  " * (common + 1) + hdr)
                open_frames[common] = target[common]
                common += 1
                switched = True
        if not switched:
            while len(open_frames) > common:
                open_frames.pop()
                lines.append("  " * (len(open_frames) + 1) + "}")
        for frame in target[common:]:
            lines.append("  " * (len(open_frames) + 1) + _open_ctrl(frame))
            open_frames.append(frame)

        indent = "  " * (len(open_frames) + 1)
        sender = name_by_id.get(it["sender"], _safe_actor(it["sender"] or ""))
        receiver = name_by_id.get(it["receiver"], _safe_actor(it["receiver"] or ""))
        label = _display_label(it, include_stage_steps)
        if it.get("kind") == "state" or it.get("sort") is None:
            lines.append(f"{indent}// {label}")
        elif it["sort"] == "reply":
            lines.append(f"{indent}return {label}")
        else:
            lines.append(f"{indent}{sender} -> {receiver}: {label}")

    while open_frames:
        open_frames.pop()
        lines.append("  " * (len(open_frames) + 1) + "}")

    return "```mermaid\n" + "\n".join(lines) + "\n```"
