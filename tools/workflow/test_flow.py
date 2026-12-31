import json
import copy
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

    def test_ready_made_video_must_match_its_render_record(self):
        self.refused(flow.video_ready)
        self.do(flow.content_ready)
        self.do(flow.content_approve, "duyệt")
        self.refused(flow.video_ready)
        made = self.video / "artifacts" / "video.mp4"
        made.write_bytes(b"v1")
        files = {"video.mp4": flow.file_sha(made), "story.json": flow.file_sha(self.video / "story.json")}
        (self.video / "artifacts" / "render-complete.json").write_text(json.dumps({"files": files}))
        self.do(flow.video_ready)
        self.assertEqual((self.ep["video_status"], self.ep["video_sha"]), ("awaiting_approval", files["video.mp4"]))
        made.write_bytes(b"other")
        self.refused(flow.video_ready)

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

    def test_longform_approval_binds_commands_source_and_evidence(self):
        path = self.video / "story.json"
        story = json.loads(path.read_text())
        story["format"] = "longform-16:9"
        story["scenes"][0]["visual"] = {"kind": "code", "source": "Example.java", "start_line": 1, "end_line": 1}
        path.write_text(json.dumps(story))
        (self.video / "Example.java").write_text("class Example {}")
        (self.video / "evidence.json").write_text("{}")
        previous = flow.script_sha(1)
        story["scenes"][0]["commands"] = ["make order ORDER_ID=DH-001"]
        path.write_text(json.dumps(story))
        changed = flow.script_sha(1)
        self.assertNotEqual(previous, changed)
        (self.video / "Example.java").write_text("class Changed {}")
        source_changed = flow.script_sha(1)
        self.assertNotEqual(changed, source_changed)
        (self.video / "evidence.json").write_text('{"run":"another"}')
        self.assertNotEqual(source_changed, flow.script_sha(1))

    def proposal(self):
        self.plan.update(version=3, status="old_plan")
        data = {"version": 4, "format": {"restart_episode": 1, "target_seconds": 900, "range_seconds": [720, 1080]},
                "episodes": [{"number": 1, "chapter": 1, "legacy_episodes": [1], "prerequisites": []}],
                "chapters": [{"number": 1, "first_episode": 1, "last_episode": 1}],
                "episode_one": {"sections": [{"start": 0, "end": 900}]}}
        path = flow.SERIES / "longform.json"
        path.write_text(json.dumps(data))
        return path, data

    def test_format_change_preserves_approved_short_and_blocks_old_cli(self):
        self.do(flow.content_ready)
        self.do(flow.content_approve, "duyệt bản ngắn")
        before = copy.deepcopy(self.ep)
        path, data = self.proposal()
        flow.propose_format(self.plan, path, "video khoảng 15 phút", "Làm lại từ tập 01")
        self.assertEqual(self.ep, before)
        self.assertEqual(flow.format_proposal(self.plan), data)
        self.assertIn("lộ trình v4 CHỜ", flow.next_step(self.plan)[0])
        with patch.object(flow, "load", return_value=self.plan), patch.object(flow.subprocess, "run") as run, patch("sys.argv", ["flow.py", "video-build", "1"]):
            self.assertEqual(flow.main(), 1)
            run.assert_not_called()

    def test_format_proposal_cannot_omit_old_topics(self):
        path, data = self.proposal()
        data["episodes"][0]["legacy_episodes"] = []
        path.write_text(json.dumps(data))
        with self.assertRaises(flow.Refuse):
            flow.propose_format(self.plan, path, "15 phút", "từ tập 01")
        self.assertNotIn("format_change", self.plan)

    def test_format_proposal_detects_changes_after_recording(self):
        path, _ = self.proposal()
        flow.propose_format(self.plan, path, "15 phút", "từ tập 01")
        path.write_text(path.read_text() + "\n")
        with self.assertRaises(flow.Refuse):
            flow.format_proposal(self.plan)

    def test_approved_new_plan_starts_with_unapproved_content_and_keeps_short_history(self):
        path, data = self.proposal()
        self.plan["series"] = "Kafka"
        data["stack"] = {"language": "Java"}
        path.write_text(json.dumps(data))
        flow.propose_format(self.plan, path, "15 phút", "từ tập 01")
        before = copy.deepcopy(self.plan)
        with patch.object(flow, "PLAN", flow.SERIES / "MASTER-PLAN.json"):
            flow.approve_format(self.plan, "Nội dung oke nhé")
            flow.save(self.plan)
            self.assertEqual(flow.production_root(), flow.SERIES.resolve() / "longform")
            with self.assertRaises(flow.Refuse):
                flow.video_dir(1)
        self.assertEqual(self.plan["master_plan_approval"]["user_statement"], "Nội dung oke nhé")
        self.assertIsNone(self.plan["episodes"][0]["content_approval"])
        self.assertIsNone(self.plan["episodes"][0]["video_approval"])
        self.assertEqual(json.loads((flow.REPO / self.plan["archived_plan"]).read_text()), before)
        with self.assertRaises(flow.Refuse):
            flow.video_build(self.plan, self.plan["episodes"][0], 1, None)


if __name__ == "__main__":
    unittest.main()
