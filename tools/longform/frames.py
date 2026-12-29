"""Xem hình một bài diner-v1 trước khi dựng.

frames.py VIDEO --check            đếm chữ trên 10 điểm mỗi câu, mọi cảnh (tối đa 18 từ)
frames.py VIDEO --sheet A B OUT    bảng khung hình cảnh A tới B, hai ô mỗi câu, nhãn "cảnh:vị trí câu"
"""
import argparse
import json
from multiprocessing import Pool
from pathlib import Path

from PIL import Image, ImageDraw

import diner
import make

_job = {}


def setup(root):
    story = json.loads((root / "story.json").read_text())
    _job.update(scenes=story["scenes"], world=make.drawing(story).load(json.loads((root / "evidence.json").read_text())["events"]))


def one(args):
    n, q, small = args
    scene = _job["scenes"][n - 1]
    words = []
    finish = diner.Page.finish
    diner.Page.finish = lambda page: (words.append(len(page.words)), finish(page))[1] if small else words.append(len(page.words))
    try:
        image = diner.draw(scene, q / len(scene["beats"]), _job["world"], q, q * 2.7)
        return n, q, words[-1], image.resize((480, 270)) if small else None
    except Exception as error:
        return n, q, repr(error), None
    finally:
        diner.Page.finish = finish


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("video_dir", type=Path)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--sheet", nargs=3, metavar=("A", "B", "OUT"))
    args = parser.parse_args()
    root = args.video_dir.resolve()
    counts = [len(s["beats"]) for s in json.loads((root / "story.json").read_text())["scenes"]]
    if args.sheet:
        a, b = int(args.sheet[0]), int(args.sheet[1])
        jobs = [(n, i + o, True) for n in range(a, b + 1) for i in range(counts[n - 1]) for o in (.35, .92)]
    else:
        jobs = [(n, i + k / 10, False) for n, c in enumerate(counts, 1) for i in range(c) for k in range(10)]
    with Pool(5, setup, (root,)) as pool:
        result = pool.map(one, jobs)
    bad = [r[:3] for r in result if isinstance(r[2], str) or r[2] > 18]
    most = max((r[:3] for r in result if not isinstance(r[2], str)), key=lambda r: r[2])
    print(f"{len(result)} khung; nhiều chữ nhất {most}; lỗi {len(bad)}", *bad[:12], sep="\n")
    if args.sheet:
        images = [r for r in result if r[3]]
        sheet = Image.new("RGB", (480 * 8, 270 * ((len(images) + 7) // 8)))
        d = ImageDraw.Draw(sheet)
        for i, (n, q, _, image) in enumerate(images):
            sheet.paste(image, (i % 8 * 480, i // 8 * 270))
            d.text((i % 8 * 480 + 5, i // 8 * 270 + 250), f"{n}:{q:.2f}", fill="black")
        sheet.resize((sheet.width * 5 // 8, sheet.height * 5 // 8)).save(args.sheet[2])
    raise SystemExit(bool(bad))


if __name__ == "__main__":
    main()
