"""Offline regression tests for the matched, method-blind workflow."""

import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import phase2 as p


def sample(mode):
    return {
        "answer": {
            "risk": "issue",
            "evidence": [{"review_id": "P012345-PPAR", "fragment": "a funding gap"}],
        },
        "checks": ["P012345-PPAR  Text match"],
        "usage": {"prompt_tokens": 123},
        "run": mode,
    }


def grade():
    return {
        l: {
            **{d: {"why": "Supported", "points": 2} for d in p.DIMENSIONS},
            "unsupported_claims": [],
            "decision_difference": "Revise",
        }
        for l in p.LABELS
    }


class BlindTests(unittest.TestCase):
    def test_misattribution(self):
        text = "P000001-ICRR\nA report.\n\nP000002-ICRR\nAnother report describing a funding gap."
        note = p.source_notes(text, sample("full")["answer"])[0]
        self.assertEqual(note["exact_matches"][0]["title"], "P000002-ICRR")
        self.assertEqual(note["id"], "P012345-PPAR")

    def test_scores(self):
        for wrong in [True, 3, -1, 1.5]:
            values = grade()
            values["B"]["test"]["points"] = wrong
            with self.assertRaises(p.ReviewError):
                p.validate_grades(values)
        with self.assertRaises(p.ReviewError):
            p.validate_grades({})

    def test_blind_packet_and_lock(self):
        with (
            TemporaryDirectory() as tmp,
            patch.object(p, "ROOT", Path(tmp)),
            patch.object(p, "INPUTS", Path(tmp)),
            patch.object(
                p, "matched", side_effect=lambda case: {m: sample(m) for m in p.MODES}
            ),
            redirect_stdout(io.StringIO()),
        ):
            (p.INPUTS / "lessons.txt").write_text("P012345-PPAR\na funding gap")
            p.prepare("parks")
            with patch.object(p, "submit", return_value=grade()) as submit:
                p.grade("parks")
                wire = json.loads(submit.call_args.args[0]["messages"][1]["content"])
                self.assertEqual(set(wire), {"proposal", "drafts"})
                for draft in wire["drafts"].values():
                    self.assertEqual(set(draft), {"answer", "checks", "source_notes"})
                with self.assertRaises(p.ReviewError):
                    p.grade("parks")
                submit.assert_called_once()
            p.reveal("parks")
            results = p.read(p.ROOT / "parks.json")
            self.assertEqual(results["full"]["total"], 10)
            altered = grade()
            altered["C"]["test"]["points"] = 0
            p.save(p.ROOT / "blind/parks/scores.json", altered)
            with self.assertRaises(p.ReviewError):
                p.reveal("parks")
