"""Optional ASR triage, NOT a human listening test or source for the captions.

Install faster-whisper==1.2.1 in the video environment before running this script.
Reading WAV with soundfile avoids dependence on PyAV's changing decode API.
"""
import json
from pathlib import Path

from faster_whisper import WhisperModel
import soundfile as sf
import soxr

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "artifacts"


def main():
    audio, sr = sf.read(OUT / "narration-hai-dang.wav", dtype="float32")
    audio = soxr.resample(audio, sr, 16000)
    model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
    segments, _ = model.transcribe(audio, language="vi", beam_size=5, vad_filter=True)
    result = []
    for segment in segments:
        item = {"start": segment.start, "end": segment.end, "text": segment.text}
        result.append(item)
        print(json.dumps(item, ensure_ascii=False), flush=True)
    (OUT / "asr-review.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
