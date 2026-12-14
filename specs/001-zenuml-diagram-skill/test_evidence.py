"""Tests for occurrence-level rationality evaluations, anchors, escaping, and hover refresh (T026)."""

from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SEQ_SCRIPTS = ROOT / ".agents/skills/generating-sequence-diagrams/scripts"
if str(SEQ_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SEQ_SCRIPTS))

import evidence as ev
import folding as fl
import generate as gen


class EvidenceAndHover(unittest.TestCase):
    def setUp(self):
        self.interactions = [
            {"occurrenceId": "e1", "nodeId": "G", "sender": "App", "receiver": "Store", "label": "Lookup", "sort": "synchCall",
             "statusByField": {"sender": "confirmed", "receiver": "confirmed", "sort": "confirmed", "implementation": "unresolved"}},
            {"occurrenceId": "e2", "nodeId": "H", "sender": "App", "receiver": "Audit", "label": "Audit", "sort": "synchCall",
             "statusByField": {"sender": "confirmed", "receiver": "confirmed", "sort": "confirmed"}},
            {"occurrenceId": "e3", "nodeId": "G", "sender": "App", "receiver": "Store", "label": "Lookup", "sort": "synchCall",
             "statusByField": {"sender": "confirmed", "receiver": "confirmed", "sort": "confirmed"}},
        ]

    def test_independent_excerpts_dedent_but_keep_visible_parent(self):
        stage = {"G": {
            "lang": "kotlin", "lines": dict(enumerate([
                "            absorbArrangementGap()", "        }", "    fun absorbArrangementGap() {",
                "        val gap = arrangementGap()", "        if (gap > 0f) {",
                "            skip()", "            snapTo(gap)", "        }", "    }",
            ], 1)),
            "owners": {1: 1, 4: 1, 5: 1, 7: 1, 8: 1},
            "groups": {3: [3, 9], 5: [5, 8], 8: [5, 8]},
            "parents": {4: 3, 5: 3, 7: 5},
        }}
        it = dict(self.interactions[0], stageSteps=[1])
        md = ev.render_evaluation_section([], stage=stage, interactions=[it])
        self.assertEqual(ev.parse_evaluation_section(md)[0]["expression"], """absorbArrangementGap()
...
val gap = arrangementGap()
if (gap > 0f) {
    ...
    snapTo(gap)
}""")

    def test_stage_excerpts_and_branch_hover(self):
        stage = {"G": {
            "lang": "kotlin", "path": "src/A.kt",
            "lines": {10: "  if (x < y) {", 11: "      skip()", 12: "      alsoSkip()",
                      13: "      run(```)", 14: "  }", 15: "  finish()"},
            "owners": {10: 1, 11: 2, 12: 2, 13: 1, 14: 1, 15: 3},
            "groups": {10: [10, 14], 14: [10, 14]}, "parents": {13: 10},
            "items": {"i": {"startLine": 10, "endLine": 14}},
        }}
        link = {"href": "../src/A.kt#L10-L15"}
        br = {"letter": "a", "key": "opt:조건", "kw": "if", "cond": "조건"}
        ce = {"branchId": "a", "links": [link], "rationale": "실행 조건"}
        it = dict(self.interactions[0], stageSteps=[1], controlPath=[br["key"]])
        evs = [{"occurrenceRefs": ["e1"], "links": [link, link], "rationale": "`finish()` 호출"}]
        md = ev.render_evaluation_section(evs, stage=stage, interactions=[it],
                                          control_branches=[br], control_evaluations=[ce])
        self.assertEqual(md.count("  ````kotlin"), 2)
        self.assertNotIn("skip()", md)
        self.assertEqual(md.count("..."), 2)
        branch, message = ev.parse_evaluation_section(md)
        self.assertEqual(branch["expression"], "if (x < y) {\n    ...\n    run(```)\n}")
        self.assertEqual(message["expression"], branch["expression"] + "\nfinish()")
        self.assertIn("run(```)", ev.build_hover_css([branch, message], [it]))
        self.assertEqual(message["tags"], ["동기 호출 (synchCall)", "구현 미확정 (implementation unresolved)"])
        pasted = ev.render_evaluation_section(
            [{"occurrenceRefs": ["e1"], "links": [{"itemId": "i"}]}],
            kind="pasted", stage=stage, interactions=[it],
            anchors={"i": {"doc": "a.stage.md", "anchor": "a", "startLine": 10, "endLine": 14}})
        self.assertEqual(ev.parse_evaluation_section(pasted)[0]["expression"], branch["expression"])
        self.assertNotIn("발췌한 코드", ev.render_evaluation_section([], kind="description", interactions=[it]))
        self.assertIn("run(```)", ev.render_evaluation_section([], stage=stage, interactions=[it]))
        with self.assertRaisesRegex(ValueError, "단계 없음"):
            ev.render_evaluation_section(evs, stage=stage, interactions=[dict(it, stageSteps=[99])])
        with self.assertRaisesRegex(ValueError, "특정"):
            ev.render_evaluation_section([{"occurrenceRefs": ["e1"], "links": [{"href": "B.kt#L10"}]}],
                                         stage=stage, interactions=[it])

    def test_clipped_outer_block_has_no_trailing_delimiter(self):
        source = {"path": "A.kt", "lang": "kotlin", "lines": {
            1: "scope {", 2: "    run()", 3: "}"},
            "owners": {1: 1, 2: 1, 3: 1}, "groups": {1: [1, 3], 2: [2], 3: [1, 3]},
            "parents": {2: 1}}
        clipped = ev.excerpt_lines({"a": source}, [{"href": "A.kt#L2-L3"}])
        self.assertIn("  run()", clipped)
        self.assertNotIn("}", "".join(clipped))

    def test_duplicate_label_distinct_links_and_escaping(self):
        evals = [
            {"nodeId": "G", "occurrenceRefs": ["e1"], "summary": "첫 <조회> & 캐시", "rationale": "토큰 확인", "limitations": "구현체 미확정",
             "links": [{"href": "src/My File.kt#L10", "label": "My File:10"}]},
            {"nodeId": "G", "occurrenceRefs": ["e3"], "summary": "두 번째 조회", "rationale": "저장 전 검증", "limitations": "",
             "links": [{"href": "src/My File.kt#L25", "label": "My File:25"}]},
        ]
        md = ev.render_evaluation_section(evals, kind="code", interactions=self.interactions)
        self.assertIn('#### <a id="seq-msg-e1"></a>1. 첫 &lt;조회&gt; &amp; 캐시', md)
        self.assertNotIn("**표현**", md)
        self.assertIn("- **상호작용 유형**: 동기 호출 (synchCall) · 구현 미확정 (implementation unresolved)", md)
        self.assertIn("- **미확정**: 구현체 미확정", md)
        self.assertNotIn("#### `e1`", md)
        self.assertIn("[My File.kt:10](src/My%20File.kt#L10)", md)
        self.assertIn("[My File.kt:25](src/My%20File.kt#L25)", md)
        self.assertIn("첫 &lt;조회&gt; &amp; 캐시", md)
        # Inline backtick code spans stay literal (no &gt; / &amp; corruption)
        code_md = ev.render_evaluation_section(
            [{"nodeId": "G", "occurrenceRefs": ["e1"], "summary": "조건", "rationale": "`gap > 0f && x < 1` 확인", "limitations": "", "links": []}],
            kind="code",
        )
        self.assertIn("`gap > 0f && x < 1`", code_md)
        self.assertNotIn("&gt;", code_md)
        css_m = ev.build_hover_css(evals, self.interactions, renderer="mermaid")
        css_z = ev.build_hover_css(evals, self.interactions, renderer="zenuml")
        for css in (css_m, css_z):
            self.assertNotIn("동기 호출", css)
            self.assertIn('[data-occ="e1"]:hover', css)
            self.assertIn('[data-occ="e3"]:hover', css)
            self.assertIn('--tip-reason: "토큰 확인"', css)
            self.assertNotIn("--tip-divider", css)

    def test_description_evaluation_has_no_code_links(self):
        md = ev.render_evaluation_section([
            {"nodeId": "G", "occurrenceRefs": ["e1"], "summary": "조회 요청", "rationale": "사용자가 요청함", "limitations": "오류 경로 미명시", "links": []}
        ], kind="description")
        self.assertIn("**명시된 내용**", md)
        self.assertIn("- **미확정**: 오류 경로 미명시", md)
        self.assertNotIn("**원문**", md)

    def test_pasted_code_uses_anchors_and_rejects_temp_paths(self):
        anchors = {"item-1": {"doc": "demo.stages/demo.md", "anchor": "src-snippet_1-item-1", "startLine": 2, "endLine": 4}}
        md = ev.render_evaluation_section([
            {"nodeId": "G", "occurrenceRefs": ["e1"], "summary": "발급", "rationale": "붙여넣은 코드 근거", "limitations": "",
             "links": [{"itemId": "item-1"}]}
        ], kind="pasted", anchors=anchors)
        self.assertIn("[L2-L4](demo.stages/demo.md#src-snippet_1-item-1)", md)
        with self.assertRaises(ValueError):
            ev.render_evaluation_section([
                {"nodeId": "G", "occurrenceRefs": ["e1"], "summary": "x", "rationale": "y", "limitations": "",
                 "links": [{"href": "demo.stages/work/original/App.kt#L1"}]}
            ], kind="code")
        with self.assertRaises(ValueError):
            ev.render_evaluation_section([
                {"nodeId": "G", "occurrenceRefs": ["e1"], "summary": "x", "rationale": "y", "limitations": "",
                 "links": [{"itemId": "missing-anchor"}]}
            ], kind="pasted", anchors=anchors)

    def test_standalone_hover_refresh_updates_only_edited_entry_and_apply_style_preserves_preview(self):
        payload = {
            "kind": "code", "slug": "hover-test",
            "confirmedTree": [
                {"id": "G", "parent": None, "depth": 0, "purpose": "인증", "with": [], "sep": [], "sourceRefs": [], "revealOrder": 1},
                {"id": "H", "parent": None, "depth": 0, "purpose": "감사", "with": [], "sep": [], "sourceRefs": [], "revealOrder": 2},
            ],
            "events": [
                {"occurrenceId": "e1", "nodeId": "G", "sender": "App", "receiver": "Store", "label": "Issue", "sort": "synchCall", "implementationUnresolved": True},
                {"occurrenceId": "e2", "nodeId": "H", "sender": "App", "receiver": "Audit", "label": "Audit", "sort": "synchCall"},
                {"occurrenceId": "e3", "nodeId": "G", "sender": "App", "receiver": "Store", "label": "Save", "sort": "synchCall"},
            ],
            "evaluations": [
                {"nodeId": "G", "occurrenceRefs": ["e1"], "summary": "초기 요약", "rationale": "초기 근거", "limitations": "구현 미확정",
                 "links": [{"href": "Login.kt#L3", "label": "Login.kt:3"}]},
                {"nodeId": "H", "occurrenceRefs": ["e2"], "summary": "감사 요약", "rationale": "감사 근거", "limitations": "",
                 "links": [{"href": "Login.kt#L4", "label": "Login.kt:4"}]},
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            res = gen.generate_sequence(payload, root=tmp, renderer="zenuml")
            doc = Path(res["output"]).read_text(encoding="utf-8")
            self.assertIn("zenuml-style", doc)
            self.assertIn("seq-preview-style", doc)
            edited = doc.replace("초기 근거", "수정된 근거")
            refreshed = ev.refresh_hover_in_document(edited, res["interactions"], renderer="zenuml")
            self.assertIn("수정된 근거", refreshed)
            self.assertIn("감사 근거", refreshed)
            hover = refreshed.split(ev.HOVER_START)[1].split(ev.HOVER_END)[0]
            self.assertIn('--tip-reason: "수정된 근거"', hover)
            self.assertNotIn("동기 호출", hover)
            self.assertNotIn("[동기 호출", refreshed)
            self.assertNotIn("원문: Login.kt:3", refreshed)
            # Every sequence edge appears in Rationale, and hover.enabled=false omits hover CSS
            self.assertIn("<!-- occ:e3 -->", doc)
            res_off = gen.generate_sequence(payload, root=tmp, renderer="mermaid", hover_override=False)
            doc_off = Path(res_off["output"]).read_text(encoding="utf-8")
            self.assertNotIn("/* seq-hover:start */", doc_off)
            self.assertIn("### Rationale", doc_off)
        # Rationale entries are sorted by ascending stage step number
        unsorted_it = [
            {"occurrenceId": "e1", "nodeId": "G", "sender": "A", "receiver": "B", "label": "늦은 단계", "sort": "synchCall", "stageSteps": [10]},
            {"occurrenceId": "e2", "nodeId": "G", "sender": "A", "receiver": "B", "label": "이른 단계", "sort": "synchCall", "stageSteps": [3]},
        ]
        ordered_md = ev.render_evaluation_section([], kind="code", interactions=unsorted_it)
        self.assertLess(ordered_md.index("3. 이른 단계"), ordered_md.index("10. 늦은 단계"))

    def test_folding_preserves_descendant_state_and_non_adjacent_visibility(self):
        tree = [
            {"id": "root", "parent": None, "depth": 0, "purpose": "루트"},
            {"id": "child", "parent": "root", "depth": 1, "purpose": "자식"},
        ]
        state = fl.initial_open_state(tree)
        self.assertEqual(state, {"root": True, "child": False})
        state = fl.toggle_group(state, "child")
        self.assertTrue(state["child"])
        state = fl.toggle_group(state, "root")
        self.assertFalse(state["root"])
        self.assertTrue(state["child"])  # descendant state preserved!
        state = fl.toggle_group(state, "root")
        self.assertTrue(state["root"] and state["child"])


if __name__ == "__main__":
    unittest.main()
