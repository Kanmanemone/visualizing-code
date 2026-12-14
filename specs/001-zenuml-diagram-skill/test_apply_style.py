import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).parents[2] / ".agents/skills/generating-sequence-diagrams"
sys.path.insert(0, str(SKILL_DIR / "scripts"))

from apply_style import BLOCK, MERMAID_BLOCK, apply  # noqa: E402
from read_settings import load_settings, strip_json_comments  # noqa: E402

FENCE = "```mermaid\nzenuml\nA.run() {\n  // state = 1\n  B.go()\n}\n```\n"


class ApplyStyleTest(unittest.TestCase):
    def test_readable_appends_one_block_after_the_fence(self):
        out = apply(FENCE, "readable")
        self.assertTrue(out.startswith(FENCE))
        self.assertEqual(1, out.count('<details class="zenuml-style">'))
        self.assertTrue(out.endswith(BLOCK))

    def test_reapplying_replaces_instead_of_duplicating(self):
        once = apply(FENCE, "readable")
        self.assertEqual(once, apply(once, "readable"))

    def test_old_editor_halo_is_replaced_without_rewriting_multiline_notes(self):
        fence = FENCE.replace("// state = 1", "// 상태 변경\n  // state = 1")
        old = fence + '\n<details class="zenuml-style"><style>.comment-text { stroke: var(--vscode-editor-background); }</style></details>'
        updated = apply(old, "readable")
        self.assertEqual(fence, apply(updated, "default"))
        self.assertNotIn("--vscode-editor-background", updated)
        self.assertIn(".vscode-dark", updated)
        self.assertIn(".vscode-light", updated)

    def test_default_style_removes_the_block_and_keeps_the_fence(self):
        self.assertEqual(FENCE, apply(apply(FENCE, "readable"), "default"))
        self.assertEqual(FENCE, apply(FENCE, "default"))

    def test_command_line_value_overrides_setting_and_bad_value_falls_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "flow.md"
            path.write_text(FENCE, encoding="utf-8")
            script = str(SKILL_DIR / "scripts/apply_style.py")
            run = lambda *args: subprocess.run([sys.executable, script, str(path), *args],
                                               capture_output=True, text=True, encoding="utf-8")
            run("--style=default")
            self.assertEqual(FENCE, path.read_text(encoding="utf-8"))
            result = run("--style=fancy")
            self.assertIn("⚙️ 설정 안내", result.stdout)
            expected = apply(FENCE, load_settings(SKILL_DIR)["values"]["diagram.style"])
            self.assertEqual(expected, path.read_text(encoding="utf-8"))

    def test_native_sequence_gets_mermaid_halo_style_and_never_zenuml_style(self):
        native = "```mermaid\nsequenceDiagram\n    A->>B: go()\n```\n"
        out = apply(native, "readable")
        self.assertTrue(out.startswith(native))
        self.assertEqual(1, out.count('<details class="mermaid-style">'))
        self.assertNotIn("zenuml-style", out)
        self.assertTrue(out.endswith(MERMAID_BLOCK))
        self.assertIn("paint-order: stroke", out)
        self.assertIn("light-dark(#fff, #1e1e1e)", out)
        # Reapplying replaces cleanly; default removes both mermaid and stale zenuml blocks
        self.assertEqual(out, apply(out, "readable"))
        self.assertEqual(out, apply(native + "\n" + BLOCK, "readable"))
        self.assertEqual(native, apply(out, "default"))

    def test_renderer_selection_and_invalid_value_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            schema = (SKILL_DIR / "settings.schema.json").read_text(encoding="utf-8")
            (root / "settings.schema.json").write_text(schema, encoding="utf-8")
            key = "diagram.renderer"
            default = next(o["default"] for o in json.loads(schema)["options"] if o["key"] == key)
            self.assertEqual(default, load_settings(root)["values"][key])
            for value in ("mermaid", "zenuml", "invalid"):
                (root / "settings.jsonc").write_text(
                    json.dumps({"diagram": {"renderer": value}}), encoding="utf-8")
                result = load_settings(root)
                self.assertEqual(default if value == "invalid" else value, result["values"][key])
                self.assertEqual(value == "invalid", bool(result["notices"]))

    def test_shipped_settings_match_schema_defaults(self):
        options = json.loads((SKILL_DIR / "settings.schema.json").read_text(encoding="utf-8"))["options"]
        shipped = json.loads(strip_json_comments((SKILL_DIR / "settings.jsonc").read_text(encoding="utf-8")))
        for option in options:
            group, name = option["key"].split(".")
            self.assertEqual(option["default"], shipped[group][name])
        self.assertEqual([], load_settings(SKILL_DIR)["notices"])


if __name__ == "__main__":
    unittest.main()
