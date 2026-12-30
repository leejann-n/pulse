import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import ask
import understand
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


class Fake:
    """anthropic 클라이언트 대신 쓰는 가짜. 받은 요청을 남긴다."""

    def __init__(self, text="", stop_reason="end_turn", error=None):
        self.calls, self.text, self.stop_reason, self.error = [], text, stop_reason, error
        self.messages = self

    def create(self, **request):
        if request["system"] == understand.SYSTEM:  # 질문 이해는 test_understand.py에서 시험한다
            raise RuntimeError("낱말 방식으로")
        self.calls.append(request)
        if self.error:
            raise self.error
        return SimpleNamespace(stop_reason=self.stop_reason, content=[
            SimpleNamespace(type="thinking", thinking=""), SimpleNamespace(type="text", text=self.text)])


class Sequence(Fake):
    """부를 때마다 다음 응답을 돌려주는 가짜."""

    def __init__(self, replies):
        super().__init__()
        self.replies = list(replies)

    def create(self, **request):
        if request["system"] == understand.SYSTEM:
            return super().create(**request)
        reply = self.replies[len(self.calls)]
        self.text, self.error = ("", reply) if isinstance(reply, Exception) else (reply, None)
        return super().create(**request)


class Summary(unittest.TestCase):
    Q = "조립식 선반 배송 불만 왜 늘었어?"
    GOOD = "[K05] 주문부터 출고까지가 0.9일에서 3.5일로 늘었고, 배송 부정 리뷰 비율은 4.6%에서 50%가 됐습니다."

    def answer(self, client, q=None, **kw):
        return ask.answer(q or self.Q, ITEMS, PRODUCTS, client=client, **kw)

    def assert_dropped(self, client, reason, q=None):
        text = self.answer(client, q)
        self.assertNotIn("요약 (LLM 작성)", text)
        line = [l for l in text.splitlines() if l.startswith("요약 없음:")]
        self.assertEqual(len(line), 1, text)
        self.assertIn(reason, line[0])
        self.assertIn("원인 판정:", text)
        if client.text.strip():
            self.assertNotIn(client.text, text)

    def test_summary_on_top_evidence_below(self):
        text = self.answer(Fake(self.GOOD))
        self.assertLess(text.index("요약 (LLM 작성)"), text.index(self.GOOD))
        self.assertLess(text.index(self.GOOD), text.index("기간: 2026-07-19"))
        self.assertIn(ask.evidence(BY_ID["K05"]), text)

    def test_only_question_and_guess_free_evidence_is_sent(self):
        client = Fake("[K04] 반품률이 올랐습니다.")
        text = self.answer(client, "USB 허브 뭐가 문제야?")
        sent = client.calls[0]["messages"][0]["content"]
        self.assertIn("USB 허브 뭐가 문제야?", sent)
        self.assertIn(ask.llm_evidence(BY_ID["K04"]), sent)
        self.assertNotIn("가능성이 높습니다", str(client.calls[0]))
        self.assertIn("추정(확인 안 됨): 실제 결함일 가능성이 높습니다.", text)

    def test_made_up_number(self):
        self.assert_dropped(Fake("[K05] 출고가 9.9일로 늘었습니다."), "9.9")

    def test_percent_must_match_percent(self):
        self.assert_dropped(Fake("[K05] 반품률이 3.5%입니다."), "3.5%")

    def test_displayed_percent_matches_raw_ratio(self):
        text = self.answer(Fake("[K03] 판매 비중이 19.7%에서 11.2%가 됐습니다."), "키보드 판매 왜 줄었어?")
        self.assertIn("요약 (LLM 작성)", text)

    def test_made_up_id(self):
        self.assert_dropped(Fake("[K99] 출고가 늦어졌습니다."), "K99")

    def test_id_of_item_not_shown(self):
        self.assert_dropped(Fake("[K02] 출고가 늦어졌습니다."), "K02")

    def test_cause_wording(self):
        self.assert_dropped(Fake("[K05] 출고 지연 때문에 불만이 늘었습니다."), "때문")

    def test_reason_wording(self):
        self.assert_dropped(Fake("[K05] 불만이 늘어난 이유는 출고 지연입니다."), "이유")

    def test_why_and_unchanged_wording(self):
        self.assert_dropped(Fake("[K05] 왜 늘었는지는 알 수 없습니다."), "왜")
        self.assert_dropped(Fake("[K05] 도착까지는 그대로였습니다."), "그대로")
        self.assert_dropped(Fake("[K05] 반품률은 변화가 없었습니다."), "변화가 없")
        self.assertIn("요약 (LLM 작성)", self.answer(Fake("[K05] 반품률은 뚜렷한 변화가 없었습니다.")))

    def test_call_failure(self):
        self.assert_dropped(Fake(error=RuntimeError("secret-key-value")), "RuntimeError")
        self.assertNotIn("secret-key-value", self.answer(Fake(error=RuntimeError("secret-key-value"))))

    def test_refusal_cut_off_or_empty(self):
        self.assert_dropped(Fake("[K05] 출고가", stop_reason="max_tokens"), "max_tokens")
        self.assert_dropped(Fake("", stop_reason="refusal"), "refusal")
        self.assert_dropped(Fake("  "), "비어")

    def test_no_diagnosis_no_call(self):
        for q in ("경쟁사 매출은 얼마야?", "맨투맨 왜 안 팔려?"):
            client = Fake("아무 말")
            text = self.answer(client, q)
            self.assertEqual(client.calls, [], q)
            self.assertNotIn("요약", text)

    def test_no_key(self):
        text = self.answer(None, missing="키가 없습니다")
        self.assertIn("요약 없음: 키가 없습니다", text)
        self.assertIn("[K05]", text)

    def test_model(self):
        client = Fake(self.GOOD)
        self.answer(client)
        self.assertEqual(client.calls[0]["model"], "claude-haiku-5-5")
        self.answer(client, model="other-model")
        self.assertEqual(client.calls[1]["model"], "other-model")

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


BANNED = f"{ask.CAUSAL}|{ask.OVERSTATED}"


def checks(**changed):
    """diagnose의 compare가 만드는 것과 같은 모양의 확인 목록."""
    rows = [("prep", "주문부터 출고까지", "일"), ("transit", "출고부터 도착까지", "일"),
            ("return", "반품률", "%"), ("price", "개당 실제 판매가", "천원")]
    return [{"key": k, "label": label, "unit": unit, "before": changed.get(k, (1, 1))[0],
             "during": changed.get(k, (1, 1))[1], "changed": k in changed} for k, label, unit in rows]


class SentEvidence(unittest.TestCase):
    def test_current_evidence_passes_its_own_check(self):
        for x in ITEMS:
            self.assertNotRegex(ask.llm_evidence(x), BANNED, x["id"])

    def test_verdict_stays_on_screen_but_is_not_sent(self):
        for x in ITEMS:
            self.assertIn("원인 판정:", ask.evidence(x), x["id"])
            self.assertNotIn("원인 판정", ask.llm_evidence(x), x["id"])

    def test_every_explain_branch_passes(self):
        for topic in ("배송", "상품 품질", "포장"):
            for changed in ({}, {"prep": (1, 3)}, {"transit": (1, 3)}, {"return": (.05, .2)}, {"price": (40, 30)}):
                fact = Diagnosis.explain(topic, checks(**changed))[0]
                self.assertNotRegex(fact, BANNED, (topic, changed))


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


class Retry(unittest.TestCase):
    Q, GOOD, BAD = Summary.Q, Summary.GOOD, "[K05] 출고가 9.9일로 늘었습니다."

    def run_with(self, *replies):
        client = Sequence(replies)
        return client, ask.answer(self.Q, ITEMS, PRODUCTS, client=client)

    def test_good_reply_is_not_retried(self):
        self.assertEqual(len(self.run_with(self.GOOD)[0].calls), 1)

    def test_retry_is_told_the_reason(self):
        client, text = self.run_with(self.BAD, self.GOOD)
        self.assertEqual(len(client.calls), 2)
        second = client.calls[1]["messages"][0]["content"]
        for part in (self.BAD, "근거에 없는 숫자가 있습니다 (9.9).", ask.llm_evidence(BY_ID["K05"])):
            self.assertIn(part, second)
        self.assertIn("요약 (LLM 작성)", text)
        self.assertNotIn(self.BAD, text)

    def test_only_once(self):
        client, text = self.run_with(self.BAD, "[K99] 없습니다.", self.GOOD)
        self.assertEqual(len(client.calls), 2)
        self.assertIn("요약 없음: 근거에 없는 진단 ID가 있습니다 (K99).", text)

    def test_failed_call_is_not_retried(self):
        client, text = self.run_with(RuntimeError("x"), self.GOOD)
        self.assertEqual(len(client.calls), 1)
        self.assertIn("요약 없음: LLM 호출에 실패했습니다", text)


if __name__ == "__main__":
    unittest.main()
