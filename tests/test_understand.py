"""질문 이해(LLM)와 시기 반영. 실제 API 대신 가짜 응답을 쓴다."""
import json
import sys
import unittest
from datetime import date
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import ask
import understand

ITEMS, PRODUCTS = ask.load()
BY_ID = {x["id"]: x for x in ITEMS}
END = date(2026, 11, 30)


def reply(types=(), products=(), categories=(), period=None, status="ok", broad=False):
    return json.dumps({"types": list(types), "products": list(products), "categories": list(categories),
                       "period": period, "status": status, "broad": broad}, ensure_ascii=False)


class Fake:
    """질문 이해 요청에 intent를 돌려주는 가짜."""

    def __init__(self, intent, stop_reason="end_turn"):
        self.intent, self.stop_reason, self.calls = intent, stop_reason, []
        self.messages = self

    def create(self, **request):
        self.calls.append(request)
        if isinstance(self.intent, Exception):
            raise self.intent
        return SimpleNamespace(stop_reason=self.stop_reason, content=[
            SimpleNamespace(type="thinking", thinking=""), SimpleNamespace(type="text", text=self.intent)])


def answer(intent, q="질문"):
    client = Fake(intent)
    return client, ask.answer(q, ITEMS, PRODUCTS, client=client)


def shown(text):
    return [x["id"] for x in ITEMS if ask.evidence(x) in text]


class Understand(unittest.TestCase):
    def test_only_question_and_lists_are_sent(self):
        client, _ = answer(reply(["promotion"]), "행사 어땠어")
        request = client.calls[0]
        sent = request["system"] + request["messages"][0]["content"]
        for part in ("행사 어땠어", "delivery_complaint", "P0027 조립식 5단 선반", "홈리빙"):
            self.assertIn(part, sent)
        for x in ITEMS:
            self.assertNotIn(x["title"], sent)
            self.assertNotIn(x["cause_fact"], sent)
        self.assertEqual(request["output_config"]["format"]["type"], "json_schema")

    def test_questions_file_is_not_used_as_examples(self):
        from evaluate_answers import load_questions
        for row in load_questions():
            self.assertNotIn(row["question"], understand.SYSTEM)

    def test_picks_diagnosis(self):
        _, text = answer(reply(["delivery_complaint"], ["P0027"]))
        self.assertEqual(shown(text), ["K05"])
        self.assertNotIn("낱말 방식", text)

    def test_unknown_values_are_dropped(self):
        client, text = answer(reply(["made_up", "quality_issue"], ["P9999"], ["가구"]))
        self.assertEqual(shown(text), ["K04"])
        for intent in (reply(["made_up"]), reply(products=["P9999"]), reply(categories=["가구"])):
            client, text = answer(intent)
            self.assertEqual(shown(text), [], intent)  # 넓은 질문으로 바뀌면 안 된다
            self.assertIn("이해하지 못했습니다", text)

    def test_not_in_data_and_unclear(self):
        for status, message in (("not_in_data", "이 데이터에 없는 내용"), ("unclear", "이해하지 못했습니다")):
            client, text = answer(reply(["channel_conversion_gap"], status=status), "광고 질문")
            self.assertEqual(shown(text), [])
            self.assertIn(message, text)

    def test_broad_question_shows_problems(self):
        _, text = answer(reply(broad=True))
        self.assertEqual(sorted(shown(text)), sorted(x["id"] for x in ITEMS if x["group"] == "problem"))

    def test_nothing_picked_and_not_broad(self):
        for intent in (reply(), reply(period="최근"), reply(period="2023-05")):
            _, text = answer(intent)
            self.assertEqual(shown(text), [], intent)
            self.assertIn("질문을 이해하지 못했습니다", text)
            self.assertEqual(len(ask.EXAMPLES), 3)
            for q in ask.EXAMPLES:
                self.assertIn(f"- {q}", text)
            self.assertNotIn("그 시기", text)
            self.assertNotIn(ask.PERIOD_NOTICE, text)

    def test_no_period_notice_without_an_answer(self):
        for status in ("not_in_data", "unclear"):
            _, text = answer(reply(period="최근", status=status), "요즘 광고비")
            self.assertNotIn(ask.PERIOD_NOTICE, text, status)

    def test_broad_is_required(self):
        client, _ = answer(reply())
        schema = client.calls[0]["output_config"]["format"]["schema"]
        self.assertEqual(schema["properties"]["broad"], {"type": "boolean"})
        self.assertIn("broad", schema["required"])
        bad = json.loads(reply())
        del bad["broad"]
        self.assertIn("읽을 수 없습니다", answer(json.dumps(bad))[1])
        self.assertIn("읽을 수 없습니다", answer(reply(broad="yes"))[1])

    def test_one_call_per_question(self):
        client, _ = answer(reply(["promotion"]))
        self.assertEqual(len(client.calls), 1)
        self.assertEqual(client.calls[0]["model"], "claude-haiku-5-5")
        client = Fake(reply(["promotion"]))
        ask.answer("질문", ITEMS, PRODUCTS, client=client, model="other-model")
        self.assertEqual(client.calls[0]["model"], "other-model")

    def test_channel_description(self):
        self.assertEqual(understand.TYPES["channel_conversion_gap"],
                         "유입 경로(광고, 검색 등)별로 방문이 구매로 이어지는 정도의 차이. 광고 효과를 묻는 질문도 포함. 광고비 금액은 데이터에 없음")

    def test_product_without_diagnosis(self):
        client, text = answer(reply(["quality_issue"], ["P0015"]))
        self.assertIn("데일리 맨투맨에서는 뚜렷한 문제를 찾지 못했습니다", text)
        self.assertEqual(shown(text), [])

    def assert_fallback(self, client, reason):
        text = ask.answer("키보드 판매 왜 줄었어?", ITEMS, PRODUCTS, client=client)
        lines = [l for l in text.splitlines() if "낱말 방식" in l]
        self.assertEqual(len(lines), 1, text)
        self.assertIn(reason, lines[0])
        self.assertEqual(shown(text), ["K03"])
        self.assertNotIn("secret", text)

    def test_broken_json(self):
        self.assert_fallback(Fake('{"types": ['), "읽을 수 없습니다")
        self.assert_fallback(Fake('["promotion"]'), "읽을 수 없습니다")
        self.assert_fallback(Fake('{"status": "maybe"}'), "읽을 수 없습니다")

    def test_call_failure_and_cut_off(self):
        self.assert_fallback(Fake(RuntimeError("secret")), "RuntimeError")
        self.assert_fallback(Fake(reply(), stop_reason="max_tokens"), "max_tokens")

    def test_no_key(self):
        text = ask.answer("키보드 판매 왜 줄었어?", ITEMS, PRODUCTS, missing="키가 없습니다")
        self.assertIn("낱말 방식으로 찾았습니다: 키가 없습니다", text)


class Period(unittest.TestCase):
    def windows(self, period):
        return understand.windows(period, END)

    def test_events_include_14_days_each_side(self):
        self.assertEqual(self.windows("설"), [(date(2025, 1, 15), date(2025, 2, 12)), (date(2026, 2, 3), date(2026, 3, 3))])
        self.assertEqual(self.windows("2025 블랙프라이데이"), [(date(2025, 11, 14), date(2025, 12, 12))])
        self.assertEqual(self.windows("추석")[1], (date(2026, 9, 11), date(2026, 10, 9)))

    def test_recent_counts_from_data_end(self):
        self.assertEqual(self.windows("최근"), [(date(2026, 10, 2), END)])

    def test_months_and_years(self):
        self.assertEqual(self.windows("2026-02"), [(date(2026, 2, 1), date(2026, 2, 28))])
        self.assertIn((date(2025, 3, 1), date(2025, 3, 31)), self.windows("3월"))
        self.assertEqual(self.windows("작년"), [(date(2025, 1, 1), date(2025, 12, 31))])
        self.assertEqual(self.windows("지난달"), [(date(2026, 10, 1), date(2026, 10, 31))])

    def test_unknown_period(self):
        for value in ("옛날", "2026-13", ""):
            self.assertIsNone(self.windows(value), value)

    def test_only_overlapping_diagnoses(self):
        _, text = answer(reply(["negative_review_spike", "delivery_complaint"], period="설"), "설 택배")
        self.assertEqual(shown(text), ["K02"])
        self.assertNotIn(ask.PERIOD_NOTICE, text)
        _, text = answer(reply(["promotion"], period="블랙프라이데이"))
        self.assertEqual(shown(text), ["K08"])

    def test_nothing_in_period_gives_nearest_in_one_line(self):
        client, text = answer(reply(["delivery_complaint", "negative_review_spike"], period="최근"), "요즘 배송")
        self.assertIn("그 시기에는 뚜렷한 문제를 찾지 못했습니다", text)
        k05 = BY_ID["K05"]
        self.assertIn(f"가장 가까운 진단: {k05['title']} ({k05['start']} ~ {k05['end']})", text)
        self.assertEqual(shown(text), [])
        self.assertNotIn("[K", text)

    def test_period_outside_data(self):
        _, text = answer(reply(["promotion"], period="2023-05"))
        self.assertIn("그 시기의 데이터는 없습니다", text)
        self.assertEqual(shown(text), [])

    def test_notice_only_when_period_not_applied(self):
        _, text = answer(reply(["promotion"], period="옛날"), "옛날 행사")
        self.assertIn(ask.PERIOD_NOTICE, text)
        _, text = answer(reply(["product_sales_decline"], ["P0085"]), "작년 키보드")
        self.assertIn(ask.PERIOD_NOTICE, text)
        _, text = answer(reply(["product_sales_decline"], ["P0085"], period="올해"), "올해 키보드")
        self.assertNotIn(ask.PERIOD_NOTICE, text)


class Basis(unittest.TestCase):
    def test_notes_are_added_by_code(self):
        self.assertIn("기준: 180일 넘게 구매가 없는 고객 기준이며, 여러 번 산 고객도 포함합니다.", ask.evidence(BY_ID["K15"]))
        self.assertIn("기준: SNS광고 전체 기준이며, 인스타그램 같은 개별 매체는 구분할 수 없습니다.", ask.evidence(BY_ID["K11"]))
        self.assertNotIn("기준:", ask.evidence(BY_ID["K05"]))


if __name__ == "__main__":
    unittest.main()
