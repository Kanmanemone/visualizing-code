#!/usr/bin/env python3
"""Stage 3 interaction validation & participant identification (Spec 001 T019-T021).

Consumes a confirmed Stage 2 abstraction tree read-only and attaches occurrence-level
participants, message sorts, control paths, partial order, and field-level statuses.
"""

import copy
import hashlib
import json

VALID_SORTS = {
    "synchCall",
    "asynchCall",
    "asynchSignal",
    "createMessage",
    "deleteMessage",
    "reply",
    None,
}
VALID_STATUSES = {"confirmed", "unresolved"}


def format_step_prefix(steps):
    """Format 1-based stage step numbers as a single representative number 'n' (FR-032: 'n. xxx')."""
    nums = sorted({int(n) for n in (steps or []) if isinstance(n, int) and not isinstance(n, bool) and n > 0})
    return str(nums[0]) if nums else ""


def tree_digest(confirmed_tree):
    raw = json.dumps(confirmed_tree, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def _allowed_evidence(confirmed_tree, evidence_by_node):
    node_ids = {n["id"] for n in confirmed_tree}
    return {nid: list(evidence_by_node.get(nid) or []) for nid in node_ids}


def identify_participants(confirmed_tree, raw_events, evidence_by_node=None):
    """Identify participants by unique id; never merge distinct targets sharing displayName."""
    evidence_by_node = evidence_by_node or {}
    allowed = _allowed_evidence(confirmed_tree, evidence_by_node)
    participants = {}
    order = []

    def add_actor(actor, node_id, extra_refs=None):
        if not actor:
            return
        if isinstance(actor, dict):
            aid = str(actor.get("id") or actor.get("displayName"))
            name = str(actor.get("displayName") or aid)
            refs = list(actor.get("evidenceRefs") or [])
        else:
            aid = str(actor)
            name = aid
            refs = []
        if extra_refs:
            refs.extend(extra_refs)
        if not refs and node_id in allowed:
            refs = list(allowed[node_id])
        if aid not in participants:
            participants[aid] = {"id": aid, "displayName": name, "evidenceRefs": []}
            order.append(aid)
        for r in refs:
            if r not in participants[aid]["evidenceRefs"]:
                participants[aid]["evidenceRefs"].append(r)

    for ev in raw_events:
        nid = ev.get("nodeId")
        if nid not in allowed:
            continue
        ev_refs = list(ev.get("evidenceRefs") or [])
        add_actor(ev.get("sender"), nid, ev_refs)
        add_actor(ev.get("receiver"), nid, ev_refs)
    return [participants[k] for k in order]


def _actor_id(actor):
    if actor is None:
        return None
    if isinstance(actor, dict):
        return str(actor.get("id") or actor.get("displayName"))
    return str(actor)


def build_interactions(confirmed_tree, raw_events, evidence_by_node=None):
    """Build validated interactions without mutating confirmed_tree."""
    snapshot = copy.deepcopy(confirmed_tree)
    before = tree_digest(snapshot)
    nodes_by_id = {n["id"]: n for n in snapshot}
    node_ids = set(nodes_by_id)
    evidence_by_node = evidence_by_node or {}

    participants = identify_participants(snapshot, raw_events, evidence_by_node)
    interactions = []
    contradictions = []
    seen_occ = set()
    occ_order = {}

    for idx, ev in enumerate(raw_events):
        occ_id = str(ev.get("occurrenceId") or f"occ-{idx + 1}")
        nid = ev.get("nodeId")
        if nid not in node_ids:
            contradictions.append({
                "nodeId": nid,
                "occurrenceId": occ_id,
                "reason": f"확정 트리에 없는 노드 참조: {nid}",
                "evidenceRefs": list(ev.get("evidenceRefs") or []),
            })
            continue
        if occ_id in seen_occ:
            contradictions.append({
                "nodeId": nid,
                "occurrenceId": occ_id,
                "reason": f"중복 발생 ID: {occ_id}",
                "evidenceRefs": list(ev.get("evidenceRefs") or []),
            })
            continue
        if ev.get("contradiction"):
            contradictions.append({
                "nodeId": nid,
                "occurrenceId": occ_id,
                "reason": str(ev["contradiction"]),
                "evidenceRefs": list(ev.get("evidenceRefs") or evidence_by_node.get(nid) or []),
            })
            continue

        # Skip non-call items (declarations, pure group headers) without inventing calls.
        if ev.get("kind") in ("declaration", "group"):
            continue

        sort = ev.get("sort")
        if sort not in VALID_SORTS:
            contradictions.append({
                "nodeId": nid,
                "occurrenceId": occ_id,
                "reason": f"허용되지 않은 메시지 유형: {sort}",
                "evidenceRefs": list(ev.get("evidenceRefs") or []),
            })
            continue

        reply_to = ev.get("replyTo")
        if reply_to is not None and reply_to not in seen_occ:
            contradictions.append({
                "nodeId": nid,
                "occurrenceId": occ_id,
                "reason": f"응답 대상 발생이 선행하지 않음: {reply_to}",
                "evidenceRefs": list(ev.get("evidenceRefs") or []),
            })
            continue

        preds = list(ev.get("predecessors") or [])
        bad_preds = [p for p in preds if p not in seen_occ]
        if bad_preds:
            contradictions.append({
                "nodeId": nid,
                "occurrenceId": occ_id,
                "reason": f"선행 발생이 유효하지 않음: {bad_preds}",
                "evidenceRefs": list(ev.get("evidenceRefs") or []),
            })
            continue

        status_raw = dict(ev.get("statusByField") or {})
        status = {k: (v if v in VALID_STATUSES else "unresolved") for k, v in status_raw.items()}
        for field in ("sender", "receiver", "sort", "implementation"):
            if field not in status:
                if field == "implementation" and ev.get("implementationUnresolved"):
                    status[field] = "unresolved"
                elif field in ("sender", "receiver", "sort"):
                    status[field] = "confirmed" if ev.get(field) is not None else "unresolved"

        raw_steps = ev.get("stageSteps")
        if raw_steps is None:
            ro = nodes_by_id[nid].get("revealOrder")
            raw_steps = [ro] if isinstance(ro, int) and not isinstance(ro, bool) and ro > 0 else []
        seen_occ.add(occ_id)
        occ_order[occ_id] = len(interactions)
        interactions.append({
            "occurrenceId": occ_id,
            "nodeId": nid,
            "sender": _actor_id(ev.get("sender")),
            "receiver": _actor_id(ev.get("receiver")),
            "label": str(ev.get("label") or ""),
            "stageSteps": list(raw_steps),
            "sort": sort,
            "kind": ev.get("kind") or ("state" if sort is None else "call"),
            "controlPath": list(ev.get("controlPath") or []),
            "predecessors": preds,
            "replyTo": reply_to,
            "statusByField": status,
            "evidenceRefs": list(ev.get("evidenceRefs") or evidence_by_node.get(nid) or []),
        })

    assert tree_digest(confirmed_tree) == before, "Stage 3 must not mutate confirmed_tree"
    return {
        "participants": participants,
        "interactions": interactions,
        "contradictions": contradictions,
        "unresolved": [
            {"occurrenceId": it["occurrenceId"], "fields": [f for f, st in it["statusByField"].items() if st == "unresolved"]}
            for it in interactions
            if any(st == "unresolved" for st in it["statusByField"].values())
        ],
        "treeDigest": before,
    }


def review_contradictions(result):
    """Return only contradictory nodes + evidence for Stage 2 re-check; empty means publishable."""
    by_node = {}
    for c in result.get("contradictions") or []:
        nid = c["nodeId"]
        by_node.setdefault(nid, {"nodeId": nid, "reasons": [], "evidenceRefs": []})
        by_node[nid]["reasons"].append(c["reason"])
        for ref in c.get("evidenceRefs") or []:
            if ref not in by_node[nid]["evidenceRefs"]:
                by_node[nid]["evidenceRefs"].append(ref)
    return list(by_node.values())
