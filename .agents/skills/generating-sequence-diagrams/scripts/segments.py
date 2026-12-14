#!/usr/bin/env python3
"""Build contiguous display segments in original execution order (Spec 001 T022)."""


def build_segments(confirmed_tree, interactions):
    """Split interactions into contiguous segments per (groupId, controlPath) without reordering."""
    nodes_by_id = {n["id"]: n for n in confirmed_tree}
    segments = []
    counts = {}

    for it in interactions:
        gid = it["nodeId"]
        cpath = list(it.get("controlPath") or [])
        if segments and segments[-1]["groupId"] == gid and segments[-1]["controlPath"] == cpath:
            segments[-1]["occurrenceRefs"].append(it["occurrenceId"])
            continue
        counts[gid] = counts.get(gid, 0) + 1
        node = nodes_by_id.get(gid) or {}
        rep = it["occurrenceId"] if it.get("kind") != "state" and it.get("sort") is not None else (node.get("purpose") or it.get("label") or gid)
        segments.append({
            "groupId": gid,
            "segmentId": f"{gid}#{counts[gid]}",
            "occurrenceRefs": [it["occurrenceId"]],
            "controlPath": cpath,
            "representative": rep,
        })

    # Include pure semantic groups that have no direct call occurrences as summary segments.
    seen_groups = {seg["groupId"] for seg in segments}
    for node in confirmed_tree:
        if node["id"] not in seen_groups:
            segments.append({
                "groupId": node["id"],
                "segmentId": f"{node['id']}#1",
                "occurrenceRefs": [],
                "controlPath": [],
                "representative": node.get("purpose") or node["id"],
            })
    return segments
