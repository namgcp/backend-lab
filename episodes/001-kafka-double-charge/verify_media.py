"""Decode the complete MP4 and verify that its evidence/voice metadata agree."""
import hashlib
import json
from pathlib import Path
import re
import subprocess

import imageio_ffmpeg
import soundfile as sf

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "artifacts"


def main():
    production = json.loads((OUT / "production.json").read_text())
    evidence = json.loads((OUT / "evidence.json").read_text())
    voice = json.loads((OUT / "voice-metadata.json").read_text())
    if production["poc_run"] != evidence["run_id"] or production["checks_passed"] != len(evidence["checks"]):
        raise ValueError("Video was rendered against different POC evidence")
    if production["voice"] != "Hải Đăng" or voice["voice"] != "Hải Đăng":
        raise ValueError("Unexpected voice")
    wav = sf.info(OUT / "narration-hai-dang.wav")
    if abs(wav.duration - production["duration_seconds"]) > 0.01:
        raise ValueError("Narration and video timeline disagree")
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    video = OUT / production["video"]
    probe = subprocess.run([ffmpeg, "-hide_banner", "-i", str(video)], capture_output=True, text=True)
    if not all(s in probe.stderr for s in ("1080x1920", "30 fps", "Audio: aac", "48000 Hz")):
        raise ValueError("Unexpected media format: " + probe.stderr)
    decode = subprocess.run([ffmpeg, "-v", "error", "-i", str(video), "-progress", "pipe:1", "-nostats", "-f", "null", "-"], capture_output=True, text=True, timeout=120)
    if decode.returncode or decode.stderr.strip():
        raise ValueError("Media decode failed: " + decode.stderr)
    frames = int(re.findall(r"^frame=(\d+)$", decode.stdout, re.M)[-1])
    if abs(frames / 30 - wav.duration) > 0.1:
        raise ValueError("Unexpected decoded video duration")
    checks = {
        "full_mp4_decode": "passed",
        "resolution": [1080, 1920],
        "fps": 30,
        "decoded_frames": frames,
        "narration_duration_seconds": wav.duration,
        "audio": "AAC, 48000 Hz, mono",
        "poc_run": evidence["run_id"],
        "poc_checks_passed": len(evidence["checks"]),
        "voice": "Hải Đăng",
        "sha256": {name: hashlib.sha256((OUT / name).read_bytes()).hexdigest() for name in (production["video"], "evidence.json", "narration-hai-dang.wav")},
        "human_listening_review": "pending",
    }
    (OUT / "media-validation.json").write_text(json.dumps(checks, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(checks, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
