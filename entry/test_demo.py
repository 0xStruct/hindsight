"""Offline tests of the demo data and local request flow. No provider calls."""

import json
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from unittest.mock import patch

import savant
import server
import snap
from build_demo import WEB, citation, table
from verify import check


def data():
    return json.loads(
        (WEB / "reviews.js")
        .read_text()
        .removeprefix("const reviews = ")
        .strip()
        .removesuffix(";")
    )


class DemoDataTests(unittest.TestCase):
    def test_ledger(self):
        replay = data()
        sources = table("citations.csv")
        for row in table("runs.csv"):
            key = (row["proposal"], row["method"])
            answer = replay[key[0]][key[1]]
            for name in [
                "input_tokens",
                "output_tokens",
                "cached_input_tokens",
                "score",
                "elapsed_seconds",
            ]:
                self.assertEqual(float(row[name]), answer[name])
            self.assertEqual(
                sum(bool(i["page"]) for i in answer["evidence"]),
                int(row["pdf_matches"]),
            )
            entries = [r for r in sources if (r["proposal"], r["method"]) == key]
            for item, source in zip(answer["evidence"], entries, strict=True):
                self.assertEqual(citation(item, source), item)
        for case, filename in [
            ("parks", "followup.csv"),
            ("connections", "connections-followup.csv"),
        ]:
            followup = replay[case]["followup"]
            for item, source in zip(followup["evidence"], table(filename), strict=True):
                self.assertEqual(citation(item, source), item)
            self.assertNotIn("score", followup)

    def test_snap_replays_match_case_payloads(self):
        replay = json.loads(
            snap.REPLAY.read_text()
            .strip()
            .removeprefix("const snapReplays = ")
            .removesuffix(";")
        )
        self.assertEqual(set(replay), {"parks", "connections"})
        for case, config in snap.CASE_CONFIG.items():
            self.assertEqual(replay[case]["checks"], config["checks"])
            for example, spec in config["packets"].items():
                row = replay[case]["cases"][example]
                self.assertEqual(row["observations"], spec["observations"])
                self.assertEqual(row["choice"], spec["expected"])
                request = snap.request_data(row["observations"], case)
                self.assertEqual(
                    savant.digest(json.dumps(request, sort_keys=True).encode()),
                    row["request_sha256"],
                )

    def test_source_mismatch(self):
        row = table("citations.csv")[1]
        with self.assertRaises(ValueError):
            citation({**row, "review_id": "P000000-PPAR"}, row)
        with self.assertRaises(ValueError):
            citation(row, {**row, "report_url": "invalid"})
        self.assertIn(
            "ID absent", check("P000000-ICRR\nexample", {"evidence": [row]})[0]
        )

    def test_custom_inputs(self):
        with self.assertRaises(savant.ReviewError):
            savant.payload("parks", "hybrid", "Different proposal")


class DemoServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def setUp(self):
        self.server.live = True
        self.connection = HTTPConnection(*self.server.server_address, timeout=5)
        self.addCleanup(self.connection.close)

    def request(self, text="Change the payment rule", path="/api/review", case="parks"):
        payload = (
            {"observations": text, "case": case}
            if path == "/api/snap"
            else {"case": case, "proposal": text}
        )
        self.connection.request(
            "POST",
            path,
            json.dumps(payload),
            {
                "Origin": f"http://127.0.0.1:{self.server.server_port}",
                "Content-Type": "application/json",
            },
        )
        response = self.connection.getresponse()
        return response.status, json.loads(response.read())

    def test_offline(self):
        self.server.live = False
        with patch.object(server, "review") as review:
            self.assertEqual(self.request()[0], 403)
            review.assert_not_called()
        for path in server.ASSETS:
            self.connection.request("GET", path)
            response = self.connection.getresponse()
            self.assertEqual(response.status, 200)
            self.assertTrue(response.read())

    def test_errors_and_retry(self):
        with patch.object(server, "api_key", return_value=""):
            self.assertEqual(self.request()[0], 503)
        with (
            patch.object(server, "api_key", return_value="stub"),
            patch.object(
                server,
                "review",
                side_effect=[savant.ReviewError("PRIVATE"), {"decision": "revise"}],
            ) as review,
        ):
            self.assertEqual(self.request("  ")[0], 400)
            status, message = self.request()
            self.assertEqual(status, 502)
            self.assertNotIn("PRIVATE", message["error"])
            self.assertEqual(self.request(), (200, {"decision": "revise"}))
            review.assert_called_with("parks", "Change the payment rule")

    def test_snap_route(self):
        with (
            patch.object(server, "api_key", return_value="stub"),
            patch.object(
                server, "decide", return_value={"choice": "request_evidence"}
            ) as decide,
        ):
            self.assertEqual(self.request("  ", "/api/snap")[0], 400)
            self.assertEqual(
                self.request("Counts only", "/api/snap"),
                (200, {"choice": "request_evidence"}),
            )
            decide.assert_called_once_with("Counts only", "parks")
            self.assertEqual(
                self.request("Meter logs", "/api/snap", case="connections"),
                (200, {"choice": "request_evidence"}),
            )
            decide.assert_called_with("Meter logs", "connections")
