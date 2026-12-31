"""Thu giọng một bài, nghe lại từng câu bằng máy và chọn lượt đọc rõ hơn cho câu nghe chưa ra.

.venv/bin/python -B tools/longform/listen.py series/kafka/longform/videos/NN-slug

Kết quả: voice-takes.json (câu nào dùng lượt đọc nào). Máy nghe đúng chữ không có nghĩa là đọc hay; câu còn yếu được in ra để người nghe.
"""
import argparse
import contextlib
import io
import json
import re
from difflib import SequenceMatcher
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import soundfile as sf
import soxr

import make
import produce

DIGITS = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]
GOOD, WEAK = .86, .80


def word(n):
    if n < 10:
        return DIGITS[n]
    if n < 20:
        return "mười" + ("" if n == 10 else " lăm" if n == 15 else " " + DIGITS[n - 10])
    if n < 100:
        return DIGITS[n // 10] + " mươi" + ("" if n % 10 == 0 else " " + {1: "mốt", 5: "lăm"}.get(n % 10, DIGITS[n % 10]))
    return DIGITS[n // 100] + " trăm" + ("" if n % 100 == 0 else " " + word(n % 100))


# Máy nghe viết "240", kịch bản viết "hai trăm bốn mươi": đưa cả hai về chữ số rồi mới so.
NUMBERS = sorted(((word(n), str(n)) for n in range(1, 1000)), key=lambda x: -len(x[0]))


def norm(text, speech):
    text = re.sub(r"phẩy|[,.]", " ", text.casefold())
    for spoken, digits in NUMBERS:
        if spoken in text:
            text = re.sub(rf"\b{spoken}\b", digits, text)
    return speech.normalize(text)


def start(out):
    global model, speech
    from faster_whisper import WhisperModel
    produce.setup(out)
    speech = produce.speech_module()
    model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2, local_files_only=True)


def hear(job):
    key, text, path = job
    sound, rate = sf.read(path, dtype="float32")
    heard = " ".join(s.text for s in model.transcribe(soxr.resample(sound, rate, 16000), language="vi", beam_size=5)[0]).strip()
    score = SequenceMatcher(None, norm(text, speech), norm(heard, speech), autojunk=False).ratio()
    return key, score, heard, len(sound) / rate


def record(job):
    """Thu lại các câu với một lượt đọc khác."""
    take, items, out = job
    produce.setup(out)
    speech = produce.speech_module()
    story = dict(voice=dict(speech.VOICE, pause=.25, scene_pause=1.), checks=dict(duration=[.1, 3000], terms=[]),
                 scenes=[dict(id="x", beats=[dict(text=t) for _, t in items])])
    folder = out / f"take{take}"
    folder.mkdir(parents=True, exist_ok=True)
    if not (folder / "voice-cache").exists():
        (folder / "voice-cache").symlink_to("../../voice-cache")
    with contextlib.redirect_stdout(io.StringIO()):
        timeline = speech.voices(story, folder, {("x", i): take for i in range(len(items))})
    return [((k, take), t, str(folder / b["file"])) for (k, t), b in zip(items, timeline["scenes"][0]["beats"])]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("video_dir", type=Path)
    root = parser.parse_args().video_dir.resolve()
    out, check = root / "artifacts", root / "artifacts/check"
    check.mkdir(parents=True, exist_ok=True)
    story = make.load(root)
    produce.setup(out)
    timeline, _ = produce.narration(story, out, produce.pace(story, root))
    saved = root / "voice-takes.json"
    takes = json.loads(saved.read_text()) if saved.exists() else {}
    jobs = [((f"{s['id']}/{i}", None), b["text"], str(out / b["file"])) for s in timeline["scenes"] for i, b in enumerate(s["beats"])]
    text = {k: t for (k, _), t, _ in jobs}
    with Pool(4, start, (check,)) as ears:
        best = {k: (score, takes.get(k, 0), heard, length) for (k, _), score, heard, length in ears.map(hear, jobs, chunksize=4)}
        pace = float(np.median([v[3] / len(text[k].split()) for k, v in best.items()]))
        steady = lambda k, length: len(text[k].split()) < 5 or .65 * pace < length / len(text[k].split()) < 1.7 * pace
        print(f"{len(jobs)} câu, {timeline['duration']:.0f} giây; nghe khớp trung bình {np.mean([v[0] for v in best.values()]):.3f}", flush=True)
        for limit, tries in ((GOOD, (1, 2, 3, 4)), (WEAK, (5, 6, 7, 8, 9))):
            todo = [(k, text[k]) for k, v in best.items() if v[0] < limit or not steady(k, v[3])]
            if not todo:
                break
            with Pool(3) as mouths:
                again = sum(mouths.map(record, [(n, todo, check) for n in tries]), [])
            for (k, n), score, heard, length in ears.map(hear, again, chunksize=6):
                old = best[k]
                if steady(k, length) and (not steady(k, old[3]) or score > old[0] + .04):
                    best[k] = (score, n, heard, length)
    saved.write_text(json.dumps({k: v[1] for k, v in sorted(best.items()) if v[1]}, indent=1) + "\n")
    print(f"Chọn lượt khác cho {sum(bool(v[1]) for v in best.values())} câu; khớp trung bình {np.mean([v[0] for v in best.values()]):.3f}")
    for k, v in sorted(best.items(), key=lambda x: x[1][0]):
        if v[0] < WEAK:
            print(f"NGHE LẠI {v[0]:.2f} {k} | {text[k]} | {v[2]}")


if __name__ == "__main__":
    main()
