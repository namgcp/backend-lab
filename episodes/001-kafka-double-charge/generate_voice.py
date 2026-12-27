"""Local ONNX FP32, the explicitly selected Hải Đăng preset. No hosted TTS."""
import json
from importlib.metadata import version
from pathlib import Path
import time

import numpy as np
import soundfile as sf
from vieneu import Vieneu

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "artifacts"


def main():
    OUT.mkdir(exist_ok=True)
    story = json.loads((ROOT / "story.json").read_text())
    old = json.loads((OUT / "voice-metadata.json").read_text()) if (OUT / "voice-metadata.json").exists() else {}
    previous = {item["id"]: item for item in old.get("segments", [])}
    started = time.monotonic()
    tts = Vieneu(backend="onnx", device="cpu", precision="fp32", threads=6)
    voices = tts.list_preset_voices()
    if not any("Hải Đăng" in str(voice) for voice in voices):
        raise RuntimeError(f"Selected voice unavailable: {voices}")
    metadata = {"voice": "Hải Đăng", "package": "vieneu==3.9.2", "backend": "onnx", "precision": "fp32", "threads": 6, "load_seconds": round(time.monotonic() - started, 3), "segments": []}
    from huggingface_hub.constants import HF_HUB_CACHE
    metadata["model_revisions"] = {}
    for repo in ("pnnbao-ump/VieNeu-TTS-v3-Turbo", "OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano-ONNX"):
        ref = Path(HF_HUB_CACHE) / ("models--" + repo.replace("/", "--")) / "refs" / "main"
        metadata["model_revisions"][repo] = ref.read_text().strip() if ref.exists() else "unknown"
    metadata["runtime_versions"] = {name: version(name) for name in ("vieneu", "onnxruntime", "sea-g2p", "numpy")}
    sr = tts.sample_rate
    full = []
    for i, scene in enumerate(story):
        path = OUT / f"voice-{i:02d}.wav"
        t0 = time.monotonic()
        cached = previous.get(scene["id"], {})
        same_engine = all(old.get(key) == metadata[key] for key in ("voice", "package", "backend", "precision", "threads"))
        same_models = old.get("model_revisions", metadata["model_revisions"]) == metadata["model_revisions"]
        reuse = path.exists() and cached.get("speech") == scene["speech"] and same_engine and same_models
        if reuse:
            audio, existing_sr = sf.read(path, dtype="float32")
            if existing_sr != sr:
                raise ValueError("Cached sample rate differs")
        else:
            audio = np.asarray(tts.infer(scene["speech"], voice="Hải Đăng"), dtype=np.float32).reshape(-1)
            if len(audio) < sr or not np.isfinite(audio).all():
                raise ValueError(f"Invalid generated audio: {scene['id']}")
            sf.write(path, audio, sr)
        # Short pause between scenes; visuals follow actual segment lengths.
        full.extend([audio, np.zeros(round(sr * 0.32), dtype=np.float32)])
        item = {"id": scene["id"], "file": path.name, "speech": scene["speech"], "audio_seconds": len(audio) / sr, "duration_seconds": len(audio) / sr + 0.32, "generation_seconds_this_run": round(time.monotonic() - t0, 3), "reused_audio": reuse}
        metadata["segments"].append(item)
        print(json.dumps(item, ensure_ascii=False), flush=True)
    sf.write(OUT / "narration-hai-dang.wav", np.concatenate(full), sr)
    metadata["duration_seconds"] = sum(x["duration_seconds"] for x in metadata["segments"])
    (OUT / "voice-metadata.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False) + "\n")
    print(f"Narration complete: {metadata['duration_seconds']:.2f}s", flush=True)


if __name__ == "__main__":
    main()
