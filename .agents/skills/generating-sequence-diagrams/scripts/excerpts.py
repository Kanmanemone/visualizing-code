"""Select original lines from the existing stage build, without reading linked files."""

import hashlib
import json
import posixpath
import re
import textwrap
from urllib.parse import unquote


def load_stage(path):
    work = path.parent / "work"
    manifest = json.loads((work / "manifest.json").read_text(encoding="utf-8"))
    confirmed = json.loads((work / "confirmed-tree.json").read_text(encoding="utf-8"))
    boxes = re.split(r'(?m)^<div class="stages">$', path.read_text(encoding="utf-8"))[1:]
    nodes = [n for n in manifest["nodes"] if n["doc"] == path.name]
    if len(nodes) != len(boxes):
        raise ValueError(f"단계 문서와 분석 대상 불일치: {path.name}")
    sources = {}
    for node, box in zip(nodes, boxes):
        if node.get("skip_reason"):
            continue
        key = node["id"]
        span = node["range"]
        # Only the final pane is the complete source. Earlier panes contain placeholders.
        pane = box.rsplit('<div class="code">\n\n', 1)[-1]
        match = re.search(r"^(`{3,})([\w.+#-]*)\n(.*?)\n\1$", pane, re.M | re.S)
        if not match:
            raise ValueError(f"단계 원문 없음: {key}")
        code = match[3]
        start = span["start_line"]
        code += "\n" * (span["end_line"] - start - code.count("\n"))
        if hashlib.sha256(code.encode()).hexdigest()[:16] != span["hash"]:
            raise ValueError(f"단계 원문과 분석 범위 불일치: {key}")
        owners = {}
        groups = {}
        parents = {}
        for step in confirmed[key]:
            for ref in step["sourceRefs"]:
                nodes = node["tree"]["nodes"]
                item = nodes[ref["nodeIndex"]]
                group = [start + j for j in item["lines"]]
                parent = item.get("parent", -1)
                if parent >= 0:
                    parents[group[0]] = start + nodes[parent]["lines"][0]
                for line in group:
                    owners[line] = step["revealOrder"]
                    groups[line] = group
        sources[key] = {
            "path": span["source"].replace("\\", "/"), "lang": match[2],
            "lines": dict(enumerate(code.split("\n"), start)), "owners": owners, "groups": groups,
            "parents": parents,
            "items": {item["id"]: item["sourceRef"] for item in node["sourceItems"]},
        }
    return sources


def format_excerpt(source, rows):
    """Keep an omission inside its visible block, otherwise start a fresh margin."""
    lines = source["lines"]
    parts = [[]]
    shown = set()
    prev = None
    for i in sorted(rows):
        group = source["groups"].get(i, [i])[0]
        if prev is not None and i > prev + 1:
            ancestor = group
            while ancestor is not None and ancestor not in shown:
                ancestor = source["parents"].get(ancestor)
            if ancestor is None:
                parts.append([])
            else:
                omitted = next((lines[j] for j in range(prev + 1, i) if lines[j].strip()), lines[i])
                parts[-1].append(re.match(r"[ \t]*", omitted)[0] + "...")
        parts[-1].append(lines[i])
        if lines[i].strip():
            shown.add(group)
        prev = i
    return "\n...\n".join(textwrap.dedent("\n".join(part)).strip("\n") for part in parts)


def excerpt_lines(sources, links, interaction=None, rationale=""):
    """Return indented Markdown fences, retaining one gap per omitted run."""
    it = interaction or {}
    steps = {int(n) for n in it.get("stageSteps", [])}
    if steps and not any(steps.intersection(src["owners"].values()) for src in sources.values()):
        raise ValueError(f"발췌할 단계 없음: {it.get('occurrenceId')} {sorted(steps)}")
    quoted = [term.partition("...")[0].strip() for term in re.findall(r"`([^`\n]+)`", rationale)]
    selected = {}
    for link in links:
        if link.get("itemId"):
            item = link["itemId"]
            keys = [k for k, src in sources.items() if item in src["items"]]
            if len(keys) != 1:
                raise ValueError(f"단계 원문 항목을 특정할 수 없음: {item}")
            ref = sources[keys[0]]["items"][item]
            lo, hi = ref["startLine"], ref["endLine"]
        else:
            path, _, fragment = link["href"].partition("#")
            path = posixpath.normpath(unquote(path).replace("\\", "/"))
            match = re.fullmatch(r"L(\d+)(?:-L?(\d+))?", fragment)
            if not match:
                raise ValueError(f"원문 줄 범위 없음: {link['href']}")
            lo, hi = int(match[1]), int(match[2] or match[1])
            keys = [k for k, src in sources.items()
                    if ("/" + path).endswith("/" + src["path"])
                    and lo in src["lines"] and hi in src["lines"]]
        if len(keys) != 1 or lo > hi:
            raise ValueError(f"단계 원문 범위를 특정할 수 없음: {link}")
        key = keys[0]
        if lo not in sources[key]["lines"] or hi not in sources[key]["lines"]:
            raise ValueError(f"단계 원문 밖의 범위: {link}")
        owners = sources[key]["owners"]
        rows = range(lo, hi + 1)
        keep = {i for i in rows if owners.get(i) in steps}
        # Preserve the cited statement's own lines, without pulling in its siblings.
        for i in rows:
            if any(term and term in sources[key]["lines"][i] for term in quoted):
                keep.update(j for j in sources[key]["groups"].get(i, [i]) if j in rows)
        if not keep:
            # Branch links start with the condition. Exclude nested steps.
            owner = next((owners[i] for i in rows if i in owners), None)
            keep = {i for i in rows if owners.get(i) == owner}
        # A cited range can end on the closing line of an enclosing block
        # whose opening line was outside the range. Omit that dangling delimiter.
        source = sources[key]
        keep = {i for i in keep if source["groups"].get(i, [i])[0] >= lo
                or not re.fullmatch(r"[})\]]+[;,]?", source["lines"][i].strip())}
        selected.setdefault(key, set()).update(keep)

    if not links and steps:
        key = it["nodeId"].rsplit(":g-", 1)[0] if len(sources) != 1 else next(iter(sources))
        if key in sources:
            selected[key] = {i for i, owner in sources[key]["owners"].items() if owner in steps}

    out = []
    for key, source in sources.items():
        if key not in selected:
            continue
        code = format_excerpt(source, selected[key])
        if not code.strip():
            continue
        fence = "`" * max(3, 1 + max(map(len, re.findall(r"`+", code)), default=0))
        out.extend(["", "  " + fence + source["lang"], textwrap.indent(code, "  "), "  " + fence, ""])
    if not out:
        raise ValueError(f"발췌할 단계 원문 없음: {it.get('occurrenceId') or links}")
    return ["- **발췌한 코드**:", *out]
