"""코드가 진단 필드로 만드는 요약. 진단 15건 전부를 확인한다."""
import copy
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import ask
import understand

ITEMS, PRODUCTS = ask.load()
BY_ID = {x["id"]: x for x in ITEMS}
CHANGE_WORDS = "늘었|줄었|올랐|내렸|커졌|작아졌"


def sentences(x):
    return re.split(r"(?<=\.)\s+", ask.summary(x, PRODUCTS))


class Summary(unittest.TestCase):
    def test_three_sentences_ending_with_action(self):
        self.assertEqual(len(ITEMS), 15)
        for x in ITEMS:
            parts = sentences(x)
            self.assertEqual(len(parts), 3, (x["id"], parts))
            self.assertEqual(parts[2], x["action"], x["id"])

    def test_verdict_wording(self):
        for x in ITEMS:
            second = sentences(x)[1]
            if x["cause_level"] == "unknown":
                self.assertTrue(second.startswith("원인은 모릅니다"), (x["id"], second))
            else:
                self.assertNotIn("모릅니다", second, x["id"])
                self.assertIn("증명된 원인은 아닙니다", second, x["id"])

    def test_unchanged_items_are_never_written_as_changed(self):
        for x in ITEMS:
            text = " ".join(sentences(x)[:2])
            for c in x["checks"]:
                if not c["changed"]:
                    self.assertNotIn(c["label"], text, (x["id"], c["label"]))

    def test_changed_items_have_numbers(self):
        for x in ITEMS:
            if x["type"] == "chronic_complaint":
                continue
            for c in x["checks"]:
                if c["changed"]:
                    part = f"{c['label']} {ask.fmt(c['before'], c['unit'])} → {ask.fmt(c['during'], c['unit'])}"
                    self.assertIn(part, sentences(x)[1], x["id"])

    def test_nothing_changed(self):
        x = copy.deepcopy(BY_ID["K04"])
        for c in x["checks"]:
            c["changed"] = False
        second = sentences(x)[1]
        self.assertIn("뚜렷하게 함께 변한 것은 없습니다", second)
        self.assertNotIn("반품률", second)

    def test_direction_matches_numbers(self):
        for x in ITEMS:
            first = sentences(x)[0]
            if x["during"] < x["before"]:
                self.assertNotRegex(first, "늘었|올랐|커졌", x["id"])
            if x["during"] > x["before"]:
                self.assertNotRegex(first, "줄었|내렸|작아졌", x["id"])

    def test_comparisons_are_not_written_as_changes(self):
        comparisons = {"chronic_complaint", "category_seasonality", "channel_conversion_gap", "repeat_purchase_gap",
                       "new_vs_existing", "dormant_customers", "high_rating_complaint"}
        for x in ITEMS:
            if x["type"] in comparisons:
                self.assertNotRegex(" ".join(sentences(x)[:2]), CHANGE_WORDS, x["id"])

    def test_how_much(self):
        self.assertIn("4.6%에서 이 기간 50.0%로", sentences(BY_ID["K05"])[0])
        self.assertIn("24.6%", sentences(BY_ID["K01"])[0])
        self.assertIn("7.2%", sentences(BY_ID["K01"])[0])
        self.assertIn("32.4건에서 행사 중 55.1건으로", sentences(BY_ID["K08"])[0])
        self.assertIn("12%에서 73%로", sentences(BY_ID["K08"])[1])
        self.assertIn("1.9%", sentences(BY_ID["K11"])[0])
        self.assertIn("37.9%", sentences(BY_ID["K15"])[0])

    def test_all_channels_from_high_to_low(self):
        expected = "이메일 6.0%, 직접방문 5.6%, 검색 4.7%, 제휴 3.3%, SNS광고 1.9%"
        self.assertIn(expected, sentences(BY_ID["K11"])[0])
        self.assertIn(expected, ask.evidence(BY_ID["K11"]))

    def test_quality_action_does_not_assume_a_defect(self):
        self.assertIn("불량이 확인되면 같은 생산분의 출고를 멈추세요", BY_ID["K04"]["action"])

    def test_period_is_written_for_dated_diagnoses(self):
        self.assertTrue(sentences(BY_ID["K03"])[0].startswith("2026년 6월 14일부터 11월 30일까지, "))
        self.assertTrue(sentences(BY_ID["K02"])[0].startswith("2026년 2월 8일부터 3월 7일까지, "))
        self.assertTrue(sentences(BY_ID["K08"])[0].startswith("2025년 11월 17일부터 11월 30일까지"))
        for x in ITEMS:  # 전체 기간을 보는 진단과 해마다 반복되는 계절 진단은 쓰지 않는다
            dated = not (x["group"] == "structure" or x["type"] in ("chronic_complaint", "category_seasonality"))
            self.assertEqual("일부터" in sentences(x)[0], dated, x["id"])

    def test_dormant_count(self):
        first = sentences(BY_ID["K15"])[0]
        self.assertIn(f"37.9%({BY_ID['K15']['impact']['count']:,}명)", first)
        self.assertIn("인원수", understand.TYPES["dormant_customers"])

    def test_answer_has_summary_without_llm(self):
        text = ask.answer("할인 행사 효과 있었어?", ITEMS, PRODUCTS)
        for i in ("K08", "K09"):
            self.assertIn(f"[{i}] {ask.summary(BY_ID[i], PRODUCTS)}", text)
        self.assertNotIn("요약 없음", text)
        self.assertNotIn("LLM 작성", text)


if __name__ == "__main__":
    unittest.main()
