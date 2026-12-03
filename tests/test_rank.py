"""Pruebas del orden por importancia, sin red."""
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import rank  # noqa: E402

NOW = datetime(2026, 12, 3, 12, tzinfo=timezone.utc)


def story(title, *names, cat="ia", kind="noticia", hours=2, summary="", points=0):
    names = names or ("Engadget",)
    return {"title": title, "url": f"https://x.com/{abs(hash(title))}", "summary": summary, "kind": kind,
            "date": (NOW - timedelta(hours=hours)).isoformat(), "categories": [cat], "points": points,
            "sources": [{"name": n, "url": f"https://x.com/{n}"} for n in names], "heat": 10}


# relleno: titulares sin relacion, para que las palabras tengan un peso realista
NOISE = [story(f"Topic{i} subject{i} thing{i} gadget{i}", cat="gadgets", hours=30) for i in range(60)]


class RankTests(unittest.TestCase):
    def test_bbc_beats_niche_site(self):
        big, small = story("Alpha chip plan revealed", "BBC Technology"), story("Omega database tool improved", "Notebookcheck")
        picks = rank.rank([small, big] + NOISE, NOW)
        self.assertEqual(picks[0]["title"], big["title"])

    def test_same_topic_is_one_entry_with_all_outlets(self):
        a = story("Tech giants urge encryption upgrade over AI threat", "BBC Technology", cat="seguridad")
        b = story("Big Tech sounds encryption alarm over AI threat", "Reuters", cat="seguridad")
        c = story("Tech giants urge cryptography upgrade after AI threat", "Wired", cat="seguridad")
        picks = rank.rank([a, b, c] + NOISE, NOW)
        top = [p for p in picks if "AI threat" in p["title"]]
        self.assertEqual(len(top), 1)
        self.assertEqual({s["name"] for s in top[0]["coverage"]}, {"BBC", "Reuters", "Wired"})

    def test_same_outlet_counts_once(self):
        self.assertEqual(len(rank.coverage([story("A", "CNBC Tech"), story("B", "CNBC")])), 1)

    def test_minor_and_rumour_go_down(self):
        cover = [{"name": "Engadget"}]
        plain = rank.story_score(story("Acme opens a plant"), cover)
        self.assertLess(rank.story_score(story("(PR) Acme opens a plant"), cover), plain)
        self.assertLess(rank.story_score(story("Acme plant leaked"), cover), plain)

    def test_at_most_one_paper(self):
        papers = [story(f"Paper{i} method{i}", "HF Daily Papers", cat="ciencia", kind="paper", points=900) for i in range(5)]
        picks = rank.rank(papers + NOISE, NOW)
        self.assertEqual(sum(p["kind"] == "paper" for p in picks), 1)

    def test_section_cap_and_old_stories(self):
        many = [story(f"Name{i} announces{i} item{i}", "Reuters") for i in range(9)]
        picks = rank.rank(many + [story("Old big news", "Reuters", cat="chips", hours=30)] + NOISE, NOW)
        self.assertEqual(sum(p["categories"] == ["ia"] for p in picks), rank.PER_SECTION)
        self.assertNotIn("Old big news", [p["title"] for p in picks])

    def test_other_takes_the_section_of_its_topic(self):
        a = story("Agency demands quantum encryption switch now", "Reuters", cat="otros")
        b = story("Agency demands quantum encryption switch", "Engadget", cat="seguridad")
        picks = rank.rank([a, b] + NOISE, NOW)
        self.assertEqual(picks[0]["categories"], ["seguridad"])

    def test_gossip_does_not_headline_a_topic(self):
        a = story("Nvidia Huang testifies to lawmakers on chips", "Reuters", cat="gpu")
        b = story("Nvidia Huang testifies: the affair everyone saw", "Tom's Hardware", cat="gpu", summary="Long summary.")
        picks = rank.rank([a, b] + NOISE, NOW)
        self.assertEqual(picks[0]["title"], a["title"])

    def test_two_stories_per_company(self):
        many = [story(f"Nvidia plan{i} deal{i} site{i}", "Reuters") for i in range(4)]
        for i, m in enumerate(many):
            m["score"] = 9 - i
        self.assertEqual(len(rank.essentials(many)), rank.MAX_COMPANY)


if __name__ == "__main__":
    unittest.main()
