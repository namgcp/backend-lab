"""FINAL.md + lượt chạy thật -> story.json và evidence.json của bài 01."""
import hashlib, json, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
LONG = HERE.parents[3]
VIDEO, LAB = LONG / "videos/01-spring-orders", LONG / "labs/01-spring-orders"
text = (HERE / "FINAL.md").read_text()
COVER = {"goi-lai": .7, "duoi-kip": .4, "mot-cau": .5, "tre-chu-khong-mat": 1, "van-vao": .97, "tat-kafka": 1}
scenes, ends = [], {}
for block in re.split(r"\n## ", text)[1:]:
    head, picture, *lines = [l for l in block.strip().splitlines() if l.strip()]
    number, name, label, layout = [x.strip() for x in head.split(" · ")]
    kind, *span = layout.split()
    visual = dict(kind="explainer", layout=kind, refs=[], short_title=label)
    if span:
        visual.update({"from": float(span[0]), "to": float(span[1])})
    if name in COVER:
        visual["cover"] = COVER[name]  # Khung đại diện trên trang duyệt.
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
run = json.loads((VIDEO / "lunch.json").read_text())
who = lambda w, e: [x for x in run["events"] if x["who"] == w and x["event"] == e]
obs = lambda event, order, value: dict(event=event, orderId=order, value=value)
direct_bad, kitchen = who("khach-direct", "ORDER_FAILED"), who("bep-kafka", "KITCHEN")
sent16 = next(x for x in who("khach-kafka", "ORDER_OK") if x["id"] == "DT-016")
done16 = next(x for x in kitchen if x["id"] == "DT-016")
broker = (LAB / "artifacts/broker-down.log").read_text()
failed = re.search(r"LAB\|(\d+)\|SEND_FAILED\|DH-003\|(\w+)", broker)
hashes = {str(p.relative_to(LAB)): hashlib.sha256(p.read_bytes()).hexdigest()
          for p in sorted([*LAB.glob("src/**/*"), LAB / "pom.xml", LAB / "compose.yaml", LAB / "Makefile"]) if p.is_file()}
evidence = dict(run=run["run"], passed=run["passed"], cleanup="make down completed", runtime=run["runtime"], observations=[
    obs("Gọi thẳng: khách gửi được", "DT-001…060", f"{len(who('khach-direct', 'ORDER_OK'))}/60"),
    obs("Gọi thẳng: đơn hỏng", f"{direct_bad[0]['id']}…{direct_bad[-1]['id']}", f"{len(direct_bad)} đơn"),
    obs("Qua Kafka: khách gửi được", "DT-001…060", f"{len(who('khach-kafka', 'ORDER_OK'))}/60"),
    obs("Qua Kafka: bếp làm được", "DT-001…060", f"{len(kitchen)}/60, đúng thứ tự: {[x['id'] for x in kitchen] == sorted(x['id'] for x in kitchen)}"),
    obs("Đơn chờ lâu nhất", "DT-016", f"{(done16['ms'] - sent16['ms']) / 1000:.2f} giây"),
    obs("Thống kê bật sau, đọc từ đầu", "DT-001…060", who("thong-ke", "STATS")[-1]["value"]),
    obs("Tắt Kafka rồi gửi", "DH-003", f"lỗi {failed[2]} (ứng dụng gửi mới khởi động, không phải phép đo thời gian chờ)")],
    events=run["events"], source_sha256=hashes)
story = dict(format="longform-16:9", visual_style="diner-v1", episode="01", title=text.splitlines()[0][2:], candidate="B",
             angle="Hai giờ chiều: ứng dụng vừa viết xong vẫn biết từng đơn buổi trưa", revision="v5", lab="../../labs/01-spring-orders",
             presentation=dict(show_source_code=False, max_screen_words=18, screen_text="Chỉ từ khóa, số đếm và tên vai trò",
                               motion="Mỗi khung là hàm của tiến độ cảnh; đơn xanh, đỏ, chờ lấy từ lượt chạy thật"),
             timing_note="Thời lượng dự kiến tính từ số từ; chưa tạo giọng hoặc video",
             selection="B được 2/4 phiếu; A và C mỗi bản 1 phiếu. Bản chốt mượn ý của A và C.", scenes=scenes)
for name, value in (("story.json", story), ("evidence.json", evidence), ("pacing.json", dict(paragraph_ends=ends))):
    (VIDEO / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
print(len(scenes), "cảnh", sum(len(b["text"].split()) for s in scenes for b in s["beats"]), "từ", sum(s["duration"] for s in scenes), "giây dự kiến")
