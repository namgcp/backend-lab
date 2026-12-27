"""Bản Claude: tranh minh họa phẳng, bố cục dọc điện thoại → Kafka → bếp.

Log đọc từ ../evidence.json, code đọc từ labs/01-intro. Sơ đồ luôn có nhãn riêng.
python render_video.py [giây ...]  → chỉ xuất ảnh thử tại các mốc đó.
"""
import json
import math
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "artifacts"
LAB = ROOT.parents[2] / "labs" / "01-intro"
W, H, FPS, SS = 1080, 1920, 30, 2
CREAM, INK, RED, GREEN, YELLOW, GREY, WHITE, SOFT = "#FFF4DF", "#23283B", "#E4572E", "#1E8A6A", "#FFC145", "#B9B4A8", "#FFFFFF", "#6D6A63"
CX = 500  # lệch trái một chút để tránh cột nút của Shorts
PHONE, KAFKA, KITCHEN = 505, 800, 1110
story = json.loads((ROOT / "story.json").read_text())
voice = json.loads((OUT / "voice-metadata.json").read_text())["segments"]
evidence = json.loads((ROOT.parent / "evidence.json").read_text())
LOG = evidence["log"][:3]
assert LOG[1]["dong"].split()[2] == LOG[2]["dong"].split()[2] == "DH-001"


@lru_cache(None)
def font(size, weight="bold"):
    if weight == "mono":
        return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", size, index=1)
    return ImageFont.truetype("/System/Library/Fonts/Avenir Next.ttc", size, index={"bold": 0, "medium": 5}[weight])


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def pop(x):
    x = min(1, max(0, x))
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2 if x > 0 else 0


def sprite(w, h, paint):
    im = Image.new("RGBA", (w * 3, h * 3))
    d = ImageDraw.Draw(im)
    paint(d, 3)
    return im.resize((w, h), Image.LANCZOS)


def rr(d, k, box, r, fill, outline=INK, width=6):
    d.rounded_rectangle([v * k for v in box], r * k, fill=fill, outline=outline, width=width * k)


def bowl(d, k, x, y):
    d.pieslice([x * k, (y - 50) * k, (x + 120) * k, (y + 55) * k], 0, 180, fill=RED, outline=INK, width=5 * k)
    d.ellipse([x * k, (y - 14) * k, (x + 120) * k, (y + 18) * k], fill=YELLOW, outline=INK, width=5 * k)
    for i in range(3):
        d.ellipse([(x + 26 + i * 25) * k, (y - 5) * k, (x + 42 + i * 25) * k, (y + 8) * k], fill=GREEN)


@lru_cache(None)
def phone():
    def paint(d, k):
        rr(d, k, (5, 5, 175, 255), 26, INK)
        rr(d, k, (18, 28, 162, 226), 12, WHITE, WHITE, 1)
        bowl(d, k, 30, 100)
        rr(d, k, (36, 170, 144, 208), 14, GREEN, GREEN, 1)
        d.text((90 * k, 189 * k), "ĐẶT", font=font(24 * k), fill=WHITE, anchor="mm")
    return sprite(180, 260, paint)


@lru_cache(None)
def kitchen(on=True):
    wall, roof = (WHITE, RED) if on else ("#D8D3C8", GREY)
    def paint(d, k):
        rr(d, k, (20, 70, 340, 235), 12, wall)
        for i in range(7):
            x = 10 + i * 48.5
            d.pieslice([x * k, 40 * k, (x + 49) * k, 110 * k], 0, 180, fill=roof if i % 2 == 0 else WHITE, outline=INK, width=5 * k)
        rr(d, k, (10, 20, 350, 78), 10, roof)
        d.text((180 * k, 49 * k), "BẾP", font=font(36 * k), fill=WHITE, anchor="mm")
        rr(d, k, (60, 125, 300, 205), 8, YELLOW if on else "#777268")
        d.text((180 * k, 165 * k), "ĐANG MỞ" if on else "ĐÃ TẮT", font=font(34 * k), fill=INK if on else WHITE, anchor="mm")
    return sprite(360, 245, paint)


@lru_cache(None)
def kafka_box():
    def paint(d, k):
        rr(d, k, (5, 5, 595, 205), 26, YELLOW)
        d.text((300 * k, 42 * k), "KAFKA", font=font(44 * k), fill=INK, anchor="mm")
        rr(d, k, (28, 78, 572, 186), 14, WHITE, INK, 5)
    return sprite(600, 210, paint)


@lru_cache(None)
def ticket(text="Phở bò", color=WHITE):
    def paint(d, k):
        rr(d, k, (3, 3, 177, 77), 10, color, INK, 4)
        d.text((90 * k, 26 * k), "ĐƠN 001", font=font(23 * k), fill=RED, anchor="mm")
        d.text((90 * k, 54 * k), text, font=font(25 * k), fill=INK, anchor="mm")
    return sprite(180, 80, paint)


def put(im, sp, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.02 or alpha <= 0.02:
        return
    if abs(scale - 1) > 0.004:
        sp = sp.resize((max(1, round(sp.width * scale)), max(1, round(sp.height * scale))), Image.BICUBIC)
    mask = sp.getchannel("A")
    if alpha < 0.99:
        mask = mask.point(lambda v: round(v * alpha))
    im.paste(sp, (round(cx - sp.width / 2), round(cy - sp.height / 2)), mask)


def text(d, x, y, s, size, fill=INK, weight="bold", anchor="mm"):
    d.text((x, y), s, font=font(size, weight), fill=fill, anchor=anchor)


def arrow(d, x, y0, y1, p=1.0, color=INK):
    y = y0 + (y1 - y0) * ease(p)
    if p <= 0.03:
        return
    d.line([(x, y0), (x, y)], fill=color, width=9)
    s = 1 if y1 > y0 else -1
    d.polygon([(x - 20, y - 16 * s), (x + 20, y - 16 * s), (x, y + 14 * s)], fill=color)


def cross(d, x, y, r=44):
    d.line([(x - r, y - r), (x + r, y + r)], fill=RED, width=18)
    d.line([(x - r, y + r), (x + r, y - r)], fill=RED, width=18)


def title(d, lines, t=9.0):
    y = 215 - round(18 * (1 - ease(t / 0.35)))
    for i, line in enumerate(lines):
        size = 76
        while font(size).getlength(line) > 850:
            size -= 2
        text(d, 75, y + i * 84, line, size, anchor="lm")


def side(d, y, s, color=SOFT):
    text(d, 75, y, s, 32, color, anchor="lm")


# Mỗi cảnh nhận c: mốc bắt đầu (giây) của từng câu trong lời đọc.
def hook(im, d, t, c):
    title(d, ["Đơn phở tới bếp", "bằng cách nào?"])
    put(im, phone(), CX, PHONE)
    put(im, kitchen(), CX, KITCHEN, pop((t - c[1]) / 0.4))
    if t < c[2]:
        put(im, ticket(), CX, 650 + 330 * ease((t - c[1] + 0.3) / 1.2), pop((t - 0.6) / 0.35))
    else:
        s = pop((t - c[2]) / 0.4)
        r = 105 * s
        d.ellipse([CX - r, KAFKA + 10 - r, CX + r, KAFKA + 10 + r], fill=YELLOW, outline=INK, width=7)
        if s > 0.5:
            text(d, CX, KAFKA + 10, "?", round(140 * s))


def direct(im, d, t, c):
    off = c[1] + 1.5
    title(d, ["Gọi thẳng cho bếp?"], t)
    side(d, 300, "Bếp phải đang mở thì mới nhận được")
    put(im, phone(), CX, PHONE)
    put(im, kitchen(t < off), CX, KITCHEN)
    arrow(d, CX, 650, 965, t / 0.7, INK if t < off else GREY)
    if t < c[1]:
        put(im, ticket(), CX, 660 + 270 * ease((t - 0.9) / 1.1), pop((t - 0.7) / 0.3))
    elif t > off:
        p = ease((t - off - 0.1) / 0.6)
        put(im, ticket(color="#FFD9CF"), CX, 660 + 130 * p)
        if t > off + 0.7:
            cross(d, CX, 900, round(48 * pop((t - off - 0.7) / 0.3)))
            text(d, CX + 80, 900, "Thất bại", 44, RED, anchor="lm")


def stack(im, d, ka=1.0):
    put(im, phone(), CX, PHONE)
    put(im, kafka_box(), CX, KAFKA, ka)
    put(im, kitchen(), CX, KITCHEN)


def kafka(im, d, t, c):
    title(d, ["Đặt Kafka vào giữa"], t)
    stack(im, d, pop(t / 0.5))
    if t > c[1]:
        arrow(d, CX - 170, 640, 690, (t - c[1]) / 0.3)
        text(d, CX - 200, 655, "1. Gửi", 38, RED, anchor="rm")
        put(im, ticket(), CX, 600 + 230 * ease((t - c[1] - 0.2) / 0.9), pop((t - c[1]) / 0.25))
    if t > c[2]:
        text(d, CX + 110, 832, "2. Lưu", 38, GREEN, anchor="lm")
    if t > c[3]:
        arrow(d, CX - 170, 985, 915, (t - c[3]) / 0.4)
        text(d, CX - 200, 948, "3. Đến lấy", 38, RED, anchor="rm")
        q = t - c[3] - 0.5
        put(im, ticket(), CX + 285 * ease(q / 0.9), 832 + 300 * ease(q / 0.9), pop(q / 0.2) if q > 0 else 0)


def shelf(im, d, t, c):
    title(d, ["Giống giá kẹp đơn"], t)
    side(d, 300, "Kẹp lên là xong việc của người gửi")
    put(im, phone(), CX - round(260 * ease((t - c[1] - 1.3) / 0.8)), PHONE)
    put(im, kafka_box(), CX, KAFKA)
    put(im, kitchen(), CX, KITCHEN)
    p = ease((t - c[1]) / 0.9)
    put(im, ticket(), CX, 620 + 212 * p, pop((t - c[0] - 0.3) / 0.3))
    if t > c[1] + 1.4:
        text(d, CX + 60, PHONE, "đi làm việc khác", 38, SOFT, anchor="mm")
    if t > c[2]:
        arrow(d, CX - 170, 985, 915, (t - c[2]) / 0.4)
        q = t - c[2] - 0.6
        put(im, ticket(), CX + 285 * ease(q / 0.8), 832 + 300 * ease(q / 0.8), pop(q / 0.2) if q > 0 else 0)
    if t > c[3]:
        put(im, ticket(color="#DDF3EA"), CX, 832, 1 + 0.12 * math.sin(min(1, (t - c[3]) / 0.5) * math.pi))
        text(d, CX + 110, 832, "vẫn còn", 38, GREEN, anchor="lm")


def panel(d, box, name, color):
    d.rounded_rectangle(box, 26, fill=INK)
    d.ellipse([box[0] + 30, box[1] + 28, box[0] + 54, box[1] + 52], fill=color)
    text(d, box[0] + 72, box[1] + 40, name, 34, WHITE, anchor="lm")


def logline(d, y, e, p, hot):
    if p <= 0:
        return
    if hot and "DH-001" in e["dong"]:
        a, b = e["dong"].split("DH-001")
        x = 105 + font(42).getlength(a)
        d.rounded_rectangle([x - 8, y - 32, x + font(42).getlength("DH-001") + 8, y + 32], 10, fill=YELLOW)
        text(d, 105, y, a, 42, WHITE, anchor="lm")
        text(d, x, y, "DH-001", 42, INK, anchor="lm")
        text(d, x + font(42).getlength("DH-001"), y, b, 42, WHITE, anchor="lm")
    else:
        text(d, 105, y, e["dong"], 42, WHITE, anchor="lm")
    text(d, 105, y + 50, f"giây {e['giay']:.3f}  ·  tiến trình {e['pid']}", 28, "#A9B0C6", "medium", "lm")


def run(im, d, t, c):
    title(d, ["Chạy thật,", "hai chương trình"], t)
    hot = t > c[2] + 0.6
    panel(d, (70, 420, 930, 680), "Chương trình đặt món", RED)
    logline(d, 550, LOG[1], t - c[1] - 0.7, hot)
    panel(d, (70, 830, 930, 1210), "Chương trình của bếp", GREEN)
    logline(d, 950, LOG[0], t - 0.8, False)
    logline(d, 1090, LOG[2], t - c[2], hot)
    if t > c[1]:
        d.rounded_rectangle([CX - 120, 715, CX + 120, 795], 20, fill=YELLOW, outline=INK, width=6)
        text(d, CX, 755, "KAFKA", 38)


def code_line(name):
    return next(re.search(r'"bootstrap\.servers": "[^"]+"', l).group() for l in (LAB / name).read_text().splitlines() if "bootstrap.servers" in l)


def code(im, d, t, c):
    title(d, ["Chỉ biết địa chỉ", "của Kafka"], t)
    for y, name, label, col, start in ((420, "order.py", "order.py  ·  đặt món", RED, c[1]), (980, "kitchen.py", "kitchen.py  ·  bếp", GREEN, c[2])):
        panel(d, (70, y, 930, y + 210), label, col)
        key, val = code_line(name).split(": ")
        if t > start:
            wv = font(33, "mono").getlength(val)
            x = 105 + font(33, "mono").getlength(key + ": ")
            d.rounded_rectangle([x - 6, y + 107, x + wv + 6, y + 163], 8, fill=YELLOW)
            text(d, x, y + 135, val, 33, INK, "mono", "lm")
        else:
            text(d, 105 + font(33, "mono").getlength(key + ": "), y + 135, val, 33, WHITE, "mono", "lm")
        text(d, 105, y + 135, key + ":", 33, "#A9B0C6", "mono", "lm")
    put(im, kafka_box().crop((0, 0, 600, 210)), CX, KAFKA + 5, 0.8)
    text(d, CX, KAFKA + 30, "127.0.0.1:29092", 38, INK, "mono")
    arrow(d, CX, 640, 700, (t - c[1]) / 0.4)
    arrow(d, CX, 970, 910, (t - c[2]) / 0.4)


def recap(im, d, t, c):
    title(d, ["Kafka là gì?"], t)
    total = c[-1]
    for i, (word, desc, col, at) in enumerate((("Nhận", "dữ liệu từ nơi gửi", RED, .14), ("Lưu", "lại trong Kafka", YELLOW, .50), ("Cho đọc", "từ nơi khác", GREEN, .72))):
        s = pop((t - total * at) / 0.35)
        if s <= 0.05:
            continue
        y, hw = 480 + i * 270, 425 * min(1, s)
        d.rounded_rectangle([CX - hw, y - 105, CX + hw, y + 105], 30, fill=col, outline=INK, width=7)
        if s > 0.8:
            f = INK if col == YELLOW else WHITE
            text(d, CX, y - 28, word, 84, f)
            text(d, CX, y + 55, desc, 40, f, "medium")


def next_(im, d, t, c):
    title(d, ["Tắt bếp rồi mới đặt:", "đơn có mất không?"])
    put(im, phone(), CX, PHONE + 45, 0.85)
    put(im, kafka_box(), CX, KAFKA + 10)
    put(im, kitchen(t < c[1] - 2.2 if len(c) > 2 else False), CX, KITCHEN + 5)
    q = (t - 1.6) / 0.8
    if q > 0:
        put(im, ticket(), CX, 660 + 182 * ease(q), pop(q))
    if q > 1:
        text(d, CX + 170, 842, "?", round(90 + 8 * math.sin(t * 5)), RED)
        text(d, CX - 170, 842, "?", round(90 + 8 * math.sin(t * 5)), RED)
    if t > c[1]:
        s = pop((t - c[1]) / 0.35)
        d.rounded_rectangle([CX - 400 * s, 1000, CX + 400 * s, 1230], 30, fill=GREEN, outline=INK, width=7)
        if s > 0.8:
            text(d, CX, 1075, "TẬP 02", 64, WHITE)
            text(d, CX, 1160, "Tự chạy Kafka trên máy bạn", 44, WHITE)


SCENES = {"hook": hook, "direct": direct, "kafka": kafka, "shelf": shelf, "run": run, "code": code, "recap": recap, "next": next_}


def sentences(s):
    return re.findall(r"[^.?!]+[.?!]", s)


def cues(s, secs):
    parts = [len(p.split()) + 1.5 for p in sentences(s["speech"])]
    out, acc = [], 0
    for p in parts:
        out.append(secs * acc / sum(parts))
        acc += p
    return out + [secs]


def wrap(s, width, size):
    lines = [""]
    for w in s.split():
        if font(size).getlength((lines[-1] + " " + w).strip()) > width:
            lines.append(w)
        else:
            lines[-1] = (lines[-1] + " " + w).strip()
    return lines


def balance(s, size=46):
    """Chia đều các dòng để không có dòng lẻ một chữ."""
    n, width = len(wrap(s, 780, size)), 780
    while width > 300 and len(wrap(s, width - 10, size)) == n:
        width -= 10
    return wrap(s, width, size)


def subtitles(s, c):
    out = []
    for i, p in enumerate(sentences(s["caption"])):
        lines = balance(p.strip())
        pages = [" ".join(lines)] if len(lines) < 4 else [" ".join(lines[j:j + 2]) for j in range(0, len(lines), 2)]
        n = sum(len(x.split()) for x in pages)
        a = c[i]
        for page in pages:
            b = a + (c[i + 1] - c[i]) * len(page.split()) / n
            out.append((a, b, page))
            a = b
    return out


timeline, cur = [], 0.0
for s, v in zip(story, voice, strict=True):
    assert s["id"] == v["id"] and s["speech"] == v["speech"]
    c = cues(s, v["audio_seconds"])
    timeline.append((cur, cur + v["duration_seconds"], s, c, subtitles(s, c)))
    cur += v["duration_seconds"]
TOTAL = cur


def frame(T):
    a, b, s, c, subs = next((x for x in timeline if x[0] <= T < x[1]), timeline[-1])
    t = T - a
    im = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W * T / TOTAL, 12], fill=RED)
    text(d, 75, 120, "KAFKA 01", 34, RED, anchor="lm")
    if s["label"]:
        real = "THẬT" in s["label"]
        w = font(26).getlength(s["label"])
        d.rounded_rectangle([930 - w - 36, 96, 930, 144], 24, fill=GREEN if real else "#EBDDBF")
        text(d, 912, 120, s["label"], 26, WHITE if real else SOFT, anchor="rm")
    SCENES[s["id"]](im, d, t, c)
    page = next((p for x, y, p in subs if x <= t < y), None)
    if page:
        lines = balance(page)
        top = 1300
        d.rounded_rectangle([70, top, 930, top + 44 + 62 * len(lines)], 24, fill=INK)
        for i, line in enumerate(lines):
            text(d, CX, top + 53 + 62 * i, line, 46, WHITE)
    return im


def stamp(x):
    ms = round(x * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def main():
    if len(sys.argv) > 1:
        shots = [frame(float(x)).resize((324, 576)) for x in sys.argv[1:]]
        sheet = Image.new("RGB", (324 * min(6, len(shots)), 576 * math.ceil(len(shots) / 6)))
        for i, x in enumerate(shots):
            sheet.paste(x, (i % 6 * 324, i // 6 * 576))
        sheet.save(OUT / "preview.jpg", quality=92)
        return
    srt = [(a + x, a + y, p) for a, _, _, _, subs in timeline for x, y, p in subs]
    (OUT / "subtitles.vi.srt").write_text("\n".join(f"{i}\n{stamp(x)} --> {stamp(y)}\n{p}\n" for i, (x, y, p) in enumerate(srt, 1)))
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "warning", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(OUT / "narration-hai-dang.wav"), "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
           "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(OUT / "video.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(round(TOTAL * FPS)):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    thumbs = [frame(a + (b - a) * 0.85).resize((270, 480)) for a, b, *_ in timeline]
    sheet = Image.new("RGB", (270 * 4, 480 * 2))
    for i, x in enumerate(thumbs):
        sheet.paste(x, (i % 4 * 270, i // 4 * 480))
    sheet.save(OUT / "storyboard.jpg", quality=92)
    print(f"{OUT / 'video.mp4'}  {TOTAL:.2f}s")


if __name__ == "__main__":
    main()
