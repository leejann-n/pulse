"""웹 서버. 실제 API 대신 가짜 응답을 쓴다."""
import http.client
import json
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ask
import serve
from test_understand import Fake, reply

ITEMS, PRODUCTS = ask.load()
BY_ID = {x["id"]: x for x in ITEMS}


class Server(unittest.TestCase):
    def start(self, client=None, missing="키가 없습니다"):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        page = Path(tmp.name) / "index.html"
        page.write_text("<title>PULSE</title>", encoding="utf-8")
        server = serve.make_server(ITEMS, PRODUCTS, client=client, missing=missing, port=0, page=page)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.address, self.port = server.server_address
        self.here = f"127.0.0.1:{self.port}"
        return server

    def send(self, method, path, body=None, headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        self.addCleanup(conn.close)
        conn.putrequest(method, path, skip_host=True, skip_accept_encoding=True)
        headers = {"Host": self.here, **(headers or {})}
        if body is not None:
            headers.setdefault("Content-Length", str(len(body)))
        for name, value in headers.items():
            if value is not None:
                conn.putheader(name, value)
        conn.endheaders(body)
        response = conn.getresponse()
        return response.status, response.read().decode("utf-8"), response

    def post(self, question="선반 배송 불만은 왜 늘었어?", raw=None, **headers):
        body = raw if raw is not None else json.dumps({"question": question}).encode("utf-8")
        base = {"Origin": f"http://{self.here}", "Content-Type": "application/json"}
        base.update({k.replace("_", "-"): v for k, v in headers.items()})
        status, text, _ = self.send("POST", "/api/ask", body, base)
        return status, json.loads(text)

    def test_listens_only_on_this_computer(self):
        self.start()
        self.assertEqual(self.address, "127.0.0.1")

    def test_page(self):
        self.start()
        status, text, response = self.send("GET", "/")
        self.assertEqual((status, text), (200, "<title>PULSE</title>"))
        self.assertIn("text/html", response.getheader("Content-Type"))

    def test_nothing_else_is_open(self):
        self.start()
        for path in ("/.env", "/.env.example", "/data/raw/products.csv", "/data/ground_truth/", "/output/insights.json",
                     "/output/index.html", "/index.html", "/ask.py", "/../.env", "/..%2f.env", "/%2e%2e/.env",
                     "/%2e%2e%2f.env", "//.env", "/api/ask", "/?file=.env"):
            status, text, _ = self.send("GET", path)
            self.assertEqual(status, 404, path)
            self.assertNotIn("ANTHROPIC", text, path)
            self.assertNotIn("product_id", text, path)
        for method in ("HEAD", "PUT", "DELETE"):
            self.assertGreaterEqual(self.send(method, "/.env")[0], 400, method)
        status, _, _ = self.send("POST", "/", b"{}", {"Origin": f"http://{self.here}", "Content-Type": "application/json"})
        self.assertEqual(status, 404)

    def test_answer_matches_terminal(self):
        client = Fake(reply(["delivery_complaint"], ["P0027"]))
        self.start(client)
        status, data = self.post()
        self.assertEqual(status, 200)
        card, = data["cards"]
        self.assertEqual((card["id"], card["title"], card["verdict"]), ("K05", BY_ID["K05"]["title"], "linked"))
        text = ask.answer("선반 배송 불만은 왜 늘었어?", ITEMS, PRODUCTS, client=client)
        self.assertIn(f"[K05] {card['summary']}", text)
        self.assertIn("\n".join([f"[K05] {card['title']}", *card["evidence"]]), text)

    def test_other_sites_are_refused(self):
        client = Fake(reply(["promotion"]))
        self.start(client)
        for headers in ({"Origin": "http://evil.example"}, {"Origin": "null"}, {"Origin": None},
                        {"Origin": f"http://127.0.0.1:{self.port + 1}"}, {"Host": "evil.example"},
                        {"Host": "evil.example", "Origin": "http://evil.example"}):
            status, data = self.post(**headers)
            self.assertEqual(status, 403, headers)
            self.assertIn("error", data)
        self.assertEqual(self.send("GET", "/", headers={"Host": "evil.example"})[0], 403)
        self.assertEqual(client.calls, [])  # 비용이 나가지 않는다
        here = f"localhost:{self.port}"
        self.assertEqual(self.post(Host=here, Origin=f"http://{here}")[0], 200)

    def test_bad_requests_say_why(self):
        client = Fake(reply(["promotion"]))
        self.start(client)
        cases = [(dict(question="가" * 201), 400, "200자"), (dict(question="   "), 400, "질문을 입력"),
                 (dict(raw=b"not json"), 400, "읽을 수 없"), (dict(raw=b'["a"]'), 400, "읽을 수 없"),
                 (dict(raw=b'{"question": 3}'), 400, "읽을 수 없"), (dict(raw=b"\xff\xfe"), 400, "읽을 수 없"),
                 (dict(Content_Type="text/plain"), 415, "JSON"), (dict(raw=b"x" * 5000), 413, "너무"),
                 (dict(Content_Length="abc", raw=b""), 400, "읽을 수 없")]
        for kwargs, expected, reason in cases:
            status, data = self.post(**kwargs)
            self.assertEqual(status, expected, kwargs)
            self.assertIn(reason, data["error"], kwargs)
        self.assertEqual(client.calls, [])
        self.assertEqual(self.post("가" * 200)[0], 200)

    def test_error_details_are_hidden(self):
        self.start(Fake(RuntimeError("sk-secret")))
        status, data = self.post("키보드 판매는 왜 줄었어?")
        text = json.dumps(data, ensure_ascii=False)
        self.assertEqual(status, 200)
        self.assertEqual(data["notices"], ["낱말 방식으로 찾았습니다."])
        self.assertEqual([c["id"] for c in data["cards"]], ["K03"])
        for word in ("secret", "RuntimeError", "ANTHROPIC", ".env"):
            self.assertNotIn(word, text)

    def test_missing_key_is_not_described(self):
        self.start(missing=".env에 ANTHROPIC_API_KEY가 없습니다.")
        self.assertNotIn("ANTHROPIC", json.dumps(self.post()[1], ensure_ascii=False))

    def test_crash_gives_a_plain_message(self):
        self.start()
        with mock.patch.object(serve.ask, "respond", side_effect=ValueError("sk-secret")), \
                mock.patch.object(serve.sys, "stderr", SimpleNamespace(write=lambda s: None, flush=lambda: None)):
            status, data = self.post()
        self.assertEqual(status, 500)
        self.assertNotIn("secret", json.dumps(data))

    def test_ask_back_has_ids(self):
        self.start(Fake(reply(categories=["뷰티"], status="unclear")))
        _, data = self.post("화장품 어쩌구")
        self.assertEqual(data["lines"], [ask.ASK_BACK])
        self.assertEqual(data["suggestions"], [{"id": "K10", "title": "뷰티 판매 비중 증가"}])
        self.assertEqual(data["cards"], [])


if __name__ == "__main__":
    unittest.main()
