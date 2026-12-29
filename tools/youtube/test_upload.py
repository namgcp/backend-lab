import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import upload
from upload import flow


class Publish(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        v = root / "videos" / "01-a"
        (v / "artifacts").mkdir(parents=True)
        (v / "artifacts" / "video.mp4").write_bytes(b"v")
        (v / "artifacts" / "subtitles.vi.srt").write_text("s")
        (v / "story.json").write_text("{}")
        (v / "youtube.json").write_text(json.dumps({"title": "T", "description": "D", "tags": [], "lab": "labs/01"}))
        self.config = root / "channel.json"
        self.config.write_text(json.dumps(dict(channel_id="C", channel_title="K", playlist_id=None, source_url=None, privacy="public", category_id="27")))
        self.api = MagicMock()
        self.api.channels().list().execute.return_value = {"items": [{"id": "C", "snippet": {"title": "K"}}]}
        self.api.playlists().insert().execute.return_value = {"id": "P"}
        for target, name, value in ((flow, "SERIES", root), (flow, "REPO", root), (flow, "PLAN", root / "plan.json"), (upload, "CONFIG", self.config), (upload, "client", lambda: self.api)):
            p = patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.store("approved", flow.file_sha(v / "artifacts" / "video.mp4"))

    def store(self, status, sha):
        flow.save({"episodes": [{"number": 1, "video_status": status, "video_approval": {"video_sha": sha}}]})

    def run_publish(self, send):
        with patch.object(upload, "send", send), patch("builtins.print"):
            upload.publish(1, False)

    def test_success_then_rerun_does_not_upload_twice(self):
        send = MagicMock(return_value="VID")
        self.run_publish(send)
        self.run_publish(send)
        self.assertEqual(send.call_count, 1)
        self.assertEqual(flow.load()["episodes"][0]["video_status"], "published")

    def test_recorded_private_video_is_not_uploaded_again(self):
        send = MagicMock(return_value="VID")
        with patch("builtins.print"):
            upload.record(1, "VID", "private")
        self.assertEqual(flow.load()["episodes"][0]["video_status"], "approved")
        self.run_publish(send)
        send.assert_not_called()
        with patch("builtins.print"):
            upload.record(1, "VID", "public")
        self.assertEqual(flow.load()["episodes"][0]["video_status"], "published")

    def test_unknown_result_blocks_second_upload(self):
        with self.assertRaises(OSError):
            self.run_publish(MagicMock(side_effect=OSError("mất mạng")))
        send = MagicMock(return_value="VID")
        with self.assertRaises(flow.Refuse):
            self.run_publish(send)
        send.assert_not_called()

    def test_unapproved_changed_or_wrong_channel_is_blocked(self):
        send = MagicMock()
        self.store("awaiting_approval", "x")
        with self.assertRaises(flow.Refuse):
            self.run_publish(send)
        self.store("approved", "sha khác")
        with self.assertRaises(flow.Refuse):
            self.run_publish(send)
        self.setUp()
        self.api.channels().list().execute.return_value = {"items": [{"id": "X", "snippet": {"title": "Khác"}}]}
        with self.assertRaises(flow.Refuse):
            self.run_publish(send)
        send.assert_not_called()

    def test_format_change_blocks_upload_and_public_record_of_old_video(self):
        plan = flow.load()
        plan["format_change"] = {"status": "awaiting_plan_approval"}
        flow.save(plan)
        send = MagicMock(return_value="VID")
        with self.assertRaises(flow.Refuse):
            self.run_publish(send)
        with self.assertRaises(flow.Refuse):
            upload.record(1, "VID", "public")
        send.assert_not_called()
        self.assertEqual(flow.load(), plan)


if __name__ == "__main__":
    unittest.main()
