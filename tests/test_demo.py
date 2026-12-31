"""설치 없이 보는 데모(docs/index.html). API는 쓰지 않는다."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import ask
import build_page

ITEMS, PRODUCTS = ask.load()
TEMPLATE = (ROOT / "web" / "template.html").read_text(encoding="utf-8")
NOTE = "저장된 답변입니다. 직접 질문하려면 설치해서 실행하세요"
SERVER_WORDS = ["api/ask", "fetch(", "127.0.0.1", "localhost", "sk-ant", "ANTHROPIC_API_KEY"]


class Demo(unittest.TestCase):
    def test_saved_answers_are_what_pulse_answers(self):
        saved = build_page.demo_answers(ITEMS, PRODUCTS)
        self.assertEqual(list(saved), build_page.SCREEN_EXAMPLES)
        for question, reply in saved.items():
            real = ask.respond(question, ITEMS, PRODUCTS)
            self.assertTrue(reply["cards"], question)
            self.assertEqual(reply["cards"], real["cards"])
            self.assertNotIn("fallback", reply)

    def test_demo_has_no_server_address_or_key(self):
        html = build_page.page(TEMPLATE, {"demo": build_page.demo_answers(ITEMS, PRODUCTS)}, demo=True)
        for word in SERVER_WORDS:
            self.assertNotIn(word, html)
        self.assertIn(NOTE, html)

    def test_normal_screen_still_asks_the_server(self):
        html = build_page.page(TEMPLATE, {}, demo=False)
        self.assertIn("fetch('/api/ask'", html)

    def test_data_cannot_close_the_script(self):
        html = build_page.page(TEMPLATE, {"x": "</script>"}, demo=False)
        self.assertNotIn('"</script>"', html)

    def test_published_demo_is_current_and_clean(self):
        html = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        for word in SERVER_WORDS:
            self.assertNotIn(word, html)
        saved = build_page.demo_answers(ITEMS, PRODUCTS)
        self.assertIn(json.dumps(saved, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c"), html)


if __name__ == "__main__":
    unittest.main()
