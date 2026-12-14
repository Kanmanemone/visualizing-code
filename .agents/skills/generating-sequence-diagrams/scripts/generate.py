#!/usr/bin/env python3
"""Generate sequence diagram document from shared Stage 2/3 analysis (Spec 001 T025 & T034).

Orchestrates renderer selection, single shared interaction validation, segment building,
evidence/hover/folding assembly (when provided), atomic replacement, and single feedback logging.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import evidence as ev_mod
import excerpts
import preview as pv_mod
import interactions as ix
import read_settings as rs
import render_mermaid as rm
import render_zenuml as rz
import segments as seg


def resolve_output_path(root, slug, mode="new", existing_path=None):
    """Resolve .visualizing-code/<slug>.sequence.md with collision numbering for new requests."""
    if mode == "regenerate" and existing_path:
        return Path(existing_path)
    out_dir = Path(root) / ".visualizing-code"
    candidate = out_dir / f"{slug}.sequence.md"
    if mode == "regenerate" or not candidate.exists():
        return candidate
    n = 2
    while (out_dir / f"{slug}-{n}.sequence.md").exists():
        n += 1
    return out_dir / f"{slug}-{n}.sequence.md"


def generate_sequence(payload, root=".", renderer=None, mode="new", existing_path=None,
                      request_summary=None, no_fs=False, style_override=None,
                      control_labels_override=None, hover_override=None):
    """Validate once, render chosen format, optionally attach evidence/preview, and publish atomically."""
    loaded = rs.load_settings()
    settings, notices = loaded["values"], loaded["notices"]
    chosen = renderer or settings.get("diagram.renderer") or "mermaid"
    control_labels = control_labels_override or settings.get("diagram.controlLabels") or "plain"
    hover_enabled = settings["hover.enabled"] if hover_override is None else bool(hover_override)
    if chosen not in ("mermaid", "zenuml"):
        raise ValueError(f"지원하지 않는 렌더러: {chosen}")

    confirmed_tree = payload.get("confirmedTree") or []
    raw_events = payload.get("events") or []
    evidence_by_node = payload.get("evidenceByNode") or {}
    kind = payload.get("kind") or "description"
    slug = payload.get("slug") or "sequence"

    analysis = ix.build_interactions(confirmed_tree, raw_events, evidence_by_node)
    if analysis["contradictions"]:
        return {
            "ok": False,
            "error": "contradictions",
            "review": ix.review_contradictions(analysis),
            "notices": notices,
        }

    segs = seg.build_segments(confirmed_tree, analysis["interactions"])
    include_steps = kind in ("code", "source", "pasted")
    fence = (rm.render_mermaid(analysis["participants"], analysis["interactions"],
                               include_stage_steps=include_steps)
             if chosen == "mermaid"
             else rz.render_zenuml(analysis["participants"], analysis["interactions"],
                                   include_stage_steps=include_steps))

    doc_body = fence + "\n"
    evaluations = payload.get("evaluations")
    if evaluations is not None:
        control_branches = pv_mod.list_control_branches(
            analysis["interactions"], control_labels=control_labels
        )
        stage = None
        if include_steps and payload.get("codeDocPath") and any(
            settings[key] != "hidden" for key in ("controlFlow.display", "messages.display")
        ):
            stage = excerpts.load_stage(Path(root) / payload["codeDocPath"])
        eval_md = ev_mod.render_evaluation_section(
            evaluations, kind=kind, stage=stage, settings=settings, anchors=payload.get("anchors") or {},
            interactions=analysis["interactions"],
            control_labels=control_labels,
            control_branches=control_branches,
            control_evaluations=payload.get("controlEvaluations") or [],
        )
        # Single source of truth: derive hover CSS strictly by parsing the rendered Rationale section.
        hover_css = (
            ev_mod.build_hover_css(
                ev_mod.parse_evaluation_section(eval_md),
                analysis["interactions"],
                renderer=chosen,
            )
            if hover_enabled
            else ""
        )
        stage_href = None
        raw_code_doc = payload.get("codeDocPath")
        if raw_code_doc and kind in ("code", "source", "pasted"):
            norm = str(raw_code_doc).replace("\\", "/")
            if norm.startswith(".visualizing-code/"):
                stage_href = "./" + norm[len(".visualizing-code/"):]
            else:
                stage_href = norm
        doc_body = pv_mod.wrap_preview_document(
            fence=fence,
            renderer=chosen,
            confirmed_tree=confirmed_tree,
            participants=analysis["participants"],
            interactions=analysis["interactions"],
            segments=segs,
            hover_css=hover_css,
            evaluation_md=eval_md, control_branches=control_branches,
            participant_roles=payload.get("participantRoles"),
            stage_doc_href=stage_href,
            control_labels=control_labels,
        )

    if no_fs:
        return {
            "ok": True,
            "renderer": chosen,
            "content": doc_body,
            "participants": analysis["participants"],
            "interactions": analysis["interactions"],
            "segments": segs,
            "notices": notices,
        }

    out_path = resolve_output_path(root, slug, mode=mode, existing_path=existing_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Atomic write: stage in a temp file in the same directory, run finishing steps, then replace.
    fd, tmp_name = tempfile.mkstemp(prefix=".seq-", suffix=".tmp", dir=str(out_path.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(doc_body)
        style_cmd = [sys.executable, str(SCRIPTS_DIR / "apply_style.py"), str(tmp_path)]
        if style_override:
            style_cmd.append(f"--style={style_override}")
        proc = subprocess.run(style_cmd, capture_output=True, text=True, encoding="utf-8")
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr.strip() or "apply_style.py 실패")
        os.replace(tmp_path, out_path)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise

    log_dir = settings.get("log.directory") or ".visualizing-code/log"
    if request_summary:
        log_path = (Path(root) / log_dir / out_path.name)
        req_fd, req_tmp = tempfile.mkstemp(prefix=".req-", suffix=".txt", dir=str(out_path.parent))
        with os.fdopen(req_fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(request_summary)
        log_mode = "append" if mode == "regenerate" else "new"
        subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "append_feedback.py"),
             str(out_path), str(log_path), req_tmp, f"--mode={log_mode}"],
            check=True, capture_output=True, text=True, encoding="utf-8",
        )

    links = [out_path.as_posix()]
    if kind in ("code", "source") and payload.get("codeDocPath"):
        links.append(str(payload["codeDocPath"]))
    return {
        "ok": True,
        "renderer": chosen,
        "output": out_path.as_posix(),
        "links": links,
        "participants": analysis["participants"],
        "interactions": analysis["interactions"],
        "segments": segs,
        "notices": notices,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(prog="generate.py")
    parser.add_argument("input_json")
    parser.add_argument("--root", default=".")
    parser.add_argument("--renderer", choices=("mermaid", "zenuml"))
    parser.add_argument("--mode", choices=("new", "regenerate"), default="new")
    parser.add_argument("--existing")
    parser.add_argument("--request-summary")
    parser.add_argument("--no-fs", action="store_true")
    parser.add_argument("--style")
    parser.add_argument("--control-labels", choices=("plain", "standard"))
    parser.add_argument("--hover", choices=("true", "false"))
    args = parser.parse_args(argv)
    payload = json.loads(Path(args.input_json).read_text(encoding="utf-8-sig"))
    res = generate_sequence(
        payload,
        root=args.root,
        renderer=args.renderer,
        mode=args.mode,
        existing_path=args.existing,
        request_summary=args.request_summary,
        no_fs=args.no_fs,
        style_override=args.style,
        control_labels_override=args.control_labels,
        hover_override=(None if args.hover is None else args.hover == "true"),
    )
    print(json.dumps(res, ensure_ascii=False))
    if not res.get("ok"):
        sys.exit(2)


if __name__ == "__main__":
    main()
