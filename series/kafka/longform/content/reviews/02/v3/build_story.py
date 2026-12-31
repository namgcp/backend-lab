"""FINAL.md + lượt chạy thật -> story.json, evidence.json, pacing.json của bài 02."""
import hashlib, json, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
LONG = HERE.parents[3]
VIDEO, LAB = LONG / "videos/02-three-books", LONG / "labs/02-three-books"
text = (HERE / "FINAL.md").read_text()
COVER = json.loads((HERE / "cover.json").read_text())  # Khung đại diện trên trang duyệt.
scenes, ends = [], {}
for block in re.split(r"\n## ", text)[1:]:
    head, picture, *lines = [l for l in block.strip().splitlines() if l.strip()]
    number, name, label, layout = [x.strip() for x in head.split(" · ")]
    kind, *mode = layout.split()
    visual = dict(kind="explainer", layout=kind, refs=[], short_title=label)
    if mode:
        visual["mode"] = mode[0]
    if name in COVER:
        visual["cover"] = COVER[name]
    # Tách theo câu để giọng đọc có nhịp; câu dưới 4 từ đi cùng câu trước.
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
    scenes.append(dict(id=name, type="explain", duration=round(words / 3.4 + 4), title=[label], takeaway=label,
                       beats=[{"text": b} for b in beats], visual=visual, direction=picture.removeprefix("Hình: ")))
run = json.loads((VIDEO / "party.json").read_text())
who = lambda w, e: [x for x in run["events"] if x["who"].startswith(w) and x["event"] == e]
place = lambda x: tuple(map(int, re.search(r"partition=(\d+) offset=(\d+)", x["value"]).groups()))
obs = lambda event, order, value: dict(event=event, orderId=order, value=value)


def day(topic):
    sent, done = who(f"khach/{topic}", "SENT"), who(f"bep/{topic}/", "COOKED")
    asked = {x["id"]: x["ms"] for x in sent}
    wait, order = max((x["ms"] - asked[x["id"]], x["id"]) for x in done)
    share = sorted((sum(x["who"] == f"bep/{topic}/{k}" for x in done) for k in (1, 2, 3)), reverse=True)
    assert len(done) == len({x["id"] for x in done}) == 240
    return (f"{(max(x['ms'] for x in done) - sent[0]['ms']) / 1000:.2f} giây; mỗi bếp {' / '.join(map(str, share))} đơn; "
            f"chờ lâu nhất {order} {wait / 1000:.2f} giây")


three = who("khach/ba-bep-ba-quyen", "SENT")
row15 = {place(x)[0]: x["id"] for x in three if place(x)[1] == 15}
paid15 = {place(x)[0]: x["id"] for x in who("khach/ba-bep-ba-quyen", "PAID") if place(x)[1] == 15}
last = lambda w: who(w, "BOARD")[-1]["value"]
cooked = [x["id"] for x in who("bep/ba-bep-ba-quyen/", "COOKED")]
assert cooked.index("DT-006") < cooked.index("DT-004")
hashes = {str(p.relative_to(LAB)): hashlib.sha256(p.read_bytes()).hexdigest()
          for p in sorted([*LAB.glob("src/**/*"), LAB / "pom.xml", LAB / "compose.yaml", LAB / "Makefile"]) if p.is_file()}
evidence = dict(run=run["run"], passed=run["passed"], cleanup="make down completed", runtime=run["runtime"], observations=[
    obs("Buổi một: 1 bếp, 1 partition", "DT-001…240", day("mot-bep")),
    obs("Buổi hai: 3 bếp, 1 partition", "DT-001…240", day("ba-bep-mot-quyen")),
    obs("Buổi ba: 3 bếp, 3 partition", "DT-001…240", day("ba-bep-ba-quyen")),
    obs("Đơn vào partition 0 / 1 / 2", "DT-001…240", " / ".join(str(sum(place(x)[0] == k for x in three)) for k in (0, 1, 2))),
    obs("Offset 15 của partition 0, 1, 2", " · ".join(row15[k] for k in (0, 1, 2)), "ba đơn khác nhau cùng số dòng"),
    obs("Topic thanh toán, partition 0, offset 15", paid15[0], f"không phải {row15[0]}"),
    obs("Màn hình đọc sổ một partition", "DT-001…240", last("man-hinh-mot-quyen")),
    obs("Màn hình đọc sổ ba partition", "DT-001…240", last("man-hinh-ba-quyen")),
    obs("Thứ tự nấu xong buổi ba", "DT-006 · DT-004", "đơn 6 xong trước đơn 4")],
    events=run["events"], source_sha256=hashes)
story = dict(format="longform-16:9", visual_style="diner-v1", episode="02", title=text.splitlines()[0][2:], candidate="A",
             angle="Trả thêm hai suất lương mà giờ trưa vẫn chậm, vì hai bếp mới không có sổ để đọc", revision=HERE.name,
             lab="../../labs/02-three-books",
             presentation=dict(show_source_code=False, max_screen_words=18, screen_text="Chỉ từ khóa, số đếm và tên vai trò",
                               motion="Hình bám từng câu; đơn chờ, đơn xong và số dòng lấy từ lượt chạy thật"),
             timing_note="Thời lượng dự kiến tính từ số từ; chưa tạo giọng hoặc video",
             selection="A được 2/4 phiếu; B và C mỗi bản 1 phiếu. Bản chốt mượn ý của B và C.", scenes=scenes)
for name, value in (("story.json", story), ("evidence.json", evidence), ("pacing.json", dict(paragraph_ends=ends))):
    (VIDEO / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
print(len(scenes), "cảnh", sum(len(b["text"].split()) for s in scenes for b in s["beats"]), "từ", sum(s["duration"] for s in scenes), "giây dự kiến")
