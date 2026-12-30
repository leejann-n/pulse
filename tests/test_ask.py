import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import ask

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

    def test_guess_is_marked_and_removable(self):
        guessed = [x for x in ITEMS if x["cause_guess"]]
        self.assertTrue({"K01", "K03", "K04"} <= {x["id"] for x in guessed})
        for x in guessed:
            self.assertIn("추정(확인 안 됨): " + x["cause_guess"], ask.evidence(x))
            hidden = ask.evidence(x, guess=False)
            self.assertNotIn(x["cause_guess"], hidden)
            self.assertNotIn("추정", hidden)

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


if __name__ == "__main__":
    unittest.main()
