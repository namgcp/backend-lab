"""FINAL.md -> story.json, evidence.json, pacing.json. Mỗi bài chỉ viết phần bằng chứng riêng trong build_story.py."""
import hashlib
import json
import re
from pathlib import Path

LONG = Path(__file__).resolve().parents[2] / "series/kafka/longform"


def parse(folder):
    """Tiêu đề, các cảnh và chỗ hết đoạn. Tách theo câu; câu dưới 4 từ đi cùng câu trước."""
    text = (folder / "FINAL.md").read_text()
    covers = folder / "cover.json"  # Khung đại diện trên trang duyệt.
    covers = json.loads(covers.read_text()) if covers.exists() else {}
    scenes, ends = [], {}
    for block in re.split(r"\n## ", text)[1:]:
        head, picture, *lines = [l for l in block.strip().splitlines() if l.strip()]
        _, name, label, layout = [x.strip() for x in head.split(" · ")]
        kind, *mode = layout.split()
        visual = dict(kind="explainer", layout=kind, refs=[], short_title=label)
        if mode:
            visual["mode"] = mode[0]
        if name in covers:
            visual["cover"] = covers[name]
        beats = []
        for line in lines:
            first = True
            for s in re.split(r"(?<=[.?!]) (?=\S)", line):
                if not first and (len(s.split()) < 4 or len(beats[-1].split()) < 4):
                    beats[-1] += " " + s
                else:
                    beats.append(s)
                first = False
            ends.setdefault(name, []).append(len(beats) - 1)
        words = sum(len(b.split()) for b in beats)
        scenes.append(dict(id=name, type="explain", duration=round(words / 4.63 + .45 * len(beats)), title=[label], takeaway=label,
                           beats=[{"text": b} for b in beats], visual=visual, direction=picture.removeprefix("Hình: ")))
    return text.splitlines()[0][2:], scenes, ends


def obs(event, order, value):
    return dict(event=event, orderId=order, value=str(value))


def write(folder, slug, drawing, candidate, angle, selection, run, events, observations):
    """folder: thư mục chứa FINAL.md; events: các sự kiện thật mà hình cần phát lại."""
    folder = Path(folder)
    video, lab = LONG / "videos" / slug, LONG / "labs" / slug
    title, scenes, ends = parse(folder)
    hashes = {str(p.relative_to(lab)): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sorted([*lab.glob("src/**/*"), *(lab / n for n in ("pom.xml", "compose.yaml", "Makefile"))]) if p.is_file()}
    story = dict(format="longform-16:9", visual_style="diner-v1", drawing=drawing, episode=slug[:2], title=title, candidate=candidate,
                 angle=angle, revision=folder.name, lab=f"../../labs/{slug}",
                 presentation=dict(show_source_code=False, max_screen_words=18, screen_text="Chỉ từ khóa, số đếm và tên vai trò",
                                   motion="Hình bám từng câu; số liệu lấy từ lượt chạy thật"),
                 timing_note="Thời lượng dự kiến tính từ số từ", selection=selection, scenes=scenes)
    evidence = dict(run=run["run"], passed=run["passed"], cleanup="make down completed", runtime=run["runtime"],
                    observations=observations, events=events, source_sha256=hashes)
    for name, value in (("story.json", story), ("evidence.json", evidence), ("pacing.json", dict(paragraph_ends=ends))):
        # Sự kiện nhiều dòng nên ghi gọn; phần còn lại để dễ đọc.
        (video / name).write_text(json.dumps(value, ensure_ascii=False, **({} if name == "evidence.json" else {"indent": 1})) + "\n")
    print(slug, len(scenes), "cảnh", sum(len(b["text"].split()) for s in scenes for b in s["beats"]), "từ",
          sum(s["duration"] for s in scenes), "giây dự kiến")
