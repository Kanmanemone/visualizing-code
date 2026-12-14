#!/usr/bin/env python3
"""Occurrence-level rationality evaluations and hover CSS generation (Spec 001 T028 & T031)."""

import html
import re
import urllib.parse

import read_settings
from excerpts import excerpt_lines

TEMP_PATH_RE = re.compile(r"(?:^|[\\/])(?:work[\\/]original|tmp[\\/]|temp[\\/])", re.I)
EVAL_HEADER = "### Rationale"
LEGACY_EVAL_HEADERS = ("### Rationale", "## Rationale", "## 근거 및 합리성 평가")
HOVER_START = "/* seq-hover:start */"
HOVER_END = "/* seq-hover:end */"


def _escape_md(text):
    """HTML-escape prose outside backtick code spans; leave inline code literal so `a > b` never becomes `a &gt; b`."""
    raw = str(text or "").replace("\n", " ").strip()
    parts = re.split(r"(`[^`]*`)", raw)
    return "".join(
        p if (len(p) >= 2 and p.startswith("`") and p.endswith("`")) else html.escape(p, quote=False)
        for p in parts
    )


def _escape_css_str(text):
    return str(text or "").replace("\\", "\\\\").replace("<", "\\3c ").replace('"', '\\"').replace("\n", "\\A ")


def _safe_href(href):
    href = str(href or "").strip()
    if not href or TEMP_PATH_RE.search(href):
        raise ValueError(f"임시 경로나 빈 링크는 노출할 수 없음: {href}")
    if re.match(r"https?://", href):
        return href
    path_part, sep, frag = href.partition("#")
    return urllib.parse.quote(path_part.replace("\\", "/"), safe="/:.-_") + (sep + frag if sep else "")


def _step_num_for_it(it, fallback_idx):
    steps = (it or {}).get("stageSteps") or []
    nums = [int(s) for s in steps if isinstance(s, int) or (isinstance(s, str) and s.isdigit())]
    return str(nums[0]) if nums else str(fallback_idx)


SORT_LABELS = {
    "synchCall": "동기 호출 (synchCall)",
    "asynchCall": "비동기 호출 (asynchCall)",
    "asynchSignal": "비동기 신호 (asynchSignal)",
    "createMessage": "생성 호출 (createMessage)",
    "deleteMessage": "삭제 호출 (deleteMessage)",
    "reply": "응답 (reply)",
}
UNRESOLVED_FIELD_LABELS = {
    "implementation": "구현 미확정 (implementation unresolved)",
    "sender": "발신자 미확정 (sender unresolved)",
    "receiver": "수신자 미확정 (receiver unresolved)",
    "sort": "호출 유형 미확정 (sort unresolved)",
}


def _tag_list(it):
    if not it:
        return []
    tags = []
    is_state = it.get("kind") == "state" or it.get("sort") is None
    if it.get("sort"):
        tags.append(SORT_LABELS.get(it["sort"], it["sort"]))
    elif is_state:
        tags.append("내부 상태 (state)")
    status = it.get("statusByField") or {}
    if status.get("implementation") == "unresolved":
        tags.append(UNRESOLVED_FIELD_LABELS["implementation"])
    for field in ("sender", "receiver", "sort"):
        if status.get(field) == "unresolved" and not is_state:
            tags.append(UNRESOLVED_FIELD_LABELS[field])
    return tags


def _plain(text):
    """Escape Markdown punctuation in link text independently of the destination."""
    text = html.escape(str(text).replace('`', ""), quote=False)
    return re.sub(r"([\\\[\]*_~])", r"\\\1", text)


def _items(name, values, indent=""):
    if not values:
        return []
    label = f"{indent}- **{name}**:"
    if len(values) == 1:
        return [label + " " + values[0]]
    return [label, *(f"{indent}  - {value}" for value in values)]


def _branch_title(br):
    title = f'{br["letter"].upper()}. {br["kw"]}'
    return title + (f' [{br["cond"]}]' if br["cond"] else '')


def _heading(key, title, marker):
    key = html.escape(key, quote=True)
    return [f'#### <a id="seq-{key}"></a>{title}'
            f'<a hidden class="seq-jump" href="#seq-diagram-{key}" aria-label="다이어그램으로 돌아가기"></a> '
            f'<!-- {marker} -->', ""]


def _format_expression_lines(it, path, linked, excerpt):
    out = excerpt or []
    indent = "  " if out else ""
    out.extend(_items("상호작용 유형", [" · ".join(_tag_list(it))], indent))
    conditions = []
    for br in path:
        title = _plain(_branch_title(br))
        conditions.append(f'[{title}](#seq-br-{br["letter"]})' if linked else title)
    out.extend(_items("조건", conditions, indent))
    return out


def _format_source_label(raw_href):
    """Derive strict '<filename>:<line-range>' label from href so prose never leaks into links."""
    href = str(raw_href or "").strip()
    path_part, _, frag = href.partition("#")
    base = path_part.replace("\\", "/").rstrip("/").rsplit("/", 1)[-1] or href
    m = re.match(r"^L(\d+)(?:-L?(\d+))?$", frag)
    if m:
        s, e = m.group(1), m.group(2)
        return f"{base}:{s}" if (not e or e == s) else f"{base}:{s}-{e}"
    return base


def _sources(links, kind, anchors):
    links_md = []
    for lk in links or []:
        if kind == "pasted" or lk.get("itemId"):
            aid = lk.get("itemId")
            info = anchors.get(aid)
            if not info:
                raise ValueError(f"붙여넣은 코드 앵커를 찾을 수 없음: {aid}")
            href = _safe_href(f"{info['doc']}#{info['anchor']}")
            label = lk.get("label") or f"L{info['startLine']}-L{info['endLine']}"
            links_md.append(f"[{_plain(label)}]({href})")
        else:
            raw_href = lk.get("href")
            href = _safe_href(raw_href)
            label = _format_source_label(raw_href)
            links_md.append(f"[{_plain(label)}]({href})")
    return _items("원문", links_md)


def _render_entry_lines(step_num, occ_tag, summary, rationale, limitations, links, kind, anchors, expr_lines=None):
    out = _heading(f"msg-{occ_tag}", f"{step_num}. {summary}", f"occ:{occ_tag}")
    if expr_lines:
        out.extend(expr_lines)
    if kind == "description":
        out.append(f"- **명시된 내용**: {rationale}")
        if limitations:
            out.append(f"- **미확정**: {limitations}")
    else:
        out.append(f"- **근거**: {rationale}")
        if limitations:
            out.append(f"- **미확정**: {limitations}")
        out.extend(_sources(links, kind, anchors))
    out.append("")
    return out


def _render_control_entry_lines(br, ce, kind, anchors, stage):
    letter = br["letter"]
    kw = br["kw"]
    cond = br["cond"]
    out = _heading(f"br-{letter}", _plain(_branch_title(br)), f"br:{letter}")
    if stage is not None:
        if not ce or not ce.get("links"):
            raise ValueError(f"분기 {letter}의 원문 근거 없음: {cond}")
        out.extend(excerpt_lines(stage, ce["links"]))
    rationale = _escape_md((ce or {}).get("rationale") or f"`{kw}` 제어 조건을 자연어로 요약함")
    out.append(f"- **근거**: {rationale}")
    out.extend(_sources((ce or {}).get("links"), kind, anchors))
    out.append("")
    return out


def _section(name, lines, display):
    if not lines or display == "hidden":
        return ""
    body = "\n".join(lines).strip()
    if display != "plain":
        opened = " open" if display == "expanded" else ""
        body = f"<details{opened}><summary>Details</summary>\n\n{body}\n\n</details>"
    return f"{EVAL_HEADER} - {name}\n\n{body}\n\n"


def render_evaluation_section(evaluations, kind="code", anchors=None, interactions=None,
                              control_labels="plain", control_branches=None, control_evaluations=None,
                              stage=None, settings=None):
    if settings is None:
        settings = read_settings.load_settings()["values"]
    flow, messages = settings["controlFlow.display"], settings["messages.display"]
    anchors = anchors or {}
    lines = []
    paths = {}
    for br in control_branches or []:
        for pos in br.get("positions", []):
            paths.setdefault(pos, []).append(br)
    if control_branches and flow != "hidden":
        ce_by_id = {}
        ce_by_key = {}
        for ce in control_evaluations or []:
            if ce.get("branchId"):
                ce_by_id[str(ce["branchId"]).lower()] = ce
            if ce.get("controlKey"):
                ce_by_key[str(ce["controlKey"])] = ce
        for br in control_branches:
            ce = ce_by_id.get(br["letter"]) or ce_by_key.get(br["key"])
            lines.extend(_render_control_entry_lines(br, ce, kind, anchors, stage))
    result = _section("Control Flow", lines, flow)
    if messages == "hidden":
        return result
    lines = []
    if interactions:
        ev_by_occ = {}
        for ev in evaluations:
            for ref in ev.get("occurrenceRefs") or []:
                ev_by_occ.setdefault(ref, ev)
        ordered = sorted(
            enumerate(interactions, 1),
            key=lambda pair: (int(_step_num_for_it(pair[1], pair[0])), pair[0]),
        )
        for idx, it in ordered:
            occ_id = it.get("occurrenceId") or f"e{idx}"
            ev = ev_by_occ.get(occ_id)
            step_num = _step_num_for_it(it, idx)
            if ev is not None:
                is_shared = len(ev.get("occurrenceRefs") or []) > 1
                raw_summary = (it.get("label") or ev.get("summary")) if is_shared else (ev.get("summary") or it.get("label"))
                summary = _escape_md(raw_summary)
                rationale = _escape_md(ev.get("rationale"))
                limitations = _escape_md(ev.get("limitations"))
                links = ev.get("links") or []
            else:
                summary = _escape_md(it.get("label") or occ_id)
                rationale = _escape_md(f"{it.get('sender') or ''} → {it.get('receiver') or ''} 호출".strip(" →"))
                limitations = ""
                links = []
            lines.extend(_render_entry_lines(
                step_num, occ_id, summary, rationale, limitations, links, kind, anchors,
                expr_lines=_format_expression_lines(
                    it, paths.get(idx, []), flow != "hidden",
                    excerpt=excerpt_lines(stage, links, it, rationale) if stage is not None else None,
                ),
            ))
        return result + _section("Messages", lines, messages)

    for idx, ev in enumerate(evaluations, 1):
        nid = str(ev.get("nodeId") or "")
        occ_refs = list(ev.get("occurrenceRefs") or [])
        occ_tag = ",".join(occ_refs) if occ_refs else nid
        lines.extend(_render_entry_lines(
            str(idx),
            occ_tag,
            _escape_md(ev.get("summary")),
            _escape_md(ev.get("rationale")),
            _escape_md(ev.get("limitations")),
            ev.get("links") or [],
            kind,
            anchors,
        ))
    return result + _section("Messages", lines, messages)


def _strip_md_inline(text):
    """Strip inline Markdown markers (`code`, [label](url)) for clean hover display."""
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", str(text or ""))
    return s.replace("`", "").strip()


def parse_evaluation_section(doc_text):
    """Read back occurrence evaluations from an existing Markdown document for standalone hover refresh."""
    header = next((h for h in LEGACY_EVAL_HEADERS if h in doc_text), None)
    if not header:
        return []
    sec = doc_text.split(header, 1)[1]
    entries = []
    for block in re.split(r"(?m)^#{3,4} ", sec)[1:]:
        blines = block.strip().splitlines()
        if not blines:
            continue
        blines[0] = re.sub(r'<a (?:hidden class="seq-jump"|id="seq-msg-)[^>]*></a>', '', blines[0])
        m_br = re.match(r'(?i)(?:<a id="seq-br-[a-z]+"></a>)?([a-z]+)\.\s*(.+?)\s*<!--\s*br:([a-z]+)\s*-->$', blines[0])
        m_new = None if m_br else re.match(r"(\d+)\.\s*(.+?)\s*<!--\s*occ:([^>]+?)\s*-->$", blines[0])
        m_old = None if (m_br or m_new) else re.match(r"`([^`]+)`\s*·\s*(.+)", blines[0])
        branch_id = ""
        if m_br:
            step_num = m_br.group(1).strip()
            summary = m_br.group(2).strip()
            branch_id = m_br.group(3).strip()
            occs = []
        elif m_new:
            step_num = m_new.group(1).strip()
            summary = m_new.group(2).strip()
            occs = [x.strip() for x in m_new.group(3).split(",") if x.strip()]
        elif m_old:
            step_num = ""
            occs = [x.strip() for x in m_old.group(1).split(",") if x.strip()]
            summary = m_old.group(2).strip()
        else:
            continue
        expression = tags_raw = condition = rationale = limitations = sources = ""
        code = []
        fence = None
        children = None
        for ln in blines[1:]:
            if fence:
                if ln == fence:
                    fence = None
                else:
                    code.append(ln[2:])
                continue
            opening = re.match(r"^  `{3,}", ln)
            if opening:
                fence = opening[0]
                continue
            sln = ln.strip()
            if sln in ("- **조건**:", "- **원문**:"):
                children = sln
                continue
            if children and ln.startswith("  ") and sln.startswith("- ") and not sln.startswith("- **"):
                if children == "- **조건**:":
                    condition = (condition + "\n" + sln[2:]).strip()
                else:
                    sources = (sources + "\n" + sln[2:]).strip()
                continue
            children = None
            if sln.startswith("- **표현**: "):
                expression = sln.split(": ", 1)[1].strip()
            elif sln.startswith(("- **상호작용 유형**: ", "- **유형**: ")) or sln.startswith("- **태그**: "):
                tags_raw = sln.split(": ", 1)[1].strip()
            elif sln.startswith("- **조건**: "):
                condition = sln.split(": ", 1)[1].strip()
            elif sln.startswith("- **근거**: ") or sln.startswith("- **명시된 내용**: "):
                rationale = sln.split(": ", 1)[1].strip()
            elif sln.startswith("- **미확정**: ") or sln.startswith("- **한계·미확정**: ") or sln.startswith("- **해석·한계**: "):
                limitations = sln.split(": ", 1)[1].strip()
            elif sln.startswith("- **원문**: "):
                sources = sln.split(": ", 1)[1].strip()
        parsed_tags = [_strip_md_inline(t) for t in tags_raw.split("·") if _strip_md_inline(t)] if tags_raw else []
        entries.append({
            "stepNum": step_num,
            "branchId": branch_id,
            "occurrenceRefs": occs,
            "summary": html.unescape(summary),
            "expression": "\n".join(code) if code else html.unescape(expression),
            "excerpt": bool(code),
            "tags": [html.unescape(t) for t in parsed_tags],
            "condition": html.unescape(condition),
            "rationale": html.unescape(rationale),
            "limitations": html.unescape(limitations),
            "sources": html.unescape(sources),
        })
    return entries


def build_hover_css(evaluations, interactions, renderer="mermaid"):
    """Keep hover content scoped to the visible Rationale entries."""
    rules = [HOVER_START]
    for entry in evaluations:
        reason = _escape_css_str(_strip_md_inline(entry.get("rationale")))
        code = _escape_css_str(entry["expression"]) if entry.get("excerpt") else ""
        if not reason and not code:
            continue
        props = []
        if code:
            props.append(f'--tip-code: "{code}";')
        if reason:
            props.append(f'--tip-reason: "{reason}";')
        if reason and code:
            props.append('--tip-divider: 1px; --tip-gap: 6px;')
        branch = entry.get("branchId")
        attr = "branch" if branch else "occ"
        for key in [branch] if branch else entry["occurrenceRefs"]:
            rules.append(f':scope:has([data-{attr}="{_escape_css_str(key)}"]:hover):not(:has(.seq-jump:hover)) > .seq-tip {{ display: block; {" ".join(props)} }}')
    return "\n".join([*rules, HOVER_END]) if len(rules) > 1 else ""


def refresh_hover_in_document(doc_text, interactions, renderer="mermaid"):
    """Regenerate ONLY the hover CSS block from the document's edited evaluation section (no LLM call)."""
    evals = parse_evaluation_section(doc_text)
    new_hover = build_hover_css(evals, interactions, renderer=renderer)
    pattern = re.compile(re.escape(HOVER_START) + r".*?" + re.escape(HOVER_END), re.S)
    if not pattern.search(doc_text):
        raise ValueError("문서에서 호버 CSS 블록을 찾을 수 없음")
    return pattern.sub(lambda _: new_hover, doc_text, count=1)
