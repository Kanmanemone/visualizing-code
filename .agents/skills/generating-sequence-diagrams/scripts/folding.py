#!/usr/bin/env python3
"""Group-level folding state, ancestor visibility, and visible participants (Spec 001 T029)."""


def initial_open_state(confirmed_tree):
    """Initially open only the shallowest depth (depth 0); deeper groups start closed."""
    return {n["id"]: (n.get("depth", 0) == 0) for n in confirmed_tree}


def toggle_group(open_by_group, group_id):
    """Toggle one group without mutating or erasing any descendant group's saved state."""
    nxt = dict(open_by_group)
    nxt[group_id] = not bool(nxt.get(group_id, False))
    return nxt


def _ancestors(nodes_by_id, gid):
    out = []
    cur = nodes_by_id.get(gid)
    seen = set()
    while cur and cur.get("parent") and cur["parent"] not in seen:
        p = cur["parent"]
        seen.add(p)
        out.append(p)
        cur = nodes_by_id.get(p)
    return out


def compute_visibility(confirmed_tree, interactions, segments, open_by_group):
    """Return visible occurrence IDs, hidden occurrence IDs, visible segment IDs, and visible participants."""
    nodes_by_id = {n["id"]: n for n in confirmed_tree}
    occ_by_id = {it["occurrenceId"]: it for it in interactions}

    visible_segments = []
    visible_occs = []
    hidden_occs = []

    for seg in segments:
        gid = seg["groupId"]
        ancestors_open = all(bool(open_by_group.get(a, True)) for a in _ancestors(nodes_by_id, gid))
        if not ancestors_open:
            hidden_occs.extend(seg["occurrenceRefs"])
            continue
        visible_segments.append(seg["segmentId"])
        refs = seg["occurrenceRefs"]
        if not refs:
            continue
        # First occurrence is the segment header/representative; remaining children hide when group is closed.
        if bool(open_by_group.get(gid, True)) or len(refs) == 1:
            visible_occs.extend(refs)
        else:
            visible_occs.append(refs[0])
            hidden_occs.extend(refs[1:])

    visible_participants = []
    for oid in visible_occs:
        it = occ_by_id.get(oid)
        if not it:
            continue
        for actor in (it.get("sender"), it.get("receiver")):
            if actor and actor not in visible_participants:
                visible_participants.append(actor)

    return {
        "visibleSegments": visible_segments,
        "visibleOccurrences": visible_occs,
        "hiddenOccurrences": hidden_occs,
        "visibleParticipants": visible_participants,
    }
