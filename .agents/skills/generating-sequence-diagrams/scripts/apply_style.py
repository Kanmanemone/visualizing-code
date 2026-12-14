#!/usr/bin/env python3
"""Add or remove the readable style block at the end of a generated sequence Markdown file
(001 FR-016, FR-018). Applies theme-aware text halo for both Mermaid sequenceDiagram and ZenUML
(plus code colors and spacing for ZenUML).

Usage: python3 apply_style.py <.visualizing-code/<slug>.sequence.md> [--style=readable|default]
--style is a value the request itself states; otherwise diagram.style in settings.jsonc decides.
Requires Python 3.9+, standard library only. Never touches the diagram code fence.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from read_settings import is_valid, load_schema, load_settings, notice  # noqa: E402

KEY = "diagram.style"
BLOCK = """<details class="zenuml-style">
<summary>이 문서에 적용되지 못한 &lt;style&gt; 코드</summary>

<style>
.zenuml-style { display: none; }
.participant-label { font-size: 14px !important; }
svg:has(> .frame-border-inner) { color-scheme: light dark; }
.vscode-light svg:has(> .frame-border-inner) { color-scheme: light; }
.vscode-dark svg:has(> .frame-border-inner) { color-scheme: dark; }
.frame-border-inner, .frame-header-bg, .participant-box, .group-title-bg, .fragment rect[fill="#fff"] {
  fill: light-dark(#fff, #1e1e1e) !important;
}
.frame-border-outer { fill: light-dark(#666, #999) !important; }
.frame-header-line, .participant-box, .lifeline, .fragment-border, .group-outline, .occurrence {
  stroke: light-dark(#666, #999) !important;
}
.occurrence, .fragment-header { fill: light-dark(#dedede, #484848) !important; }
.message-line, .return-line, .return-arrow, .message path[stroke="#000"] { stroke: light-dark(#000, #ddd) !important; }
.message path[fill="#000"], .fragment > svg { fill: light-dark(#000, #ddd) !important; }
.return-icon, .frame-title, .group-title-text,
.participant-label, .return-label, .fragment-section-label { fill: light-dark(#222, #ddd) !important; }
.participant-icon { color: light-dark(#222, #ddd) !important; }
.divider-bg { fill: light-dark(#fff5ad, #514622) !important; }
.divider-label { fill: light-dark(#333, #fff5ad) !important; }
.message-label { fill: light-dark(#000000, #e6e6e6) !important; font-weight: 600; }
.fragment-label { fill: light-dark(#AF00DB, #c586c0) !important; }
.fragment-condition { fill: light-dark(#001080, #9cdcfe) !important; opacity: 1 !important; transform: translateX(6px); }
.comment-text { fill: light-dark(#008000, #89c77b) !important; opacity: 1 !important; transform: translateX(6px); }
.seq-number { fill: light-dark(#237893, #70c6dc) !important; font-weight: 400 !important; }
.message-label, .fragment-label, .fragment-condition, .comment-text, .seq-number, .return-label {
  paint-order: stroke; stroke: light-dark(#fff, #1e1e1e); stroke-width: 4px; stroke-linejoin: round;
}
</style>

</details>
"""
MERMAID_BLOCK = """<details class="mermaid-style">
<summary>이 문서에 적용되지 못한 &lt;style&gt; 코드</summary>

<style>
.mermaid-style { display: none; }
svg[aria-roledescription="sequence"] { color-scheme: light dark; }
.vscode-light svg[aria-roledescription="sequence"] { color-scheme: light; }
.vscode-dark svg[aria-roledescription="sequence"] { color-scheme: dark; }
svg[aria-roledescription="sequence"] :is(.messageText, .loopText, .labelText, .noteText) {
  paint-order: stroke !important; stroke: light-dark(#fff, #1e1e1e) !important; stroke-width: 4px !important; stroke-linejoin: round !important;
}
</style>

</details>
"""
EXISTING = re.compile(r'\n*<details class="(?:zenuml|mermaid)-style">.*?</details>\n*', re.S)
INLINE_READABLE = re.compile(r'\n?/\* readable-style:start \*/.*?/\* readable-style:end \*/\n?', re.S)
PREVIEW_STYLE_END = re.compile(r'(<details class="seq-preview-style">.*?)(</style>)', re.S)


def _extract_css(block):
    m = re.search(r"<style>\n(.*?)\n</style>", block, re.S)
    return m.group(1) if m else ""


def apply(text, style):
    """text uses \n line ends. Returns it without any style block, plus the matching block when readable."""
    text = EXISTING.sub("\n", text)
    text = INLINE_READABLE.sub("\n", text).rstrip("\n") + "\n"
    if style != "readable":
        return text
    if re.search(r"^```mermaid[ \t]*\nzenuml[ \t]*$", text, re.M):
        chosen = BLOCK
    elif re.search(r"^```mermaid[ \t]*\nsequenceDiagram[ \t]*$", text, re.M):
        chosen = MERMAID_BLOCK
    else:
        return text
    # Merge into existing seq-preview-style so the document has only one trailing <details> style block.
    if PREVIEW_STYLE_END.search(text):
        css_body = _extract_css(chosen)
        snippet = f"\n/* readable-style:start */\n{css_body}\n/* readable-style:end */\n"
        return PREVIEW_STYLE_END.sub(lambda m: m.group(1).rstrip("\n") + snippet + m.group(2), text, count=1)
    return text + "\n" + chosen


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    style = load_settings()["values"][KEY]
    for arg in list(args):
        if arg.startswith("--style="):
            value = arg[len("--style="):].strip()
            option = next(o for o in load_schema() if o["key"] == KEY)
            if is_valid(option, value):
                style = value
            else:
                print(notice("명령줄 `" + KEY + "` 값이 허용되지 않아 설정 값 사용"))
            args.remove(arg)
    if len(args) != 1:
        print("usage: apply_style.py <.visualizing-code/<slug>.sequence.md> [--style=readable|default]", file=sys.stderr)
        return 2
    path = Path(args[0])
    try:
        raw = path.read_bytes().decode("utf-8")
    except (OSError, ValueError) as e:
        print("스타일 적용 실패: " + str(e), file=sys.stderr)
        return 1
    nl = "\r\n" if "\r\n" in raw else "\n"
    path.write_bytes(apply(raw.replace("\r\n", "\n"), style).replace("\n", nl).encode("utf-8"))
    print("스타일 적용(" + style + "): " + str(path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
