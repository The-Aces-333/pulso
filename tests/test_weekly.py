"""Pruebas del email semanal, sin red: python -m unittest discover tests"""
import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import weekly  # noqa: E402

NOW = datetime(2026, 11, 30, 7, tzinfo=timezone.utc)


def story(n, cat="ia", outlets=1, days_ago=1, context=None, summary="A summary sentence."):
    # desde 2, palabras propias: si no, todas parecerian el mismo tema
    title = f"Story {n}" if n == 1 else f"Alpha{n} beta{n} gamma{n} delta{n}"
    return {"title": title, "url": f"https://x.com/{n}", "date": (NOW - timedelta(days=days_ago)).isoformat(),
            "sources": [{"name": f"Outlet {i}"} for i in range(outlets)], "categories": [cat], "kind": "noticia",
            "heat": outlets * 10, "summary": summary, **({"context": context} if context else {})}


class StoreTests(unittest.TestCase):
    def test_keeps_seven_days_and_merges(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "weekly.json"
            weekly.update_store([story(1, days_ago=8), story(2, days_ago=2)], NOW, path)
            self.assertEqual(list(json.loads(path.read_text())["items"]), ["https://x.com/2"])
            # a later run adds the AI note to the same story without losing it
            weekly.update_store([story(2, days_ago=2, context="What it is and why it matters.")], NOW, path)
            item = json.loads(path.read_text())["items"]["https://x.com/2"]
            self.assertEqual(item["context"], "What it is and why it matters.")

    def test_other_section_never_enters(self):
        self.assertEqual(weekly.candidates([story(1, cat="otros")]), [])


class DigestTests(unittest.TestCase):
    def test_top_ten_with_section_cap(self):
        items = [story(i, cat="gpu", outlets=5) for i in range(6)]
        for n, cat in enumerate(["ia", "software", "seguridad"]):
            items += [story(100 * (n + 1) + i, cat=cat, outlets=2) for i in range(4)]
        week = weekly.pick_week(items)
        self.assertEqual(len(week), 10)
        self.assertEqual(sum(1 for it in week if it["categories"] == ["gpu"]), 3)
        self.assertEqual(week[0]["categories"], ["gpu"])  # most outlets first

    def test_fills_to_ten_when_few_sections(self):
        items = [story(i, cat="gpu", outlets=5) for i in range(8)] + [story(20 + i, cat="ia") for i in range(4)]
        self.assertEqual(len(weekly.pick_week(items)), 10)

    def test_body_links_and_labels_ai_notes(self):
        items = [story(1, outlets=3, context="Plain-English context."), story(2)]
        subject, body = weekly.build_digest(items, NOW, "https://site/", [{"term": "Nvidia"}],
                                            {"nvidia": {"text": "US chip designer.", "ai": False}})
        self.assertIn("Story 1", subject)
        self.assertIn("[Story 1](https://x.com/1)", body)
        self.assertIn("*(AI note)*", body)
        self.assertIn("**Nvidia**: US chip designer.", body)
        self.assertIn("https://site/#sources", body)


class SendTests(unittest.TestCase):
    def test_sends_to_all_subscribers_in_one_call(self):
        calls = []

        def fake(method, path, key, body=None, extra_headers=None):
            calls.append((method, path, body["status"]))
            self.assertEqual(extra_headers, {"X-Buttondown-Live-Dangerously": "true"})
            return {"id": "em_1"}

        with mock.patch.object(weekly, "_call", fake):
            self.assertEqual(weekly.send("S", "B", "k"), "em_1")
        # send-draft only reaches listed test recipients, so it must not be used
        self.assertEqual(calls, [("POST", "/emails", "about_to_send")])


if __name__ == "__main__":
    unittest.main()
