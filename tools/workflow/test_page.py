import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import page


class LongformReview(unittest.TestCase):
    def test_new_plan_page_shows_all_topics_and_does_not_ask_to_approve_old_video(self):
        proposal = json.loads((Path(__file__).resolve().parents[2] / "series/kafka/LONGFORM-PLAN.json").read_text())
        with tempfile.TemporaryDirectory() as folder, patch.object(page, "OUT", Path(folder)), patch.object(page, "PUBLISHED", Path(folder) / "missing"):
            values = page.longform_values({"episodes": []}, proposal)
            page.write_page(values)
            html = (Path(folder) / "index.html").read_text()
        self.assertEqual(html.count('class="ep"'), 24)
        self.assertNotIn("{{", html)
        self.assertNotIn("Video tập 02 chờ bạn duyệt", html)
        self.assertIn("15 phút", html)
        self.assertIn("14:00–15:00", html)
        self.assertIn('id="tap-24"', html)
        self.assertIn('id="source"', html)
        self.assertIn("KafkaTemplate", html)
        self.assertIn("@KafkaListener", html)
        self.assertIn("Spring Boot", html)
        self.assertNotIn("Python", html)
        self.assertEqual(proposal["stack"]["language"], "Java")
        mapped = [old for ep in proposal["episodes"] for old in ep["legacy_episodes"]]
        self.assertEqual(sorted(mapped), list(range(1, 46)))


if __name__ == "__main__":
    unittest.main()
