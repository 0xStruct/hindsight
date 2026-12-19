"""Run with python -m unittest discover -s entry. No hosted requests."""

import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import review_replay
import savant

ANSWER = {
    "decision": "revise",
    **dict.fromkeys(savant.FIELDS, "A substantive response."),
    "evidence": [],
}
USAGE = {"prompt_tokens": 36, "completion_tokens": 23}


class Response:
    status_code = 200

    def __init__(self, answer=None, finish="stop", done=True):
        events = [
            {"choices": [{"delta": {"reasoning_content": "PRIVATE"}}]},
            {
                "choices": [
                    {
                        "delta": {
                            "content": json.dumps(ANSWER) if answer is None else answer
                        },
                        "finish_reason": finish,
                    }
                ]
            },
            {"usage": USAGE, "choices": []},
        ]
        self.lines = [b": ping"] + [b"data: " + json.dumps(e).encode() for e in events]
        if done:
            self.lines.append(b"data: [DONE]")

    def iter_lines(self):
        return iter(self.lines)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass


class TestReview(unittest.TestCase):
    def test_collect(self):
        meta = {}
        self.assertEqual(savant.collect(Response(), meta), ANSWER)
        self.assertEqual(meta["usage"], USAGE)
        self.assertTrue(meta["terminated"])
        self.assertNotIn("PRIVATE", str(meta))

    def test_broken_streams(self):
        for response in (
            Response(done=False),
            Response(finish=None),
            Response(finish="length"),
            Response(finish="error"),
            Response(answer="{}"),
            Response(answer="invalid"),
            Response(answer="null"),
        ):
            with (
                self.subTest(response=response),
                self.assertRaises((savant.ReviewError, ValueError)),
            ):
                savant.collect(response, {})
        error = Response()
        error.lines.insert(0, b'data: {"error":"PRIVATE"}')
        with self.assertRaisesRegex(savant.ReviewError, "streaming error"):
            savant.collect(error, {})

    def test_reject_schema_mismatch(self):
        for change in (
            {"evidence": ["project"]},
            {"decision": "maybe"},
            {"extra": 1},
            {"test": ""},
        ):
            with self.assertRaises(savant.ReviewError):
                savant.validate({**ANSWER, **change})

    def test_no_network_replay(self):
        with (
            TemporaryDirectory() as path,
            patch.object(savant, "RUNS", Path(path)),
            patch.object(savant, "payload", return_value=({}, {})),
            patch.object(
                savant,
                "submit",
                side_effect=lambda data, meta: savant.collect(Response(), meta),
            ) as submit,
            redirect_stdout(io.StringIO()),
        ):
            savant.run("parks", "smoke")
            folder = next(Path(path).iterdir())
            self.assertEqual(review_replay.replay(folder)[1], ANSWER)
            self.assertEqual(submit.call_count, 1)
            (folder / "answer.json").write_text("{}")
            with self.assertRaises(savant.ReviewError):
                review_replay.replay(folder)

    def test_failure_record(self):
        with (
            TemporaryDirectory() as path,
            patch.object(savant, "RUNS", Path(path)),
            patch.object(savant, "payload", return_value=({}, {})),
            patch.object(savant, "submit", side_effect=ValueError("PRIVATE")),
            redirect_stdout(io.StringIO()),
        ):
            with self.assertRaises(savant.ReviewError):
                savant.run("parks", "full")
            folder = next(Path(path).iterdir())
            meta = (folder / "run.json").read_text()
            self.assertNotIn("PRIVATE", meta)
            self.assertEqual(json.loads(meta)["status"], "failed")
            self.assertFalse((folder / "answer.json").exists())
            with self.assertRaises(savant.ReviewError):
                review_replay.replay(folder)

    def test_live_request_contract(self):
        with (
            patch.object(savant, "api_key", return_value="mock"),
            patch("requests.Session") as client,
        ):
            session = client.return_value.__enter__.return_value
            session.post.return_value = Response()
            meta = {}
            self.assertEqual(savant.submit({"stream": True}, meta), ANSWER)
            self.assertFalse(session.trust_env)
            self.assertFalse(session.post.call_args.kwargs["allow_redirects"])
            self.assertEqual(session.post.call_args.args[0], savant.PROVIDER)
            self.assertNotIn("mock", str(meta))

    def test_request_matches_one_case(self):
        with TemporaryDirectory() as path:
            root = Path(path)
            (root / "parks.txt").write_text("Example proposal")
            (root / "prompt.txt").write_text("Review.")
            (root / "tests.json").write_text("NEVER SEND")
            (root / "CASEBOOK.md").write_text("NEVER SEND")
            (root / "inputs.json").write_text(
                json.dumps({"../lessons.txt": {"sha256": "source"}})
            )
            text = "Example evidence"
            (root / "lessons.txt").write_text(text)
            (root / "manifest.json").write_text(
                json.dumps(
                    {
                        "lessons.txt": {
                            "source_sha256": "source",
                            "sha256": savant.digest(text.encode()),
                            "cl100k_base": 2,
                        }
                    }
                )
            )
            with (
                patch.object(savant, "HERE", root),
                patch.object(savant, "INPUTS", root),
            ):
                req, meta = savant.payload("parks", "full")
                self.assertEqual(
                    req["messages"],
                    [
                        {"role": "system", "content": "Review."},
                        {
                            "role": "user",
                            "content": "Evaluation archive\nExample evidence\nCommittee proposal\nExample proposal",
                        },
                    ],
                )
                self.assertNotIn("Example evidence", str(meta))
                self.assertNotIn("NEVER SEND", str(req))
                (root / "lessons.txt").write_text("changed")
                with self.assertRaises(savant.ReviewError):
                    savant.payload("parks", "full")

    def test_missing_key_and_http_errors(self):
        with (
            patch.object(savant, "api_key", return_value=""),
            patch("requests.Session") as client,
        ):
            with self.assertRaises(savant.ReviewError):
                savant.submit({}, {})
            client.assert_not_called()
        with (
            patch.object(savant, "api_key", return_value="mock"),
            patch("requests.Session") as client,
        ):
            response = Response()
            response.status_code = 429
            session = client.return_value.__enter__.return_value
            session.post.return_value = response
            with self.assertRaisesRegex(savant.ReviewError, "429"):
                savant.submit({}, {})
            self.assertEqual(session.post.call_count, 1)

    def test_bad_replay_record(self):
        with TemporaryDirectory() as path:
            folder = Path(path)
            for status, terminated in [
                ("running", True),
                ("complete", False),
                ("failed", True),
            ]:
                savant.save(
                    folder / "run.json", {"status": status, "terminated": terminated}
                )
                with self.assertRaises(savant.ReviewError):
                    review_replay.replay(folder)
