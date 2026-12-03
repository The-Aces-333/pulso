"""Pruebas del pipeline sin red: python -m unittest discover tests"""
import json
import sys
import unittest
from unittest import mock
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import fetch  # noqa: E402

NOW = datetime(2026, 11, 29, 12, tzinfo=timezone.utc)


def item(title, source="Test", summary="", hours_ago=1, url=None):
    return {"title": title, "summary": summary, "source": source, "via": source,
            "url": url or f"https://example.com/{abs(hash(title))}", "date": NOW - timedelta(hours=hours_ago)}


class ParseTests(unittest.TestCase):
    def test_gzip_feed_is_unpacked(self):
        import gzip
        with mock.patch.object(fetch, "urlopen") as op:
            op.return_value.__enter__.return_value.read.return_value = gzip.compress(b"<rss/>")
            self.assertEqual(fetch.get("https://x.com"), b"<rss/>")

    def test_rss_and_atom(self):
        rss = b"""<rss><channel><item><title>Hola &amp; adios</title><link>https://a.com/1</link>
                  <description>&lt;p&gt;Texto &lt;b&gt;largo&lt;/b&gt;&lt;/p&gt;</description>
                  <pubDate>Sat, 28 Nov 2026 10:00:00 GMT</pubDate></item></channel></rss>"""
        atom = b"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>v1.2.0</title>
                   <link rel="alternate" href="https://gh.com/r/1"/><updated>2026-11-28T10:00:00Z</updated>
                   <content>Notes</content></entry></feed>"""
        (r,), (a,) = fetch.parse_feed(rss), fetch.parse_feed(atom)
        self.assertEqual(r["title"], "Hola & adios")
        self.assertEqual(r["summary"], "Texto largo")
        self.assertEqual(r["date"].day, 28)
        self.assertEqual(a["url"], "https://gh.com/r/1")

    def test_releases_skip_prereleases(self):
        atom = b"""<feed xmlns="http://www.w3.org/2005/Atom">
          <entry><title>v2.0.0-rc1</title><link href="https://gh.com/1"/><updated>2026-11-28T10:00:00Z</updated></entry>
          <entry><title>nightly build</title><link href="https://gh.com/2"/><updated>2026-11-28T09:00:00Z</updated></entry>
          <entry><title>v1.9.3</title><link href="https://gh.com/3"/><updated>2026-11-27T10:00:00Z</updated>
            <content>What's Changed: fixed a crash on startup. More notes.</content></entry></feed>"""
        (rel,) = fetch.parse_releases(atom, "org/tool")
        self.assertEqual(rel["title"], "tool v1.9.3")
        self.assertEqual(rel["summary"], "fixed a crash on startup.")

    def test_hf_papers_sorted_by_votes(self):
        raw = json.dumps([
            {"paper": {"id": "1", "title": "Low", "upvotes": 2, "ai_summary": "A short summary of the low paper here."}},
            {"paper": {"id": "2", "title": "High", "upvotes": 40, "summary": "Abstract of a very good paper. Second."}},
        ]).encode()
        papers = fetch.parse_hf_papers(raw)
        self.assertEqual([p["title"] for p in papers], ["High", "Low"])
        self.assertEqual(papers[0]["url"], "https://huggingface.co/papers/2")


class ClassifyTests(unittest.TestCase):
    def cats(self, title, hint=None):
        return fetch.classify({"title": title, "summary": "", "hint": hint})

    def test_gpu_and_markets(self):
        cats = self.cats("Nvidia stock plunges as investors fear AI bubble")
        self.assertIn("mercados", cats)
        self.assertIn("gpu", cats)

    def test_security(self):
        self.assertEqual(self.cats("Ransomware gang exploits zero-day in VPN")[0], "seguridad")

    def test_word_boundaries(self):
        # "ai" no debe saltar dentro de "said" o "maintain"
        self.assertNotIn("ia", self.cats("He said they maintain the garden"))

    def test_unrelated_is_otros(self):
        self.assertEqual(self.cats("Receta de tortilla de patatas"), ["otros"])

    # regresiones: noticias reales que salieron mal clasificadas el 2026-11-30
    def test_game_news_is_not_hardware(self):
        self.assertEqual(self.cats("EA Was Working on an Open-World Star Wars Game: Orca Gameplay Footage Leaked", "chips"), ["otros"])

    def test_game_studio_is_not_software(self):
        self.assertEqual(self.cats('Little Nightmares III Developer Planning 2.5D Horror Adventure Game "Built on Dread"', "chips"), ["otros"])

    def test_word_processor_is_not_a_chip(self):
        cats = self.cats("Amazon unveils AI-powered word processor, spreadsheet apps to challenge Microsoft", "mercados")
        self.assertNotIn("chips", cats)
        self.assertIn("ia", cats)

    def test_hint_alone_is_low_confidence(self):
        self.assertEqual(self.cats("¿Cuánto cuesta jugar a todos los nominados al GOTY 2026?", "chips"), ["otros"])

    def test_kev_is_security(self):
        self.assertEqual(self.cats("ARTEX, Four Agencies Deep: GeoServer, Mitel and Drupal Hit KEV", "seguridad")[0], "seguridad")

    def test_blocklist(self):
        self.assertTrue(fetch.BLOCKED.search("best cyber monday deals on laptops"))
        self.assertFalse(fetch.BLOCKED.search("intel launches new laptop chips"))


class MergeTests(unittest.TestCase):
    def test_same_story_two_outlets(self):
        groups = fetch.merge([
            item("Nvidia unveils RTX 5090 Ti with 32GB of memory", "A"),
            item("NVIDIA RTX 5090 Ti unveiled: 32GB memory and more", "B"),
            item("Microsoft releases Windows 12 preview", "C"),
        ])
        self.assertEqual(len(groups), 2)
        merged = next(g for g in groups if len(g["sources"]) == 2)
        self.assertEqual({s["name"] for s in merged["sources"]}, {"A", "B"})

    def test_same_url_dedup(self):
        groups = fetch.merge([item("One title", "A", url="https://x.com/a?utm=1"),
                              item("Other title", "B", url="https://www.x.com/a")])
        self.assertEqual(len(groups), 1)


class TrendTests(unittest.TestCase):
    def test_entities_group_names(self):
        ents = fetch.entities("Nvidia CEO Jensen Huang to testify before Congress")
        self.assertIn("Jensen Huang", ents)
        self.assertIn("Nvidia", ents)
        self.assertNotIn("CEO", ents)

    def test_trending_ranks_repeated_names(self):
        items = []
        for i in range(4):
            items.append({"title": f"Anthropic ships feature {i}", "summary": "", "date": (NOW - timedelta(hours=i + 1)).isoformat(),
                          "sources": [{"name": "x"}]})
        items.append({"title": "Qualcomm teases chip", "summary": "", "date": (NOW - timedelta(hours=2)).isoformat(),
                      "sources": [{"name": "x"}]})
        trends = fetch.trending(items, NOW)
        self.assertEqual(trends[0]["term"], "Anthropic")
        self.assertEqual(trends[0]["count"], 4)
        self.assertEqual(len(trends[0]["spark"]), 12)


class LanguageTests(unittest.TestCase):
    def test_spanish_and_portuguese_are_dropped(self):
        for t in ["El Snapdragon 8 Elite Extreme Gen 7 perdería la memoria LPDDR6 si Qualcomm mantiene el bus de 64 bits",
                  "NVIDIA RTX Spark en un mini PC: hasta 128 GB para editar vídeo, 3D e IA en algo del tamaño de un libro",
                  "¿Se tambalea el boom de la IA? Nvidia pierde en bolsa 24% durante noviembre",
                  "Ollama falha com signal: killed: falta de memória",
                  "VPS Linux vs VPS Windows: quando escolher cada uma"]:
            self.assertFalse(fetch.is_english(t), t)

    def test_english_survives(self):
        for t in ["Nvidia unveils RTX 5090 Ti with 32GB of memory",
                  "Show HN: A tiny Lua interpreter in 500 lines",
                  "TSMC Sees Most Chipmakers Bypassing A16 on the Way to A14",
                  "Los Alamos lab picks Nvidia for its next supercomputer",
                  "Linux 7.4-rc5 Released: Another Huge RC With All The AI Activity"]:
            self.assertTrue(fetch.is_english(t), t)


class GlossaryTests(unittest.TestCase):
    def test_fixed_then_previous_then_ai(self):
        trends = [{"term": "Nvidia"}, {"term": "Exodus"}, {"term": "Inkling"}]
        previous = {"exodus": {"text": "A video game by Archetype Entertainment.", "ai": True}}
        asked = []

        def fake_define(terms):
            asked.extend(terms)
            return {"inkling": "An open AI model family."}

        with mock.patch.object(fetch, "define_terms", fake_define):
            g = fetch.build_glossary(trends, previous)
        self.assertFalse(g["nvidia"]["ai"])
        self.assertEqual(g["exodus"]["text"], "A video game by Archetype Entertainment.")
        self.assertEqual(g["inkling"], {"text": "An open AI model family.", "ai": True})
        self.assertEqual(asked, ["inkling"])


class TextTests(unittest.TestCase):
    def test_first_sentence(self):
        self.assertEqual(fetch.first_sentence("This is the first sentence of the text. And the second."),
                         "This is the first sentence of the text.")


if __name__ == "__main__":
    unittest.main()
