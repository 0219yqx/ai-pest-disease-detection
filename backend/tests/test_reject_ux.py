"""Distinct reject reasons, v4 other-class, and the softened plant gate."""
import os
import unittest
from pathlib import Path

os.environ.setdefault("PLANT_GATE_ENABLED", "0")

import numpy as np

from ai.plant_gate import plant_gate_action
from ai.reject_copy import REJECT_COPY, reject_text
from tests.test_other_class_reject import _predictor, _probs


def _manual_probs(values, top1):
    data = np.array(values, dtype=np.float64)

    class Probs:
        pass

    probs = Probs()
    probs.data = data
    probs.top1 = top1
    probs.top1conf = float(data[top1])
    order = [int(i) for i in np.argsort(-data)[:5]]
    probs.top5 = order
    probs.top5conf = [float(data[i]) for i in order]
    return probs


class RejectCopyTest(unittest.TestCase):
    def test_api_messages_are_distinct_for_the_three_user_outcomes(self):
        not_plant = reject_text("not_plant")["full"]
        other = reject_text("other_class")["full"]
        unsure = reject_text("low_confidence")["full"]
        self.assertEqual(not_plant, "这张图看起来不是植物叶片，请对准单片叶子重拍")
        self.assertEqual(other, "暂无法识别这类图片，请上传常见作物叶片")
        self.assertEqual(unsure, "把握不够，请换一张更清晰、背景更干净的近距离叶片图")
        self.assertEqual(reject_text("small_gap")["full"], unsure)
        self.assertNotEqual(not_plant, other)
        self.assertNotEqual(other, unsure)
        for item in REJECT_COPY.values():
            self.assertNotIn("未识别到作物", item["title"])
            self.assertNotIn("非农作物", item["title"])
            self.assertNotIn("未识别到作物", item["message"])

    def test_frontend_copy_keys_off_the_same_reasons(self):
        js = Path(__file__).resolve().parents[2].joinpath("frontend/src/data/rejectCopy.js")
        text = js.read_text(encoding="utf-8")
        self.assertNotIn("未识别到作物", text)
        self.assertNotIn("非农作物", text)
        for reason, item in REJECT_COPY.items():
            self.assertIn(reason, text)
            self.assertIn(item["title"], text)
            self.assertIn(item["message"], text)

    def test_predictor_reasons_and_messages_do_not_collapse(self):
        import ai.plant_gate as plant_gate

        names = {0: "class_0", 1: "class_1", 2: "class_2", 3: "class_3"}
        low = _predictor(names, _probs(0, 0.2, 4)).predict("blur.jpg")
        gap = _predictor(names, _manual_probs([0.55, 0.40, 0.03, 0.02], 0)).predict("close.jpg")

        class Gate:
            threshold = 0.57
            hard_reject = 0.02

            def score(self, path):
                return 0.0

        predictor = _predictor(names, _probs(0, 0.93, 4))
        original = plant_gate.get_gate
        plant_gate.get_gate = lambda: Gate()
        try:
            blocked = predictor.predict("food.jpg")
        finally:
            plant_gate.get_gate = original

        self.assertEqual(low["reason"], "low_confidence")
        self.assertEqual(gap["reason"], "small_gap")
        self.assertEqual(blocked["reason"], "not_plant")
        messages = {low["message"], gap["message"], blocked["message"]}
        self.assertEqual(low["message"], gap["message"])
        self.assertEqual(len(messages), 2)
        self.assertIn(reject_text("not_plant")["full"], messages)
        self.assertIn(reject_text("low_confidence")["full"], messages)
        self.assertTrue(low["low_confidence"])
        self.assertTrue(gap["low_confidence"])
        self.assertNotEqual(low["title"], blocked["title"])


class PlantGatePolicyTest(unittest.TestCase):
    def test_fixture_table_from_recorded_scores(self):
        # PR #3 live checks: food/person/bus = 0.0, random = 0.0003.
        # 0.57 was a hard cutoff and rejected field shots outside that cluster.
        cases = [
            (None, "skip"),
            (0.0, "not_plant"),
            (0.0003, "not_plant"),
            (0.019, "not_plant"),
            (0.02, "borderline"),
            (0.15, "borderline"),
            (0.569, "borderline"),
            (0.57, "pass"),
            (0.99, "pass"),
        ]
        for score, expected in cases:
            got = plant_gate_action(score, hard_reject=0.02, confident=0.57)
            self.assertEqual(got, expected, score)

    def test_borderline_field_score_reaches_yolo(self):
        import ai.plant_gate as plant_gate

        names = {0: "class_0", 1: "class_1"}
        predictor = _predictor(names, _probs(0, 0.93, 2))

        class Gate:
            threshold = 0.57
            hard_reject = 0.02

            def score(self, path):
                return 0.15

        original = plant_gate.get_gate
        plant_gate.get_gate = lambda: Gate()
        try:
            result = predictor.predict("field-wheat.jpg")
        finally:
            plant_gate.get_gate = original
        self.assertEqual(predictor._model.calls, 1)
        self.assertEqual(result["source"], "yolov8")
        self.assertEqual(result["disease"], "樱桃健康")
        self.assertNotEqual(result.get("reason"), "not_plant")

    def test_recorded_nonplant_score_still_blocks_before_yolo(self):
        import ai.plant_gate as plant_gate

        names = {0: "class_0", 1: "class_1"}
        predictor = _predictor(names, _probs(0, 0.99, 2))

        class Gate:
            threshold = 0.57
            hard_reject = 0.02

            def score(self, path):
                return 0.0003

        original = plant_gate.get_gate
        plant_gate.get_gate = lambda: Gate()
        try:
            result = predictor.predict("bus.jpg")
        finally:
            plant_gate.get_gate = original
        self.assertEqual(predictor._model.calls, 0)
        self.assertEqual(result["reason"], "not_plant")
        self.assertEqual(result["message"], "这张图看起来不是植物叶片，请对准单片叶子重拍")
        self.assertEqual(result["title"], "这张图看起来不是植物叶片")


if __name__ == "__main__":
    unittest.main()
