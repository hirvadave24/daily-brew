"""Local web server for Part A static files and Part B Brew Buddy /api/chat."""

import json
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from brewbuddy.assistant import answer_question


class BrewBuddyHandler(SimpleHTTPRequestHandler):
    """Serve part_a/ static files and route POST /api/chat to brewbuddy.assistant."""

    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:
        if self.path != "/api/chat":
            self._send_json(404, {"error": "Not found"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8")
            data = json.loads(raw) if raw else {}
            question = (data.get("question") or "").strip()
            if not question:
                self._send_json(400, {"error": "Please enter a question."})
                return

            result = answer_question(question, label="web_chat")
            self._send_json(200, {
                "answer": result["answer"],
                "retrieved_ids": result["retrieved_ids"],
            })
        except Exception as exc:
            self._send_json(500, {"error": f"Brew Buddy is unavailable right now ({type(exc).__name__})."})


class ReusableThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True


def main() -> None:
    port = int(os.environ.get("PORT", "8001"))
    handler = partial(BrewBuddyHandler, directory="part_a")
    server = ReusableThreadingHTTPServer(("127.0.0.1", port), handler)
    print(f"Serving Daily Brew at http://127.0.0.1:{port} (Ctrl+C to stop)")
    server.serve_forever()


if __name__ == "__main__":
    main()

