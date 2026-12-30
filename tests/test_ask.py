import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import ask
from engine.diagnose import Diagnosis, basket_sentence, chronic_text

ITEMS, PRODUCTS = ask.load()
BY_ID = {x["id"]: x for x in ITEMS}


def ids(q):
    return [x["id"] for x in ask.find(q, ITEMS, PRODUCTS)[0]]


class Find(unittest.TestCase):
    def test_sample_questions(self):
        self.assertEqual(ids("조립식 선반 배송 불만 왜 늘었어?"), ["K05"])
        self.assertEqual(ids("키보드 판매 왜 줄었어?"), ["K03"])
        self.assertEqual(ids("USB 허브 뭐가 문제야?"), ["K04"])
        self.assertEqual(ids("할인 행사 효과 있었어?"), ["K08", "K09"])
        self.assertEqual(ids("경쟁사 매출은 얼마야?"), [])
        self.assertEqual(ids("맨투맨 왜 안 팔려?"), [])

    def test_unknown_subject_gets_nothing(self):
        self.assertEqual(ids("청바지 왜 안 팔려?"), [])

    def test_no_substitute_diagnosis(self):
        for q in ("조립식 선반 품질 어때?", "홈리빙 품질 불만 있어?"):
            found, note = ask.find(q, ITEMS, PRODUCTS)
            self.assertEqual(found, [], q)
            self.assertIn("상품 품질 불만", note, q)
            self.assertIn("찾지 못했습니다", note, q)

    def test_broad_and_topic(self):
        self.assertEqual(ids("지금 뭐가 문제야?"), [x["id"] for x in ITEMS if x["group"] == "problem"])
        self.assertEqual(ids("배송 불만 왜 늘었어?"), ["K02", "K05"])


class Evidence(unittest.TestCase):
    def test_checks_split_by_changed(self):
        text = ask.evidence(BY_ID["K04"])
        changed, same = text.split("함께 변한 것")[1].split("뚜렷한 변화 없음")
        self.assertIn("반품률: 5.1% → 10.8%", changed)
        self.assertIn("주문부터 출고까지: 1.0일 → 0.9일", same)
        self.assertIn("원인 판정: 모릅니다", text)

    def test_peer_comparison_is_not_before_after(self):
        text = ask.evidence(BY_ID["K01"])
        self.assertIn("다른 상품과 비교", text)
        self.assertIn("이 상품 24.6% / 패션의류 다른 상품 7.2%", text)
        self.assertNotIn("→", text)

    def test_linked_without_checks_shows_cause_as_evidence(self):
        text = ask.evidence(BY_ID["K08"])
        self.assertIn("근거: " + BY_ID["K08"]["cause_fact"], text)

    def test_guess_is_marked(self):
        guessed = [x for x in ITEMS if x["cause_guess"]]
        self.assertTrue({"K01", "K03", "K04"} <= {x["id"] for x in guessed})
        for x in guessed:
            self.assertIn("추정(확인 안 됨): " + x["cause_guess"], ask.evidence(x))

    def test_every_item_renders(self):
        for x in ITEMS:
            self.assertIn(x["title"], ask.evidence(x))


class Causes(unittest.TestCase):
    def test_fact_and_guess_are_separate_fields(self):
        for x in ITEMS:
            self.assertNotIn("cause", x)
            self.assertTrue(x["cause_fact"], x["id"])
            self.assertNotRegex(x["cause_fact"], "보이지만|보입니다|수 있습니다|가능성", x["id"])
            self.assertNotIn("그대로", x["cause_fact"] + (x["cause_guess"] or ""), x["id"])

    def test_mixed_sentence_is_split(self):
        k04 = BY_ID["K04"]
        self.assertIn("반품률도 5%에서 11%로 함께 올랐습니다.", k04["cause_fact"])
        self.assertIn("가능성", k04["cause_guess"])
        self.assertNotIn("반품률", k04["cause_guess"])

    def test_no_clear_change_wording(self):
        self.assertIn("뚜렷한 변화가 없습니다", BY_ID["K03"]["cause_fact"])
        self.assertIn("뚜렷한 변화가 없습니다", BY_ID["K02"]["cause_fact"])

    def test_screen_template(self):
        html = (ROOT / "web" / "template.html").read_text(encoding="utf-8")
        self.assertIn("추정(확인 안 됨)", html)
        self.assertIn("뚜렷한 변화 없음", html)
        self.assertNotIn("그대로", html)
        self.assertNotRegex(html, r"x\.cause\b")


class Answer(unittest.TestCase):
    NOTICE = "기간 조건은 아직 반영하지 못합니다"

    def answer(self, q):
        return ask.answer(q, ITEMS, PRODUCTS)

    def test_period_is_announced_first(self):
        for q, i in (("2월에는 배송 어땠어?", "K02"), ("작년 키보드 판매 왜 줄었어?", "K03"),
                     ("지난달 할인 행사 효과 있었어?", "K08"), ("2026년 3월 USB 허브 뭐가 문제야?", "K04")):
            text = self.answer(q)
            self.assertTrue(text.startswith(self.NOTICE), q)
            self.assertIn(f"[{i}]", text, q)
        self.assertTrue(self.answer("올해 맨투맨 왜 안 팔려?").startswith(self.NOTICE))

    def test_no_period_no_notice(self):
        for q in ("키보드 판매 왜 줄었어?", "여름가전 언제 잘 팔려?", "조립식 5단 선반 뭐가 문제야?"):
            self.assertNotIn(self.NOTICE, self.answer(q), q)

    def test_product_without_diagnosis(self):
        text = self.answer("맨투맨 왜 안 팔려?")
        self.assertIn("데일리 맨투맨에서는 뚜렷한 문제를 찾지 못했습니다", text)
        self.assertIn("문제가 없다는 뜻은 아닙니다", text)
        self.assertNotIn("[K", text)


class Env(unittest.TestCase):
    def test_env_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ".env"
            self.assertEqual(ask.read_env(path), {})
            path.write_text("# 설명\nANTHROPIC_API_KEY='abc'\nexport PULSE_MODEL = m1  # 메모\nEMPTY=\n", encoding="utf-8")
            self.assertEqual(ask.read_env(path), {"ANTHROPIC_API_KEY": "abc", "PULSE_MODEL": "m1"})


class Basket(unittest.TestCase):
    def test_clear_difference_is_stated_with_numbers(self):
        text = basket_sentence(pd.Series([1, 2] * 200), pd.Series([2, 3] * 200))
        self.assertEqual(text, "한 번에 담는 상품 개수는 첫 구매 평균 1.5개, 재구매 평균 2.5개입니다.")

    def test_unclear_difference_is_omitted(self):
        self.assertEqual(basket_sentence(pd.Series([1, 2] * 200), pd.Series([1, 2] * 200)), "")
        self.assertEqual(basket_sentence(pd.Series([1, 2]), pd.Series([2, 3])), "")  # 표본이 너무 적다

    def test_k14_in_current_result(self):
        self.assertIn("첫 구매 평균 1.6개, 재구매 평균 2.1개", BY_ID["K14"]["cause_fact"])


def checks(**changed):
    """diagnose의 compare가 만드는 것과 같은 모양의 확인 목록."""
    rows = [("prep", "주문부터 출고까지", "일"), ("transit", "출고부터 도착까지", "일"),
            ("return", "반품률", "%"), ("price", "개당 실제 판매가", "천원")]
    return [{"key": k, "label": label, "unit": unit, "before": changed.get(k, (1, 1))[0],
             "during": changed.get(k, (1, 1))[1], "changed": k in changed} for k, label, unit in rows]


class ComputedSentences(unittest.TestCase):
    def test_changed_checks_are_named(self):
        fact = Diagnosis.explain("포장", checks(prep=(.9, 3.5), price=(40, 30)))[0]
        self.assertIn("주문부터 출고까지 0.9일 → 3.5일", fact)
        self.assertIn("개당 실제 판매가 40.0천원 → 30.0천원", fact)
        self.assertNotIn("찾지 못했습니다", fact)
        self.assertIn("찾지 못했습니다", Diagnosis.explain("포장", checks())[0])
        self.assertIn("반품률 5.0% → 20.0%", Diagnosis.explain("포장", checks(**{"return": (.05, .2)}))[0])

    def test_size_wording_only_for_size_topic(self):
        self.assertIn("치수", " ".join(chronic_text("사이즈 및 사용성")))
        for topic in ("배송", "포장", "상품 품질"):
            self.assertNotRegex(" ".join(chronic_text(topic)), "치수", topic)

    def test_season_title_uses_years_from_data(self):
        self.assertEqual(BY_ID["K07"]["title"], "여름가전은 2025년, 2026년 6~8월에 몰렸습니다")

    def test_current_results(self):
        for i in ("K06", "K10"):
            self.assertIn("작년 같은 기간과 비교한 값입니다.", BY_ID[i]["cause_fact"])
            self.assertNotIn("계절", BY_ID[i]["cause_fact"])
        self.assertIn("2025년, 2026년 모두", BY_ID["K07"]["cause_fact"])
        self.assertNotIn("두 해", BY_ID["K07"]["cause_fact"])
        self.assertRegex(BY_ID["K13"]["cause_fact"], r"리뷰 \d+건 중 641건")
        self.assertNotIn("보이지 않습니다", BY_ID["K13"]["cause_fact"])


if __name__ == "__main__":
    unittest.main()
