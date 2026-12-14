"""Output tests for shared Mermaid/ZenUML rendering, publishing, logs, and safety (T018)."""

import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SEQ_SCRIPTS = ROOT / ".agents/skills/generating-sequence-diagrams/scripts"
if str(SEQ_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SEQ_SCRIPTS))

import generate as gen


def sample_payload(kind="description", slug="login-flow", code_doc=None):
    return {
        "kind": kind,
        "slug": slug,
        "codeDocPath": code_doc,
        "confirmedTree": [
            {"id": "G", "parent": None, "depth": 0, "purpose": "토큰 처리", "with": [], "sep": [], "sourceRefs": [], "revealOrder": 1},
            {"id": "H", "parent": None, "depth": 0, "purpose": "감사 기록", "with": [], "sep": [], "sourceRefs": [], "revealOrder": 2},
        ],
        "events": [
            {"occurrenceId": "e1", "nodeId": "G", "sender": "App", "receiver": "Store", "label": "issueToken", "sort": "synchCall"},
            {"occurrenceId": "e2", "nodeId": "H", "sender": "App", "receiver": "Audit", "label": "audit", "sort": "synchCall", "controlPath": ["if:enabled"]},
            {"occurrenceId": "e3", "nodeId": "G", "sender": "App", "receiver": "Store", "label": "save", "sort": "synchCall", "implementationUnresolved": True},
        ],
    }


class SequenceOutput(unittest.TestCase):
    def test_both_renderers_share_events_participants_and_conditions(self):
        with tempfile.TemporaryDirectory() as tmp:
            m = gen.generate_sequence(sample_payload(), root=tmp, renderer="mermaid")
            z = gen.generate_sequence(sample_payload(), root=tmp, renderer="zenuml")
            self.assertTrue(m["ok"] and z["ok"])
            self.assertEqual([p["id"] for p in m["participants"]], [p["id"] for p in z["participants"]])
            self.assertEqual([it["occurrenceId"] for it in m["interactions"]], [it["occurrenceId"] for it in z["interactions"]])
            m_text = Path(m["output"]).read_text(encoding="utf-8")
            z_text = Path(z["output"]).read_text(encoding="utf-8")
            self.assertIn("sequenceDiagram", m_text)
            self.assertIn("mermaid-style", m_text)
            self.assertNotIn("zenuml-style", m_text)
            self.assertIn("alt enabled", m_text)
            self.assertIn("zenuml", z_text)
            self.assertIn("if (enabled)", z_text)
            self.assertIn("zenuml-style", z_text)
            # Explicit style=default omits style block on Mermaid too
            m_def = gen.generate_sequence(sample_payload(slug="def-style"), root=tmp, renderer="mermaid", style_override="default")
            self.assertNotIn("mermaid-style", Path(m_def["output"]).read_text(encoding="utf-8"))
            # Collision numbering for second new request
            self.assertTrue(z["output"].endswith("login-flow-2.sequence.md"))

    def test_code_vs_description_links_regeneration_and_logging(self):
        with tempfile.TemporaryDirectory() as tmp:
            desc = gen.generate_sequence(sample_payload(kind="description"), root=tmp, renderer="mermaid",
                                         request_summary="설명 요청")
            self.assertEqual(len(desc["links"]), 1)
            code = gen.generate_sequence(sample_payload(kind="code", slug="auth", code_doc=".visualizing-code/auth.stages/auth.md"),
                                         root=tmp, renderer="mermaid", request_summary="코드 요청")
            self.assertEqual(len(code["links"]), 2)
            # Regenerate replaces exact path and appends round 2 to same log
            regen = gen.generate_sequence(sample_payload(kind="code", slug="auth", code_doc=".visualizing-code/auth.stages/auth.md"),
                                          root=tmp, renderer="zenuml", mode="regenerate",
                                          existing_path=code["output"], request_summary="ZenUML로 변경")
            self.assertEqual(regen["output"], code["output"])
            log_file = Path(tmp) / ".visualizing-code/log/auth.sequence.md"
            self.assertTrue(log_file.is_file())
            log_text = log_file.read_text(encoding="utf-8")
            self.assertIn("Round 1", log_text)
            self.assertIn("Round 2", log_text)

    def test_error_preserves_existing_file_and_no_log_and_no_fs_returns_fence(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = gen.generate_sequence(sample_payload(slug="safe"), root=tmp, renderer="mermaid")
            orig = Path(first["output"]).read_text(encoding="utf-8")
            bad = sample_payload(slug="safe")
            bad["events"][0]["contradiction"] = "모순 발생"
            res = gen.generate_sequence(bad, root=tmp, renderer="mermaid", mode="regenerate",
                                        existing_path=first["output"], request_summary="실패 요청")
            self.assertFalse(res["ok"])
            self.assertEqual(Path(first["output"]).read_text(encoding="utf-8"), orig)
            self.assertFalse((Path(tmp) / ".visualizing-code/log/safe.sequence.md").exists())
            nofs = gen.generate_sequence(sample_payload(), renderer="mermaid", no_fs=True)
            self.assertTrue(nofs["ok"])
            self.assertIn("```mermaid", nofs["content"])

    def test_documented_interactions_json_runs_generate_py(self):
        import json
        import re
        ref = (ROOT / ".agents/skills/generating-sequence-diagrams/references/interactions.md").read_text(encoding="utf-8")
        m = re.search(r"```json\n(.*?)\n```", ref, re.S)
        self.assertIsNotNone(m, "references/interactions.md must include a JSON payload example")
        payload = json.loads(m.group(1))
        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp) / payload["codeDocPath"]
            work = stage.parent / "work"
            work.mkdir(parents=True)
            code = "issue()\nlookup()"
            stage.write_text('<div class="stages">\n<div class="code">\n\n```kotlin\n' + code + '\n```\n', encoding="utf-8")
            node = {"id": "G", "doc": stage.name, "sourceItems": [],
                    "range": {"source": "Login.kt", "start_line": 3, "end_line": 4,
                              "hash": hashlib.sha256(code.encode()).hexdigest()[:16]},
                    "tree": {"nodes": [{"lines": [0]}, {"lines": [1]}]}}
            steps = [{"revealOrder": n+1, "sourceRefs": [{"nodeIndex": n}]} for n in range(2)]
            (work / "manifest.json").write_text(json.dumps({"nodes": [node]}), encoding="utf-8")
            (work / "confirmed-tree.json").write_text(json.dumps({"G": steps}), encoding="utf-8")
            for renderer in ("mermaid", "zenuml"):
                res = gen.generate_sequence(payload, root=tmp, renderer=renderer)
                self.assertTrue(res["ok"])
                doc = Path(res["output"]).read_text(encoding="utf-8")
                self.assertTrue(
                    doc.startswith(
                        "- 이 문서 제작에 사용한 재료 문서: [login-flow.stage.md](./login-flow.stages/login-flow.stage.md).\n"
                        "- 간선 번호는 위 문서의 '코드 펼치기 단계'의 번호와 동일하며, 클래스·함수 선언이나 다른 단계에 포함된 세부 구현 번호는 생략했습니다.\n"
                    )
                )
                self.assertIn("### Sequence", doc)
                self.assertIn('<strong style="background:color-mix(in srgb,#E69F00 24%,transparent);padding:0 3px;">App</strong> — 로그인 요청을 시작하는 진입점', doc)
                self.assertLess(doc.index("### Sequence"), doc.index(f'<div class="seq-preview seq-{renderer}" hidden>'))
                self.assertIn(f'<div class="seq-preview seq-{renderer}" hidden>', doc)
                self.assertIn('<div class="seq-document">', doc)
                self.assertIn('<details class="seq-preview-style">', doc)
                self.assertIn("### Rationale", doc)
                self.assertIn("1. 토큰 발급 요청", doc)
                self.assertIn("2. 캐시 조회", doc)
                self.assertEqual(doc.count("- **발췌한 코드**:"), 2)
                for call in ("issue()", "lookup()"):
                    self.assertIn(f"  ```kotlin\n  {call}\n  ```", doc)
            stage.write_text(stage.read_text(encoding="utf-8").replace("issue()", "changed()"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "원문과 분석"):
                gen.generate_sequence(payload, root=tmp, mode="regenerate")
            self.assertEqual(Path(res["output"]).read_text(encoding="utf-8"), doc)

    def test_independent_displays_and_occurrence_links(self):
        payload = sample_payload()
        payload["evaluations"] = []
        loaded = gen.rs.load_settings()
        choices = ("hidden", "plain", "collapsed", "expanded")
        for renderer in ("mermaid", "zenuml"):
            for flow in choices:
                for messages in choices:
                    with self.subTest(renderer=renderer, flow=flow, messages=messages):
                        loaded["values"].update({"controlFlow.display": flow, "messages.display": messages})
                        with patch.object(gen.rs, "load_settings", return_value=loaded):
                            doc = gen.generate_sequence(payload, renderer=renderer, no_fs=True, hover_override=True)["content"]
                        for title, mode, key, attr in (
                            ("Control Flow", flow, "br-a", 'data-branch="a"'),
                            ("Messages", messages, "msg-e2", 'data-occ="e2"'),
                        ):
                            heading = f"### Rationale - {title}\n\n"
                            visible = mode != "hidden"
                            self.assertEqual(heading in doc, visible)
                            self.assertEqual(f'href="#seq-{key}"' in doc, visible)
                            self.assertEqual(f'href="#seq-diagram-{key}"' in doc, visible)
                            self.assertEqual(f'[{attr}]:hover' in doc, visible)
                            if visible:
                                prefix = {"plain": "#### ", "collapsed": "<details>", "expanded": "<details open>"}
                                self.assertIn(heading + prefix[mode], doc)
                        self.assertEqual("](#seq-br-a)" in doc, flow != "hidden" and messages != "hidden")

    def test_stage_step_prefixes_only_on_code_requests(self):
        with tempfile.TemporaryDirectory() as tmp:
            desc = gen.generate_sequence(sample_payload(kind="description"), root=tmp, renderer="mermaid")
            desc_text = Path(desc["output"]).read_text(encoding="utf-8")
            self.assertNotIn("1. issueToken", desc_text)
            code_p = sample_payload(kind="code", slug="step-fmt")
            code_p["events"][0]["stageSteps"] = [1]
            code_p["events"][1]["stageSteps"] = [13, 14, 15, 16, 17, 18]
            code_p["events"][2]["stageSteps"] = [17, 21, 88]
            for r in ("mermaid", "zenuml"):
                out = gen.generate_sequence(code_p, root=tmp, renderer=r)
                txt = Path(out["output"]).read_text(encoding="utf-8")
                self.assertIn("1. issueToken", txt)
                self.assertIn("13. audit", txt)
                self.assertIn("17. save", txt)
                self.assertNotIn("13~18.", txt)
                self.assertNotIn("17, 21, 88.", txt)


if __name__ == "__main__":
    unittest.main()
