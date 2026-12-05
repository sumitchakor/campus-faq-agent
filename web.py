"""A small web page for the agent, using only the Python standard library.

    python web.py              # then open http://127.0.0.1:8000
    python web.py --port 8080
    python web.py --llm        # optional LLM step (see README)

Questions are not saved anywhere: nothing is logged to disk.
"""

import argparse
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from faq_agent import CampusFAQAgent

STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "faq_agent", "static", "index.html")


def make_handler(agent, use_llm):
    class Handler(BaseHTTPRequestHandler):
        def _send(self, code, body, content_type):
            data = body.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path in ("/", "/index.html"):
                with open(STATIC, encoding="utf-8") as fh:
                    self._send(200, fh.read(), "text/html; charset=utf-8")
            else:
                self._send(404, "Not found", "text/plain; charset=utf-8")

        def do_POST(self):
            if self.path != "/api/ask":
                self._send(404, json.dumps({"error": "not found"}), "application/json")
                return
            try:
                length = min(int(self.headers.get("Content-Length", 0)), 10_000)
                payload = json.loads(self.rfile.read(length) or b"{}")
                question = str(payload.get("question", ""))
            except (ValueError, TypeError):
                self._send(400, json.dumps({"error": "send JSON like {\"question\": \"...\"}"}), "application/json")
                return
            answer = agent.ask(question, use_llm=use_llm)
            self._send(200, json.dumps(answer.to_dict()), "application/json")

        def log_message(self, *args):
            pass  # do not print or store students' questions

    return Handler


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--llm", action="store_true")
    args = ap.parse_args()

    llm = None
    if args.llm:
        from faq_agent.llm import OpenAICompatibleLLM, LLMError
        try:
            llm = OpenAICompatibleLLM()
        except LLMError as exc:
            sys.exit(f"Cannot use --llm: {exc}. See README.md, section 'Optional LLM mode'.")

    agent = CampusFAQAgent(llm=llm)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(agent, args.llm))
    print(f"Campus FAQ agent running at http://127.0.0.1:{args.port}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
