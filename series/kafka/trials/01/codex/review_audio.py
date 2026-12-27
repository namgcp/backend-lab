"""Local ASR triage, not a human listening test. Uses an already cached model."""
import os
os.environ["HF_HUB_OFFLINE"] = "1"
import json
from pathlib import Path
import soundfile as sf
import soxr
from faster_whisper import WhisperModel

OUT = Path(__file__).resolve().parent / "artifacts"
wav, sr = sf.read(OUT / "narration-hai-dang.wav", dtype="float32")
model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4, local_files_only=True)
segments, _ = model.transcribe(soxr.resample(wav, sr, 16000), language="vi", beam_size=5, word_timestamps=True,
                             initial_prompt="Kafka. Đặt món. Bếp. Lưu dữ liệu. Phở bò.")
rows = []
for segment in segments:
    row = {"start": segment.start, "end": segment.end, "text": segment.text,
           "words": [{"word": w.word, "start": w.start, "end": w.end} for w in segment.words]}
    rows.append(row)
    print(f"{segment.start:.2f}–{segment.end:.2f}: {segment.text}", flush=True)
(OUT / "asr-review.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2))
