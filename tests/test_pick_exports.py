import json
import unittest
from html.parser import HTMLParser
from pathlib import Path

from ffw.pick_exports import PAGES_URL, export_files


class PickPage(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids = []
        self.scripts = 0
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            self.scripts += 1
        if tag == "tr" and "id" in dict(attrs):
            self.ids.append(dict(attrs)["id"])


class PickExportsTests(unittest.TestCase):
    def test_static_pages_and_source_feeds_match_the_committed_dashboard_catalog(self):
        archive = Path(__file__).resolve().parents[1] / "archive"
        index = json.loads((archive / "index.json").read_bytes())
        catalog = json.loads((archive / "cards.json").read_bytes())
        cards = catalog["cards"]
        files = export_files(index, catalog)
        all_picks = PickPage(files["picks/"])
        self.assertEqual(all_picks.ids, [pick["id"] for pick in cards])
        self.assertEqual(all_picks.scripts, 0)
        self.assertIn("href=\"../archive/cards.json\"", files["picks/"])
        for source_id in ("mtg-fast-finance", "brainstorm-brewery"):
            path = f"picks/{source_id}/"
            source_picks = [pick for pick in cards if pick["episode"]["source_id"] == source_id]
            self.assertTrue(source_picks)
            feed = json.loads(files[path + "picks.json"])
            self.assertEqual(feed["cards"], source_picks)
            self.assertEqual(feed["count"], len(source_picks))
            self.assertEqual(feed["generated_at"], index["metadata"]["generated_at"])
            page = PickPage(files[path])
            self.assertEqual(page.ids, [pick["id"] for pick in source_picks])
            self.assertEqual(page.scripts, 0)
            self.assertIn(PAGES_URL + path, files["llms.txt"])
            self.assertIn(PAGES_URL + path + "picks.json", files["llms.txt"])

    def test_static_html_contains_recommendation_and_distinct_prices_as_escaped_text(self):
        catalog = {"notice": "Automated extraction", "cards": [{
            "id": "pick-test",
            "card": "<Test & Card>",
            "printing": "Showcase",
            "foil": True,
            "mentioned_price": "9",
            "entry_target": {"raw": "7–8"},
            "exit_target": {"raw": "15"},
            "recommendation": "Pick up copies",
            "reasoning": ["An example rationale."],
            "listen_url": "https://example.test/audio#t=600",
            "timestamp": "00:10:00",
            "review_status": "needs_review",
            "episode": {
                "source_id": "mtg-fast-finance",
                "source_name": "MTG Fast Finance",
                "title": "An episode",
                "published_at": "2016-10-09T13:50:03Z",
                "episode_url": "javascript:alert(1)",
            },
        }]}
        index = {"metadata": {"sources": [], "generated_at": "2026-12-17T01:00:00Z"}}
        html = export_files(index, catalog)["picks/"]
        for value in ("&lt;Test &amp; Card&gt;", "Showcase", "Foil", "<td>9</td>",
                      "<td>7–8</td>", "<td>15</td>", "Pick up copies", "An example rationale.",
                      "Needs review", "2016-10-09", "2026-12-17T01:00:00Z", "audio#t=600"):
            self.assertIn(value, html)
        self.assertNotIn("<Test & Card>", html)
        self.assertNotIn("javascript:", html)
