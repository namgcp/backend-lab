"""Hình bài 02: một buổi trưa, một quyển hay ba quyển. Dùng bộ nét của diner.py.

Đơn chờ, đơn xong, số quyển, số dòng đều đọc từ party.json (lượt chạy thật); cảnh giả định thì không gắn mã đơn thật.
"""
import math
import re

import diner
from diner import (AMBER, BLUE, DISH, FADE, GREEN, INK, NIGHT, PAPER, RED, WHITE, WOOD, clamp, ease, fly, interp, mix, part)

BOOK = (BLUE, "#8A5FB0", "#23808F")  # Màu cố định của quyển 0, 1, 2.
ONE, SAME, THREE = "mot-bep", "ba-bep-mot-quyen", "ba-bep-ba-quyen"
TOTAL = 240


class Party:
    """Ba buổi trưa, tính bằng giây từ đơn đầu tiên của mỗi buổi."""

    def __init__(self, events):
        self.runs = {}
        for topic in (ONE, SAME, THREE):
            sent = [e for e in events if e["who"] == f"khach/{topic}" and e["event"] == "SENT"]
            zero = sent[0]["ms"]
            sec = lambda e: (e["ms"] - zero) / 1000
            run = self.runs[topic] = dict(sent={}, done={}, cook={}, place={}, at={})
            for e in sent:
                n = int(e["id"][3:])
                k, row = map(int, re.search(r"partition=(\d+) offset=(\d+)", e["value"]).groups())
                run["sent"][n], run["place"][n], run["at"][k, row] = sec(e), (k, row), n
            for e in events:
                if e["who"].startswith(f"bep/{topic}/") and e["event"] == "COOKED":
                    n = int(e["id"][3:])
                    run["done"][n], run["cook"][n] = sec(e), run["place"][n][0]
            run["end"] = max(run["done"].values())
            run["wait"] = max(run["done"][n] - run["sent"][n] for n in run["sent"])
            run["peak"] = max(len(self.queue(topic, t)) for t in run["sent"].values())
        self.paid = {tuple(map(int, re.search(r"partition=(\d+) offset=(\d+)", e["value"]).groups())): int(e["id"][3:])
                     for e in events if e["event"] == "PAID"}

    def queue(self, topic, t, k=None):
        run = self.runs[topic]
        return [n for n, at in run["sent"].items() if at <= t < run["done"].get(n, 1e9) and k in (None, run["place"][n][0])]

    def done(self, topic, t, k=None):
        run = self.runs[topic]
        return sum(at <= t and k in (None, run["cook"][n]) for n, at in run["done"].items())

    def share(self, k):
        return self.done(THREE, 99, k)


def comma(x, digits=1):
    return f"{x:.{digits}f}".replace(".", ",")


# ---- Đồ vật dùng chung ----------------------------------------------------

def kitchen(p, x, y, s=.6, busy=True, on=True, count=None):
    """Bếp sáng đèn mà không có việc thì không bốc khói; tối đèn nghĩa là tắt."""
    p.kitchen(x, y, on, p.t * .5, s, busy)
    if count is not None:
        p.text(x, y - 30 * s, count, round(74 * s), GREEN if busy else INK, count=False)


def quyen(p, x, y, k, s=1.0, number=True, color=None):
    """Bìa một quyển mỏng, tâm ở (x, y)."""
    w, h, color = 150 * s, 200 * s, color or BOOK[k]
    p.box(x - w / 2 + 7 * s, y - h / 2 + 9 * s, w, h, mix(PAPER, INK, .25), 12)
    p.box(x - w / 2, y - h / 2, w, h, color, 12, INK, 5)
    p.box(x - w / 2 + 16 * s, y - h / 2 + 6, 8 * s, h - 12, mix(color, WHITE, .35), 2)
    p.box(x - w * .26, y - h * .3, w * .66, h * .42, WHITE, 8)
    if number:
        p.text(x + w * .07, y - h * .09, k, round(62 * s), color, count=False)


def head(p, x, y, r, color=BLUE):
    p.box(x - r * 1.3, y + r * 1.05, r * 2.6, r * 1.7, color, int(r * .7), INK, 4)
    p.disc(x, y, r, "#F0C9A0", INK, 4)
    p.d.pieslice([v * diner.S for v in (x - r, y - r, x + r, y + r * .8)], 180, 360, INK)


def worried(p, x, y):
    p.person(x, y, RED)
    p.box(x - 30, y + 36, 60, 24, "#F0C9A0", 4)
    p.line([(x - 20, y + 54), (x, y + 46), (x + 20, y + 54)], INK, 5)


def dish(p, x, y, s, kind):
    if kind == "phở":
        p.bowl(x, y, s)
    elif kind == "bánh mì":
        p.box(x - 78 * s, y - 28 * s, 156 * s, 60 * s, AMBER, int(30 * s), INK, 4)
        for i in (-1, 0, 1):
            p.line([(x + i * 38 * s - 10 * s, y + 10 * s), (x + i * 38 * s + 10 * s, y - 14 * s)], WHITE, 5)
    else:
        p.d.ellipse([v * diner.S for v in (x - 80 * s, y - 14 * s, x + 80 * s, y + 46 * s)], WHITE, INK, 8)
        p.d.pieslice([v * diner.S for v in (x - 48 * s, y - 40 * s, x + 30 * s, y + 52 * s)], 180, 360, mix(AMBER, WHITE, .6), INK, 6)
        p.box(x + 4 * s, y - 4 * s, 54 * s, 24 * s, "#A5562E", int(8 * s), INK, 3)


def tag(p, x, y, name, color=GREEN, size=44):
    w = max(120, len(name) * size * .62 + 50)
    p.box(x - w / 2, y - size * .8, w, size * 1.6, color, 16, INK, 4)
    p.text(x, y, name, size, WHITE)


def message(p, x, y, w, lines, color=WHITE, size=50):
    h = 70 + 66 * len(lines)
    p.box(x, y, w, h, color, 36, INK, 6)
    for i, line in enumerate(lines):
        p.text(x + w / 2, y + h / 2 + (i - (len(lines) - 1) / 2) * 66, line, size)


def link(p, a, b, color=INK, width=6):
    p.line([a, b], color, width)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    p.poly([b, *[(b[0] - 28 * math.cos(ang + d), b[1] - 28 * math.sin(ang + d)) for d in (.5, -.5)]], color)


def bar(p, y, label, value, top, color, text, x=560, w=1000, h=84):
    p.text(x - 40, y, label, 48, INK, "rm")
    p.box(x, y - h / 2, w, h, mix(PAPER, INK, .08), 16)
    if value > 0:
        p.box(x, y - h / 2, max(24, w * value / top), h, color, 16)
    if text:
        p.text(x + w * value / top + 28, y, text, 56, color, "lm")


def board(p, lit, x=560, y=250, cols=24, cell=48, size=None, dark=True):
    """Màn hình theo dõi: mỗi ô một mã; ô sáng là đơn màn hình đang giữ."""
    rows = TOTAL // cols
    p.box(x - 30, y - 30, cols * cell + 52, rows * cell + 52, INK, 24)
    for i in range(TOTAL):
        on = i < lit if isinstance(lit, (int, float)) else i in lit
        p.box(x + i % cols * cell, y + i // cols * cell, cell - 8, cell - 8, GREEN if on else mix(NIGHT, INK, .55), 7)


def lanes(p, L, topic, t, on=(True, True, True), y0=470):
    """Khách, sổ, bếp của một buổi trưa ở giây t; hàng chờ vẽ đủ từng đơn."""
    run = L.runs[topic]
    q = L.queue(topic, t)
    sent = sum(at <= t for at in run["sent"].values())
    p.phone(190, y0, "ok" if sent else None)
    p.arrow(312, 420, y0, sent < TOTAL)
    if topic != THREE:
        p.box(440, 220, 800, 500, WHITE, 26, BLUE, 7)
        for i in range(len(q)):
            p.box(466 + i % 14 * 54, 246 + i // 14 * 45, 44, 34, AMBER, 6)
        if q:
            p.text(840, 762, f"{len(q)} đơn chờ", 44, AMBER)
    else:
        for k in range(3):
            y, mine = 270 + k * 190, L.queue(topic, t, k)
            p.box(440, y - 74, 800, 148, WHITE, 22, BOOK[k], 7)
            quyen(p, 510, y, k, .56)
            for i in range(len(mine)):
                p.box(1150 - i * 72, y - 26, 62, 52, AMBER, 8)
        if q:
            p.text(840, 783, f"{len(q)} đơn chờ", 44, AMBER)
    if topic == ONE:
        busy = 0 < t < run["end"]
        p.arrow(1260, 1370, y0, busy)
        kitchen(p, 1600, y0, 1.0, busy)
    else:
        for k in range(3):
            y = 270 + k * 190
            mine = L.done(topic, t, k) if topic == THREE else L.done(topic, t) if k == 0 else 0
            busy = bool(L.queue(topic, t, k)) if topic == THREE else k == 0 and 0 < t < run["end"]
            p.arrow(1260, 1370, y, busy)
            kitchen(p, 1520, y + 4, .53, busy, on[k])
            p.text(1680, y, mine, 60, GREEN if mine else FADE, "lm", count=False)
    done = L.done(topic, t)
    p.box(440, 838, 1120, 54, mix(PAPER, INK, .1), 14)
    if done:
        p.box(440, 838, max(28, 1120 * done / TOTAL), 54, GREEN, 14)
    p.text(410, 865, "Đã nấu", 42, INK, "rm")
    p.text(1590, 865, done, 48, GREEN, "lm")
    p.text(960, 962, f"{comma(clamp(t, 0, run['end']))} giây", 60)


def trio(p, y=520, busy=(1, 0, 0), s=.95, xs=(400, 960, 1520), count=None):
    for i, x in enumerate(xs):
        kitchen(p, x, y, s, bool(busy[i]), count=count[i] if count else None)


def openbook(p, x, y, k, w=430, n=7, start=0, title=None, ribbons=(), fresh=None):
    """Sổ mở không vẽ món: mỗi dòng có thể là phở, bánh mì hay một lần trả tiền."""
    p.book(x, y, w, [None] * n, start, ribbons)
    for i in range(n):
        cy = y + 22 + 66 * (i + .5)
        p.text(x + 48, cy, start + i, 28, BLUE, count=False)
        p.line([(x + 125, cy), (x + 150 + (w - 230) * (.35 + .65 * (DISH[(start + i + 3 * k) % 10] - 3) / 3), cy)], INK, 9)
        if fresh == i:
            p.box(x + 100, cy - 28, w - 114, 56, None, 10, AMBER, 5)
    p.box(x, y - 26, w, 34, BOOK[k], 10, INK, 4)


# ---- Từng cảnh ------------------------------------------------------------

def scene_hire(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 3, 5, 8)
    if k == 0:
        g = part(q, .1, .7)
        kitchen(p, 400, 540, .95)
        kitchen(p, 960 + 1100 * (1 - g), 540, .95, False)
        kitchen(p, 1520 + 1100 * (1 - g), 540, .95, False)
    elif k == 1:
        kitchen(p, 1580, 520, 1.1)
        for i in range(int(1 + 8 * part(q, 1.1, 1.8))):
            head(p, 1250 - i * 130, 570 + 8 * math.sin(p.t * 3 + i), 42, [BLUE, GREEN, AMBER, RED][i % 4])
    elif k == 2:
        bar(p, 400, "1 bếp", 3, 3, RED, "")
        bar(p, 640, "3 bếp", interp(q, (2.1, 3), (2.4, 1), (2.6, 1), (2.8, 1.5)), 3, GREEN, "?")
    elif k == 3:
        f = part(q, 3.1, 4.5)
        head(p, 960, 760, 90, WOOD)
        bar(p, 330, "hôm trước", 1, 1, BLUE, "")
        bar(p, 500, "hôm nay", f, 1, RED if f == 1 else AMBER, "")
        if f == 1:
            p.line([(1560, 250), (1560, 580)], INK, 7)
    elif k == 4:
        trio(p, 470)
        head(p, interp(q, (5, 150), (5.8, 1240)), 790, 60, WOOD)
        for x in (960, 1520):
            if q > 5.6:
                p.text(x, 700, "0", 80, RED, count=False)
        if q > 7.2:
            for x in (400, 960, 1520):
                p.tick(x + 150, 330, 34)
    else:
        p.phone(480, 560, None)
        message(p, 700, 380, 900, ["phần mềm của em", "có bị gì không?"], size=60)


def scene_noon(p, v, u, L):
    topic, q = v["mode"], p.q
    {ONE: _noon_one, SAME: _noon_same, THREE: _noon_three}[topic](p, q, L)


def _noon_one(p, q, L):
    run = L.runs[ONE]
    k = p.stage(3, 9, 11)
    if k == 0:
        shown = int(interp(q, (.3, 2), (1.1, 3), (2, 7)))
        p.phone(300, 560, "ok" if q > 1 else None)
        p.book(680, 230, 560, [DISH[i] if i < shown else None for i in range(9)], 0,
               [(interp(q, (2.1, 0), (2.9, 6)), GREEN, None)] if q > 2 else [], shown - 1 if 1 < q < 2 else None)
        p.text(960, 940, "Kafka", 70, BLUE)
        p.arrow(420, 660, 560)
        kitchen(p, 1620, 570, .9, q > 2)
    elif k == 1:
        peak = next(t for t in run["sent"].values() if len(L.queue(ONE, t)) == run["peak"])
        t = interp(q, (3.4, -.05), (4, .3), (5, 2), (6, 3), (7, 5), (7.5, peak), (8.1, peak), (8.35, 6), (8.95, run["end"]))
        lanes(p, L, ONE, t)
    elif k == 2:
        p.ticket(960, 330, TOTAL, 2.2, AMBER)
        if q > 10:
            bar(p, 560, "giờ trưa", 6 * part(q, 10.1, 10.5), 9, BLUE, "6 giây" if q > 10.5 else "")
        bar(p, 730, "chờ", run["wait"] * part(q, 9.2, 9.8), 9, RED, f"{comma(run['wait'])} giây" if q > 9.8 else "")
    else:
        p.box(660, 300, 600, 460, WHITE, 24, INK, 6)
        p.clock(960, 530, 170, .4 + .5 * (q - 11))
        p.text(960, 850, "chỉ để so sánh", 64, FADE)


def _noon_same(p, q, L):
    run, first = L.runs[SAME], L.runs[ONE]
    k = p.stage(3, 4, 5, 7, 11)
    if k == 0:
        lanes(p, L, SAME, interp(q, (2.1, -.05), (2.9, 4)), tuple(q > 1 + i * .25 or q < 1 and i == 0 for i in range(3)))
    elif k == 1:
        for i in range(3):
            g = part(q, 3.2 + i * .15, 3.35 + i * .15)
            kitchen(p, 330, 370 + i * 200, .5)
            for j in range(int(20 * g)):
                p.box(470 + (j + i * 20) * 19, 400, 14, 90, GREEN, 4)
        p.text(1760, 445, 60, 70, GREEN)
        if q > 3.65:
            for j in range(int(40 * part(q, 3.65, 3.85))):
                p.box(470 + j * 19, 640, 14, 90, AMBER, 4)
            p.text(1380, 685, "40 khách", 60, AMBER)
        if q > 3.9:
            p.tick(1640, 685, 50)
    elif k == 2:
        lanes(p, L, SAME, interp(q, (4, 4), (4.9, run["end"])))
    elif k == 3:
        bar(p, 360, "1 bếp", first["end"], 16, BLUE, f"{comma(first['end'])} giây")
        bar(p, 510, "3 bếp", run["end"] * part(q, 5.1, 5.6), 16, RED, f"{comma(run['end'])} giây" if q > 5.6 else "")
        if q > 6:
            bar(p, 760, "đơn chờ", run["peak"] * part(q, 6.1, 6.4), 160, AMBER, run["peak"] if q > 6.4 else "")
    elif k == 4:
        n = int(TOTAL * part(q, 8, 8.7)) if q < 9 else TOTAL
        trio(p, 480)
        for x, value, at in zip((400, 960, 1520), (n, 0, 0), (8, 9, 9)):
            if q > at:
                p.text(x, 760, value, 110, GREEN if value else RED, count=False)
        if q > 10:
            for x in (400, 960, 1520):
                p.tick(x + 150, 330, 36)
    else:
        trio(p, 480)
        for i in range(2):
            for j in range(5):
                f = (p.t * .55 + j * .2 + i * .1) % 1
                x, y = 960 + i * 560 - 80 + j * 40, 690 + 230 * f
                p.disc(x, y, 26, AMBER, INK, 4)
                p.text(x, y, "đ", 28, INK, count=False)


def _noon_three(p, q, L):
    run, before = L.runs[THREE], L.runs[SAME]
    k = p.stage(1, 3, 8, 9, 10, 11, 12)
    if k == 0:
        g = part(q, .2, .8)
        for i in range(3):
            quyen(p, 960 + (i - 1) * 420 * g, 540, i, 1.7, g > .3)
        p.text(960, 830, "đơn trưa", 64)
    elif k == 1:
        for i, (name, a, b) in enumerate((("khách", TOTAL, TOTAL), ("bếp", 3, 3), ("quyển", 1, 3))):
            if i == 2 and q < 2:
                continue
            y = 330 + i * 200
            p.text(560, y, name, 60, INK, "rm")
            p.text(860, y, a, 90, BLUE)
            p.arrow(1000, 1200, y)
            p.text(1360, y, b, 90, RED if a != b else BLUE)
    elif k == 2:
        peak = max(t for t in run["sent"].values() if len(L.queue(THREE, t)) == run["peak"])
        lanes(p, L, THREE, interp(q, (3, -.03), (4, .6), (5.1, peak), (5.9, peak), (6.7, run["end"])))
    elif k == 3:
        bar(p, 420, "buổi trước", before["wait"] * part(q, 8.05, 8.3), 9, RED, f"{comma(before['wait'])} giây")
        bar(p, 640, "buổi này", run["wait"], 9, GREEN, f"{comma(run['wait'], 2)} giây")
    elif k == 4:
        n = int(TOTAL * part(q, 9.05, 9.6))
        board(p, n, 400)
        p.text(960, 860, n, 90, GREEN)
        if q > 9.7:
            p.tick(1120, 860, 40)
    elif k == 5:
        for i, value in enumerate((12.98, 12.90, 6.10)):  # Lượt hai, ghi ở artifacts/run2.txt.
            y = 440 + i * 170
            a = L.runs[(ONE, SAME, THREE)[i]]["end"]
            p.text(400, y, ("1 bếp", "3 bếp", "3 quyển")[i], 42, INK, "rm")
            p.box(420, y - 45, 700 * a / 13, 40, BLUE, 8)
            p.box(420, y + 5, 700 * value / 13 * part(q, 10.1 + i * .15, 10.35 + i * .15), 40, GREEN, 8)
            p.text(1220, y - 25, comma(a), 48, BLUE, "lm")
            p.text(1400, y + 25, comma(value), 48, GREEN, "lm")
    elif k == 6:
        trio(p, 460)
        for x, n in ((400, TOTAL), (960, 0), (1520, 0)):
            p.text(x, 720, n, 90, GREEN if n else RED, count=False)
        p.box(690, 830, 540, 120, INK, 20)
        p.text(960, 890, "make party", 64, WHITE)
    else:
        for i in range(5):
            kitchen(p, 330 + i * 315, 380, .55, i == 0)
        quyen(p, 330, 700, 0, 1.2)
        p.arrow(480, 1500, 700, False)
        if q > 12.4:
            p.text(1000, 860, "đếm số quyển", 64, RED)


def scene_names3(p, v, u, L):
    q = p.q
    k = p.stage(2, 3, 5, 7, 11, 12, 14)
    if k == 0:
        trio(p)
        if q > .4:
            p.bubble(1240, 250, "?")
    elif k == 1:
        p.book(620, 260, 560, [DISH[i] for i in range(8)], 0, [(interp(q, (2.3, 0), (2.9, 5)), GREEN, "bếp")])
        p.text(960, 920, "consumer group", 64, GREEN)
    elif k == 2:
        trio(p, 560)
        if q < 4:
            p.line([(400, 290), (1520, 290)], GREEN, 10)
            tag(p, 960, 290, "bếp")
        else:
            for x, name, color in ((400, "bếp A", GREEN), (960, "bếp B", BLUE), (1520, "bếp C", AMBER)):
                tag(p, x, 290, name, color)
    elif k == 3:
        busy = q > 6
        p.book(180, 250, 520, [DISH[i] for i in range(8)], 0, [(1 + i * 2.2 + .3 * math.sin(p.t + i), c, None) for i, c in enumerate((GREEN, BLUE, AMBER))])
        for i in range(3):
            kitchen(p, 1240 + (i % 2) * 340, 330 + i * 210, .62, busy)
            if busy:
                p.tick(1240 + (i % 2) * 340 + 140, 260 + i * 210, 28)
    elif k == 4:
        p.box(660, 220, 600, 130, WHITE, 18, INK, 6)
        p.bowl(740, 280, .6)
        p.text(990, 285, "phở, bàn 7", 54)
        trio(p, 560, tuple(q > 8 + i for i in range(3)), .8)
        for i, x in enumerate((400, 960, 1520)):
            if q > 8 + i:
                link(p, (960, 360), (x, 420), GREEN)
                if q > 8.5 + i:
                    p.bowl(x, 800, 1.1)
    elif k == 5:
        head(p, 960, 330, 90)
        p.box(420, 640, 1080, 40, WOOD, 12, INK, 5)
        for i in range(3):
            if q > 11.2 + i * .2:
                p.bowl(660 + i * 300, 560, 1.3, RED if i == 0 else FADE)
        p.text(960, 830, "gọi 1, ra 3", 70, RED)
    elif k == 6:
        p.book(680, 260, 520, [DISH[i] for i in range(8)], 0,
               [(5, GREEN, "bếp"), (7.4, AMBER, "thống kê")] if q > 12.3 else [])
        kitchen(p, 340, 560, .9)
        p.app(1650, 420, 1.0)
    else:
        trio(p, 560, (1, 0, 0))
        p.line([(400, 290), (1520, 290)], GREEN, 10)
        tag(p, 960, 290, "bếp")
        if q > 15.2:
            for x in (960, 1520):
                p.text(x, 830, "0", 90, RED, count=False)


def scene_bookmark(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 9, 11, 14)
    ks = [(1500, 300), (1500, 530), (1500, 760)]
    if k == 0:
        p.book(300, 260, 520, [DISH[i] for i in range(8)], 9)
        for i, (x, y) in enumerate(ks):
            kitchen(p, x, y, .62)
            for j in range(i, 8, 3):
                if q > .2 + j * .08:
                    p.line([(830, 315 + j * 66), (1360, y)], [GREEN, BLUE, AMBER][i], 5)
    elif k == 1:
        for i, x in enumerate((620, 960, 1300)):
            kitchen(p, x, 480, .7)
        p.text(960, 760, "kiểu nhóm khác", 60, FADE)
        p.text(960, 850, "để dịp khác", 48, FADE)
    elif k == 2:
        mark = interp(q, (6, 1), (7, 1), (7.25, 3), (8, 3), (8.25, 1))
        if 6 < q < 7:
            mark = 2 + math.sin(p.t * 5)
        p.book(360, 270, 560, [DISH[i] for i in range(7)], 9, [(mark, BLUE, None)],
               1 if 4 < q < 5 else 2 if 5 < q < 5.6 else None)
        p.box(470, 433, 64, 48, WHITE, 4)  # Dòng 11 là ổ bánh mì.
        dish(p, 502, 457, .34, "bánh mì")
        for i, (x, y) in enumerate(ks):
            kitchen(p, x, y, .62, i == 0 and q > 4 or i == 1 and 5 < q < 5.6)
        if q > 4:
            link(p, (1010, 391), (1360, 300), AMBER)
        if q > 5:
            link(p, (1010, 457), (1360, 530), GREEN)
        if q > 4:
            p.box(792, 368, 96, 46, AMBER, 14)
            p.text(840, 391, "nấu", 32, INK)
        if q > 5.6:
            p.tick(840, 457, 24)
        if 6 < q < 7:
            p.bubble(230, 400, "?")
        if 7.3 < q < 8:
            p.tick(290, 391, 44, False)
        if q > 8.3:
            p.tick(290, 457, 44, False)
    elif k == 3:
        row = interp(q, (9, 3), (10, 3), (10.9, 6))
        p.box(690, 292, 560, 66 * row, mix(GREEN, WHITE, .7), 10)
        p.book(680, 270, 580, [DISH[i] for i in range(8)], 9, [(row, BLUE, "xong")], int(row) if q > 10 else None)
        for i in range(int(row)):
            p.tick(1200, 325 + i * 66, 20)
        if q > 10:
            kitchen(p, 340, 560, .9)
            link(p, (510, 560), (660, 325 + 66 * row), GREEN)
    elif k == 4:
        quyen(p, 960, 330, 0, 1.2, False)
        trio(p, 700, s=.75)
        link(p, (850, 380), (480, 560), GREEN, 9)
        if q > 12.4:
            for x, y in ((960, 560), (1520, 560)):
                link(p, (960, 460), (x, y), FADE)
                p.tick((960 + x) / 2, 512, 30, False)
            for x in (960, 1520):
                p.text(x, 900, "đợi", 54, FADE, count=False)
    else:
        for i in range(3):
            kitchen(p, 330 + i * 300, 540, .75, i == 0)
        p.text(1160, 540, ">", 110, RED, count=False)
        quyen(p, 1480, 540, 0, 1.6, False)


def cover(p, x, y, w, h, name="đơn trưa", color=WOOD):
    p.box(x + 9, y + 12, w, h, mix(PAPER, INK, .25), 28)
    p.box(x, y, w, h, color, 28, INK, 7)
    p.text(x + w / 2, y + 48, name, 54)


def scene_split(p, v, u, L):
    q = p.q
    k = p.stage(2, 4, 7, 8, 11)
    if k == 0:
        g = part(q, .3, 1.2)
        for i in range(3):
            quyen(p, 960 + (i - 1) * 430 * g, 520, i, 1.8, q > 1)
        if q > 1.2:
            p.text(960, 830, "đơn trưa", 70)
    elif k == 1:
        p.phone(230, 540, "ok")
        for i in range(3):
            y = 320 + i * 220
            quyen(p, 960, y, i, .95)
            kitchen(p, 1550, y + 10, .62, q > 2.6)
            link(p, (1070, y), (1400, y), BOOK[i])
        f = p.t * .8 % 1
        i = [L.runs[THREE]["place"][n][0] for n in range(1, 9)][int(p.t * .8) % 8]
        p.ticket(360 + 480 * ease(f), 540 + (320 + i * 220 - 540) * ease(f), None, .8, AMBER)
    elif k == 2:
        cover(p, 460, 220, 1000, 520)
        for i in range(3):
            quyen(p, 660 + i * 300, 520, i, 1.35)
        p.text(300, 280, "topic", 70, RED, "mm")
        p.arrow(390, 455, 280)
        if q > 6.2:
            for i in range(3):
                p.line([(660 + i * 300, 670), (960, 810)], RED, 5)
            p.text(960, 860, "partition", 70, RED)
    elif k == 3:
        for x in (300, 1060):
            cover(p, x, 260, 560, 480)
            quyen(p, x + 280, 540, 0, 1.4)
    elif k == 4:
        busy = q > 9.6
        for i in range(3):
            x = 400 + i * 560
            quyen(p, x, 400, i, 1.2)
            kitchen(p, x, 740, .7, busy and (i == 1 or q > 10))
            link(p, (x, 530), (x, 620), BOOK[i])
            if q > 10:
                p.poly([(x + 80, 330 + 60 * part(q, 10, 10.8)), (x + 170, 330 + 60 * part(q, 10, 10.8)), (x + 170, 366 + 60 * part(q, 10, 10.8)), (x + 80, 366 + 60 * part(q, 10, 10.8))], GREEN)
        if q < 9:
            p.bubble(680, 250, "?")
        if q > 9 and q < 10:
            p.bowl(960, interp(q, (9.05, 210), (9.4, 390)), .7)
    else:
        for i in range(3):
            x = 400 + i * 560
            quyen(p, x, 400, i, 1.2)
            dead = i == 1 and q > 12.2
            kitchen(p, x, 740, .7, not dead, not dead)
            link(p, (x, 530), (x, 620), FADE if dead else BOOK[i])
        if q > 12.6:
            p.text(960, 930, "để dành", 54, FADE)


def scene_share(p, v, u, L):
    q = p.q
    k = p.stage(5, 8, 10, 11, 13)
    if k == 0:
        for i in range(3):
            n = L.share(i)
            g = part(q, 1 + i, 1.6 + i)
            x = 520 + i * 440
            quyen(p, x, 880, i, .62)
            h = 5.6 * n * g
            p.box(x - 90, 790 - h, 180, max(6, h), BOOK[i], 12, INK, 5)
            if g > .9:
                p.text(x, 750 - h, n, 76, BOOK[i])
        if q < 1 or q > 4:
            head(p, 190, 420, 70, WOOD)
            p.text(190, 260, "?", 90, RED, count=False)
    elif k == 1:
        for i in range(3):
            kitchen(p, 1640, 320 + i * 220, .5, q < 6)
            quyen(p, 1300, 320 + i * 220, i, .9)
            link(p, (1390, 320 + i * 220), (1520, 320 + i * 220), FADE)
        p.phone(400, 540, "ok" if q > 7 else None)
        if q > 6:
            for i in range(3):
                link(p, (530, 540), (1200, 320 + i * 220), INK if q > 7 else FADE)
        if q > 7:
            p.text(400, 800, "bên gửi", 60, RED)
    elif k == 2:
        run = L.runs[THREE]
        order = (1, 2, 5) if q < 9 else (50, 50, 50)
        step = clamp((q - 8.1) / .28, 0, 2.99) if q < 9 else clamp((q - 9.1) / .28, 0, 2.99)
        n, f = order[int(step)], step % 1
        goal = run["place"][n][0]
        p.box(790, 440, 260, 200, WHITE, 24, INK, 7)
        p.text(920, 540, "tính", 64)
        for i in range(3):
            quyen(p, 1500, 320 + i * 220, i, .95)
        link(p, (1060, 540), (1390, 320 + goal * 220), BOOK[goal], 9)
        p.ticket(interp(f, (0, 330), (.4, 760)), 540, n, 1.5, WHITE) if f < .4 else p.ticket(1600 if f > .8 else interp(f, (.4, 1080), (.8, 1380)), interp(f, (.4, 540), (.8, 320 + goal * 220)), n, 1.2, WHITE)
        p.text(330, 660, "mã đơn", 52, BLUE)
        p.ticket(330, 540, n, 1.5, WHITE)
    elif k == 3:
        for i in range(3):
            x, n = 520 + i * 440, L.share(i)
            for j in range(n // 5):
                p.box(x - 120, 800 - j * 24, 240, 18, BOOK[i], 5)
            p.text(x, 870, i, 60, BOOK[i], count=False)
        p.ticket(960, 300 + 14 * math.sin(p.t * 3), None, 1.4, AMBER)
    elif k == 4:
        kitchen(p, 480, 420, .9, False)
        kitchen(p, 1440, 420, .9, True)
        quyen(p, 480, 780, 1, 1.0)
        quyen(p, 1440, 780, 2, 1.0)
        p.line([(1440, 580), (1440, 670)], BOOK[2], 9)
        p.line([(480, 580), (480, 670)], BOOK[1], 9)
        p.arrow(680, interp(q, (11.2, 720), (11.8, 1230)), 480, q < 12)
        if q > 12:
            p.tick(960, 480, 60, False)
    else:
        many = q > 14
        for i in range(3):
            y = 300 + i * 220
            kitchen(p, 1600, y, .6, not many or i == 2)
            quyen(p, 1330, y, i, .8)
            n = (int(interp(q, (14.05, 2), (14.7, 14))) if i == 2 else 0) if many else 1 + int(p.t * 2 + i) % 2
            for j in range(n):
                p.box(1200 - j * 76, y - 30, 64, 60, RED if n > 6 else AMBER, 8)
            if not many:
                p.tick(1770, y, 28)


def scene_fourth(p, v, u, L):
    q = p.q
    k = p.stage(5, 7, 9, 13)
    if k == 0:
        g = part(q, .3, .8)
        for i in range(3):
            x = 280 + i * 400
            quyen(p, x, 380, i, 1.1)
            kitchen(p, x, 720, .72)
            if q > 2:
                link(p, (x, 500), (x, 590), BOOK[i], 9)
        kitchen(p, 1560 + 600 * (1 - g), 720, .72, False)
        if 3 < q:
            p.slot(1475, 270, 170, 220)
        if q > 4:
            p.text(960, 940, "3 quyển, tối đa 3 bếp có việc", 60, RED)
    elif k == 1:
        kitchen(p, 1400, 540, 1.1, q > 6)
        for i in range(3):
            y = 320 + i * 220
            quyen(p, 520, y, i, .95)
            link(p, (620, y), (1170, 540 + (i - 1) * 50), BOOK[i], 8)
    elif k == 2:
        for i in range(3):
            y = 320 + i * 220
            quyen(p, 960, y, i, .95)
            kitchen(p, 1580, y, .55)
            link(p, (1060, y), (1450, y), BOOK[i])
            if q > 8:
                link(p, (860, y), (500, 540 + (i - 1) * 60), AMBER)
        p.app(340, 540, 1.1)
        p.text(340, 760, "thống kê", 52, AMBER)
        if q > 8:
            p.text(1580, 940, "bếp", 52, GREEN)
    elif k == 3:
        if 10 < q < 11:  # Thêm quyển thứ tư: cùng một mã, phép tính ra chỗ khác.
            for i in range(4):
                x = 360 + i * 400
                if i < 3:
                    quyen(p, x, 640, i, 1.3)
                elif q > 10.25:
                    quyen(p, x, 640, 3, 1.3, True, "#8C6A3F")
            f = part(q, 10.5, 10.85)
            p.ticket(interp(f, (0, 760), (1, 1560)), 400 - 90 * math.sin(math.pi * f), "mã", 1.5, AMBER)
        elif q < 11:
            for i in range(6):
                x = 330 + i * 250
                quyen(p, x, 440, 0, .95, False, BOOK[i % 3]) if i < 3 else p.slot(x - 70, 345, 140, 190)
                head(p, x, 730, 46, [BLUE, GREEN, AMBER][i % 3])
            p.bubble(960, 240, "?")
        else:
            many = q > 12
            for i in range(3):
                x = 400 + i * 560 if many else 960
                if i == 0 or many:
                    w = 420 if many else 900
                    p.box(x - w / 2, 330, w, 460, NIGHT, 26, INK, 7)
                    for j in range(3):
                        p.disc(x - w / 2 + 50 + j * 36, 750, 11, GREEN)
                bx = x if many else 700 + i * 260
                quyen(p, bx, 540, i, 1.2)
            p.text(960, 870, "nhiều máy" if many else "một máy", 60)
    else:
        if q < 14:
            head(p, interp(q, (13, 700), (14, 250)), 480, 100, WOOD)
        shake = 9 * math.sin(p.t * 40) if q > 14.3 else 0
        p.phone(1200 + shake, 540, None, q < 14.3)
        if q > 14.6:
            p.bubble(1460, 330, "!")


def scene_board(p, v, u, L):
    q = p.q
    real = L.share(2)
    k = p.stage(1, 3, 5, 7, 9, 12)
    if k == 0:
        worried(p, 960, 480)
        p.bubble(1200, 330, "!")
    elif k == 1:
        n = int(interp(q, (1.1, 0), (2, 95)))
        for i in range(3):
            quyen(p, 240, 320 + i * 210, i, .85)
            p.arrow(330, 500, 320 + i * 210)
        board(p, n, 590)
        if q > 2:
            p.bubble(1600, 860, "?")
    elif k == 2:
        board(p, real, 400)
        p.text(700, 860, f"{TOTAL} đơn", 70)
        p.text(1230, 860, f"hiện {real}", 70, RED)
    elif k == 3:
        board(p, real, 400)
        if q > 6:
            for i in range(real, TOTAL):
                if i < real + 145 * part(q, 6.05, 6.5):
                    p.box(400 + i % 24 * 48, 250 + i // 24 * 48, 40, 40, mix(RED, INK, .35), 7)
            p.text(960, 860, f"{TOTAL - real} đơn?", 90, RED)
    elif k == 4:
        kitchen(p, 330, 400, .8)
        for i in range(3):
            quyen(p, 850 + i * 110, 390, i, .9)
        p.box(1370, 280, 360, 230, INK, 20)
        for i in range(24):
            p.box(1392 + i % 8 * 40, 305 + i // 8 * 60, 32, 46, GREEN if i < 9 else mix(NIGHT, INK, .4), 6)
        for x, n, at, ok in ((330, TOTAL, 7.1, 1), (960, TOTAL, 7.5, 1), (1550, real, 8, 0)):
            if q > at:
                p.text(x, 640, n, 90, GREEN if ok else RED)
                if ok:
                    p.tick(x, 760, 36)
        if q > 8.3:
            p.text(1550, 760, "không báo lỗi", 46, FADE)
    elif k == 5:
        n = int(TOTAL * part(q, 9.3, 10.4))
        quyen(p, 250, 480, 0, 1.3)
        p.arrow(370, 500, 480)
        board(p, n, 590)
        p.text(1160, 860, n, 90, GREEN)
        if q > 10.6:
            p.tick(1320, 860, 40)
    else:
        p.text(960, 540, real, 340, RED)


def scene_row15(p, v, u, L):
    q = p.q
    run = L.runs[THREE]
    real = L.share(2)
    k = p.stage(3, 5, 6, 8, 10, 11, 15, 18)
    dishes = ("bánh mì", "cơm tấm", "phở")
    if k == 0:
        for i in range(3):
            x = 400 + i * 560
            quyen(p, x, 480, i, 1.8)
            p.text(x, 760, L.share(i), 90, RED if i == 2 else FADE)
            if q > 1.3 and i < 2:
                p.tick(x, 480, 80, False)
    elif k == 1:
        n = int(TOTAL * part(q, 3.05, 3.8))
        bar(p, 420, "đã đọc", n, 300, GREEN, n)
        if q > 4:
            bar(p, 640, "nhớ", real, 300, RED, real)
    elif k == 2:
        p.box(560, 300, 800, 460, WHITE, 20, INK, 7)
        for i in range(5):
            w = (520, 380, 600, 300, 460)[i]
            p.box(630 + (i % 3) * 30, 370 + i * 72, w * part(q, 5.1 + i * .1, 5.3 + i * .1), 26, mix(BLUE, WHITE, .5), 8)
    elif k == 3:
        openbook(p, 660, 260, 0, 600, 8, 0)
        p.box(664, 268, 92, 560, None, 10, RED, 7)
        p.text(560, 540, "offset", 60, RED, "rm")
        if q > 7:
            p.text(1500, 480, "= mã đơn?", 70, RED)
    elif k == 4:
        if q < 9:
            openbook(p, 700, 280, 0, 520, 7, 12)
            p.tick(1320, 500, 60)
        else:
            for i in range(3):
                openbook(p, 160 + i * 580, 300, i, 430, int(1 + 6 * part(q, 9.1 + i * .1, 9.8)), 0)
    elif k == 5:
        for i in range(3):
            x = 400 + i * 560
            p.box(x - 170, 260, 340, 600, BOOK[i], 14, INK, 7)
            for r in range(5):
                for c in range(3):
                    lit = r == 2 and c == 1
                    p.box(x - 130 + c * 95, 300 + r * 108, 70, 76, AMBER if lit else mix(BOOK[i], WHITE, .6), 6, INK, 3)
                    if lit:
                        p.text(x, 338 + r * 108, 15, 38, INK, count=False)
    elif k == 6:
        for i in range(3):
            x = 400 + i * 560
            openbook(p, x - 215, 230, i, 430, 3, 14, fresh=1 if q > 12 + i else None)
            if q > 12 + i:
                p.box(x - 215, 540, 430, 330, WHITE, 24, BOOK[i], 7)
                dish(p, x, 650, 1.2, dishes[i])
                p.text(x, 800, ("bàn 30", "bàn 21", "bàn 23")[i], 54)
    elif k == 7:
        order = (1, 0, 2)  # Thứ tự màn hình đọc xong từng quyển ở lượt chạy này.
        p.slot(760, 440, 400, 330)
        p.text(690, 600, 15, 90, INK, "rm")
        for step, i in enumerate(order):
            g = part(q, 15.1 + step * .28, 15.35 + step * .28)
            if g:
                y = -200 + 805 * g
                p.box(760 + step * 14, y - 165 + step * 10, 400, 330, WHITE, 24, BOOK[i], 8)
                dish(p, 960 + step * 14, y + step * 10, 1.4, dishes[i])
        if 16 < q < 17:
            p.tick(1300, 600, 50)
            p.text(1380, 600, "cập nhật", 56, GREEN, "lm")
        for i in range(2):
            if q > 17:
                dish(p, 1400 + i * 270, 640, 1.3, dishes[i])
                p.tick(1490 + i * 270, 570, 32, False)
    else:
        n = int(interp(q, (18, 16), (19, 60), (19.6, real)))
        board(p, n, 400)
        p.text(960, 860, n, 90, RED)


def scene_address(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 6, 7, 10, 12, 13, 15)
    n0, paid = L.runs[THREE]["at"][0, 15], L.paid[0, 15]
    if k == 0:
        g = part(q, .3, .8)
        for i in range(3):
            x = 960 + (i - 1) * 480 * g
            p.box(x - 180, 400, 360, 280, WHITE, 24, BOOK[i], 9)
            quyen(p, x - 80, 540, i, .8)
            p.text(x + 80, 540, 15, 80, INK, count=False)
    elif k == 1:
        n = int(L.share(2) + (TOTAL - L.share(2)) * part(q, 1.05, 1.8))
        board(p, n, 400)
        p.text(960, 860, n, 90, GREEN)
    elif k == 2:
        if q < 3:
            p.person(960, 480, RED)
            p.tick(1180, 380, 60)
        else:
            cover(p, 160, 280, 760, 480)
            for i in range(3):
                quyen(p, 320 + i * 220, 560, i, 1.1)
            if q > 4:
                p.tick(860, 330, 36)
            if q > 5:
                p.slot(1010, 280, 740, 480)
                p.text(1380, 520, "?", 140, RED, count=False)
    elif k == 3:
        for x, name in ((160, "đơn trưa"), (1000, "thanh toán")):
            cover(p, x, 280, 760, 480, name, WOOD if x == 160 else mix(GREEN, WHITE, .6))
            for i in range(3):
                quyen(p, x + 160 + i * 220, 560, i, 1.1)
    elif k == 4:
        for x, name, n, at in ((230, "đơn trưa", n0, 8), (1070, "thanh toán", paid, 9)):
            p.text(x + 310, 230, name, 54)
            openbook(p, x, 300, 0, 620, 3, 14, fresh=1)
            if q > at:
                p.box(x, 590, 620, 280, WHITE, 24, BOOK[0], 7)
                dish(p, x + 160, 730, 1.2, "bánh mì") if at == 8 else p.disc(x + 160, 730, 70, AMBER, INK, 6)
                if at == 9:
                    p.text(x + 160, 730, "đ", 70, INK, count=False)
                p.text(x + 420, 730, f"đơn {n}", 70)
    elif k == 5:
        for i, (word, name) in enumerate((("topic", "sổ nào"), ("partition", "quyển mấy"), ("offset", "dòng mấy"))):
            x = 400 + i * 560
            if q > 10.25 + i * .22:
                p.box(x - 230, 380, 460, 300, WHITE, 26, BOOK[i], 9)
                p.text(x, 470 if q > 11 else 530, name, 64)
                if q > 11:
                    p.text(x, 590, word, 60, RED)
            if i and q > 10.25 + i * .22:
                p.text(x - 280, 530, "›", 100, INK, count=False)
    elif k == 6:
        message(p, 260, 300, 620, ["offset 15?"], size=64)
        if q > 12.4:
            message(p, 860, 560, 800, ["topic nào,", "partition mấy?"], mix(GREEN, WHITE, .7), 64)
    elif k == 7:
        openbook(p, 240, 300, 1, 560, 6, 11, fresh=4)
        if q < 14:
            p.text(1300, 580, "chỗ nằm", 80, BLUE)
            p.arrow(1120, 830, 595)
        else:
            p.ticket(1300, 500, 50, 2.8, WHITE)
            p.text(1300, 720, "mã đơn", 70, GREEN)
    else:
        f = part(q, 15.2, 15.8)
        openbook(p, 200, 330, 1, 480, 5, 13, fresh=2 if f < .1 else None)
        openbook(p, 1180, 330, 2, 480, 5, 40, fresh=3 if f == 1 else None)
        p.ticket(interp(f, (0, 440), (1, 1420)), 560 - 180 * math.sin(math.pi * f), "mã", 1.4, AMBER)
        if q > 15.75:
            p.text(960, 850, "đổi chỗ nằm, mã vẫn vậy", 60, GREEN)


def scene_record(p, v, u, L):
    q = p.q
    k = p.stage(4, 8, 11, 14, 15)
    if k == 0:
        f = part(q, 2.6, 3.2)
        openbook(p, 660, 260, 1, 600, 8, 11, fresh=4 if q > 3 else None)
        p.text(960, 930, "đơn trưa · quyển 1 · dòng 15" if q > 2 else "đơn trưa · quyển giữa · dòng 15", 56, BOOK[1])
        if q > 3:
            link(p, (interp(f, (0, 250), (1, 560)), 579), (630, 579), RED, 12)
    elif k == 1:
        _record(p, 1 if q > 6 else 0, q > 5, q > 7)
    elif k == 2:
        p.phone(260, 540, "ok")
        p.kafka(960, 540, w=620, h=460)
        kitchen(p, 1620, 550, .85)
        if q < 10:
            x = 960
            p.box(x - 170, 480, 340, 220, WOOD, 12, INK, 6)
            p.line([(x - 165, 486), (x, 600), (x + 165, 486)], INK, 6)
            for i in range(10):
                p.box(x - 260 + i * 53, 740 - 20, 40, 26, NIGHT if (i * 5) % 3 else FADE, 4)
            p.arrow(390, 630, 540)
            p.arrow(1290, 1450, 540)
        else:
            p.box(780, 500, 360, 180, WHITE, 14, INK, 6)
            p.text(960, 590, "bàn 900", 64, RED)
            if q > 10.5:
                p.tick(960, 730, 34)
    elif k == 3:
        if q < 13:
            _record(p, 2, True, True)
        else:
            p.phone(360, 540, "ok")
            p.ticket(800, 540, 50, 2.0, WHITE)
            p.text(800, 690, "key", 64, RED)
            for i in range(3):
                quyen(p, 1500, 320 + i * 220, i, .95)
            link(p, (940, 540), (1390, 540), BOOK[1], 10)
    elif k == 4:
        p.phone(480, 540, "ok")
        p.clock(1200, 540, 210, interp(q, (14, .2), (14.8, 1)))
        p.text(1200, 850, "giờ gửi", 64, INK)
        p.arrow(620, 960, 540)
    else:
        p.box(610, 340, 700, 420, WOOD, 16, INK, 7)
        p.line([(618, 348), (960, 570), (1302, 348)], INK, 7)
        g = part(q, 15.2, 15.6)
        x, y = 1180 + 300 * (1 - g), 690 - 300 * (1 - g)
        p.box(x - 130, y - 65, 260, 130, AMBER, 8, INK, 5)
        p.text(x, y, "app" if q > 16 else "…", 64)
        p.text(960, 860, "header", 70, RED)


def _record(p, lit, name, value):
    p.box(360, 300, 1200, 480, WHITE, 26, BOOK[1], 9)
    p.line([(780, 310), (780, 770)], FADE, 5)
    p.box(376, 316, 396, 448, mix(AMBER, WHITE, .5) if lit == 2 else WHITE, 18)
    p.box(790, 316, 754, 448, mix(AMBER, WHITE, .5) if lit == 1 else WHITE, 18)
    p.text(575, 500, "đơn 50", 70, INK if lit == 2 or not lit else FADE)
    dish(p, 960, 530, 1.4, "cơm tấm")
    p.text(1310, 530, "bàn 21", 70)
    if name:
        p.text(960, 860, "record", 70, BOOK[1])
    if value:
        p.text(1165, 700, "value", 60, RED)
    if lit == 2:
        p.text(575, 700, "key", 60, RED)


def scene_order(p, v, u, L):
    q = p.q
    run = L.runs[THREE]
    k = p.stage(1, 2, 3, 6, 7, 10)
    if k == 0:
        p.person(420, 500, RED)
        board(p, TOTAL, 760, 300, 24, 38)
        if q > .6:
            p.bubble(600, 300, "?")
    elif k == 1:
        for n, y in ((4, 400), (6, 680)):
            p.ticket(480, y, n, 1.8, WHITE)
            p.box(660, y - 14, 900, 28, mix(PAPER, INK, .1), 10)
            a, b = (660 + (at - .05) / .13 * 900 for at in (run["sent"][n], run["done"][n]))
            g = clamp((q - 1.35) / .5)
            now = 700 + 860 * g
            if now > a:
                p.box(a, y - 30, min(now, b) - a, 60, GREEN if now >= b else AMBER, 12)
            if now >= b:
                p.tick(b + 70, y, 38)
    elif k == 2:
        t = p.t * .8
        for i in range(8):
            p.ticket(350 + i * 170, 520, i + 1, 1.3, GREEN if i < clamp((q - 2) * 10, 0, 8) else WHITE)
        p.text(960, 740, "một hàng", 60)
    elif k == 3:
        t = interp(q, (3.6, .02), (4, .07), (5, .12), (5.4, .12), (5.9, .168))
        for i, part_no in enumerate((0, 1, 2)):
            x = 400 + i * 560
            quyen(p, x, 300, part_no, .85)
            rows = [run["at"][part_no, r] for r in range(3)]
            for r, n in enumerate(rows):
                if n > 7:
                    continue
                on = {4: 4, 6: 5}.get(n)
                done = t >= run["done"][n]
                p.ticket(x, 480 + r * 125, n, 1.25, GREEN if done else WHITE if run["sent"][n] > t else AMBER if all(t >= run["done"][m] for m in rows[:r]) else mix(AMBER, WHITE, .65))
                if on and q > on:
                    p.box(x - 90, 420 + r * 125, 180, 122, None, 18, RED, 8)
        if q > 5.85:
            p.tick(1680, 605, 40)
    elif k == 4:
        for y, n, moving in ((380, 5, 0), (700, 2, 1)):
            p.box(1420, y - 90, 260, 200, WOOD, 16, INK, 6)
            for i in range(n):
                head(p, 1300 - i * 170 + (150 * part(q, 6.4, 6.9) if moving else 0), y, 48, RED if i == n - 1 else [BLUE, GREEN, AMBER][i % 3])
        if q > 6.85:
            p.tick(1550, 720, 50)
    elif k == 5:
        for i in range(3):
            x = 400 + i * 560
            openbook(p, x - 215, 300, i, 430, 6, 0)
            if q < 8:
                g = part(q, 7.1, 7.8)
                p.line([(x + 185, 340), (x + 185, 340 + 330 * g + 1)], GREEN, 12)
                if g == 1:
                    p.tick(x, 800, 38)
            elif i:
                p.text(x - 285, 500, "?", 120, RED, count=False)
        if q > 9:
            p.box(185 + 0, 454, 430, 66, None, 12, RED, 7)
            p.box(745, 586, 430, 66, None, 12, RED, 7)
    else:
        g = part(q, 11.1, 11.6)
        for n in range(12):
            a = (300 + n * 120, 540)
            b = (560 + n // 3 * 270, 340 + n % 3 * 200)
            p.ticket(a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g, None, .85, BOOK[n % 3] if g else BLUE)
        p.text(960, 880, f"{comma(run['end'])} giây, ba hàng" if g else f"{comma(L.runs[SAME]['end'])} giây, một hàng", 60, GREEN if g else RED)


def scene_cancel(p, v, u, L):
    q = p.q
    k = p.stage(1, 3, 6, 8, 11, 13, 14)
    words = (("đặt", GREEN), ("thêm trứng", AMBER), ("hủy", RED))
    if k == 0:
        for x, c, kind in ((620, BLUE, "phở"), (1300, GREEN, "bánh mì")):
            head(p, x, 430, 90, c)
            if kind == "phở" or q > .5:
                dish(p, x, 760, 1.4, kind)
    elif k == 1:
        for i in range(5):
            p.ticket(480 + i * 240, 500, i + 1, 1.5, WHITE)
            p.line([(420 + i * 240, 620), (540 + i * 240, 620)], INK, 9)
        if q > 2:
            p.tick(960, 780, 50, False)
    elif k == 2:
        head(p, 380, 480, 110)
        for i, (w, c) in enumerate(words):
            if q > 3 + i:
                message(p, 660 + i * 90, 240 + i * 210, 560, [w], mix(c, WHITE, .55), 60)
    elif k == 3:
        g = part(q, 7.1, 7.7)
        for i, (w, c) in enumerate(words):
            y = 330 + i * 200
            x = interp(g, (0, 700), (1, 1300))
            p.box(x - 220, interp(g, (0, y), (1, 420 + i * 120)) - 48, 440, 96, mix(c, WHITE, .45), 18, INK, 5)
            p.text(x, interp(g, (0, y), (1, 420 + i * 120)), w, 52)
        if q > 7:
            p.box(1050, 340, 500, 400, None, 24, BOOK[1], 9)
            quyen(p, 1690, 540, 1, 1.0)
            p.text(1300, 820, "cùng mã đơn", 56, GREEN)
        if g == 1:
            p.tick(1300, 910, 34)
    elif k == 4:
        near, g = part(q, 9.1, 9.7), part(q, 10.05, 10.5)
        for i, (w, c) in enumerate(words):
            y = 330 + i * 210
            quyen(p, 1500, y, i, .9)
            x = 560 + 570 * near
            y += (540 + (i - 1) * 110 - y) * near * (1 - g)
            p.box(x - 220, y - 48, 440, 96, mix(c, WHITE, .45), 18, INK, 5)
            p.text(x, y, w, 52)
        if q < 9:
            p.text(960, 920, "key: trống", 60, RED)
    elif k == 5:
        kitchen(p, 480, 600, .95, False)
        kitchen(p, 1440, 600, .95, q > 12.3)
        p.box(320, 250, 320, 110, mix(RED, WHITE, .45), 18, INK, 5)
        p.text(480, 305, "hủy", 60)
        if q > 11.4:
            p.bubble(760, 380, "?")
        if q > 12:
            p.box(1280, 250, 320, 110, mix(GREEN, WHITE, .45), 18, INK, 5)
            p.text(1440, 305, "đặt", 60)
    elif k == 6:
        p.box(420, 640, 1080, 40, WOOD, 12, INK, 5)
        dish(p, 960, 575, 1.6, "cơm tấm")
        p.steam(960, 480, p.t * .5)
        p.slot(860, 240, 200, 170)
    else:
        one = q > 15
        for i in range(9):
            x, y = 360 + i * 150, 420
            if one and i in (1, 4, 7):
                continue
            p.ticket(x, y, None, 1.0, WHITE if not one else mix(PAPER, INK, .08), INK if not one else FADE)
        if one:
            for i, (w, c) in enumerate(words):
                p.box(400 + i * 380, 600, 350, 110, mix(c, WHITE, .45), 18, INK, 5)
                p.text(575 + i * 380, 655, w, 52)
                if i:
                    p.text(385 + i * 380, 655, "›", 60, INK, count=False)
            p.line([(400, 760), (1510, 760)], GREEN, 10)
            p.tick(1510, 760, 34)
        elif q > 14.5:
            p.tick(960, 640, 50, False)


def scene_answer(p, v, u, L):
    q = p.q
    k = p.stage(2, 3, 4, 6, 7, 9, 11)
    if k == 0:
        p.phone(480, 560, "ok" if q > 1 else None)
        if q > .5:
            message(p, 720, 420, 840, ["phần mềm", "không bị gì đâu anh"], mix(GREEN, WHITE, .7), 60)
    elif k == 1:
        quyen(p, 480, 330, 0, 1.1, False)
        link(p, (480, 450), (480, 540), GREEN, 9)
        trio(p, 680, s=.75, xs=(480, 960, 1440))
        p.text(1700, 330, f"{comma(L.runs[SAME]['end'])} giây", 60, RED)
    elif k == 2:
        for i, x in enumerate((480, 960, 1440)):
            quyen(p, x, 330, i, 1.1)
            link(p, (x, 450), (x, 540), BOOK[i], 9)
            kitchen(p, x, 680, .75)
        p.text(1700, 330, f"{comma(L.runs[THREE]['end'])} giây", 60, GREEN)
    elif k == 3:
        for i in range(3):
            y = 320 + i * 210
            quyen(p, 420, y, i, .9)
            for j in range(5):
                n = L.runs[THREE]["at"][i, j]  # Đúng thứ tự nấu xong ở đầu buổi ba, chậm lại nhiều lần.
                done = L.runs[THREE]["done"][n] <= interp(q, (4.1, .03), (4.6, .1685), (4.8, .1685), (4.95, .3), (5.2, .5))
                p.ticket(640 + j * 160, y, n, 1.0, GREEN if done else WHITE)
                if n in (4, 6) and q < 5:
                    p.box(640 + j * 160 - 72, y - 54, 144, 108, None, 16, RED, 7)
            if q > 5:
                kitchen(p, 1540, y, .5)
        if q > 5.3:
            kitchen(p, 1790, 530, .36, False)
            p.text(1790, 640, "?", 70, RED, count=False)
    elif k == 4:
        for i, w in enumerate(("sổ", "quyển", "dòng")):
            p.box(300 + i * 330, 400, 290, 180, WHITE, 24, BOOK[i], 8)
            p.text(445 + i * 330, 490, w, 64)
        p.text(1420, 490, "≠", 110, RED, count=False)
        p.ticket(1630, 490, 50, 1.7, AMBER)
        p.text(1630, 640, "mã đơn", 52)
    elif k == 5:
        for i in range(3):
            quyen(p, 1480, 320 + i * 210, i, .95)
        if q > 8:
            f = part(q, 8.1, 8.7)
            for i in range(3):
                p.ticket(interp(f, (0, 420), (1, 1080)) + i * 135, 530, None, 1.0, [GREEN, AMBER, RED][i])
        else:
            p.text(700, 530, "?", 200, RED, count=False)
    elif k == 6:
        p.box(200, 280, 330, 560, NIGHT, 14, INK, 7)
        for r in range(5):
            for c in range(3):
                p.box(235 + c * 95, 320 + r * 100, 68, 66, AMBER, 6)
        p.text(365, 905, "công ty", 56)
        n = int(40 * part(q, 10.05, 10.7)) if q > 10 else 0
        for i in range(3):
            y = 320 + i * 220
            quyen(p, 1330, y, i, .9)
            kitchen(p, 1640, y, .55, i == 1)
        for j in range(n):
            p.box(1200 - j % 10 * 60, 470 + j // 10 * 40, 50, 32, RED, 6)
        if not n:
            for j in range(20):
                p.box(640 + j % 5 * 60, 460 + j // 5 * 44, 50, 34, AMBER, 6)
    else:
        p.text(960, 480, "key = ?", 200, RED)
        for i in range(3):
            quyen(p, 760 + i * 200, 780, i, .9)


NEW = {name[6:]: f for name, f in list(globals().items()) if name.startswith("scene_")}
if clash := NEW.keys() & diner.SCENES.keys():
    raise ValueError(f"Trùng tên hình với bài 01: {clash}")
diner.SCENES.update(NEW)


def load(events):
    """Chọn bộ số liệu theo bài: có buổi 'mot-bep' là bài 02, còn lại là bài 01."""
    return Party(events) if any(e["who"] == f"khach/{ONE}" for e in events) else diner.Lunch(events)
