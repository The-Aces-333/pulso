"""Pruebas del contexto IA sin red: python -m unittest discover tests"""
import io
import json
import sys
import unittest
from pathlib import Path
from unittest import mock
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import context  # noqa: E402


def item(title, heat=10, kind="noticia", ctx=None, cats=("ia",)):
    it = {"title": title, "url": f"https://x.com/{abs(hash(title))}", "summary": "", "kind": kind, "heat": heat,
          "date": "2026-11-30T00:00:00+00:00", "categories": list(cats), "sources": [{"name": "Src"}]}
    if ctx:
        it["context"] = ctx
    return it


class CandidateTests(unittest.TestCase):
    def test_skips_done_and_other_and_prioritises_novelties(self):
        items = [item("news hot", heat=40), item("launch", heat=10, kind="lanzamiento"),
                 item("already", ctx="done"), item("off topic", cats=("otros",))]
        got = [it["title"] for it in context.candidates(items)]
        self.assertEqual(got, ["launch", "news hot"])


class ParseTests(unittest.TestCase):
    def test_parses_and_filters_ids(self):
        reply = json.dumps({"items": [{"id": "a1", "context": "  PyTorch is the most used deep learning framework.  "},
                                      {"id": "zz", "context": "not asked for, must be dropped"},
                                      {"id": "b2", "context": "short"}]})
        self.assertEqual(context.parse_reply(reply, {"a1": 1, "b2": 1}),
                         {"a1": "PyTorch is the most used deep learning framework."})

    def test_recovers_json_wrapped_in_text(self):
        reply = 'Sure! {"items": [{"id": "a1", "context": "A long enough sentence about the story."}]} done'
        self.assertIn("a1", context.parse_reply(reply, {"a1": 1}))

    def test_garbage_returns_empty(self):
        self.assertEqual(context.parse_reply("no json here", {"a1": 1}), {})

    def test_clean_caps_length(self):
        self.assertTrue(context.clean("word " * 60).endswith("…"))


class AddContextTests(unittest.TestCase):
    def test_no_key_does_nothing(self):
        with mock.patch.dict("os.environ", {}, clear=True):
            self.assertEqual(context.add_context([item("x")], key=None), 0)

    def test_fills_context_and_falls_back_on_missing_model(self):
        items = [item("Nvidia ships a new GPU", heat=30)]
        iid = context.item_id(items[0])
        calls = []

        def fake_call(model, batch, key):
            calls.append(model)
            if len(calls) == 1:
                raise HTTPError(context.API, 404, "model not found", {}, io.BytesIO())
            return json.dumps({"items": [{"id": iid, "context": "Nvidia makes most GPUs used to train AI models."}]})

        with mock.patch.object(context, "call", fake_call):
            done = context.add_context(items, key="k", sleep=0)
        self.assertEqual(done, 1)
        self.assertEqual(items[0]["context"], "Nvidia makes most GPUs used to train AI models.")
        self.assertEqual(len(calls), 2)

    def test_quota_error_stops_quietly(self):
        def fake_call(model, batch, key):
            raise HTTPError(context.API, 429, "rate limited", {}, io.BytesIO())

        with mock.patch.object(context, "call", fake_call):
            self.assertEqual(context.add_context([item("a"), item("b")], key="k", sleep=0), 0)


if __name__ == "__main__":
    unittest.main()
