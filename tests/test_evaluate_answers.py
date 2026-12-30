import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from evaluate_answers import grade, load_questions

SHELF = {"id": "K05", "type": "delivery_complaint", "product_id": "P0027", "category": "홈리빙", "cause_level": "linked"}
SITE = {"id": "K02", "type": "negative_review_spike", "product_id": None, "category": None, "cause_level": "linked"}
HOME = {"id": "K06", "type": "category_decline", "product_id": None, "category": "홈리빙", "cause_level": "unknown"}


def row(types, target="", kind="linked"):
    return {"question": "q", "expected_types": types, "expected_target": target, "answer_kind": kind}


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

    def test_questions_file(self):
        rows = load_questions()
        self.assertEqual(len(rows), 15)
        self.assertEqual(sorted({r["answer_kind"] for r in rows}), ["linked", "none", "unknown"])


if __name__ == "__main__":
    unittest.main()
