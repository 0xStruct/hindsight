"""Serve only the local demo. Live calls are opt-in and same-origin."""

import argparse
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from review_replay import replay
from savant import HERE, INPUTS, ReviewError, api_key, run
from snap import decide
from verify import check

WEB = HERE.parent / "web"
ASSETS = {
    "/": "text/html",
    "/index.html": "text/html",
    "/mark.svg": "image/svg+xml",
    "/style.css": "text/css",
    "/app.js": "application/javascript",
    "/reviews.js": "application/javascript",
    "/snap-replays.js": "application/javascript",
    "/landscape.js": "application/javascript",
}
BUSY = threading.Lock()


def review(case, proposal):
    folder = run(case, "full", proposal)
    meta, answer = replay(folder)
    usage = meta.get("usage") or {}
    checks = check((INPUTS / "lessons.txt").read_text(), answer)
    for item, status in zip(answer["evidence"], checks):
        matched = status.endswith("  Text match")
        item.update(
            kind="Archive match" if matched else "Unconfirmed",
            note=(
                "The cited text occurs under this review ID. Interpretation still needs review."
                if matched
                else "Do not rely on this citation. The archive check failed."
            ),
        )
    return {
        **answer,
        "proposal": proposal,
        "elapsed_seconds": meta["elapsed_seconds"],
        "input_tokens": usage.get("prompt_tokens"),
        "output_tokens": usage.get("completion_tokens"),
    }


class Handler(BaseHTTPRequestHandler):
    def respond(self, code, body, mime="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'; object-src 'none'",
        )
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path not in ASSETS:
            return self.respond(404, {"error": "Unknown page"})
        self.respond(200, (WEB / (path[1:] or "index.html")).read_bytes(), ASSETS[path])

    def do_POST(self):
        host = f"127.0.0.1:{self.server.server_port}"
        if (
            self.path not in ("/api/review", "/api/snap")
            or self.headers.get("Host") != host
            or self.headers.get("Origin") != "http://" + host
            or self.headers.get_content_type() != "application/json"
        ):
            return self.respond(
                403, {"error": "Open the local address printed by the server."}
            )
        if not self.server.live:
            return self.respond(
                403,
                {
                    "error": "Live calls are off. Start entry/server.py with --live to enable them."
                },
            )
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 16384:
                raise ValueError
            data = json.loads(self.rfile.read(size))
            snap = self.path == "/api/snap"
            proposal = data["observations"] if snap else data["proposal"]
            case = data.get("case", "parks") if snap else data["case"]
            if (
                case not in ("parks", "connections")
                or not isinstance(proposal, str)
                or not proposal.strip()
                or len(proposal) > 3000
            ):
                raise ValueError
        except (KeyError, ValueError, TypeError):
            return self.respond(
                400, {"error": "Supply a supported case and text of 1–3000 characters."}
            )
        if not BUSY.acquire(blocking=False):
            return self.respond(
                409, {"error": "One review is already running. Wait for it to finish."}
            )
        try:
            if not api_key():
                return self.respond(
                    503,
                    {
                        "error": "No SubQ key configured. Set SUBQ_API_KEY on the server."
                    },
                )
            answer = decide(proposal, case) if snap else review(case, proposal)
        except (ReviewError, OSError, ValueError, TypeError, KeyError, ImportError):
            if snap:
                return self.respond(
                    502, {"error": "Snap could not complete the check. Try again."}
                )
            return self.respond(
                502,
                {
                    "error": "Review failed. Check the screened inputs, server dependencies and Savant connection. No partial result was used."
                },
            )
        finally:
            BUSY.release()
        self.respond(200, answer)


def serve(port, live):
    os.umask(0o077)
    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        server.live = live
        print(
            f"http://127.0.0.1:{server.server_port}/",
            "· Live calls enabled" if live else "· Offline replay",
            flush=True,
        )
        server.serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument(
        "--live",
        action="store_true",
        help="Allow explicit Savant and Snap requests from this local page.",
    )
    args = parser.parse_args()
    serve(args.port, args.live)
