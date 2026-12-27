"""Use only the installed, cached local VieNeu model; write only under this folder."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "artifacts"
OUT.mkdir(exist_ok=True)
for name in ("tmp", "cache"):
    (ROOT / name).mkdir(exist_ok=True)
os.environ.update(HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1",
                  HF_HUB_CACHE=str(Path.home() / ".cache/huggingface/hub"),
                  TMPDIR=str(ROOT / "tmp"), XDG_CACHE_HOME=str(ROOT / "cache"),
                  MPLCONFIGDIR=str(ROOT / "cache"), NUMBA_CACHE_DIR=str(ROOT / "cache"))

import json
import time
import subprocess
from importlib.metadata import version
import imageio_ffmpeg
import numpy as np
import soundfile as sf
from vieneu import Vieneu


def main():
    assert version("vieneu") == "3.9.2"
    story = json.loads((ROOT / "story.json").read_text())
    tts = Vieneu(backend="onnx", device="cpu", precision="fp32", threads=6)
    assert any(v[1] == "Hải Đăng" for v in tts.list_preset_voices())
    sr, cursor, clips, timeline = tts.sample_rate, 0, [], []
    for scene in story["scenes"]:
        start = cursor / sr
        beats = []
        for index, text in enumerate(scene["beats"]):
            path = OUT / f"voice-{scene['id']}-{index:02}.wav"
            meta = path.with_suffix(".json")
            began = time.monotonic()
            cached = json.loads(meta.read_text()) if meta.exists() else {}
            if path.exists() and cached.get("text") == text and ("Kafka" not in text or cached.get("pronunciation") == "native"):
                wav, rate = sf.read(path, dtype="float32")
                assert rate == sr
            else:
                wav = np.asarray(tts.infer(text, voice="Hải Đăng"), dtype=np.float32).reshape(-1)
                assert len(wav) > sr * .4 and np.isfinite(wav).all()
                # Keep 70 ms of natural room at either edge; remove excessive TTS silence.
                indices = np.flatnonzero(np.abs(wav) > .004)
                assert len(indices)
                wav = wav[max(0, indices[0] - int(.07 * sr)):min(len(wav), indices[-1] + int(.1 * sr))]
                sf.write(path, wav, sr, subtype="PCM_24")
                meta.write_text(json.dumps({"text": text, "samples": len(wav), "sample_rate": sr, "pronunciation": "native"}, ensure_ascii=False, indent=2))
            # 10% slower without a pitch shift; keep each subtitle on its measured utterance.
            slowed = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", str(path),
                "-af", "atempo=0.9", "-f", "f32le", "-ar", str(sr), "pipe:1"], check=True, capture_output=True)
            wav = np.frombuffer(slowed.stdout, dtype=np.float32)
            pause = .28 if index < len(scene["beats"]) - 1 else .56
            if scene["id"] == "question" and index == 1:
                pause = .65
            begin = cursor / sr
            clips.extend([wav, np.zeros(round(sr * pause), dtype=np.float32)])
            cursor += len(wav) + round(sr * pause)
            beats.append({"text": text, "start": begin, "speech_end": begin + len(wav) / sr, "end": cursor / sr, "file": path.name})
            print(f"{scene['id']} {index}: {len(wav)/sr:.2f}s, generation {time.monotonic()-began:.1f}s", flush=True)
        timeline.append({**scene, "start": start, "end": cursor / sr, "beats": beats})
    joined = np.concatenate(clips)
    assert 45 <= len(joined) / sr <= 90, f"Duration outside brief: {len(joined)/sr}"
    sf.write(OUT / "narration-raw.wav", joined, sr, subtype="PCM_24")
    metadata = {"voice": story["voice"], "tempo": 0.9, "sample_rate": sr, "duration": len(joined) / sr,
                "scenes": timeline, "runtime_versions": {p: version(p) for p in ["vieneu", "onnxruntime", "numpy", "sea-g2p"]}}
    (OUT / "timeline.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2))
    print(f"Voice complete: {len(joined)/sr:.3f}s", flush=True)


if __name__ == "__main__":
    main()
