import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import evaluate_answers
from evaluate_answers import ROOT, grade, load_questions, parse_args, result_path

SHELF = {"id": "K05", "start": "2026-07-19", "end": "2026-09-26", "type": "delivery_complaint", "product_id": "P0027", "category": "홈리빙", "cause_level": "linked"}
SITE = {"id": "K02", "start": "2026-02-08", "end": "2026-03-07", "type": "negative_review_spike", "product_id": None, "category": None, "cause_level": "linked"}
HOME = {"id": "K06", "start": "2026-09-01", "end": "2026-11-30", "type": "category_decline", "product_id": None, "category": "홈리빙", "cause_level": "unknown"}


def row(types, target="", kind="linked", period=""):
    return {"question": "q", "expected_types": types, "expected_target": target, "expected_period": period, "answer_kind": kind}


class Grade(unittest.TestCase):
    def test_pass(self):
        r = grade(row("negative_review_spike|delivery_complaint"), [SITE, SHELF])
        self.assertEqual((r["found"], r["clean"], r["verdict"], r["passed"], r["reasons"]), (True, True, True, True, []))

    def test_wrong_target_is_not_found(self):
        r = grade(row("delivery_complaint", "P0085"), [SHELF])
        self.assertFalse(r["found"])
        self.assertIsNone(r["verdict"])
        self.assertFalse(r["passed"])

    def test_category_target(self):
        self.assertTrue(grade(row("category_decline", "홈리빙", "unknown"), [HOME])["passed"])

    def test_mixed_in(self):
        r = grade(row("delivery_complaint"), [SHELF, HOME])
        self.assertEqual((r["found"], r["clean"], r["passed"]), (True, False, False))

    def test_wrong_verdict(self):
        r = grade(row("delivery_complaint", "P0027", "unknown"), [SHELF])
        self.assertEqual((r["found"], r["verdict"], r["passed"]), (True, False, False))

    def test_none(self):
        self.assertTrue(grade(row("", kind="none"), [])["passed"])
        self.assertFalse(grade(row("", kind="none"), [SHELF])["passed"])

    def test_period_must_overlap(self):
        both = "negative_review_spike|delivery_complaint"
        r = grade(row(both, period="2026-02"), [SITE, SHELF])
        self.assertEqual((r["found"], r["clean"], r["passed"]), (True, False, False))
        self.assertTrue(grade(row(both, period="2026-02"), [SITE])["passed"])
        self.assertFalse(grade(row(both, period="2025-02"), [SITE])["found"])

    def test_other_target_is_mixed_in(self):
        other = {**SHELF, "id": "K99", "product_id": "P0001"}
        r = grade(row("delivery_complaint", "P0027"), [SHELF, other])
        self.assertEqual((r["found"], r["clean"]), (True, False))

    def test_questions_option(self):
        self.assertEqual(parse_args([]).questions, ROOT / "tests" / "questions.csv")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "other.csv"
            path.write_text("question,expected_types,expected_target,expected_period,answer_kind\n새 질문,,,,none\n", encoding="utf-8")
            args = parse_args(["--questions", str(path)])
            self.assertEqual([r["question"] for r in load_questions(args.questions)], ["새 질문"])

    def test_result_file_per_question_file(self):
        self.assertEqual(result_path(ROOT / "tests" / "questions.csv"), ROOT / "output" / "answers_questions.md")
        self.assertEqual(result_path(Path("x/questions_final.csv")), ROOT / "output" / "answers_questions_final.md")

    def test_saved_file_name_is_printed(self):
        reply = SimpleNamespace(stop_reason="end_turn", content=[SimpleNamespace(type="text", text="x")])
        fake = SimpleNamespace(messages=SimpleNamespace(create=lambda **request: reply))
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(evaluate_answers.ask, "make_client", return_value=(fake, None)), \
                mock.patch.object(evaluate_answers, "result_path", return_value=Path(tmp) / "answers_new.md"), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            evaluate_answers.run_llm([row("", kind="none")], *evaluate_answers.ask.load(), Path("new.csv"))
        self.assertIn("output/answers_new.md에 저장했습니다.", out.getvalue())

    def test_questions_file(self):
        rows = load_questions()
        self.assertEqual(len(rows), 15)
        self.assertEqual([sum(r["answer_kind"] == k for r in rows) for k in ("linked", "unknown", "none")], [4, 6, 5])
        self.assertEqual({r["question"][:2]: r["expected_period"] for r in rows if r["expected_period"]},
                         {"설 ": "2026-02", "블프": "2025-11"})


if __name__ == "__main__":
    unittest.main()
