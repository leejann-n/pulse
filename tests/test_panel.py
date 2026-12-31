"""질문 답변 창의 근거. 상세 화면처럼 표로 보여 주고, 요약에 있는 말은 되풀이하지 않는다."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import ask

ITEMS, PRODUCTS = ask.load()
BY_ID = {x["id"]: x for x in ITEMS}


def panel(item_id):
    x = BY_ID[item_id]
    return ask.panel_evidence(x, ask.summary(x, PRODUCTS))


class Panel(unittest.TestCase):
    def test_rows_follow_the_checked_records(self):
        rows = panel("K05")["rows"]
        self.assertEqual(rows[0], {"label": "주문부터 출고까지", "before": "0.9일", "during": "3.5일", "changed": True})
        self.assertEqual([r["changed"] for r in rows], [True, False, False, False])

    def test_peer_comparison_is_already_in_the_summary(self):
        self.assertEqual(panel("K01")["rows"], [])

    def test_guess_is_kept_apart(self):
        self.assertEqual(panel("K03")["guess"], BY_ID["K03"]["cause_guess"])
        self.assertIsNone(panel("K05")["guess"])

    def test_notes_add_only_what_is_new(self):
        self.assertEqual(panel("K03")["notes"], [])
        self.assertEqual(panel("K04")["notes"], ["생산분 기록이 없어 결함인지는 확인하지 못했습니다."])
        self.assertEqual(panel("K05")["notes"], ["택배사보다 출고 단계에서 늦어졌습니다."])
        self.assertEqual(panel("K08")["notes"], ["행사 뒤 2주 주문은 평소의 0.98배입니다."])

    def test_no_period_verdict_or_repeated_sentence(self):
        for x in ITEMS:
            summary = ask.summary(x, PRODUCTS)
            shown = panel(x["id"])
            for note in shown["notes"]:
                self.assertNotIn(note.rstrip("."), summary, x["id"])
                self.assertFalse(note.startswith(("기간:", "원인 판정")), x["id"])
            if x["type"] in ask.BASIS:
                self.assertIn(f"기준: {ask.BASIS[x['type']]}", shown["notes"])

    def test_answer_cards_carry_the_table(self):
        card = ask.respond("선반 배송 불만은 왜 늘었어?", ITEMS, PRODUCTS)["cards"][0]
        self.assertEqual(card["detail"], panel("K05"))

    def test_screen_folds_the_evidence_and_writes_text_only(self):
        html = (ROOT / "web" / "template.html").read_text(encoding="utf-8")
        code = html[html.index("const recordRow="):html.index("const render=")]
        card = code[code.index("const card="):]
        self.assertIn("el('details'", code)
        self.assertNotIn("innerHTML", code)
        self.assertLess(card.index("el('p',c.summary),more"), card.index("proof(c.detail)"))


if __name__ == "__main__":
    unittest.main()
