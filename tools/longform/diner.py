"""Hình quán phở cho bài dài: mỗi khung là hàm của tiến độ cảnh u trong [0, 1].

Đơn xanh, đỏ, chờ và hàng đợi lấy thẳng từ sự kiện của lượt chạy thật trong evidence.json,
không vẽ theo trí nhớ. Vẽ gấp đôi rồi thu nhỏ để nét mềm.
"""
import functools
import math
import re

from PIL import Image, ImageDraw, ImageFont

FONT = "/System/Library/Fonts/Avenir Next.ttc"  # 0 đậm, 5 vừa
PAPER, INK, FADE, WHITE = "#F6ECDB", "#22303C", "#B9AE9B", "#FFFDF8"
GREEN, RED, AMBER, BLUE, NIGHT, WOOD = "#2F8F6B", "#D5452F", "#E8A33D", "#3D6FB4", "#4A5561", "#E9D8BC"
S = 2
MAX_WORDS = 18


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def part(u, a, b):
    """Tiến độ của một đoạn con trong cảnh."""
    return ease((u - a) / (b - a))


def interp(q, *points):
    """Nối thẳng qua các điểm (vị trí câu, giá trị); ngoài khoảng thì giữ nguyên hai đầu."""
    if q <= points[0][0]:
        return points[0][1]
    for (a, x), (b, y) in zip(points, points[1:]):
        if q < b:
            return x + (y - x) * (q - a) / (b - a)
    return points[-1][1]


def mix(a, b, t):
    pa, pb = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (a, b))
    return "#%02X%02X%02X" % tuple(round(x + (y - x) * t) for x, y in zip(pa, pb))


@functools.lru_cache(None)
def font(size, index=0):
    return ImageFont.truetype(FONT, size * S, index=index)


class Lunch:
    """Hai lượt chạy thật, tính bằng giây từ đơn đầu tiên."""

    def __init__(self, events):
        self.runs = {}
        for mode in ("direct", "kafka"):
            sent = [e for e in events if e["who"] == f"khach-{mode}" and e["event"].startswith("ORDER_")]
            zero = sent[0]["ms"]
            mine = [e for e in events if e["who"] == f"bep-{mode}"]
            self.runs[mode] = dict(
                sent={e["id"]: ((e["ms"] - zero) / 1000, e["event"] == "ORDER_OK") for e in sent},
                done={e["id"]: (e["ms"] - zero) / 1000 for e in mine if e["event"] == "KITCHEN"},
                stop=next((e["ms"] - zero) / 1000 for e in mine if e["event"] == "KITCHEN_STOPPED"),
                end=(sent[-1]["ms"] - zero) / 1000)
            run = self.runs[mode]
            run["back"] = min(t for t in run["done"].values() if t > run["stop"]) - .05  # lúc bắt đầu làm món đầu tiên
        # Đơn đầu tiên tới sau khi bếp mở lại mà không còn ai chờ trước mặt: lúc bếp làm xong nó là hết nợ.
        run = self.runs["kafka"]
        first = next(o for o, (at, _) in run["sent"].items() if at > run["back"] and not self.queue(at - .001))
        self.clear = run["done"][first]
        self.dishes = {}
        for e in events:
            if e["who"] == "thong-ke" and e["event"] == "STATS":
                self.dishes = dict((k.strip(), int(v)) for k, v in re.findall(r"([^{,=]+)=(\d+)", e["value"].split("{")[1]))

    def kitchen_on(self, mode, t):
        return not self.runs[mode]["stop"] <= t < self.runs[mode]["back"]

    def status(self, mode, n, t):
        """none, ok (bếp đã làm), fail, wait (Kafka đang giữ)."""
        order = f"DT-{n:03}"
        run = self.runs[mode]
        at, ok = run["sent"][order]
        if t < at:
            return "none"
        if not ok:
            return "fail"
        return "ok" if t >= run["done"].get(order, 1e9) else "wait" if mode == "kafka" else "ok"

    def queue(self, t):
        return [n for n in range(1, 61) if self.status("kafka", n, t) == "wait"]


class Page:
    def __init__(self, color=PAPER):
        self.im = Image.new("RGB", (1920 * S, 1080 * S), color)
        self.d = ImageDraw.Draw(self.im)
        self.words = []
        self.cuts = []

    def box(self, x, y, w, h, fill=None, r=18, line=None, width=0):
        if w * S < 1 or h * S < 1:  # hình đang thu nhỏ tới mất hẳn
            return
        self.d.rounded_rectangle([v * S for v in (x, y, x + w, y + h)], r * S, fill, line, width * S)

    def disc(self, x, y, r, fill=None, line=None, width=0):
        self.d.ellipse([v * S for v in (x - r, y - r, x + r, y + r)], fill, line, width * S)

    def line(self, points, color=INK, width=6):
        pts = [(x * S, y * S) for x, y in points]
        self.d.line(pts, color, width * S, joint="curve")
        for x, y in (pts[0], pts[-1]):
            r = width * S / 2
            self.d.ellipse((x - r, y - r, x + r, y + r), color)

    def poly(self, points, fill):
        self.d.polygon([(x * S, y * S) for x, y in points], fill)

    def text(self, x, y, value, size=36, color=INK, anchor="mm", index=0, count=True):
        value = str(value)
        if count:
            self.words += value.split()
        if size < 1:  # thẻ đang thu nhỏ tới mất hẳn
            return
        f = font(size, index)
        if f.getlength(value) > 1760 * S:
            raise ValueError(f"Dòng chữ quá dài: {value}")
        self.d.text((x * S, y * S), value, color, f, anchor)

    def tick(self, x, y, r=22, ok=True):
        self.disc(x, y, r, GREEN if ok else RED)
        if ok:
            self.line([(x - r * .45, y), (x - r * .1, y + r * .38), (x + r * .5, y - r * .38)], WHITE, max(3, r // 5))
        else:
            for a in (1, -1):
                self.line([(x - r * .36, y - a * r * .36), (x + r * .36, y + a * r * .36)], WHITE, max(3, r // 5))

    def bowl(self, x, y, s=1.0, color=RED):
        self.d.pieslice([v * S for v in (x - 60 * s, y - 52 * s, x + 60 * s, y + 62 * s)], 0, 180, color)
        self.box(x - 22 * s, y + 54 * s, 44 * s, 10 * s, color, 4)
        self.d.ellipse([v * S for v in (x - 60 * s, y - 10 * s, x + 60 * s, y + 18 * s)], mix(AMBER, WHITE, .45))

    def steam(self, x, y, t, color=FADE):
        for i in (-1, 0, 1):
            pts = [(x + i * 30 + 9 * math.sin(k / 3 + t * 6 + i), y - k * 7) for k in range(9)]
            self.line(pts, color, 5)

    def ticket(self, x, y, n=None, s=1.0, color=WHITE, edge=INK, tilt=0):
        w, h = 118 * s, 82 * s
        self.box(x - w / 2 + 5 * s, y - h / 2 + 7 * s, w, h, mix(PAPER, INK, .22), 10 * s)
        self.box(x - w / 2, y - h / 2, w, h, color, 10 * s, edge, 4)
        if n is not None:
            self.text(x, y - 2 * s, n, round(40 * s), WHITE if color in (GREEN, RED, BLUE, NIGHT) or color not in (WHITE, AMBER) and int(color[3:5], 16) < 130 else INK, count=False)

    def phone(self, x, y, state=None, asleep=False):
        self.box(x - 105, y - 190, 210, 380, INK, 34)
        if asleep:
            self.box(x - 90, y - 160, 180, 316, NIGHT, 16)
            return
        self.box(x - 90, y - 160, 180, 316, WHITE, 16)
        self.bowl(x, y - 60, .95)
        color = {None: AMBER, "ok": GREEN, "fail": RED}[state]
        self.box(x - 66, y + 62, 132, 56, color, 28)
        if state:
            self.tick(x, y + 90, 22, state == "ok")
        else:
            self.poly([(x - 10, y + 76), (x - 10, y + 104), (x + 15, y + 90)], WHITE)

    def kitchen(self, x, y, on=True, t=0.0, s=1.0, busy=True):
        body = WHITE if on else mix(NIGHT, INK, .35)
        self.box(x - 170 * s, y - 100 * s, 340 * s, 270 * s, body, 16, INK, 6)
        for i in range(6):
            a = RED if i % 2 == 0 else WHITE
            if not on:
                a = mix(a, NIGHT, .72)
            left = x - 192 * s + i * 64 * s
            self.box(left, y - 160 * s, 64 * s, 84 * s, a, 6, INK, 4)
        self.box(x - 150 * s, y + 112 * s, 300 * s, 34 * s, WOOD if on else NIGHT, 8, INK, 4)
        pot = INK if on else mix(NIGHT, PAPER, .15)
        self.box(x - 72 * s, y + 22 * s, 144 * s, 90 * s, pot, 14)
        self.box(x - 92 * s, y + 38 * s, 184 * s, 14 * s, pot, 7)
        if on:
            if busy:
                self.steam(x, y + 4 * s, t)
        else:
            self.line([(x - 30, y - 38), (x + 30, y - 38), (x - 30, y + 2), (x + 30, y + 2)], mix(PAPER, NIGHT, .3), 6)

    def person(self, x, y, color):
        self.box(x - 115, y + 90, 230, 200, color, 60, INK, 6)
        self.disc(x, y, 82, "#F0C9A0", INK, 6)
        self.d.pieslice([k * S for k in (x - 82, y - 84, x + 82, y + 70)], 180, 360, INK)
        self.disc(x - 28, y + 12, 7, INK)
        self.disc(x + 28, y + 12, 7, INK)
        self.line([(x - 20, y + 46), (x, y + 52), (x + 20, y + 46)], INK, 5)

    def bubble(self, x, y, mark):
        self.box(x - 90, y - 60, 180, 120, WHITE, 40, INK, 6)
        self.text(x, y, mark, 80, RED, count=False)

    def app(self, x, y, s=1.0, k=1.0):
        """Ứng dụng thống kê thu nhỏ."""
        self.box(x - 120 * s, y - 110 * s, 240 * s, 220 * s, WHITE, 20, INK, 6)
        for i, h in enumerate((130, 98, 65, 33)):
            h = max(4, h * k) * s
            self.box(x - 92 * s + i * 48 * s, y + 80 * s - h, 36 * s, h, [RED, AMBER, GREEN, BLUE][i], 5)

    def slot(self, x, y, w, h):
        """Khung nét đứt: chỗ còn thiếu."""
        for a in range(0, int(w), 40):
            for yy in (y, y + h):
                self.line([(x + a, yy), (x + min(a + 20, w), yy)], FADE, 6)
        for a in range(0, int(h), 40):
            for xx in (x, x + w):
                self.line([(xx, y + a), (xx, y + min(a + 20, h))], FADE, 6)

    def stage(self, *cuts):
        """Đổi hình ngay khi câu mới bắt đầu; trả về số thứ tự hình, draw() tự làm mờ chỗ nối."""
        self.cuts = [c + .08 for c in cuts]
        return sum(self.q >= c for c in self.cuts)

    def kafka(self, x, y, on=True, w=420, h=400, label="Kafka"):
        self.box(x - w / 2 + 9, y - h / 2 + 12, w, h, mix(PAPER, INK, .25), 26)
        self.box(x - w / 2, y - h / 2, w, h, WHITE if on else mix(NIGHT, INK, .3), 26, INK, 7)
        self.box(x - w / 2, y - h / 2, w, 74, BLUE if on else NIGHT, 26, INK, 7)
        self.text(x, y - h / 2 + 37, label, 40, WHITE)

    def arrow(self, a, b, y, on=True):
        color = INK if on else FADE
        if on:
            self.line([(a, y), (b - (20 if b > a else -20), y)], color, 7)
        else:
            lo, hi = (a, b - 30) if b > a else (b + 30, a)
            for x in range(int(lo), int(hi), 38):
                self.line([(x, y), (x + 16, y)], color, 6)
        back = 30 if b > a else -30
        self.poly([(b, y), (b - back, y - 19), (b - back, y + 19)], color)

    def book(self, x, y, w, rows, start=0, ribbons=(), fresh=None, faded=0):
        """Sổ mở: mỗi dòng là một đơn, số dòng bên lề; ribbons là (dòng, màu, tên)."""
        rh = 66
        h = rh * len(rows) + 44
        self.box(x + 10, y + 14, w, h, mix(PAPER, INK, .25), 18)
        self.box(x, y, w, h, WHITE, 18, INK, 6)
        self.line([(x + 92, y + 8), (x + 92, y + h - 8)], mix(RED, WHITE, .45), 3)
        for i, dish in enumerate(rows):
            cy = y + 22 + rh * (i + .5)
            if i:
                self.line([(x + 14, cy - rh / 2), (x + w - 14, cy - rh / 2)], mix(BLUE, WHITE, .72), 2)
            if dish is None:
                continue
            color = FADE if i < faded else INK
            self.text(x + 48, cy, start + i, 28, color if i < faded else BLUE, count=False)
            self.bowl(x + 142, cy - 2, .34, FADE if i < faded else RED)
            self.line([(x + 190, cy), (x + 190 + 40 * dish, cy)], color, 9)
            if fresh == i:
                self.box(x + 100, cy - rh / 2 + 5, w - 114, rh - 10, None, 10, AMBER, 5)
        for row, color, name in ribbons:
            cy = y + 22 + rh * row
            self.poly([(x + w - 30, cy - 17), (x + w + 66, cy - 17), (x + w + 66, cy + 17), (x + w - 30, cy + 17), (x + w - 12, cy)], color)
            if name:
                self.text(x + w + 84, cy, name, 40, color, "lm")

    def clock(self, x, y, r, seconds):
        self.disc(x, y, r, WHITE, INK, 8)
        self.d.pieslice([v * S for v in (x - r + 16, y - r + 16, x + r - 16, y + r - 16)], -90, -90 + seconds * 90, mix(AMBER, WHITE, .25))
        a = math.radians(seconds * 90 - 90)
        self.line([(x, y), (x + (r - 26) * math.cos(a), y + (r - 26) * math.sin(a))], INK, 8)
        self.disc(x, y, 10, INK)

    def dip(self, q, cuts, width=.08):
        """Mờ nhanh về màu giấy quanh mỗi lần đổi hình trong cùng một cảnh."""
        k = min(abs(q - c) for c in cuts) / width
        if k < 1:
            self.im = Image.blend(Image.new("RGB", self.im.size, PAPER), self.im, k)
            self.d = ImageDraw.Draw(self.im)

    def finish(self):
        if len(self.words) > MAX_WORDS:
            raise ValueError(f"{len(self.words)} từ trên hình, vượt {MAX_WORDS}: {' '.join(self.words)}")
        return self.im.reduce(S)  # Trung bình ô S×S: nhanh hơn LANCZOS khoảng mười lần, mắt thường không phân biệt được.


COLORS = {"none": mix(PAPER, INK, .09), "ok": GREEN, "fail": RED, "wait": AMBER}


def grid(p, lunch, mode, t, y=250, numbers=True, x0=236, cell=145, h=92, pitch=112, cols=10, recolor=None):
    for n in range(1, 61):
        x, cy = x0 + (n - 1) % cols * cell, y + (n - 1) // cols * pitch
        state = lunch.status(mode, n, t)
        color = recolor(n, state) if recolor else COLORS[state]
        p.box(x, cy, cell - 18, h, color, 12)
        if numbers:
            p.text(x + (cell - 18) / 2, cy + h / 2, n, 30, FADE if state == "none" else WHITE, count=False)


def fly(p, u, a, b, y, n, color=WHITE, lift=70, s=1.0):
    x = a + (b - a) * ease(u)
    p.ticket(x, y - lift * math.sin(math.pi * clamp(u)), n, s, color)


# ---- Từng loại cảnh -------------------------------------------------------

def scene_boss(p, v, u, L):
    """Hai giờ chiều: sếp hỏi, 60 đơn còn úp mặt."""
    a, q = math.radians, p.q
    p.disc(200, 330, 100, WHITE, INK, 8)
    p.line([(200, 330), (200 + 48 * math.cos(a(-30)), 330 + 48 * math.sin(a(-30)))], INK, 10)
    p.line([(200, 330), (200, 258)], RED, 6)
    p.text(200, 470, "14:00", 44)
    # Sếp đi ngang, dừng lại hỏi.
    dx = -620 * (1 - part(q, 1.3, 1.6))
    if dx > -600:
        p.box(255 + dx, 760, 230, 200, BLUE, 60, INK, 6)
        p.disc(370 + dx, 670, 82, "#F0C9A0", INK, 6)
        p.d.pieslice([v_ * S for v_ in (288 + dx, 586, 452 + dx, 740)], 180, 360, INK)
        p.disc(342 + dx, 682, 7, INK)
        p.disc(398 + dx, 682, 7, INK)
        p.line([(350 + dx, 716), (370 + dx, 722), (390 + dx, 716)], INK, 5)
    if q > 1.68:
        p.box(400, 420, 210, 130, WHITE, 40, INK, 6)
        p.poly([(440, 542), (490, 542), (425, 592)], WHITE)
        p.line([(440, 548), (425, 592), (488, 548)], INK, 5)
        p.bowl(480, 478, .6)
        p.text(565, 484, "?", 70, RED, count=False)
    if q < 3:  # Quán chỉ có hai ứng dụng: đặt món và bếp.
        away = 1300 * part(q, 2.85, 3)
        p.kitchen(1160 + 340 * part(q, 2.1, 2.35) + away, 600, True, p.t * .5, 1.1)
        p.phone(900 + 1400 * (1 - part(q, 2.3, 2.5)) + away, 600, "ok" if q > 2.6 else None)
        return
    lit = part(q, 3, 4.9) * 60
    lost = part(q, 6, 6.4) * (1 - part(q, 7, 7.4)) * .75  # "coi như bỏ", rồi lại không bỏ.
    for n in range(60):
        x, y = 690 + n % 10 * 108, 290 + n // 10 * 104
        on = n < lit
        soft = lambda c: mix(c, PAPER, lost)
        p.box(x, y, 92, 84, soft(mix(WOOD, INK, .12) if on else mix(PAPER, INK, .06)), 12, soft(mix(PAPER, INK, .35)) if on else None, 3)
        if on:
            p.text(x + 46, y + 42, "?", 40, soft(mix(WOOD, INK, .5)), count=False)


def scene_call(p, v, u, L):
    q = p.q
    dark = q > 9.78
    if q > 6.9:  # 60 đơn, mỗi giây năm đơn: 12 cột, mỗi cột một giây.
        now = L.runs["direct"]["stop"] * clamp((q - 9) / .7) + (.01 if q > 9.7 else 0)
        for n in range(1, 61):
            x, y = 405 + (n - 1) // 5 * 94, 830 + (n - 1) % 5 * 42
            if (n - 1) / 60 > (q - 6.9) / .9:
                break
            done = q > 9 and L.status("direct", n, now) == "ok"
            p.box(x, y, 78, 32, GREEN if done else mix(PAPER, INK, .14), 8)
    y = 560 - 60 * part(q, 6.6, 6.9)
    p.phone(380 - 700 * (1 - part(q, 0, .5)), y, "ok" if 3.8 < q < 4 or (q >= 4 and p.t * .8 % 1 > .8) else None)
    p.kitchen(1500 + 800 * (1 - part(q, 1.45, 1.75)), y + 10, not dark, p.t * .5)
    if q > 2:
        p.arrow(540, 1280, y + 130, not dark)
    if q < 4:
        go, back = (q - 2.25) / .6, (q - 3.2) / .55
    else:
        k = p.t * .8 % 1
        go, back = k / .42, (k - .46) / .34
    if dark:
        return
    if 0 < go < 1:
        fly(p, go, 560, 1270, y - 20, None)
    if 0 < back < 1:
        p.tick(1270 - 710 * ease(back), y + 40, 34)


def scene_stats(p, v, u, L):
    q, data = p.q, sorted(L.dishes.items(), key=lambda x: -x[1])
    if q < 8.08:  # Ứng dụng mới: bật lên, đọc sổ, bốn cột mọc theo lời đọc.
        on = part(q, 1.2, 1.5)
        p.box(836, 220, 1020, 740, mix(mix(PAPER, INK, .3), WHITE, on), 26, INK, 6)
        p.box(836, 220, 1020, 46, mix(NIGHT, BLUE, on), 20, INK, 6)
        bars(p, part(q, 2, 2.5), data, .88, [part(q, s, s + .4) for s in (3, 4, 5, 5.55)] if on else [None] * 4)
        if q > 6.3:
            p.text(1590, 330, f"{sum(L.dishes.values())} đơn", 64, GREEN)
    elif q < 13.08:  # Đơn có trước, ứng dụng sinh sau: ai kể cho nó?
        p.line([(230, 640), (1700, 640)], INK, 7)
        p.text(520, 850, "12:00", 56)
        p.text(1500, 850, "14:00", 56)
        for n in range(int(60 * part(q, 8.1, 8.9))):
            p.box(300 + n % 12 * 38, 670 + n // 12 * 26, 30, 18, AMBER, 5)
        if q > 9:
            drop = 500 * (1 - part(q, 9, 9.35))
            p.box(1380, 390 - drop, 240, 220, WHITE, 20, INK, 6)
            for i, h in enumerate((130, 98, 65, 33)):
                p.box(1408 + i * 48, 580 - h - drop, 36, h, [RED, AMBER, GREEN, BLUE][i], 5)
        if 10 < q < 12:
            p.arrow(800, 1340, 500, False)
            if q > 10.4:
                p.tick(1060, 500, 52, False)
        if q > 12:
            p.text(1060, 480 + 14 * math.sin(p.t * 3), "?", 260, RED, count=False)
    elif q < 15.08:  # Quay ngược về mười hai giờ.
        back = 120 * part(q, 13.1, 14)
        p.disc(960, 540, 270, WHITE, INK, 14)
        for i in range(12):
            c, s = math.cos(math.radians(i * 30)), math.sin(math.radians(i * 30))
            p.line([(960 + 226 * c, 540 + 226 * s), (960 + 246 * c, 540 + 246 * s)], INK, 8)
        for deg, r, color, w in ((60 - back / 2 - 90, 130, INK, 20), (-back * 6 - 90, 200, RED, 12)):
            p.line([(960, 540), (960 + r * math.cos(math.radians(deg)), 540 + r * math.sin(math.radians(deg)))], color, w)
        p.disc(960, 540, 18, INK)
        minute = round(120 - back)
        p.text(960, 910, f"{12 + minute // 60}:{minute % 60:02}", 72)
    else:  # Buổi trưa gọi thẳng, phát lại từ lượt chạy thật.
        grid(p, L, "direct", L.runs["direct"]["end"] * clamp((q - 15.15) / 1.6) + (.2 if q > 16.75 else 0))
    p.dip(q, (8.08, 13.08, 15.08))


def bars(p, k, data, scale=1.0, each=None):
    """k là tiến độ đọc sổ; each là tiến độ riêng từng cột, None là chưa hiện tên."""
    p.book(150, 230, 520, [DISH[i] for i in range(9)], 0, [(9 * k, BLUE, None)])
    for i, (name, value) in enumerate(data):
        g = each[i] if each else k
        if g is None:
            continue
        x, h = 960 + i * 230, value * 22 * g * scale
        p.box(x - 74, 850 - h, 148, max(h, 6), [RED, AMBER, GREEN, BLUE][i], 10)
        p.text(x, 900, name, 36)
        if g > .98:
            p.text(x, 850 - h - 40, value, 50, count=False)


def scene_crash(p, v, u, L):
    """Bếp tối: đơn 16–34 bay tới, dội cửa, rơi xuống; đơn 35 lại vào được."""
    q = p.q
    on = q > 10.15
    p.kitchen(1500, 570, on, p.t * .5)
    p.phone(380, 560, "fail" if 4.2 < q < 11.1 else "ok" if q > 11.6 else None)
    p.arrow(540, 1280, 690, on)
    if 1 < q < 3.05 or 7.5 < q < 10:  # Đang cập nhật, đang khởi động.
        k = (q - 1) / 2 if q < 4 else part(q, 7.5, 10)
        p.box(1350, 330, 300, 34, mix(PAPER, INK, .15), 17, INK, 4)
        p.box(1350, 330, max(34, 300 * clamp(k)), 34, AMBER, 17, INK, 4)
    if 2.3 < q < 3.05:
        p.text(960, 330, "12:00", 90)
    start = {16: 3.15, 17: 5.0, 18: 5.32, 19: 5.64}
    start.update({20 + i: 6.05 + i * .18 for i in range(5)})
    start.update({25 + i: 7.05 + i * .15 for i in range(6)})
    start.update({31: 8.2, 32: 8.6, 33: 9.05, 34: 9.45})
    for n, s in start.items():
        k = (q - s) / .32
        if 0 < k < 1:
            fly(p, k, 560, 1255, 520, n)
        elif k >= 1:
            f, i = ease((k - 1) / .8), n - 16
            p.ticket(1255 - (90 + i * 83 % 640) * f, 520 + (390 + i * 37 % 60) * f, n, .95, RED)
    if 10.2 < q < 11.05:
        p.text(960, 330, "≈ 4 giây", 90, RED)
    if q > 11.1:
        k = clamp((q - 11.1) / .35)
        if k < 1:
            fly(p, k, 560, 1255, 520, 35)
        else:
            p.tick(1255 - 690 * part(q, 11.5, 11.8), 600, 34)


def scene_grid(p, v, u, L):
    q, run = p.q, L.runs["direct"]
    lost = [n for n in range(1, 61) if not run["sent"][f"DT-{n:03}"][1]]
    k = p.stage(3, 8, 9)
    if k == 0:
        dim = .8 * part(q, 2.1, 2.5)
        grid(p, L, "direct", run["end"] * clamp(q / .85) + (.2 if q > .85 else 0),
             recolor=lambda n, s: mix(COLORS[s], PAPER, dim) if s == "ok" else COLORS[s])
        if q > 1.3:
            p.text(960, 985, f"{60 - len(lost)} vào bếp, {len(lost)} rơi", 58, RED)
    elif k == 1:
        p.kitchen(1500, 520, q > 3.5, p.t * .5)
        p.phone(330 - 700 * part(q, 7.45, 7.9), 520, "fail")
        for i, n in enumerate(lost):
            p.ticket(620 + i % 10 * 76, 860 + i // 10 * 78, n, .8, mix(RED, PAPER, .55 * part(q, 5.2, 5.8)))
        if q > 6.2:
            p.bubble(1240, 250, "?")
    elif k == 2:  # Nhật ký của bếp: sau đơn 15 là đơn 35.
        p.box(610, 220, 700, 700, WHITE, 18, INK, 6)
        for i, n in enumerate((12, 13, 14, 15, None, None, 35, 36, 37)):
            y = 262 + i * 77
            if n:
                p.tick(690, y, 22)
                p.text(770, y, n, 40, count=False)
                p.line([(830, y), (1080 + n * 37 % 130, y)], INK, 9)
            elif q > 8.3:
                for x in range(660, 1260, 40):
                    p.line([(x, y), (x + 18, y)], RED, 6)
    else:
        for x, value, name, at in ((620, len(lost), "lần một", 9), (1300, 18, "lần hai", 9.5)):
            if q > at:
                p.text(x, 520, value, 300, RED)
                p.text(x, 760, name, 56)


def scene_retry(p, v, u, L):
    q = p.q
    k = p.stage(5, 8, 13, 15)
    if k == 0:
        asleep = q > 3.4
        p.kitchen(1500, 570, False)
        p.phone(380, 560, "ok" if 1.2 < q < 3 and (q < 2 or p.t % 1 > .4) else None, asleep)
        if q > 4.1:  # Chuông reo, đầu kia không bắt máy.
            for i in range(3):
                r = (p.t * .6 + i / 3) % 1
                x = 540 + 660 * r
                p.d.arc([(x - 60) * S, 470 * S, (x + 20) * S, 650 * S], -60, 60, mix(INK, PAPER, r), 9 * S)
            p.tick(1230, 560, 40, False)
    elif k == 1:
        up = q > 7.55
        p.kitchen(1500, 570, up, p.t * .5)
        p.arrow(540, 1280, 690, up)
        if up:
            p.phone(380, 560, "ok" if q > 7.85 else None)
            if q < 7.85:
                fly(p, (q - 7.55) / .3, 560, 1250, 520, 16, AMBER)
            return
        p.phone(380, 560, "fail" if q > 5.4 else None)
        a = p.t * .5 % 1
        if a < .4:
            fly(p, a / .4, 560, 1250, 520, 16, AMBER)
        elif a < .7:
            fly(p, (a - .4) / .3, 1250, 560, 520, 16, RED, 20)
        else:
            p.ticket(560, 520, 16, 1, RED)
        p.clock(900, 300, 90, 4 * clamp((a - .7) / .3))
    elif k == 2:
        dead, f = q > 12.35, part(q, 12.4, 12.8)
        p.phone(330, 560, None, dead)
        if q < 9:
            p.ticket(960, 540, 16, 2, AMBER)
            p.text(1180, 540, "?", 150, RED, count=False)
        elif q < 11:
            count = 1 if q < 10 else 1 + int(19 * part(q, 10.05, 10.8))
            for j in range(count):
                p.ticket(640 + j % 5 * 100, 760 - j // 5 * 90, 16 + j, .95, AMBER)
            if q > 10.5:
                p.text(1450, 560, "20 đơn", 90)
        else:
            many = int(420 * part(q, 11.05, 11.9))
            for j in range(many):
                x, y = 560 + j % 30 * 42, 900 - j // 30 * 44
                p.box(x + (x - 960) * .5 * f, y + (1100 - y) * f, 36, 26, mix(AMBER, PAPER, f), 5, mix(INK, PAPER, .4 + .6 * f), 2)
            if q > 11.5 and f < .5:
                p.text(960, 230, "3.000 đơn", 90, RED if dead else INK)
    elif k == 3:
        on = 13.3 < q < 14.45
        shake = 14 * math.sin(p.t * 40) if 14 < q < 14.45 else 0
        p.kitchen(1400 + shake, 570, on, p.t * .5, 1.15)
        for j in range(60):
            g = part(q, 13.4 + j % 12 * .05, 13.75 + j % 12 * .05)
            x, y = 180 + j % 10 * 62, 330 + j // 10 * 90
            if g < 1:
                p.ticket(x + (1300 - x) * g, y + (600 - y) * g, None, .5, AMBER)
    else:
        p.phone(380, 560, "ok" if q > 17.3 else None)
        p.kitchen(1560, 570, not 17 < q, p.t * .5)
        p.slot(760, 330, 400, 470)
        if q < 17:
            p.ticket(960, 250 + 14 * math.sin(p.t * 3), 16, 1.1, AMBER)
        else:
            for i in range(4):
                g = part(q, 17.1 + i * .2, 17.4 + i * .2)
                if g > 0:
                    p.ticket(560 + 400 * g, 520 - 120 * g + 95 * i * g, None, .9, AMBER)
        if q > 18.1:
            p.text(1240, 330, "?", 170, RED, count=False)


DISH = [4, 6, 4, 5, 6, 4, 5, 4, 6, 5]


def scene_book(p, v, u, L):
    q = p.q
    k = p.stage(6, 14)
    if k == 0:
        shown = int(interp(q, (.2, 0), (.4, 1), (1.2, 1), (2, 4), (3.1, 4), (3.9, 7), (5, 7), (5.9, 9)))
        seen = interp(q, (2.2, 0), (2.9, 4), (4.1, 4), (4.9, 7), (5.2, 7), (6, 9))
        p.phone(300, 560, "ok" if shown else None)
        p.book(680, 220, 560, [DISH[i] if i < shown else None for i in range(9)], 0,
               [(seen, GREEN, None)] if q > 2 else [], shown - 1 if shown else None)
        p.kitchen(1630, 590, not 3.05 < q < 4.05, p.t * .5, .82)
    elif k == 1:  # Bảng trong cơ sở dữ liệu, cứ thêm người đọc là thêm cột.
        names = [("bếp", GREEN, 6.5), ("giao hàng", AMBER, 10.1), ("tích điểm", RED, 11.3)]
        f = part(q, 13.1, 13.8)
        shake = 6 * math.sin(p.t * 34) if 12.1 < q < 12.7 else 0
        p.box(300 + shake, 230, 430, 640, WHITE, 14, INK, 6)
        p.text(515 + shake, 278, "đơn", 40)
        for i in range(7):
            y = 360 + i * 74
            p.line([(312 + shake, y - 36), (718 + shake, y - 36)], mix(BLUE, WHITE, .7), 3)
            p.text(350 + shake, y, i + 1, 30, BLUE, count=False)
            p.bowl(440 + shake, y - 2, .34)
            p.line([(490 + shake, y), (490 + 36 * DISH[i] + shake, y)], INK, 9)
        for c, (name, color, at) in enumerate(names):
            g = part(q, at, at + .3)
            if not g:
                continue
            x, y = 750 + c * 300 + 900 * (1 - g) + shake, 230 + 1000 * f
            p.box(x, y, 280, 640, WHITE, 14, color, 7)
            p.text(x + 140, y + 48, name, 40, color)
            for i in range(7):
                if i < 5 - c * 2:
                    p.tick(x + 140, y + 130 + i * 74, 22)
                else:
                    p.box(x + 120, y + 112 + i * 74, 40, 40, None, 8, FADE, 4)
        if 8.2 < q < 10.05:  # Bên giao hàng tới, định dùng ké cột của bếp.
            p.person(1500, 560, AMBER)
            p.text(1500, 905, "giao hàng", 46, AMBER)
            if q > 9.2:
                p.arrow(1360, 1060, 600, False)
                p.tick(1210, 600, 46, False)
    else:
        shown = 3 + int(5 * part(q, 14.1, 14.8))
        p.book(560, 210, 640, [DISH[i] if i < shown else None for i in range(9)], 0,
               [(g * at_row, color, name) for at, at_row, color, name in
                ((15.15, 7.8, GREEN, "bếp"), (15.4, 5, AMBER, "giao hàng"), (15.65, 2.5, RED, "tích điểm"))
                if (g := part(q, at, at + .3))], shown - 1 if q < 15 else None)
        if q > 16.35:
            p.text(960, 960, "Kafka", 110, BLUE)


def scene_names(p, v, u, L):
    q = p.q
    k = p.stage(10, 14, 18)
    if k == 0:
        p.phone(300, 520, "ok" if q > 3.75 else None)
        p.kitchen(1610, 520, True, p.t * .5, .9)
        top = 520 + 900 * (1 - part(q, .1, .5))
        rows = 4 if q < 2.9 else 5
        p.kafka(960, top, h=560, w=480)
        for i in range(rows):
            cy = top - 140 + i * 82
            fresh = i == 4 and q < 4
            p.box(765, cy, 390, 58, mix(AMBER, WHITE, .5) if fresh else mix(BLUE, WHITE, .88), 8)
            p.text(800, cy + 29, i, 28, BLUE, count=False)
            p.bowl(866, cy + 26, .32)
            p.line([(910, cy + 29), (910 + 32 * DISH[i], cy + 29)], INK, 8)
        if q > .7:
            p.arrow(440, 700, 600)
        if q > 6:  # Bếp tự tới lấy: chiều đi là từ bếp hỏi sang.
            p.arrow(1410, 1220, 600)
        if 2.35 < q < 2.9:
            fly(p, (q - 2.35) / .55, 450, 740, 480, None, AMBER)
        if 3.25 < q < 3.8:
            p.tick(740 - 290 * ease((q - 3.25) / .55), 500, 34)
        if 6.4 < q < 6.95:
            fly(p, (q - 6.4) / .55, 1180, 1450, 480, None, AMBER)
        if 8.15 < q < 9:
            p.arrow(1220, 1410, 440, False)
            p.tick(1315, 440, 36, False)
        if q > 9.1:
            a = p.t * .6 % 1
            if a < .4:
                p.disc(1430 - 210 * ease(a / .4), 480, 16, GREEN)
            else:
                fly(p, (a - .4) / .6, 1200, 1450, 480, None, AMBER, 30)
        for x, y, name, at in ((960, 868, "broker", 1.6), (300, 780, "producer", 5.6), (1610, 780, "consumer", 7.35)):
            if q > at:
                p.text(x, y, name, 50, BLUE)
    elif k == 1:
        plain = part(q, 12.4, 12.8)
        for x, name, at in ((330, "mã đơn", 11.05), (760, "tên món", 11.4), (1190, "giờ ghi", 11.7)):
            p.box(x, 240, 400, 150, mix(WHITE, FADE, .5 * plain), 14, INK, 5)
            if q > at:
                p.text(x + 200, 315, name, 52, mix(INK, FADE, plain))
        shown = 1 + int(5 * part(q, 13.05, 13.8))
        p.book(660, 480, 600, [DISH[i] if i < shown else None for i in range(6)], 0, [], shown - 1)
    elif k == 2 and q < 15:
        p.tick(960, 430, 120)
        p.text(960, 700, "thành công?", 130)
    elif k == 2:
        p.line([(960, 230), (960, 930)], mix(PAPER, INK, .2), 4)
        if q > 15.05:
            p.kitchen(480, 500, True, p.t * .5, 1.1)
            p.text(480, 820, "bếp làm xong", 52, GREEN)
            if q > 15.5:
                p.tick(700, 330, 50)
        if q > 16.05:
            p.kafka(1440, 480, h=360)
            for i in range(3):
                p.box(1270, 400 + i * 80, 340, 56, mix(AMBER, WHITE, .5) if i == 2 else mix(BLUE, WHITE, .85), 8)
            p.text(1440, 820, "nằm trong sổ", 52, BLUE)
            if q > 16.5:
                p.tick(1680, 330, 50)
        if q > 17.1:
            p.bowl(1380, 910, .9, FADE)
            p.text(1520, 920, "?", 90, RED, count=False)
    else:
        p.kafka(700, 540)
        p.kitchen(1400, 560, q < 18.45, p.t * .5, 1.2)


def scene_live(p, v, u, L):
    """Phát lại lượt chạy thật qua Kafka; thời gian thí nghiệm bám theo câu đang đọc."""
    q = p.q
    first = v["from"] < 5
    if first:
        t = interp(q, (1, -.05), (2, .5), (2.9, 2.88), (4.1, 2.88), (4.5, 3.05), (7.1, 3.07), (7.5, 3.25), (8.1, 3.3), (8.5, 3.45),
                   (11, 3.6), (12.15, 3.9), (12.55, 4.9), (12.95, 5.95), (14.2, 6.1), (14.6, 6.81))
    else:
        t = interp(q, (.4, 6.81), (1, 6.9), (2, 7.1), (3, 7.45), (3.9, L.clear), (9, L.clear), (9.9, L.runs["kafka"]["end"] + .5))
        if p.stage(6, 9) == 1:  # Tính nhẩm: vào 5, làm 20, trả bớt 15.
            debt = interp(q, (8.1, 20), (8.6, 5), (8.85, 0))
            for y, count, color, label, at in ((330, 5, AMBER, "khách +5", 6.05), (520, 20, GREEN, "bếp −20", 6.5), (710, 15, BLUE, "bớt 15", 7.2)):
                if q > at:
                    p.text(420, y, label, 60, color, "rm")
                    for i in range(int(count * part(q, at, at + .3) + .001)):
                        p.box(480 + i * 62, y - 34, 50, 68, color, 8)
            if q > 8:
                p.text(420, 900, "nợ", 60, RED, "rm")
                for i in range(math.ceil(debt)):
                    p.box(480 + i * 62, 866, 50, 68, RED, 8)
                if debt == 0:
                    p.tick(520, 900, 40)
            return
    # Đơn 16 thật ra vào sổ chừng 30 ms trước khi bếp tắt hẳn; hình dừng ngay trước nó, bếp đã tối.
    on = L.kitchen_on("kafka", t) and not (first and 2.85 < q < 5)
    queue = L.queue(t)
    sent = sum(L.status("kafka", n, t) != "none" for n in range(1, 61))
    done = sum(L.status("kafka", n, t) == "ok" for n in range(1, 61))
    p.phone(250, 450, "ok" if sent else None)
    if first and 3 < q < 4:
        p.box(556, 221, 808, 458, None, 34, AMBER, 14)
    p.kafka(960, 450, w=760, h=410)
    p.kitchen(1650, 470, on, p.t * .5, .9)
    p.arrow(375, 560, 450)
    p.arrow(1470, 1360, 450, on)
    for i, n in enumerate(queue[:21]):
        p.ticket(655 + i % 7 * 102, 370 + i // 7 * 92, n, .8, AMBER)
    if not queue:
        p.text(960, 470, "không còn đơn chờ", 40, FADE)
    if first:
        for a, n in ((4.12, 16), (7.08, 17), (8.08, 18)):
            if a < q < a + .36:
                fly(p, (q - a) / .36, 380, 560, 380, n, AMBER, 30, .8)
        for a in (5.35, 7.55, 8.55):
            if a < q < a + .4:
                p.tick(560 - 180 * ease((q - a) / .4), 520, 30)
        if 9.1 < q < 11.05:
            p.bubble(430, 210, "?")
        if q > 15.1:
            p.bubble(1430, 210, "?" if q > 16 else "…")
    for y, label, value, color in ((790, "Khách gửi", sent, BLUE), (900, "Bếp làm", done, GREEN)):
        p.text(330, y, label, 38, INK, "rm")
        p.box(370, y - 28, 1320, 56, mix(PAPER, INK, .1), 14)
        if value:
            p.box(370, y - 28, max(30, 22 * value), 56, color, 14)
        p.text(1715, y, value, 44, color, "lm")
        if q > 10 and value == 60 and not first:
            p.tick(1830, y, 30)


def scene_offset(p, v, u, L):
    q = p.q
    k = p.stage(3, 10)
    if k == 0:  # Ba cách làm lại: từ đầu, từ cuối, đúng chỗ dở.
        spot = 1 if q < 1 else 35 if q < 2 else 16
        for n in range(1, 36):
            x, y = 330 + (n - 1) % 12 * 105, 330 + (n - 1) // 12 * 190
            bad = (q < 1 and q > .4 and n <= 15) or (1.4 < q < 2 and 16 <= n < 35)
            p.box(x, y, 90, 90, RED if bad else GREEN if n <= 15 else AMBER, 12)
            p.text(x + 45, y + 45, n, 32, WHITE, count=False)
            if n == spot:
                p.poly([(x + 45, y - 8), (x + 15, y - 48), (x + 75, y - 48)], INK)
                p.box(x - 6, y - 6, 102, 102, None, 16, INK, 7)
        if q % 1 > .45 or q > 2.4:
            p.tick(960, 920, 52, q > 2)
    elif k == 1:
        top = int(12 * part(q, 4.6, 5.05))
        mark = interp(q, (6.1, 13), (6.35, 14), (6.7, 14), (6.95, 15), (9.1, 15), (9.9, 18)) - top
        if q > 7.1:  # Dải đánh dấu do Kafka giữ.
            p.box(370, 190, 960, 690, mix(BLUE, WHITE, .75), 30, BLUE, 7)
            p.text(850, 930, "Kafka", 60, BLUE)
        p.book(420, 250, 660, [DISH[(top + i) % 10] for i in range(8)], top, [(mark, GREEN, "bếp")] if q > 5.6 else [],
               3 if 5.4 < q < 6 or 9 < q < 9.3 else None)
        p.kitchen(1580, 560, not 7.45 < q < 8.1, p.t * .5, .9)
        if q > 3.6:
            p.text(468, 222, "offset", 46, BLUE)
        if 5.4 < q < 6.05:
            p.ticket(280, 503, 16, 1.2, AMBER)
        if 8.35 < q < 9.05:
            p.bubble(1360, 240, "?")
    else:
        p.line([(960, 230), (960, 930)], mix(PAPER, INK, .2), 4)
        p.kitchen(480, 500, q < 10.6, p.t * .5, 1.1)
        p.ticket(480, 850, 15, 1.2, GREEN if q > 10.4 else AMBER)
        if q > 10.4:
            p.tick(610, 850, 36)
        if q > 11:
            p.kitchen(1440, 500, q < 11.3, p.t * .5, 1.1)
            p.ticket(1300, 850, 16, 1.2, AMBER)
            if q > 11.5:
                p.ticket(1340, 880, 16, 1.2, RED)
                p.text(1320, 970, "hai lần?", 42, RED)
            if q > 11.72:
                p.slot(1530, 800, 142, 100)
                p.text(1600, 970, "bỏ sót?", 42, RED)


def scene_wait(p, v, u, L):
    q, run = p.q, L.runs["kafka"]
    wait = run["done"]["DT-016"] - run["sent"]["DT-016"][0]
    k = p.stage(2, 5, 10, 13)
    if k == 0:
        s = wait * part(q, .9, 1.6)
        p.ticket(430, 500, 16, 2.6, AMBER if q < 1.6 else GREEN)
        p.clock(960, 500, 190, s)
        p.text(960, 780, f"{s:.1f} giây".replace(".", ","), 66)
        p.kitchen(1500, 520, q > 1.55, p.t * .5)
    elif k == 1:
        p.text(300, 370, "gọi thẳng", 52)
        p.ticket(660, 370, 16, 1.5, RED if q > 2.5 else AMBER)
        if q > 2.5:
            p.tick(1560, 370, 60, False)
            p.arrow(800, 1440, 370, False)
        if q > 3.05:
            p.text(300, 740, "qua Kafka", 52)
            p.ticket(660, 740, 16, 1.5, GREEN if q > 4.5 else AMBER)
            p.clock(1080, 740, 130, wait * part(q, 3.3, 4.4))
        if q > 4.5:
            p.tick(1560, 740, 60)
    elif k == 2:
        p.phone(380, 560, None, True) if q > 7.3 else p.phone(380, 560, "ok")
        p.kitchen(1500, 570, True, p.t * .5)
        p.ticket(1160, 420, 16, 1.2, AMBER)
        if q > 6.4:
            p.bowl(1160, 560, .9, FADE)
            p.tick(1230, 610, 34, False)
        if q > 8.3:  # Phải tự nghĩ cách nhắn lại.
            x = 1280 - 740 * ease(p.t * .4 % 1)
            p.box(x - 65, 790, 130, 86, WHITE, 8, INK, 5)
            p.line([(x - 62, 794), (x, 840), (x + 62, 794)], INK, 5)
    elif k == 3:
        waiting = int(interp(q, (10.1, 9), (10.8, 0), (11.1, 0), (12, 21)))
        p.phone(250, 560, "ok")
        p.kafka(960, 560, w=760, h=410)
        p.kitchen(1650, 580, True, p.t * .5, .9)
        p.arrow(375, 560, 560)
        p.arrow(1470, 1360, 560)
        for i in range(waiting):
            p.ticket(655 + i % 7 * 102, 480 + i // 7 * 92, None, .8, RED if waiting > 14 else AMBER)
        a = p.t * (3 if q > 11 else 1) % 1
        fly(p, a, 390, 560, 460, None, AMBER, 20, .6)
    else:
        p.disc(960, 480, 230, WHITE, INK, 14)
        p.line([(960, 480), (960 + 110 * math.cos(math.radians(-30)), 480 + 110 * math.sin(math.radians(-30)))], INK, 18)
        p.line([(960, 480), (960, 310)], RED, 12)
        p.text(960, 800, "14:00", 80)
        if q > 14.1:
            p.person(420, 620, BLUE)
            p.bubble(560, 300, "?")


def scene_replay(p, v, u, L):
    """Tình huống giả định: đếm nhầm bún chả thành phở, xóa số rồi đọc lại."""
    q = p.q
    right = sorted(L.dishes.items(), key=lambda x: -x[1])
    wrong = dict(right)
    wrong["Phở bò"] += wrong["Bún chả"]
    wrong["Bún chả"] = 0
    wrong = [(name, wrong[name]) for name, _ in right]
    k = p.stage(2, 3, 6)
    if k == 0:
        bars(p, 1, wrong, .52)
        if q > 1.6:
            p.tick(1190, 400, 50, False)
    elif k == 1:  # Gọi thẳng, không ai lưu lại.
        p.phone(380, 560, "ok")
        p.kitchen(1560, 570, True, p.t * .5)
        p.arrow(540, 1330, 690)
        p.slot(790, 330, 340, 260)
        if q > 2.5:
            p.text(960, 460, "?", 170, RED, count=False)
    elif k == 2:
        if q < 3.5:
            bars(p, 1, wrong, .52, [1 - part(q, 3.2, 3.45)] * 4)
        else:
            bars(p, 1 - part(q, 3.5, 3.65) if q < 3.7 else part(q, 3.7, 4), right, .52, [part(q, 3.72, 4)] * 4)
        if q > 4.3:
            p.tick(1650, 330, 46)
    else:
        p.phone(270, 560, "ok")
        p.book(560, 215, 640, [DISH[i] for i in range(9)], 0, [(9.3, GREEN, "bếp"), (8.5, BLUE, "thống kê")] + [
            (row * g, color, name) for at, row, color, name in ((6.3, 5.5, AMBER, "giao hàng"), (6.6, 3, RED, "tích điểm")) if (g := part(q, at, at + .35))])


def scene_readers(p, v, u, L):
    q = p.q
    if p.stage(7) == 0:
        read = interp(q, (1.1, 0), (1.95, 9.75), (5.3, 9.75), (5.7, 0), (6.1, 0), (6.8, 9.75))
        p.app(230, 480, 1.1)
        p.book(520, 215, 700, [DISH[i] for i in range(10)], 0,
               [(10.45, GREEN, "bếp")] + ([(read, BLUE, "thống kê")] if q > .6 else []))
        p.kitchen(1700, 470, True, p.t * .5, .7)
        if 2.3 < q < 4.05:
            p.bubble(1510, 215, "?")
        if q > 4.5:
            p.text(870, 985, "consumer group", 56, BLUE)
    else:
        old = q > 9.35
        shown = 5 + int(3 * part(q, 8.55, 8.95))
        row = 8 * part(q, 9.45, 9.9) if old else 5 + 3 * part(q, 8.65, 8.98)
        p.book(660, 225, 640, [DISH[i] if i < shown else None for i in range(9)], 0,
               [(row, RED, "tên mới")] if q > 8.2 else [], None, 0 if old or q < 8.2 else 5)
        blank = q > 10
        p.app(300, 520, 1.5, 0 if blank or not old else part(q, 9.45, 9.9))
        if blank:
            p.text(300, 510, "?", 170, RED, count=False)
        elif old:
            p.text(300, 800, "từ đầu", 52, GREEN)


def scene_pipe(p, v, u, L):
    q = p.q
    k = p.stage(3, 9)
    if k == 0:
        p.box(420, 400, 860, 170, mix(BLUE, WHITE, .75), 80, INK, 8)
        for i in range(12):
            g = (q - .1 - i * .05) / .3
            if 0 < g < 1:
                p.ticket(330 + 1100 * g, 485 + 330 * max(0, g - .85) ** 2 * 40, None, .9, AMBER)
        if q > 1:
            p.kitchen(1660, 470, True, p.t * .5, .8)
            p.app(850, 790, 1.2, 0 if q < 2 else part(q, 2.1, 2.6))
            if q < 2:
                p.tick(1010, 700, 40, False)
        if q > 2.5:
            p.text(1260, 790, "60 đơn?", 80, RED)
    elif k == 1:
        p.book(560 - 260 * part(q, 8, 8.3), 230, 600, [DISH[i] for i in range(8)], 0, [(8 * part(q, 4.1, 5.8), GREEN, None)] if q > 4 else [])
        x = 860 - 260 * part(q, 8, 8.3)
        if q > 6.4:
            p.text(x, 870, "đơn trưa", 60)
        if q > 7.5:
            p.text(x, 960, "topic", 60, BLUE)
        if q > 8.35:
            p.book(1130, 230, 560, [DISH[9 - i] for i in range(8)], 0)
            p.text(1410, 870, "thanh toán", 60)
            p.text(1410, 960, "topic", 60, BLUE)
    else:  # Quá hạn bảy ngày thì dọn.
        gone = 3 * part(q, 10.5, 10.95)
        for d in range(10):
            x = 160 + d * 165
            f = clamp(gone - d)
            p.box(x, 400 + 300 * f, 145, 190, mix(WHITE, PAPER, f), 16, mix(BLUE if d < 9 else GREEN, PAPER, f), 6)
            for r in range(3):
                p.line([(x + 28, 450 + r * 45 + 300 * f), (x + 116, 450 + r * 45 + 300 * f)], mix(INK, PAPER, f), 6)
        if q > 10.35:
            p.line([(655, 650), (655, 680), (1790, 680), (1790, 650)], BLUE, 7)
            p.text(1222, 740, "7 ngày", 70, BLUE)
        if q > 11.2:
            p.text(330, 850, "tháng trước", 56, RED)
            p.tick(330, 940, 36, False)
        if q > 12.15:
            p.box(1636, 391, 163, 208, None, 22, GREEN, 10)
            p.text(1600, 850, "2 tiếng trước", 56, GREEN)
            p.tick(1600, 940, 36)


def scene_kafka_down(p, v, u, L):
    q = p.q
    k = p.stage(3, 7, 10, 11)
    if k == 0:
        p.kafka(760, 540, q < 2.4)
        p.kitchen(1430, 560, q < 1.2, p.t * .5, 1.1)
        for i in range(int(6 * part(q, 1.3, 1.9))) if q < 2.4 else ():
            p.ticket(650 + i % 3 * 110, 500 + i // 3 * 100, None, .8, AMBER)
        if q < 1 or q > 2.5:
            p.text(300, 560, "?", 260 if q > 2.5 else 200, RED, count=False)
    elif k == 1:
        dead, go, fall = q > 4.25, part(q, 4.5, 4.9), part(q, 5.1, 5.5)
        p.phone(330, 520, "fail" if q > 5.25 else None)
        p.kafka(1010, 520, not dead)
        p.kitchen(1610, 540, True, p.t * .5, .9)
        p.arrow(480, 790, 640, not dead)
        if q > 4.4:
            p.ticket(500 + 250 * go - 60 * fall, 480 + 440 * fall, None, 1, RED if fall else WHITE)
    elif k == 2:  # Trước: mọi ứng dụng phải cùng chạy. Giờ: một chỗ phải luôn mở.
        p.phone(330, 460)
        p.kitchen(1600, 330, not 8.25 < q, p.t * .5, .7)
        p.app(1600, 740, 1.2, 1 if q < 8.35 else 0)
        p.kafka(960, 540)
        for x, y in ((445, 500), (1470, 380), (1470, 720)):
            p.line([(x, y), (740 if x < 900 else 1180, 540)], INK, 7)
        if q > 8.5:
            p.box(728, 318, 464, 444, None, 44, AMBER, 14)
        if q > 9.3:
            p.tick(1170, 340, 56)
    elif k == 3:
        dead = q > 10.6
        for i, x in enumerate((420, 960, 1500)):
            on = not (i == 0 and dead)
            p.kafka(x, 540, on, 400, 400, "Kafka" if i == 1 else "")
            for r in range(int(4 * part(q, 10 + i * .05, 10.35))):
                p.box(x - 160, 450 + r * 66, 320, 44, mix(BLUE, WHITE, .85) if on else NIGHT, 8)
        lead = 960 if dead else 420  # Các bản sao chép từ máy đang giữ bản chính.
        for x in (960, 1500):
            if x != lead:
                p.line([(lead, 345), (lead, 265), (x, 265), (x, 305)], INK, 7)
                p.poly([(x, 336), (x - 18, 304), (x + 18, 304)], INK)
        p.text(lead, 800, "bản chính", 40, BLUE)
    else:
        dead = q > 11.4
        p.phone(330, 520, "fail" if dead else "ok")
        p.kafka(960, 520, not dead)
        p.kitchen(1590, 540, True, p.t * .5, .9)
        p.arrow(480, 740, 640, not dead)
        p.arrow(1400, 1190, 640, not dead)


def scene_choose(p, v, u, L):
    q = p.q
    k = p.stage(5, 7, 9, 10)
    if k == 0:
        p.phone(300, 480, "ok" if 1.7 < q < 2 or q > 4.4 else None, 2.6 < q < 3)
        if q < 1:
            p.kafka(1100, 500)
            p.arrow(450, 860, 500)
            if q > .6:
                p.tick(660, 500, 70, False)
        elif 2 < q < 3.05:
            p.kafka(960, 480)
            p.ticket(960, 500, "?", 1.2, AMBER)
            p.clock(1450, 480, 150, 4 * part(q, 2, 3))
        else:
            p.kitchen(1500, 500, True, p.t * .5)
            p.arrow(450, 1280, 600)
            if q < 2:
                p.text(870, 360, "Còn phở không?", 56)
                if q > 1.6:
                    p.tick(1250 - 780 * part(q, 1.6, 1.85), 500, 40)
        if q > 3.05:
            for x, name, at in ((620, "mật khẩu", 3.15), (1050, "giá", 3.6)):
                if q > at:
                    p.box(x - 170, 730, 340, 120, WHITE, 20, INK, 5)
                    p.text(x, 790, name, 52)
        if q > 4.45:
            p.text(870, 420, "gọi thẳng", 80, GREEN)
    elif k == 1:
        p.phone(300, 540, "ok")
        p.arrow(440, 620, 540)
        p.box(650, 270, 400, 560, WHITE, 14, INK, 6)
        p.box(1070, 270, 180, 560, WHITE, 14, GREEN, 6)
        for i in range(6):
            y = 330 + i * 88
            p.bowl(730, y - 2, .4)
            p.line([(790, y), (790 + 36 * DISH[i], y)], INK, 9)
            if i < 6 * part(q, 5.3, 5.9):
                p.tick(1160, y, 24)
        p.kitchen(1580, 560, True, p.t * .5, .95)
        if q > 6.1:
            p.tick(950, 930, 52)
    elif k == 2:
        x = 960 - 480 * part(q, 7.7, 8.1)
        p.kafka(x, 540, w=460, h=440)
        for r in range(4):
            p.box(x - 190, 440 + r * 72, 380, 50, mix(BLUE, WHITE, .85), 8)
        if q > 8.2:
            p.person(1000, 480, GREEN)
        if q > 8.45:
            for i in range(3):
                y = 660 - i * 70
                p.box(1230, y, 220, 60, NIGHT, 14, INK, 5)
                p.disc(1410, y + 30, 9, GREEN)
        if q > 8.7:
            p.disc(1680, 540, 110, AMBER)
            p.disc(1730, 500, 100, PAPER)
    elif k == 3:
        for y, name, at in ((340, "không được mất", 9.08), (540, "trễ cũng được", 9.4), (740, "nhiều bên đọc", 9.7)):
            if q > at:
                p.tick(620, y, 50)
                p.text(730, y, name, 80, INK, "lm")
    else:
        p.kafka(560, 540)
        p.line([(780, 540), (1130, 360)], INK, 7)
        p.kitchen(1320, 380, True, p.t * .5, .7)
        gone = part(q, 11.3, 11.7)
        for y in (640, 860):
            p.line([(780, 540), (1220, y)], mix(FADE, PAPER, gone), 5)
            p.text(1320, y, "?", 170, mix(RED, PAPER, gone), count=False)
        if gone == 1:
            p.tick(1320, 750, 50, False)


def scene_finale(p, v, u, L):
    q = p.q
    k = p.stage(2, 6, 9, 10)
    if k == 0:
        p.person(560, 560, BLUE)
        p.person(1360, 560, GREEN)
        p.box(790, 720, 340, 40, WOOD, 12, INK, 5)
        p.box(915, 640, 90, 80, WHITE, 14, INK, 5)
        p.steam(960, 625, p.t * .5)
        if q > 1.1:
            p.bubble(1430, 270, "?")
    elif k == 1:
        shown = 5 + int(4 * part(q, 3.05, 3.4))
        ribbons = []
        if q > 3.55:
            ribbons.append((8.8, GREEN, "bếp"))
        if q > 3.7:
            ribbons.append((interp(q, (4, 0), (5.35, 0), (5.9, 7.9)), BLUE, "thống kê"))
        p.book(640, 220, 640, [DISH[i] if i < shown else None for i in range(9)], 0, ribbons, shown - 1 if 3 < q < 3.45 else None)
        if q > 2.4:
            p.text(960, 960, "sổ chung", 70, BLUE)
        if q > 4.1:
            p.app(320, 540, 1.5, part(q, 5.4, 5.9))
            if q < 5:
                p.text(320, 530, "?", 170, RED, count=False)
    elif k == 2:
        fails = [n for n in range(1, 61) if L.status("direct", n, 99) == "fail"]

        def recolor(n, state):
            if n not in fails:
                return mix(GREEN, PAPER, .45)
            i = fails.index(n) / len(fails)
            return mix(mix(RED, AMBER, part(q, 7.4 + i * .5, 7.55 + i * .5)), GREEN, part(q, 8.4 + i * .4, 8.55 + i * .4))
        grid(p, L, "direct", 99, recolor=recolor)
    elif k == 3:
        on = int(p.t * .7) % 2 == 0
        p.kitchen(960, 480, on, p.t * .5, 1.3)
        p.text(960, 880, "Hướng dẫn ở phần mô tả", 70, BLUE)
    else:
        many = q > 12.1
        p.book(260, 220, 520, [DISH[i] for i in range(9)], 0)
        p.text(520, 950, "60.000 đơn" if many else "60 đơn", 70)
        for i, y in enumerate((540, 310, 770)):
            g = 1 if i == 0 else part(q, 12.4 + i * .12, 12.6 + i * .12)
            if g:
                p.kitchen(1560 + 700 * (1 - g), y + 10, True, p.t * .5 + i, .62)
                if q > 13:
                    p.line([(1130, 540), (1400, y)], RED if q > 13.3 else INK, 6)
        if q > 13:
            p.bowl(1060, 530, 1.2)
        if q > 13.45:
            p.text(1060, 350, "?", 170, RED, count=False)


SCENES = {name[6:]: f for name, f in list(globals().items()) if name.startswith("scene_")}


# Khung đại diện khi story không chỉ định.
COVER = {"stats": .4, "call": .28}


def draw(scene, u, lunch, q=None, t=None):
    """u: tiến độ cảnh; q: vị trí theo câu đọc (3.5 = giữa câu thứ tư); t: giây trong cảnh."""
    p = Page()
    p.q = clamp(u) * len(scene["beats"]) if q is None else q
    p.t = clamp(u) * scene["duration"] if t is None else t
    SCENES[scene["visual"]["layout"]](p, scene["visual"], clamp(u), lunch)
    if p.cuts:
        p.dip(p.q, p.cuts)
    title = scene["visual"].get("short_title")
    if title:
        p.text(960, 108, title, 72)
    return p.finish()
