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


def when(event=None, year=None, month=None, season=None, recent=False, other=None):
    return {"event": event, "year": year, "month": month, "season": season, "recent": recent, "other": other}


def reply(types=(), products=(), categories=(), period=None, status="ok", broad=False, topics=()):
    return json.dumps({"types": list(types), "products": list(products), "categories": list(categories),
                       "topics": list(topics), "period": period or when(), "status": status, "broad": broad},
                      ensure_ascii=False)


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
        client, text = answer(reply(["made_up", "quality_issue"], ["P9999", "P0091"]))
        self.assertEqual(shown(text), ["K04"])
        for intent in (reply(["made_up"]), reply(products=["P9999"]), reply(categories=["가구"]),
                       reply(topics=["소음"]), reply(["quality_issue"], ["P9999"])):  # 대상이 사라진 채 답하면 안 된다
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
        for intent in (reply(), reply(period=when(recent=True)), reply(period=when(year=2023))):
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
            _, text = answer(reply(period=when(recent=True), status=status), "요즘 광고비")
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
        self.assertEqual(client.calls[0]["model"], "claude-sonnet-5-6")
        client = Fake(reply(["promotion"]))
        ask.answer("질문", ITEMS, PRODUCTS, client=client, model="other-model")
        self.assertEqual(client.calls[0]["model"], "other-model")

    def test_channel_description(self):
        for word in ("광고", "이메일", "광고비 금액은 데이터에 없음"):
            self.assertIn(word, understand.TYPES["channel_conversion_gap"])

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


class Matching(unittest.TestCase):
    """유형, 대상, 주제에 모두 맞는 진단만 보여 준다."""

    def test_no_substitute_when_type_differs(self):
        _, text = answer(reply(["quality_issue"], ["P0027"]))
        self.assertEqual(shown(text), [])
        self.assertNotIn("[K", text)
        self.assertIn("조립식 5단 선반의 품질 불만 급증에서는 뚜렷한 문제를 찾지 못했습니다", text)

    def test_no_substitute_when_topic_differs(self):
        _, text = answer(reply(["quality_issue", "product_complaint"], ["P0068"], topics=["상품 품질"]))
        self.assertIn("저소음 서큘레이터의 상품 품질 불만에서는 뚜렷한 문제를 찾지 못했습니다", text)
        _, text = answer(reply(["product_complaint"], categories=["여름가전"], topics=["상품 품질"]))
        self.assertEqual(shown(text), [])
        self.assertIn("여름가전의 상품 품질 불만에서는", text)
        _, text = answer(reply(categories=["홈리빙"], topics=["가격"]))
        self.assertEqual(shown(text), [])
        self.assertIn("홈리빙의 가격 불만에서는", text)

    def test_type_is_named_when_it_made_the_difference(self):
        _, text = answer(reply(["quality_issue"], ["P0027"], topics=["배송"]))
        self.assertEqual(shown(text), [])
        self.assertIn("조립식 5단 선반의 배송 불만(품질 불만 급증)에서는", text)

    def test_topic_filters(self):
        _, text = answer(reply(["negative_review_spike", "delivery_complaint"], topics=["배송"]))
        self.assertEqual(shown(text), ["K02", "K05"])
        _, text = answer(reply(topics=["사이즈 및 사용성"]))
        self.assertEqual(shown(text), ["K01"])
        _, text = answer(reply(categories=["홈리빙"], topics=["배송"]))
        self.assertEqual(shown(text), ["K05"])

    def test_target_only_shows_its_diagnoses(self):
        _, text = answer(reply(products=["P0027"]))
        self.assertEqual(shown(text), ["K05"])

    def test_topics_are_limited_to_the_list(self):
        client, _ = answer(reply())
        schema = client.calls[0]["output_config"]["format"]["schema"]
        self.assertEqual(schema["properties"]["topics"]["items"]["enum"],
                         ["배송", "상품 품질", "가격", "디자인", "사이즈 및 사용성", "고객 서비스", "포장", "기타"])
        self.assertIn("topics", schema["required"])

    def test_broad_is_ignored_when_something_is_named(self):
        for intent, expected in ((reply(["promotion"], broad=True), ["K08", "K09"]),
                                 (reply(topics=["사이즈 및 사용성"], broad=True), ["K01"]),
                                 (reply(products=["P0091"], broad=True), ["K04"])):
            _, text = answer(intent)
            self.assertEqual(shown(text), expected, intent)

    def test_unclear_with_something_read_asks_back(self):
        client, text = answer(reply(products=["P0027"], status="unclear"), "선반 어쩌구")
        self.assertEqual(text, "\n".join([ask.ASK_BACK, "- " + BY_ID["K05"]["title"]]))
        self.assertEqual(ask.ASK_BACK, "질문을 정확히 이해하지 못했습니다. 혹시 이걸 찾으셨나요?")
        _, text = answer(reply(topics=["사이즈 및 사용성"], status="unclear"))
        self.assertEqual(text.splitlines()[1:], ["- " + BY_ID["K01"]["title"]])
        _, text = answer(reply(products=["P0091"], status="unclear"))  # 상품 이름의 숫자는 그대로 둔다
        self.assertEqual(text.splitlines()[1:], ["- " + BY_ID["K04"]["title"]])

    def test_ask_back_has_no_numbers_or_cause(self):
        _, text = answer(reply(categories=["뷰티"], status="unclear", period=when(recent=True)), "요즘 화장품")
        self.assertEqual(text, "\n".join([ask.ASK_BACK, "- 뷰티 판매 비중 증가"]))
        _, text = answer(reply(categories=["홈리빙", "여름가전", "뷰티"], status="unclear"))
        lines = text.splitlines()[1:]
        self.assertEqual(len(lines), 3)  # 최대 3개
        for line in lines:
            for name in PRODUCTS.values():  # 상품 이름의 숫자는 값이 아니다
                line = line.replace(name, "")
            self.assertNotRegex(line, r"\d|원인")
        self.assertEqual(shown(text), [])
        self.assertNotIn("[K", text)

    def test_nothing_to_suggest_shows_examples(self):
        for intent in (reply(status="unclear"), reply(products=["P0015"], status="unclear"),
                       reply(["quality_issue"], ["P9999"], status="unclear"),
                       reply(products=["P9999"], topics=["배송"])):  # 코드가 unclear로 바꾼 것은 되묻지 않는다
            _, text = answer(intent)
            self.assertNotIn(ask.ASK_BACK, text, intent)
            self.assertIn(f"- {ask.EXAMPLES[0]}", text, intent)
        _, text = answer(reply(products=["P0027"], status="not_in_data"))
        self.assertNotIn(ask.ASK_BACK, text)

    def test_every_type_has_a_description_and_a_name(self):
        self.assertEqual(set(understand.TYPES), set(understand.LABELS))
        self.assertIn("출고 단계와 택배 이동 구간 중 어디서 늦어졌는지", understand.TYPES["delivery_complaint"])

    def test_prompt_says_not_to_guess_a_type(self):
        self.assertIn("어떤 종류의 일인지 말하지 않고", understand.SYSTEM)

    def test_prompt_states_missing_values(self):
        for word in ("건수", "재고", "예측", "추천", "not_in_data", "작년보다"):
            self.assertIn(word, understand.SYSTEM)


class Period(unittest.TestCase):
    START = date(2024, 12, 1)

    def windows(self, **fields):
        return understand.windows(when(**fields), self.START, END)

    def test_events_include_14_days_each_side(self):
        self.assertEqual(self.windows(event="설"),
                         [(date(2025, 1, 15), date(2025, 2, 12)), (date(2026, 2, 3), date(2026, 3, 3))])
        self.assertEqual(self.windows(event="블랙프라이데이", year=2025), [(date(2025, 11, 14), date(2025, 12, 12))])
        self.assertEqual(self.windows(event="추석", year="올해"), [(date(2026, 9, 11), date(2026, 10, 9))])

    def test_recent_counts_from_data_end(self):
        self.assertEqual(self.windows(recent=True), [(date(2026, 10, 2), END)])

    def test_months(self):
        self.assertEqual(self.windows(month=11, year="작년"), [(date(2025, 11, 1), date(2025, 11, 30))])
        self.assertEqual(self.windows(month=2, year=2026), [(date(2026, 2, 1), date(2026, 2, 28))])
        self.assertEqual(self.windows(month=3), [(date(y, 3, 1), date(y, 3, 31)) for y in (2024, 2025, 2026)])
        self.assertEqual(self.windows(month="지난달"), [(date(2026, 10, 1), date(2026, 10, 31))])
        self.assertEqual(self.windows(month="이번 달"), [(date(2026, 11, 1), END)])

    def test_years_and_seasons(self):
        self.assertEqual(self.windows(year="작년"), [(date(2025, 1, 1), date(2025, 12, 31))])
        self.assertEqual(self.windows(season="여름", year=2026), [(date(2026, 6, 1), date(2026, 8, 31))])
        self.assertEqual(self.windows(season="겨울", year=2025), [(date(2025, 12, 1), date(2026, 2, 28))])
        self.assertEqual(len(self.windows(season="봄")), 3)

    def test_no_period(self):
        self.assertIsNone(self.windows())

    def test_only_overlapping_diagnoses(self):
        _, text = answer(reply(["negative_review_spike", "delivery_complaint"], period=when(event="설")), "설 택배")
        self.assertEqual(shown(text), ["K02"])
        self.assertNotIn(ask.PERIOD_NOTICE, text)
        _, text = answer(reply(["promotion"], period=when(event="블랙프라이데이")))
        self.assertEqual(shown(text), ["K08"])
        _, text = answer(reply(["promotion"], period=when(month=11, year="작년")), "작년 11월 행사")
        self.assertEqual(shown(text), ["K08"])
        self.assertNotIn(ask.PERIOD_NOTICE, text)

    def test_nothing_in_period_gives_nearest_in_one_line(self):
        _, text = answer(reply(["delivery_complaint", "negative_review_spike"], period=when(recent=True),
                               topics=["배송"]), "요즘 배송")
        self.assertIn("그 시기에는 뚜렷한 문제를 찾지 못했습니다", text)
        self.assertIn("찾아본 것: 배송 불만", text)
        k05 = BY_ID["K05"]
        self.assertIn(f"가장 가까운 진단: {k05['title']} ({k05['start']} ~ {k05['end']})", text)
        self.assertEqual(shown(text), [])
        self.assertNotIn("[K", text)

    def test_period_outside_data(self):
        _, text = answer(reply(["promotion"], period=when(year=2023, month=5)))
        self.assertIn("그 시기의 데이터는 없습니다", text)
        self.assertEqual(shown(text), [])

    def test_unread_period_is_told(self):
        _, text = answer(reply(["promotion"], period=when(other="지난주")), "지난주 행사")
        self.assertIn("'지난주'라는 시기는 읽지 못해 반영하지 못했습니다", text)
        self.assertEqual(shown(text), ["K08", "K09"])
        _, text = answer(reply(["promotion"], period=when(year="작년", other="3분기")), "작년 3분기 행사")
        self.assertIn("'3분기'라는 시기는 읽지 못해", text)
        self.assertEqual(shown(text), ["K08"])
        _, text = answer(reply(["promotion"], period=when(month=13)))
        self.assertIn("'13월'이라는 시기는 읽지 못해", text)

    def test_period_the_llm_missed_is_told(self):
        _, text = answer(reply(["product_sales_decline"], ["P0085"]), "작년 키보드")
        self.assertIn(ask.PERIOD_NOTICE, text)
        _, text = answer(reply(["product_sales_decline"], ["P0085"], period=when(year="올해")), "올해 키보드")
        self.assertNotIn(ask.PERIOD_NOTICE, text)

    def test_comparison_is_not_a_period(self):
        for intent in (reply(["category_growth"], categories=["뷰티"]),
                       reply(["category_growth"], categories=["뷰티"], period=when(year="작년"))):
            _, text = answer(intent, "작년보다 화장품 잘 나가?")
            self.assertEqual(shown(text), ["K10"], intent)
            self.assertNotIn(ask.PERIOD_NOTICE, text)
        _, text = answer(reply(["promotion"], period=when(year="작년")), "작년 행사가 지난달보다 나았어?")
        self.assertEqual(shown(text), ["K08"])

    def test_broken_period(self):
        bad = json.loads(reply(["promotion"]))
        bad["period"] = "설"
        self.assertIn("읽을 수 없습니다", answer(json.dumps(bad))[1])


class Basis(unittest.TestCase):
    def test_notes_are_added_by_code(self):
        self.assertIn("기준: 180일 넘게 구매가 없는 고객 기준이며, 여러 번 산 고객도 포함합니다.", ask.evidence(BY_ID["K15"]))
        self.assertIn("기준: SNS광고 전체 기준이며, 인스타그램 같은 개별 매체는 구분할 수 없습니다.", ask.evidence(BY_ID["K11"]))
        self.assertNotIn("기준:", ask.evidence(BY_ID["K05"]))


if __name__ == "__main__":
    unittest.main()
