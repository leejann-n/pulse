"""질문창이 있는 화면을 이 컴퓨터에서만 여는 작은 서버.

    python serve.py          http://127.0.0.1:8000

여는 주소는 GET / (output/index.html)와 POST /api/ask 둘뿐이다. 폴더는 공개하지 않는다.
답은 ask.py의 respond가 만든다. 질문마다 API 비용이 나가므로 다른 사이트의 요청은 받지 않는다.
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import ask

HOST, PORT = "127.0.0.1", 8000
PAGE = ask.ROOT / "output" / "index.html"
MAX_QUESTION = 200
MAX_BODY = 4096  # 바이트. 질문 200자를 담기에 넉넉하다
UNREADABLE = "요청을 읽을 수 없습니다."


class Refused(Exception):
    def __init__(self, status, reason):
        self.status, self.reason = status, reason


class Handler(BaseHTTPRequestHandler):
    timeout = 10  # 요청을 다 보내지 않는 연결은 끊는다

    def log_message(self, *args):  # 접속할 때마다 찍히는 기록은 남기지 않는다
        pass

    def do_GET(self):
        try:
            self.check_host()
            if self.path != "/":
                raise Refused(404, "없는 주소입니다.")
            if not self.server.page.exists():
                raise Refused(503, "화면 파일이 없습니다. python build_page.py를 실행하세요.")
            self.send(200, "text/html; charset=utf-8", self.server.page.read_bytes())
        except Refused as refused:
            self.send_json(refused.status, {"error": refused.reason})

    def do_POST(self):
        try:
            body = self.read_body()  # 거절해도 보낸 내용은 읽어야 응답이 끊기지 않는다
            self.check_host()
            if self.headers.get("Origin") != f"http://{self.headers.get('Host')}":
                raise Refused(403, "이 화면에서 보낸 질문만 받습니다.")
            if self.path != "/api/ask":
                raise Refused(404, "없는 주소입니다.")
            reply = ask.respond(self.question(body), self.server.items, self.server.products, client=self.server.client,
                                model=self.server.model, missing=self.server.missing)
            # 낱말 방식으로 찾은 이유에는 키나 오류 내용이 들어갈 수 있어 화면에는 사실만 알린다
            if reply.pop("fallback"):
                reply["notices"].append("낱말 방식으로 찾았습니다.")
            self.send_json(200, reply)
        except Refused as refused:
            self.send_json(refused.status, {"error": refused.reason})
        except Exception as error:
            print(f"답을 만들지 못했습니다 ({type(error).__name__}).", file=sys.stderr)
            self.send_json(500, {"error": "답을 만들지 못했습니다. 잠시 뒤 다시 물어봐 주세요."})

    def check_host(self):
        # 다른 이름으로 이 서버를 가리키는 공격(DNS 리바인딩)을 막는다
        port = self.server.server_port
        if self.headers.get("Host") not in (f"127.0.0.1:{port}", f"localhost:{port}"):
            raise Refused(403, "이 주소로는 열 수 없습니다.")

    def read_body(self):
        try:
            length = int(self.headers.get("Content-Length", ""))
        except ValueError:
            raise Refused(400, UNREADABLE) from None
        if length < 0:
            raise Refused(400, UNREADABLE)
        if length > MAX_BODY:
            self.rfile.read(min(length, MAX_BODY * 16))
            raise Refused(413, "요청이 너무 큽니다.")
        return self.rfile.read(length)

    def question(self, body):
        if self.headers.get_content_type() != "application/json":
            raise Refused(415, "JSON으로 보내 주세요.")
        try:
            question = json.loads(body.decode("utf-8"))["question"].strip()
        except (ValueError, KeyError, TypeError, AttributeError):
            raise Refused(400, UNREADABLE) from None
        if not question:
            raise Refused(400, "질문을 입력해 주세요.")
        if len(question) > MAX_QUESTION:
            raise Refused(400, f"질문은 {MAX_QUESTION}자까지 받습니다.")
        return question

    def send_json(self, status, data):
        self.send(status, "application/json; charset=utf-8", json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def send(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")  # 다른 사이트가 화면을 끼워 넣지 못하게
        self.end_headers()
        self.wfile.write(body)


class Server(ThreadingHTTPServer):
    allow_reuse_address = False  # Windows에서 같은 포트를 두 번 여는 것을 막는다


def make_server(items, products, client=None, model=ask.DEFAULT_MODEL, missing="LLM을 연결하지 않았습니다.",
                port=PORT, page=PAGE):
    server = Server((HOST, port), Handler)
    server.items, server.products, server.client = items, products, client
    server.model, server.missing, server.page = model, missing, page
    return server


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    env = ask.read_env(ask.ROOT / ".env")
    client, missing = ask.make_client(env.get("ANTHROPIC_API_KEY"))
    model = env.get("PULSE_MODEL", ask.DEFAULT_MODEL)
    try:
        server = make_server(*ask.load(), client=client, model=model, missing=missing)
    except OSError:
        sys.exit(f"{PORT} 포트를 열 수 없습니다. 이미 실행 중인 serve.py가 있는지 확인하세요.")
    print(f"http://{HOST}:{PORT} 에서 열렸습니다. 끝내려면 Ctrl+C를 누르세요.")
    print(f"질문 이해: {model}" if client else f"낱말 방식으로 찾습니다: {missing}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n서버를 끝냈습니다.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
