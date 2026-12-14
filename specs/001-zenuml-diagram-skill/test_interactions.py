"""Contract tests for Stage 3 interactions, participants, segments, and description trees (T017)."""

import copy
import importlib.util
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
SEQ_SCRIPTS = ROOT / ".agents/skills/generating-sequence-diagrams/scripts"
STAGE_SCRIPT = ROOT / ".agents/skills/revealing-code-step-by-step/scripts/stages.py"
if str(SEQ_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SEQ_SCRIPTS))

import interactions as ix
import segments as seg

_spec = importlib.util.spec_from_file_location("stages", STAGE_SCRIPT)
stages = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(stages)


class InteractionsContract(unittest.TestCase):
    def setUp(self):
        self.tree = [
            {"id": "G", "parent": None, "depth": 0, "purpose": "인증 상태 유지", "with": [], "sep": [], "sourceRefs": [{"line": 1}], "revealOrder": 1},
            {"id": "H", "parent": None, "depth": 0, "purpose": "감사 기록", "with": [], "sep": [], "sourceRefs": [{"line": 3}], "revealOrder": 2},
        ]

    def test_same_display_name_distinct_targets_and_interface_unresolved(self):
        events = [
            {"occurrenceId": "e1", "nodeId": "G",
             "sender": {"id": "app.Client", "displayName": "Client"},
             "receiver": {"id": "auth.Store", "displayName": "Store"},
             "label": "save", "sort": "synchCall", "implementationUnresolved": True},
            {"occurrenceId": "e2", "nodeId": "H",
             "sender": {"id": "app.Client", "displayName": "Client"},
             "receiver": {"id": "audit.Store", "displayName": "Store"},
             "label": "save", "sort": "synchCall"},
        ]
        before = copy.deepcopy(self.tree)
        res = ix.build_interactions(self.tree, events)
        self.assertEqual(self.tree, before)  # immutable Stage 2 tree
        self.assertEqual(res["contradictions"], [])
        self.assertEqual([p["id"] for p in res["participants"]], ["app.Client", "auth.Store", "audit.Store"])
        # SC-031: synchCall confirmed + implementation unresolved coexist independently
        e1 = res["interactions"][0]
        self.assertEqual(e1["sort"], "synchCall")
        self.assertEqual(e1["statusByField"]["sort"], "confirmed")
        self.assertEqual(e1["statusByField"]["implementation"], "unresolved")
        self.assertEqual(len(res["unresolved"]), 1)

    def test_branches_recursion_async_parallel_and_no_extra_calls(self):
        events = [
            {"occurrenceId": "d1", "nodeId": "G", "kind": "declaration", "label": "val x"},
            {"occurrenceId": "e1", "nodeId": "G", "sender": "A", "receiver": "B", "label": "check", "sort": "synchCall", "controlPath": ["if:ok"]},
            {"occurrenceId": "e2", "nodeId": "G", "sender": "B", "receiver": "B", "label": "recurse", "sort": "synchCall", "controlPath": ["if:ok"]},
            {"occurrenceId": "e3", "nodeId": "G", "sender": "A", "receiver": "C", "label": "fallback", "sort": "asynchCall", "controlPath": ["else:"]},
            {"occurrenceId": "e4", "nodeId": "H", "sender": "A", "receiver": "D", "label": "notify", "sort": "asynchSignal", "controlPath": ["par:a"]},
            {"occurrenceId": "e5", "nodeId": "H", "sender": "A", "receiver": "E", "label": "metric", "sort": "asynchSignal", "controlPath": ["par:b"]},
            {"occurrenceId": "e6", "nodeId": "G", "sender": "B", "receiver": "A", "label": "done", "sort": "reply", "replyTo": "e1"},
        ]
        res = ix.build_interactions(self.tree, events)
        self.assertEqual(res["contradictions"], [])
        self.assertEqual([it["occurrenceId"] for it in res["interactions"]], ["e1", "e2", "e3", "e4", "e5", "e6"])

    def test_contradiction_halts_only_affected_node(self):
        events = [
            {"occurrenceId": "e1", "nodeId": "G", "sender": "A", "receiver": "B", "label": "x", "sort": "synchCall"},
            {"occurrenceId": "e2", "nodeId": "H", "sender": "A", "receiver": "B", "label": "y", "sort": "synchCall",
             "contradiction": "요약과 실제 호출 대상이 모순됨", "evidenceRefs": [{"line": 3}]},
        ]
        res = ix.build_interactions(self.tree, events)
        review = ix.review_contradictions(res)
        self.assertEqual([r["nodeId"] for r in review], ["H"])
        self.assertEqual(review[0]["evidenceRefs"], [{"line": 3}])

    def test_non_adjacent_segments_preserve_order(self):
        events = [
            {"occurrenceId": "e1", "nodeId": "G", "sender": "App", "receiver": "Store", "label": "Issue", "sort": "synchCall"},
            {"occurrenceId": "e2", "nodeId": "H", "sender": "App", "receiver": "Store", "label": "Audit", "sort": "synchCall"},
            {"occurrenceId": "e3", "nodeId": "G", "sender": "App", "receiver": "Store", "label": "Save", "sort": "synchCall"},
        ]
        res = ix.build_interactions(self.tree, events)
        segs = seg.build_segments(self.tree, res["interactions"])
        self.assertEqual([(s["groupId"], s["segmentId"], s["occurrenceRefs"]) for s in segs], [
            ("G", "G#1", ["e1"]),
            ("H", "H#1", ["e2"]),
            ("G", "G#2", ["e3"]),
        ])

    def test_description_tree_blocks_missing_and_duplicate_events(self):
        events = [{"id": "ev1", "sentenceRef": 1}, {"id": "ev2", "sentenceRef": 2}]
        dup = [{"id": "ev1", "sentenceRef": 1}, {"id": "ev1", "sentenceRef": 2}]
        self.assertTrue(stages.validate_description_tree(dup, [{"sep": [{"ids": [1, 2], "s": "흐름을 수행한다."}]}])[0])
        self.assertTrue(stages.validate_description_tree(events, [{"sep": [{"ids": [1], "s": "일부만 덮는다."}]}])[0])
        errs, confirmed = stages.validate_description_tree(
            events, [{"sep": [{"ids": [1], "s": "요청을 보낸다."}, {"ids": [2], "s": "목록을 돌려준다."}]}]
        )
        self.assertEqual(errs, [])
        self.assertEqual([c["id"] for c in confirmed], ["Description:g-1", "Description:g-2"])

    def test_format_step_prefix_always_single_number(self):
        self.assertEqual(ix.format_step_prefix([1]), "1")
        self.assertEqual(ix.format_step_prefix([13, 14, 15, 16, 17, 18]), "13")
        self.assertEqual(ix.format_step_prefix([17, 21, 88]), "17")
        self.assertEqual(ix.format_step_prefix([1, 2, 3, 7, 10, 11]), "1")
        self.assertEqual(ix.format_step_prefix([]), "")


if __name__ == "__main__":
    unittest.main()
