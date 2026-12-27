"""Decode every frame and audio packet; verify format, captions and source provenance."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf
from PIL import Image

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "artifacts"


def main():
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    video = OUT / "video.mp4"
    production = json.loads((OUT / "production.json").read_text())
    timeline = json.loads((OUT / "timeline.json").read_text())
    evidence = json.loads((ROOT.parent / "evidence.json").read_text())
    probe = subprocess.run([ff, "-hide_banner", "-i", str(video)], capture_output=True, text=True)
    (OUT / "media-info.txt").write_text(probe.stderr)
    for spec in ("Video: h264", "1080x1920", "30 fps", "yuv420p", "Audio: aac", "48000 Hz"):
        assert spec in probe.stderr, spec
    decoded = subprocess.run([ff, "-v", "error", "-xerror", "-err_detect", "explode", "-i", str(video),
        "-map", "0:v:0", "-map", "0:a:0", "-progress", "pipe:1", "-nostats", "-f", "null", "-"], capture_output=True, text=True, timeout=120)
    (OUT / "decode.log").write_text(decoded.stdout + decoded.stderr)
    assert decoded.returncode == 0 and not decoded.stderr.strip(), decoded.stderr
    count = int(re.findall(r"^frame=(\d+)$", decoded.stdout, re.M)[-1])
    assert count == production["frames"]
    assert 45 <= count / 30 <= 90
    assert abs(count / 30 - timeline["duration"]) <= 1 / 30 + .001
    assert production["source_evidence_run"] == evidence["run"]
    assert production["source_evidence_log_indices"] == [1, 2]
    assert "DH-001" in evidence["log"][1]["dong"] and "DH-001" in evidence["log"][2]["dong"]
    assert timeline["voice"] == {"preset":"Hải Đăng","engine":"vieneu","version":"3.9.2","backend":"onnx","precision":"fp32"}
    beats = [b for s in timeline["scenes"] for b in s["beats"]]
    cues = (OUT / "subtitles.vi.srt").read_text().strip().split("\n\n")
    assert len(cues) == len(beats)
    for i, (cue, beat) in enumerate(zip(cues, beats)):
        assert " ".join(cue.splitlines()[2:]) == beat["text"]
        assert 0 <= beat["start"] < beat["speech_end"] < beat["end"] <= timeline["duration"] + .001
        if i:
            assert abs(beat["start"] - beats[i-1]["end"]) < .001
    # Analyze the actual encoded AAC, rather than only the input WAV.
    audio = subprocess.run([ff, "-v", "error", "-i", str(video), "-vn", "-f", "f32le", "-ac", "1", "-ar", "48000", "pipe:1"], capture_output=True, check=True)
    samples = np.frombuffer(audio.stdout, dtype=np.float32)
    assert np.isfinite(samples).all() and np.max(np.abs(samples)) < 1
    measurement = subprocess.run([ff, "-hide_banner", "-i", str(video), "-vn", "-af", "loudnorm=I=-16:TP=-1.5:LRA=7:print_format=json", "-f", "null", "-"], capture_output=True, text=True, check=True)
    loudness, _ = json.JSONDecoder().raw_decode(measurement.stderr[measurement.stderr.rfind("{"):])
    assert -18 <= float(loudness["input_i"]) <= -14
    assert float(loudness["input_tp"]) < 0
    decoded_dir = OUT / "decoded-frames"
    decoded_dir.mkdir(exist_ok=True)
    sheet = Image.new("RGB", (1080, 960))
    for index, scene in enumerate(timeline["scenes"]):
        at = (scene["start"] + scene["end"]) / 2
        path = decoded_dir / f"{index+1:02}-{scene['id']}.png"
        subprocess.run([ff, "-v", "error", "-y", "-ss", str(at), "-i", str(video), "-frames:v", "1", str(path)], check=True)
        with Image.open(path) as im:
            sheet.paste(im.resize((270,480),Image.Resampling.LANCZOS), ((index%4)*270, (index//4)*480))
    sheet.save(OUT / "storyboard.jpg", quality=95)
    result = {"full_mp4_decode":"passed", "decoded_video_frames":count,"duration_seconds":count/30,
        "resolution":[1080,1920],"fps":30,"video_codec":"H.264 / yuv420p","audio_codec":"AAC / 48000 Hz / mono",
        "subtitle_cues":len(cues),"caption_timing":"measured per utterance", "all_frame_text_bounds":"asserted during rendering",
        "audio_loudness_lufs":float(loudness["input_i"]),"audio_true_peak_dbtp":float(loudness["input_tp"]),
        "aac_samples_peak":float(np.max(np.abs(samples))),"evidence_run":evidence["run"],
        "visual_review":"See REVIEW.md; extracted MP4 frames included", "human_listening_review":False,
        "sha256":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [video,OUT/"subtitles.vi.srt",ROOT/"story.json",ROOT.parent/"evidence.json"]}}
    (OUT / "validation.json").write_text(json.dumps(result, ensure_ascii=False, indent=2))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
