import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import flow


class Gates(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.video = root / "videos" / "01-a"
        (self.video / "artifacts").mkdir(parents=True)
        (root / "content").mkdir()
        (root / "content" / "01-a.md").write_text("x")
        self.write("câu một")
        for name, value in (("SERIES", root), ("REPO", root)):
            p = patch.object(flow, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.review()
        self.ep = {"number": 1, "chapter": 1, "content_status": "not_started", "content_approval": None, "video_status": "awaiting_content_approval"}
        self.plan = {"episodes": [self.ep], "master_plan_approval": {"approved_episodes": [1, 1]}}

    def write(self, text, speed=1):
        (self.video / "story.json").write_text(json.dumps({"title": "t", "voice": {"speed": speed}, "scenes": [{"type": "log", "title": ["a"], "beats": [{"text": text}]}]}))

    def review(self, **last):
        with patch.object(flow, "SERIES", self.video.parents[1]):
            final = {"script_sha": flow.script_sha(1), "scores": dict.fromkeys(flow.PERSPECTIVES, 8), "must_fix": [], **last}
        path = self.video.parents[1] / "content" / "reviews" / "01.json"
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps({"rounds": [{"candidates": ["A", "B", "C"], "votes": dict.fromkeys(flow.PERSPECTIVES, "A")}, final]}))

    def do(self, f, text=None):
        f(self.plan, self.ep, 1, text)

    def build(self, data=b"v1"):
        (self.video / "artifacts" / "video.mp4").write_bytes(data)
        with patch.object(flow.subprocess, "run") as run:
            run.return_value.returncode = 0
            self.do(flow.video_build)

    def refused(self, f, text=None):
        with self.assertRaises(flow.Refuse):
            self.do(f, text)

    def test_no_video_before_content_approval(self):
        self.refused(flow.video_build)
        self.do(flow.content_ready)
        self.refused(flow.video_build)
        self.do(flow.content_changes, "sửa câu đầu")
        self.refused(flow.video_build)
        self.refused(flow.content_approve, "duyệt")
        self.do(flow.content_ready)
        self.do(flow.content_approve, "duyệt")
        self.build()
        self.assertEqual((self.ep["content_version"], self.ep["video_status"]), (2, "awaiting_approval"))

    def test_script_change_reopens_content_gate_but_speed_does_not(self):
        self.do(flow.content_ready)
        self.do(flow.content_approve, "duyệt")
        self.write("câu một", speed=0.95)
        self.build()
        self.write("câu khác")
        self.refused(flow.video_build)
        self.refused(flow.video_approve, "duyệt")

    def test_publish_only_the_approved_file(self):
        self.do(flow.content_ready)
        self.do(flow.content_approve, "duyệt")
        self.build()
        with self.assertRaises(flow.Refuse):
            flow.check_publishable(self.ep, 1)
        self.do(flow.video_changes, "chậm quá")
        self.refused(flow.video_approve, "duyệt")
        self.build(b"v2")
        self.do(flow.video_approve, "duyệt")
        flow.check_publishable(self.ep, 1)
        (self.video / "artifacts" / "video.mp4").write_bytes(b"other")
        with self.assertRaises(flow.Refuse):
            flow.check_publishable(self.ep, 1)

    def test_content_must_pass_current_review(self):
        self.review(must_fix=["câu sai"])
        self.refused(flow.content_ready)
        self.review()
        self.write("câu sửa sau khi chấm")
        self.refused(flow.content_ready)
        self.review()
        self.do(flow.content_ready)

    def test_outline_only_chapter_is_blocked(self):
        self.plan["master_plan_approval"]["approved_episodes"] = [2, 11]
        self.refused(flow.content_ready)


if __name__ == "__main__":
    unittest.main()
