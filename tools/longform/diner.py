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

    def box(self, x, y, w, h, fill=None, r=18, line=None, width=0):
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
            self.text(x, y - 2 * s, n, round(40 * s), WHITE if color in (GREEN, RED, BLUE, NIGHT) else INK, count=False)

    def phone(self, x, y, state=None):
        self.box(x - 105, y - 190, 210, 380, INK, 34)
        self.box(x - 90, y - 160, 180, 316, WHITE, 16)
        self.bowl(x, y - 60, .95)
        color = {None: AMBER, "ok": GREEN, "fail": RED}[state]
        self.box(x - 66, y + 62, 132, 56, color, 28)
        if state:
            self.tick(x, y + 90, 22, state == "ok")
        else:
            self.poly([(x - 10, y + 76), (x - 10, y + 104), (x + 15, y + 90)], WHITE)

    def kitchen(self, x, y, on=True, t=0.0, s=1.0):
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
            self.steam(x, y + 4 * s, t)
        else:
            self.line([(x - 30, y - 38), (x + 30, y - 38), (x - 30, y + 2), (x + 30, y + 2)], mix(PAPER, NIGHT, .3), 6)

    def kafka(self, x, y, on=True, w=420, h=400, label="Kafka"):
        self.box(x - w / 2 + 9, y - h / 2 + 12, w, h, mix(PAPER, INK, .25), 26)
        self.box(x - w / 2, y - h / 2, w, h, WHITE if on else mix(NIGHT, INK, .3), 26, INK, 7)
        self.box(x - w / 2, y - h / 2, w, 74, BLUE if on else NIGHT, 26, INK, 7)
        self.text(x, y - h / 2 + 37, label, 40, WHITE)

    def arrow(self, a, b, y, on=True):
        color = INK if on else FADE
        if on:
            self.line([(a, y), (b - 20, y)], color, 7)
        else:
            for x in range(int(a), int(b) - 30, 38):
                self.line([(x, y), (x + 16, y)], color, 6)
        self.poly([(b, y), (b - 30, y - 19), (b - 30, y + 19)], color)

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
        return self.im.resize((1920, 1080), Image.LANCZOS)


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


def scene_grid(p, v, u, L):
    mode = v.get("mode", "direct")
    run = L.runs[mode]
    t = run["end"] * clamp(u / .82) if v.get("play", True) else run["end"] + 1
    grid(p, L, mode, t + (.2 if u > .82 else 0))
    done = sum(L.status(mode, n, t) == "fail" for n in range(1, 61))
    if u > .82 and done:
        p.text(960, 985, f"{60 - done} vào bếp, {done} rơi", 58, RED)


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


def scene_crash(p, v, u, L):
    dead = u > .12
    p.kitchen(1500, 570, not dead, p.t * .5)
    p.phone(380, 560, "fail" if u > .3 else None)
    p.arrow(540, 1280, 690, not dead)
    shown = clamp((u - .15) / .75) * 9
    for i in range(int(shown) + 1):
        k = clamp(shown - i)
        if u <= .12:
            break
        if k < .5:
            fly(p, k * 2, 560, 1255, 520, 16 + i)
        else:
            f = ease((k - .5) * 2)
            x = 1255 - (90 + (i * 83) % 520) * f
            p.ticket(x, 520 + (400 + (i * 37) % 60) * f, 16 + i, .95, RED)


def scene_retry(p, v, u, L):
    down = u > .8
    p.kitchen(1560, 570, False)
    pile = int(2 + 17 * clamp(u / .72))
    if not down:
        p.phone(330, 560, "fail")
        for j in range(pile):
            p.ticket(620 + j % 4 * 74, 760 - j // 4 * 62 - j % 4 * 6, 16 + j, .8, AMBER)
        k = u * 9 % 1
        a = 960 + 360 * (ease(k * 2) if k < .5 else 1 - ease(k * 2 - 1))
        p.ticket(a, 520, None, .8, AMBER if k < .5 else RED)
        p.arrow(930, 1340, 690, False)
    else:
        f = part(u, .8, .95)
        p.box(225, 370, 210, 380, mix(NIGHT, INK, .4), 34)
        p.text(330, 560, "?", 110, FADE)
        for j in range(19):
            x, y = 620 + j % 4 * 74, 760 - j // 4 * 62
            p.ticket(x + (j - 9) * 26 * f, y + (980 - y) * f, None, .8, mix(AMBER, PAPER, .8 * f), mix(INK, PAPER, .7 * f))


DISH = [4, 6, 4, 5, 6, 4, 5, 4, 6, 5]


def scene_book(p, v, u, L):
    p.phone(300, 560, "ok" if u > .15 else None)
    shown = 1 + int(clamp(u / .7) * 7)
    rows = [DISH[i] if i < shown else None for i in range(9)]
    seen = 3 * part(u, .2, .4) + 5 * part(u, .72, 1)  # bếp tắt thì dải đánh dấu đứng yên
    p.book(680, 220, 560, rows, 0, [(seen, GREEN, None)] if u > .2 else [], shown - 1 if shown <= 8 else None)
    p.kitchen(1630, 590, not .4 < u < .7, p.t * .5, .82)


def scene_names(p, v, u, L):
    p.phone(300, 520, "ok")
    p.kitchen(1610, 520, True, p.t * .5, .9)
    p.arrow(440, 700, 540)
    p.arrow(1220, 1410, 540)
    p.kafka(960, 520, h=560, w=480)
    for i in range(5):
        cy = 380 + i * 82
        p.box(765, cy, 390, 58, mix(BLUE, WHITE, .88), 8)
        p.text(800, cy + 29, i, 28, BLUE, count=False)
        p.bowl(866, cy + 26, .32)
        p.line([(910, cy + 29), (910 + 32 * DISH[i], cy + 29)], INK, 8)
    names = [(300, 780, "producer", .1), (1610, 780, "consumer", .3), (960, 868, "broker", .5)]
    for x, y, name, at in names:
        if u > at:
            p.text(x, y, name, 50, BLUE)


def scene_live(p, v, u, L):
    """Phát lại đúng lượt chạy qua Kafka trong khoảng thời gian v['from']..v['to']."""
    t = v["from"] + (v["to"] - v["from"]) * u
    on = L.kitchen_on("kafka", t)
    q = L.queue(t)
    sent = sum(L.status("kafka", n, t) != "none" for n in range(1, 61))
    done = sum(L.status("kafka", n, t) == "ok" for n in range(1, 61))
    p.phone(250, 450, "ok")
    p.kafka(960, 450, w=760, h=410)
    p.kitchen(1650, 470, on, p.t * .5, .9)
    p.arrow(375, 560, 450)
    p.arrow(1360, 1470, 450, on)
    for i, n in enumerate(q[:21]):
        p.ticket(655 + i % 7 * 102, 370 + i // 7 * 92, n, .8, AMBER)
    if not q:
        p.text(960, 470, "không còn đơn chờ", 40, FADE)
    for y, label, value, color in ((790, "Khách gửi", sent, BLUE), (900, "Bếp làm", done, GREEN)):
        p.text(330, y, label, 38, INK, "rm")
        p.box(370, y - 28, 1320, 56, mix(PAPER, INK, .1), 14)
        if value:
            p.box(370, y - 28, max(30, 22 * value), 56, color, 14)
        p.text(1715, y, value, 44, color, "lm")


def scene_wait(p, v, u, L):
    order = L.runs["kafka"]
    wait = order["done"]["DT-016"] - order["sent"]["DT-016"][0]
    s = wait * part(u, .1, .6)
    p.ticket(430, 500, 16, 2.6, AMBER if u < .6 else GREEN)
    p.clock(960, 500, 190, s)
    p.text(960, 780, f"{s:.1f} giây".replace(".", ","), 66)
    p.kitchen(1500, 520, u > .55, p.t * .5)
    if u > .7:
        p.text(430, 780, "đã nhận", 46, BLUE)
        p.text(1500, 780, "đã làm", 46, GREEN)


def scene_offset(p, v, u, L):
    top = 12
    rows = [DISH[(top + i) % 10] for i in range(8)]
    mark = 2 + (1 if u > .15 else 0) + 3 * part(u, .7, 1)
    p.book(420, 250, 660, rows, top, [(mark, GREEN, "bếp")])
    p.kitchen(1580, 560, not .25 < u < .6, p.t * .5, .9)
    if u > .1:
        p.text(468, 205, "offset", 46, BLUE)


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


def scene_replay(p, v, u, L):
    """Tình huống giả định: đếm nhầm bún chả thành phở, xóa số rồi đọc lại."""
    right = sorted(L.dishes.items(), key=lambda x: -x[1])
    if u < .45:
        wrong = dict(right)
        wrong["Phở bò"] += wrong["Bún chả"]
        wrong["Bún chả"] = 0
        bars(p, 1, [(name, wrong[name]) for name, _ in right], .52)
        p.tick(1650, 300, 40, False)
    else:
        bars(p, 1 - part(u, .45, .55) if u < .55 else part(u, .6, .9), right, .52)
        if u > .9:
            p.tick(1650, 300, 40)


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


def scene_readers(p, v, u, L):
    ribbons = [(10.45, GREEN, "bếp")]
    if u > .15:
        ribbons.append((9.75 * part(u, .2, .55), BLUE, "thống kê"))
    if u > .65:
        ribbons.append((5 * part(u, .65, .9), AMBER, "giao hàng"))
    if u > .78:
        ribbons.append((3 * part(u, .78, 1), RED, "tích điểm"))
    p.book(520, 215, 700, [DISH[i] for i in range(10)], 0, ribbons)


def scene_pipe(p, v, u, L):
    p.box(140, 430, 640, 130, mix(BLUE, WHITE, .75), 60, INK, 7)
    k = u * 4 % 1
    drop = clamp((k - .7) / .3)
    x = 205 + 600 * ease(k / .7) + 60 * drop
    p.ticket(x, 495 + 380 * drop ** 2, None, .8, mix(AMBER, PAPER, drop), mix(INK, PAPER, drop))
    p.text(460, 700, "đọc là hết", 46, RED)
    faded = int(3 * part(u, .65, .95))
    p.book(1060, 230, 560, [DISH[i] for i in range(8)], 0, [(8 * part(u, .1, .55), GREEN, None)], None, faded)
    p.text(1340, 850, "đọc xong vẫn còn", 46, GREEN)
    if u > .55:
        p.text(1340, 930, "topic: đơn trưa", 46, BLUE)


def scene_kafka_down(p, v, u, L):
    if u < .5:
        dead = u > .08
        p.phone(330, 520, "fail" if u > .25 else None)
        p.kafka(1010, 520, not dead)
        p.kitchen(1610, 540, True, p.t * .5, .9)
        p.arrow(480, 790, 640, not dead)
        k = part(u, .12, .24)
        f = part(u, .24, .4)
        if dead:
            p.ticket(500 + 250 * k - 60 * f, 480 + 440 * f, None, 1, RED if f else WHITE)
    else:
        for i, x in enumerate((420, 960, 1500)):
            p.kafka(x, 520, not (i == 0 and u > .75), 400, 400, "Kafka" if i == 1 else "")
            for r in range(4):
                p.box(x - 160, 430 + r * 66, 320, 44, mix(BLUE, WHITE, .85) if not (i == 0 and u > .75) else NIGHT, 8)
        lead = 420 if u <= .75 else 960  # các bản sao chép từ máy đang giữ bản chính
        for x in (960, 1500):
            if x != lead:
                p.line([(lead, 330), (lead, 260), (x, 260), (x, 285)], INK, 7)
                p.poly([(x, 316), (x - 18, 284), (x + 18, 284)], INK)
        p.text(lead, 780, "bản chính", 40, BLUE)


def scene_choose(p, v, u, L):
    p.line([(960, 230), (960, 900)], mix(PAPER, INK, .2), 4)
    p.phone(240, 540, "ok" if u > .25 else None)
    p.arrow(385, 600, 540)
    p.kitchen(760, 560, True, p.t * .5, .7)
    p.text(490, 860, "Còn phở không?", 44)
    if u > .4:
        p.ticket(1080, 540, 1, 1.1)
        p.kafka(1330, 540, w=230, h=240)
        for i, (name, color) in enumerate((("bếp", GREEN), ("giao hàng", AMBER), ("tích điểm", RED))):
            if u > .5 + i * .12:
                y = 360 + i * 180
                p.line([(1450, 540), (1590, y)], INK, 6)
                p.disc(1610, y, 26, color)
                p.text(1650, y, name, 34, INK, "lm")


def scene_finale(p, v, u, L):
    fails = [n for n in range(1, 61) if L.status("direct", n, 99) == "fail"]

    def recolor(n, state):
        if n not in fails:
            return GREEN
        i = fails.index(n) / len(fails)
        a, b = part(u, .1 + i * .3, .2 + i * .3), part(u, .5 + i * .3, .58 + i * .3)
        return mix(mix(RED, AMBER, a), GREEN, b)
    grid(p, L, "direct", 99, recolor=recolor)


SCENES = {name[6:]: f for name, f in list(globals().items()) if name.startswith("scene_")}


# Khung đại diện khi story không chỉ định.
COVER = {"stats": .4, "call": .28}


def draw(scene, u, lunch, q=None, t=None):
    """u: tiến độ cảnh; q: vị trí theo câu đọc (3.5 = giữa câu thứ tư); t: giây trong cảnh."""
    p = Page()
    p.q = clamp(u) * len(scene["beats"]) if q is None else q
    p.t = clamp(u) * scene["duration"] if t is None else t
    SCENES[scene["visual"]["layout"]](p, scene["visual"], clamp(u), lunch)
    title = scene["visual"].get("short_title")
    if title:
        p.text(960, 108, title, 72)
    return p.finish()
