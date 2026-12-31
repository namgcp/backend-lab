"""Hình bài 03: khách đã hủy mà bếp vẫn nấu, chọn key nào cho đúng thứ tự. Dùng bộ nét của diner.py và party.py.

Số ô đỏ, hàng chờ, số dòng, mốc giây đều đọc từ evidence.json (lượt chạy thật, đồng hồ tính từ dòng gửi đầu tiên của mỗi buổi);
cảnh giả định thì không gắn mã đơn thật.
"""
import math
from bisect import bisect_left, bisect_right

from PIL import Image, ImageDraw

import diner
from diner import AMBER, BLUE, FADE, GREEN, INK, NIGHT, PAPER, RED, WHITE, WOOD, clamp, ease, interp, mix, part
from party import bar, comma, dish, head, kitchen, link, message, quyen

BOOKS = (BLUE, "#8A5FB0", "#23808F", "#8C6A3F")  # Màu cố định của quyển 0, 1, 2, 3.
YOU, CHI, LAN, PHU = GREEN, "#6B7A99", "#D64F8C", "#7A8B3C"  # Bạn, chị quản lý, chị Lan, anh Phú. Sếp là WOOD, chị công ty là NIGHT.
ONE, MANY, ORDER = "trong-mot-may", "trong-ba-may", "ma-don"
COMPANY, SMALL, FLOOR = "cong-ty-ma-cong-ty", "cong-ty-ma-don", "cong-ty-theo-tang"
KEEP, GROW, DRAIN = "giu-ba-quyen", "them-quyen", "lam-het-roi-them"
ACT = {"dat": ("đặt", GREEN), "them": ("thêm", AMBER), "huy": ("hủy", RED)}
DARK = mix(NIGHT, INK, .55)
TOTAL = 240


def murmur2(data):
    """Phép tính chọn quyển của Kafka Java client; load() đối chiếu với mọi dòng gửi thật."""
    full, m = 0xffffffff, 0x5bd1e995
    h = 0x9747b28c ^ len(data)
    whole = len(data) // 4 * 4
    for i in range(0, whole, 4):
        k = int.from_bytes(data[i:i + 4], "little") * m & full
        h = (h * m & full) ^ ((k ^ k >> 24) * m & full)
    if data[whole:]:
        h = (h ^ int.from_bytes(data[whole:], "little")) * m & full
    h = (h ^ h >> 13) * m & full
    return (h ^ h >> 15) & 0x7fffffff


class Run:
    """Một buổi trưa: giây tính từ dòng gửi đầu tiên."""

    def __init__(self, events):
        sent = [e for e in events if e["event"] == "SENT"]
        zero = min(e["ms"] for e in sent)
        sec = lambda e: (e["ms"] - zero) / 1000
        name = lambda e: (int(e["order"][3:]), e["action"])
        self.sent = {name(e): sec(e) for e in sent}
        self.place = {name(e): (e["partition"], e["offset"]) for e in sent}
        self.floor = {int(e["order"][3:]): e["floor"] for e in sent}
        self.done, self.off, self.rank = {}, {}, {}
        for i, e in enumerate(e for e in events if e["event"] == "COOKED"):
            self.done[name(e)], self.rank[name(e)] = sec(e), i
            if e["outcome"] == "da-huy":
                self.off[name(e)[0]] = sec(e)
        self.line = sorted(self.sent, key=self.sent.get)
        self.rows = [sorted((x for x in self.sent if self.place[x][0] == k), key=lambda x: self.place[x][1]) for k in range(4)]
        self.sents = [sorted(self.sent[x] for x in rows) for rows in self.rows]
        self.dones = [sorted(self.done[x] for x in rows) for rows in self.rows]
        self.open = {int(e["order"][3:]) for e in events if e["event"] == "STILL_OPEN"}
        self.last, self.end = max(self.sent.values()), max(self.done.values())
        self.marks = {}
        for e in events:
            if e["event"] in ("GROWN", "PAUSED", "RESUMED") or e["event"] == "ASSIGNED" and e["partitions"] == [3]:
                self.marks[e["event"]] = sec(e)
        orders = sorted(self.floor)
        three = (orders[0], "huy") in self.sent
        self.split = [n for n in orders if three and len({self.place[n, a][0] for a in ACT}) > 1]
        self.wrong = [n for n in orders if three and not self.rank[n, "dat"] < self.rank[n, "them"] < self.rank[n, "huy"]]
        self.apps = {}
        for e in sent:
            self.apps.setdefault(e["who"], []).append((sec(e), e["partition"]))

    def queue(self, k, t):
        return bisect_right(self.sents[k], t) - bisect_right(self.dones[k], t)

    def waiting(self, k, t):
        return self.rows[k][bisect_right(self.dones[k], t):bisect_right(self.sents[k], t)]

    def busy(self, k, t):
        """Bếp ôm quyển k đang làm một dòng (mỗi dòng 0,05 giây, chừa chút hở giữa hai dòng)."""
        i = bisect_left(self.dones[k], t - .02)
        return self.queue(k, t) > 0 and i < len(self.dones[k]) and self.dones[k][i] - t < .13

    def lit(self, n, t):
        return self.done[n, "dat"] <= t < self.off.get(n, 1e9)

    def wait(self, n):
        return self.done[n, "dat"] - self.sent[n, "dat"]

    def peak(self, k):
        return max(self.sents[k], key=lambda t: self.queue(k, t))


class Keys:
    def __init__(self, events):
        rounds = {}
        for e in events:
            rounds.setdefault(e["round"], []).append(e)
        self.runs = {name: Run(rounds[name]) for name in (ONE, MANY, ORDER, COMPANY, SMALL, FLOOR, KEEP, GROW, DRAIN)}
        for e in events:
            if e["event"] == "SENT" and e["key"]:
                assert murmur2(e["key"].encode()) % e["known_partitions"] == e["partition"], e
        number = [murmur2(f"DT-{n:03}".encode()) for n in range(1, TOTAL + 1)]
        self.home3, self.home4 = [x % 3 for x in number], [x % 4 for x in number]
        self.moved = [i for i in range(TOTAL) if self.home3[i] != self.home4[i]]
        small = self.runs[SMALL]
        self.firm = [n for n in sorted(small.floor) if small.floor[n]]
        self.passed = {}  # Suất bị vượt -> (tầng của nó, tầng của suất vượt); ưu tiên người cùng tầng.
        for i, n in enumerate(self.firm):
            over = [small.floor[m] for m in self.firm[i + 1:] if small.rank[m, "dat"] < small.rank[n, "dat"]]
            if over:
                mine = small.floor[n]
                self.passed[n] = (mine, mine if mine in over else over[0])
        hot = self.runs[COMPANY]
        self.walkin = [n for n in sorted(hot.floor) if not hot.floor[n]]
        self.slow = {n for n in self.walkin if hot.wait(n) > 1}


def load(events):
    return Keys(events)


# ---- Đồ vật dùng chung ----------------------------------------------------

def book(p, x, y, k, s=1.0, number=True):
    quyen(p, x, y, k, s, number, BOOKS[k])


def man(p, x, y, color, s=1.0, hair=False, mood=0, look=0, hat=False):
    """Người: mood 1 vui, 0 thường, -1 buồn; look dời hai mắt sang bên."""
    w = max(3, round(5 * s))
    if hair:
        p.box(x - 98 * s, y - 50 * s, 196 * s, 190 * s, INK, 60 * s)
    p.box(x - 115 * s, y + 90 * s, 230 * s, 190 * s, color, 60 * s, INK, w)
    p.disc(x, y, 82 * s, "#F0C9A0", INK, w)
    if hat:
        p.box(x - 74 * s, y - 128 * s, 148 * s, 84 * s, WHITE, 30 * s, INK, w)
    else:
        p.d.pieslice([v * diner.S for v in (x - 82 * s, y - 84 * s, x + 82 * s, y + 70 * s)], 180, 360, INK)
    for i in (-1, 1):
        p.disc(x + i * 28 * s + look * 14 * s, y + 14 * s, 7 * s, INK)
    p.line([(x - 22 * s, y + (48 - 5 * mood) * s), (x, y + (48 + 5 * mood) * s), (x + 22 * s, y + (48 - 5 * mood) * s)], INK, w)


def small_phone(p, x, y, s=.6, state=None):
    p.box(x - 105 * s, y - 190 * s, 210 * s, 380 * s, INK, 34 * s)
    p.box(x - 90 * s, y - 160 * s, 180 * s, 316 * s, WHITE, 16 * s)
    p.bowl(x, y - 60 * s, .95 * s)
    p.box(x - 66 * s, y + 62 * s, 132 * s, 56 * s, {None: AMBER, "ok": GREEN, "fail": RED}[state], 28 * s)


def machine(p, x, y, s=1.0, on=True):
    """Một máy đang chạy ứng dụng đặt món."""
    p.box(x - 100 * s, y - 70 * s, 200 * s, 140 * s, NIGHT if on else FADE, 20 * s, INK, 5)
    p.bowl(x, y - 12 * s, .6 * s)
    for i in range(3):
        p.disc(x - 70 * s + i * 26 * s, y + 48 * s, 8 * s, GREEN if on else PAPER)


def act(p, x, y, a, s=1.0, pale=False):
    word, color = ACT[a]
    w, h = 210 * s, 96 * s
    p.box(x - w / 2, y - h / 2, w, h, mix(color, WHITE, .8 if pale else .45), 18 * s, FADE if pale else INK, 5)
    p.text(x, y - 2, word, round(52 * s), FADE if pale else INK)


def slip(p, x, y, key, a=None, s=1.0, hot=False):
    """Một dòng gửi đi: ô key bên trái, nội dung bên phải. key None là để trống."""
    w, h = 660 * s, 150 * s
    p.box(x - w / 2 + 8, y - h / 2 + 10, w, h, mix(PAPER, INK, .22), 20)
    p.box(x - w / 2, y - h / 2, w, h, WHITE, 20, INK, 6)
    lx, cw = x - w / 2 + 20 * s, 340 * s
    p.box(lx, y - h / 2 + 20 * s, cw, h - 40 * s, mix(AMBER, WHITE, .5) if key else mix(PAPER, WHITE, .5), 14, RED if hot else FADE, 6 if hot else 4)
    if key:
        p.text(lx + cw / 2, y - 2, key, round(52 * s))
    if a:
        act(p, x + 200 * s, y, a, .95 * s)
    else:
        p.line([(x + 80 * s, y - 18 * s), (x + 280 * s, y - 18 * s)], INK, 9)
        p.line([(x + 80 * s, y + 20 * s), (x + 210 * s, y + 20 * s)], INK, 9)


def pages(p, x, y, k, rows, w=430, height=None, ribbon=None, ribbon_color=GREEN, seed=0):
    """Sổ mở chỉ vẽ dòng cần xem. rows: (số dòng, việc hoặc None) hay None là quãng bỏ bớt."""
    rh, n = 66, height or len(rows)
    p.box(x + 10, y + 14, w, rh * n + 44, mix(PAPER, INK, .25), 18)
    p.box(x, y, w, rh * n + 44, WHITE, 18, INK, 6)
    p.line([(x + 98, y + 8), (x + 98, y + rh * n + 36)], mix(RED, WHITE, .45), 3)
    for i, row in enumerate(rows):
        cy = y + 28 + rh * (i + .5)
        if row is None:
            for j in range(3):
                p.disc(x + w / 2 + 30, cy - 16 + 16 * j, 5, FADE)
            continue
        off, a = row
        if off is not None:
            p.text(x + 52, cy, off, 32, BLUE, count=a is not None)
        if a in ACT:
            p.box(x + 112, cy - 29, w - 132, 58, mix(ACT[a][1], WHITE, .45), 12, INK, 4)
            p.text(x + 112 + (w - 132) / 2, cy - 2, ACT[a][0], 40)
        else:
            p.line([(x + 125, cy), (x + 145 + (w - 220) * (.35 + ((off or i) * 37 + seed * 13) % 60 / 100), cy)], INK, 9)
    p.box(x, y - 26, w, 38, BOOKS[k], 10, INK, 4)
    p.text(x + w / 2, y - 8, k, 28, WHITE, count=False)
    if ribbon is not None:
        strap(p, x + w, y + 28 + rh * ribbon, ribbon_color)


def strap(p, x, cy, color=GREEN):
    p.poly([(x - 30, cy - 17), (x + 66, cy - 17), (x + 66, cy + 17), (x - 30, cy + 17), (x - 12, cy)], color)


def lens(p, x, y, r=70):
    p.line([(x + r * .7, y + r * .7), (x + r * 1.7, y + r * 1.7)], WOOD, 26)
    p.disc(x, y, r, None, INK, 12)


def cells(p, color, x=390, y=215, cell=48, cols=24, ring=None):
    """Bảng 240 ô, mỗi ô một đơn; color(n) trả về màu hoặc None nếu tắt."""
    g = max(2, cell // 6)
    p.box(x - 24, y - 24, cols * cell + 48 - g, TOTAL // cols * cell + 48 - g, INK, 22)
    for i in range(TOTAL):
        a, b = x + i % cols * cell, y + i // cols * cell
        p.d.rectangle([v * diner.S for v in (a, b, a + cell - g, b + cell - g)], color(i + 1) or DARK)
    if ring:
        a, b = x + (ring - 1) % cols * cell, y + (ring - 1) // cols * cell
        p.box(a - 7, b - 7, cell - g + 14, cell - g + 14, None, 8, WHITE, 5)


def flow(p, run, t, books=(0, 1, 2), cap=150, y0=285, gap=205, h=170, marks=(), clock=970, color=None, apps=1, off=(), shut=False, hold=False, tail=True):
    """Phát lại buổi trưa ở giây t: mỗi ô một dòng đang đợi, ô sát bếp là dòng sắp được đọc. Trả về chỗ của các dòng trong marks."""
    left, right, spot = 330, 1380, {}
    rows, px, py = (5, 26, 30) if cap > 60 else (3, 36, 47)
    if h < 150:
        rows, py = (4, 31) if cap > 60 else (3, 40)
    sending = 0 <= t < run.last and not shut
    mid = y0 + gap * (len(books) - 1) / 2
    for i in range(apps):
        y = mid + (i - (apps - 1) / 2) * 150
        machine(p, 160, y, .85) if apps > 1 else small_phone(p, 170, y, .75, "ok" if sending else None)
    if tail:
        p.arrow(255, 322, mid, sending)
    if shut:
        p.tick(288, mid, 34, False)
    for i, k in enumerate(books):
        y = y0 + i * gap
        p.box(left, y - h / 2, right - left, h, WHITE, 22, BOOKS[k], 7)
        book(p, left + 66, y, k, .5 if h < 150 else .62)
        mine = run.waiting(k, t)
        if mine:
            p.text(left + 172, y, len(mine), 56, RED if len(mine) >= 50 else INK)
        for j, x in enumerate(mine):
            cx, cy = right - 22 - (j // rows + 1) * px, y + (j % rows - (rows - 1) / 2) * py - (py - 6) / 2
            fill = color(x) if color else AMBER
            if x in marks:
                spot[x] = (cx + px / 2, cy + py / 2)
            else:
                p.d.rectangle([v * diner.S for v in (cx, cy, cx + px - 6, cy + py - 6)], fill)
        busy = k not in off and (run.busy(k, t) or hold and bool(mine))
        p.arrow(1392, 1462, y, k not in off)
        kitchen(p, 1580, y + 2, .42 if h < 150 else .52, busy)
    for x, (cx, cy) in spot.items():
        s = 1 if cap <= 60 else .8
        p.box(cx - 30 * s, cy - 24 * s, 60 * s, 48 * s, marks[x], 10, INK, 5)
    if clock:
        p.text(960, clock, f"{comma(clamp(t, 0, run.end))} giây", 60)
    return spot


def building(p, x, y, lit=(1, 2, 3, 4, 5), s=1.0, number=False, folk=None):
    """Tòa nhà năm tầng, tầng 1 ở dưới cùng. Trả về tung độ từng tầng."""
    w, fh, floor_y = 420 * s, 128 * s, {}
    p.box(x - w / 2, y - 2.5 * fh - 20 * s, w, 5 * fh + 40 * s, NIGHT, 16, INK, 7)
    for f in range(1, 6):
        cy = floor_y[f] = y + (3 - f) * fh
        p.box(x - w / 2 + 18 * s, cy - fh / 2 + 9 * s, w - 36 * s, fh - 18 * s, mix(AMBER, WHITE, .45) if f in lit else mix(NIGHT, INK, .4), 8)
        if number:
            p.text(x - w / 2 + 58 * s, cy, f, round(56 * s), INK if f in lit else FADE)
        for i in range(3 if folk is None else folk):
            head(p, x - w / 2 + (150 + i * 95) * s, cy - 8 * s, 22 * s, [BLUE, GREEN, RED][(i + f) % 3] if f in lit else NIGHT)
    return floor_y


def ring(p, x, y, rx, ry, color, fill=None, width=9):
    p.d.ellipse([v * diner.S for v in (x - rx, y - ry, x + rx, y + ry)], fill, color, width * diner.S)


def ghost(p, x, y, r):
    """Vòng nét đứt: chỗ đáng lẽ có người."""
    for i in range(12):
        a = [(x + r * math.cos(i * math.pi / 6 + d), y + r * math.sin(i * math.pi / 6 + d)) for d in (0, .13, .26)]
        p.line(a, FADE, 6)


def table(p, x, y, w=1000):
    p.box(x - w / 2 + 60, y + 30, 36, 190, mix(WOOD, INK, .35), 8, INK, 5)
    p.box(x + w / 2 - 96, y + 30, 36, 190, mix(WOOD, INK, .35), 8, INK, 5)
    p.box(x - w / 2, y, w, 46, WOOD, 14, INK, 6)


def chair(p, x, y):
    c = mix(WOOD, INK, .2)
    p.box(x - 60, y - 190, 120, 160, c, 20, INK, 5)
    p.box(x - 70, y - 30, 140, 28, c, 8, INK, 5)
    for i in (-52, 36):
        p.box(x + i, y - 2, 18, 110, c, 4, INK, 4)


def wall(p, x, y, names, hot=None, w=560):
    """Cái bảng treo tường: mỗi dòng là một bàn hoặc một đơn sắp nấu."""
    h = 60 + 96 * 4
    p.box(x - w / 2, y, w, h, INK, 20, WOOD, 12)
    for i, name in enumerate(names):
        cy = y + 78 + i * 96
        if hot == i:
            p.box(x - w / 2 + 24, cy - 42, w - 48, 84, mix(AMBER, INK, .35), 12, AMBER, 4)
        if name:
            p.text(x - w / 2 + 56, cy, name, 48, WHITE, "lm")
            for j in range(3):
                p.bowl(x + 60 + j * 74, cy - 4, .42)
        else:
            p.line([(x - w / 2 + 60, cy), (x - w / 2 + 170, cy)], FADE, 8)


def chain(p, points, color=AMBER, width=9):
    p.line(points, color, width)


def torn(p, x, y, name, g, s=1.0, halves=()):
    """Thẻ đơn bị xé đôi; g từ 0 tới 1."""
    w, h = 300 * s, 170 * s
    for side in (-1, 1):
        cx, cy = x + side * 150 * g * s, y + side * 14 * g
        zig = [(cx + (12 if i % 2 else -12) * s, cy - h / 2 + h * i / 6) for i in range(7)]
        edge = cx + side * w / 2
        p.poly([(edge, cy - h / 2), *zig, (edge, cy + h / 2)], WHITE)
        p.line([(edge, cy - h / 2), *zig, (edge, cy + h / 2), (edge, cy - h / 2)], INK, 6)
        if halves and g > .4:
            act(p, cx + side * 62 * s, cy, halves[side > 0], .5 * s)
    if name and g < .05:
        p.text(x, y, name, round(90 * s))


# ---- Từng cảnh ------------------------------------------------------------

def scene_empty_table(p, v, u, L):
    q = p.q
    k = p.stage(2, 5, 8, 10)
    if k == 0:
        for x in (560, 960, 1360):
            chair(p, x, 640)
        table(p, 960, 700, 1240)
        for i in range(4):
            g = part(q, .1 + i * .16, .4 + i * .16)
            if g:
                x, y = 600 + i * 240, 645 - 330 * (1 - g)
                dish(p, x, y, 1.1, ("phở", "cơm tấm", "phở", "bánh mì")[i])
                if g == 1:
                    p.steam(x, y - 50, p.t * .5 + i)
        if q > 1.1:
            for i, x in enumerate((560, 960, 1360)):
                if q > 1.1 + i * .22:
                    ghost(p, x, 375, 62)
        p.disc(1700, 330, 80, WHITE, INK, 8)
        p.line([(1700, 330), (1700, 275)], INK, 9)
    elif k == 1:
        if q < 4.08:
            man(p, 420, 480, CHI, 1.1, True, 0 if q < 3 else -1, 1)
            small_phone(p, 610, 600, .42)
            man(p, 1500, 480, AMBER, 1.1, mood=0)
            shake = 7 * math.sin(p.t * 40) if q < 3 else 0
            small_phone(p, 1310 + shake, 600, .42, "ok" if q > 3 else None)
            if q < 3:
                for i in range(int(p.t * 3) % 4):
                    p.disc(780 + i * 120, 600, 13, INK)
            else:
                message(p, 730, 250, 520, ["em hủy từ", "sáng rồi mà"], mix(AMBER, WHITE, .7), 56)
        else:
            p.box(660, 210, 600, 760, INK, 60)
            p.box(690, 250, 540, 680, WHITE, 36)
            act(p, 900, 400, "dat", 1.25)
            p.tick(1120, 400, 42)
            if 4.3 < q:
                p.box(760, 510, 400, 130, mix(PAPER, INK, .06), 24)
                p.text(960, 573, "trưa có họp", 48)
            if q > 4.55:
                act(p, 900, 770, "huy", 1.25)
            if q > 4.72:
                p.tick(1120, 770, round(42 + 10 * (1 - part(q, 4.72, 4.85))))
    elif k == 2:
        wall(p, 960, 260, ["bàn 2", "bàn 7", "bàn 9", "bàn 4"], 1 if q > 6.2 else None)
        kitchen(p, 1580, 560, .95, q > 7)
        man(p, 330, 500, CHI, 1.1, True, 0, 1)
        if q < 6:
            p.bubble(480, 300, "?")
        elif q < 7:
            p.arrow(1390, 1262, 434)
        if q > 6.6:
            p.slot(700, 770, 520, 110)
            act(p, 960, 825, "huy", .85, True)
            p.tick(1130, 825, 30, False)
    elif k == 3:
        look = part(q, 9.1, 9.5)
        for x, color, hair, hat in ((300, AMBER, 0, 0), (640, WHITE, 0, 1), (980, CHI, 1, 0)):
            man(p, x, 520, color, .95, hair, 0, look, hat)
        if q < 9.08:
            p.tick(300, 330, 40)
            if q > 8.5:
                p.tick(640, 330, 40)
        g = part(q, 9.05, 9.4)
        x = 1530 + 600 * (1 - g)
        man(p, x, 480, YOU, 1.1, mood=0, look=-1)
        p.box(x - 150, 690, 300, 190, NIGHT, 16, INK, 6)
        p.box(x - 190, 875, 380, 26, FADE, 10, INK, 5)
    else:
        small_phone(p, 260, 560, 1.0, "ok")
        book(p, 1650, 560, 1, 1.35, False)
        p.arrow(400, 1510, 560, False)
        f = clamp((q - 10.1) / .75)
        x = 420 + 540 * min(1, f / .55)
        fall = clamp((f - .55) / .45)
        if q < 11.08:
            act(p, x + 60 * fall, 500 + 360 * fall * fall, "huy", 1.0)
        else:
            lens(p, 960 + 400 * math.sin((q - 11) * 5.5), 560, 90)
            p.text(960, 850, "?", 120, RED, count=False)


def scene_cancel_found(p, v, u, L):
    q = p.q
    k = p.stage(3, 4, 6, 9, 11, 12)
    if k == 0:
        small_phone(p, 260, 560, 1.0, "ok" if q > 2.2 else None)
        g = part(q, 1.15, 1.7)
        if q < 1.08:
            p.kafka(1150, 550, w=620, h=460)
            p.arrow(400, 800, 550, False)
        else:
            for i in (2, 1, 0):
                x = 960 + (i - 1) * 420 * g + 190
                pages(p, x - 180, 330, i, [(r, None) for r in range(5 if q < 2.7 or i != 1 else 6)], 360, 7)
            p.text(1150, 940, "Kafka", 60, BLUE)
        if 2.1 < q < 2.72:
            f = ease((q - 2.1) / .6)
            act(p, 380 + 770 * f, 520 + 170 * f - 160 * math.sin(math.pi * f), "dat", .9)
    elif k == 1:
        for i in range(3):
            x = 400 + i * 560
            row = min(5.9, (q - 3) * (6.2 - i * .7) + .3)
            pages(p, x - 230, 250, i, [(r, None) for r in range(6)], 400, 6, row)
            man(p, x + 120, 850, WHITE, .62, hat=True, look=-1)
    elif k == 2:
        row = interp(q, (4, 0), (5, .5), (5.85, 3.4))
        said = ("dat", "them", "dat", "dat")
        pages(p, 150, 300, 0, [(r, said[r]) for r in range(4)], 430, 5, row)
        if q < 5:
            p.clock(960, 540, 150, 2.4 + (q - 4) * .8)
            p.text(960, 780, "trưa mới nấu", 60)
        else:
            wall(p, 980, 300, ["bàn 2" if row > .9 else None, "bàn 7" if row > 2.4 else None, None, None], None, 520)
            p.arrow(680, 712, 430)
        kitchen(p, 1580, 580, .95, q > 5.7)
        if q > 5.7:
            p.arrow(1255, 1390, 560)
    elif k == 3:
        found = q > 6.55
        for i in range(3):
            pages(p, 130 + i * 580, 260, i, [(40 + r, "huy" if i == 1 and r == 3 else None) for r in range(6)], 430, 6)
        x, y = interp(q, (6.05, 340), (6.25, 480), (6.55, 960)), interp(q, (6.05, 350), (6.25, 600), (6.55, 519))
        if q < 7.08:
            lens(p, x, y, 95)
        if q > 7.1:
            p.box(700, 482, 442, 74, None, 14, RED, 7)
            for j, word in enumerate(("đúng mã", "đúng giờ")):
                if q > 7.15 + j * .4:
                    p.tick(720 + j * 300, 790, 32)
                    p.text(768 + j * 300, 790, word, 48, GREEN, "lm")
        if q > 8.1:
            small_phone(p, 200, 900, .42, "ok")
            p.arrow(270, 300 + 1300 * part(q, 8.1, 8.6), 910)
            if q > 8.6:
                p.tick(1660, 910, 40)
    elif k == 4:
        row = interp(q, (9, .4), (10.1, 1.2), (10.75, 4.2), (11, 5))
        pages(p, 640, 250, 1, [(41 + r, "huy" if r == 2 else None) for r in range(7)], 520, 7, row)
        man(p, 1500, 480, WHITE, 1.1, hat=True, look=-1)
        if q < 10:
            p.text(420, 520, "sót?", 90, RED)
        elif row > 3:
            p.tick(470, 443, 50)
            p.text(470, 550, "1 lần", 60, GREEN)
    elif k == 5:
        man(p, 420, 480, WHITE, 1.2, hat=True, look=1)
        g = part(q, 11.1, 11.4)
        p.box(740, 330 + 60 * (1 - g), 860, 360, mix(AMBER, WHITE, .75), 12, INK, 6)
        if q > 11.2:
            p.text(1170, 440, "không thấy đơn này", 64)
        if q > 11.6:
            p.text(1170, 570, "bỏ qua", 74, RED)
    else:
        wall(p, 700, 270, ["bàn 2", "bàn 7", "bàn 9", "bàn 4"], 1, 620)
        if q > 12.2:
            man(p, 1450, 520, WHITE, 1.2, hat=True, look=-1)
            p.bubble(1640, 330, "?")


def scene_rerun(p, v, u, L):
    q, run = p.q, L.runs[ONE]
    k = p.stage(1, 3, 5, 6, 9, 11, 13)
    if k == 0:
        small_phone(p, 260, 540, .95, "ok" if q > .5 else None)
        for i in range(3):
            y = 320 + i * 220
            book(p, 900, y, i, .95)
            kitchen(p, 1560, y + 10, .58, q > .6)
            if q > .25 + i * .1:
                link(p, (390, 540), (800, y), INK)
                link(p, (1000, y), (1430, y), BOOKS[i])
    elif k == 1:
        n = int(TOTAL * part(q, 1.05, 1.35))
        if q < 2:
            for i in range(n):
                x, y = 398 + i % 24 * 49, 235 + i // 24 * 42
                p.d.pieslice([w * diner.S for w in (x - 15, y + 8, x + 15, y + 38)], 180, 360, (BLUE, GREEN, AMBER, CHI)[i * 7 % 4])
                p.disc(x, y, 9, "#F0C9A0", INK, 2)
            for i, (a, at) in enumerate((("dat", 1.42), ("them", 1.58), ("huy", 1.82))):
                if q > at:
                    act(p, 600 + i * 360, 790, a, 1.3)
        else:
            p.line([(480, 560), (1440, 560)], INK, 10)
            f = part(q, 2.1, 2.6)
            act(p, 480, 440, "dat", 1.3)
            p.disc(480, 560, 20, GREEN, INK, 5)
            p.disc(480 + 960 * f, 560, 24, AMBER, INK, 5)
            if f == 1:
                act(p, 1440, 440, "huy", 1.3)
                p.disc(1440, 560, 24, RED, INK, 5)
                p.text(960, 660, "1 giây", 80)
    elif k == 2:
        left = TOTAL * (1 - part(q, 4.05, 4.5))
        shown = part(q, 3.05, 3.4) * TOTAL
        cells(p, lambda n: AMBER if n <= shown and TOTAL - n < left else None)
        if q > 3.4 and q < 4:
            act(p, 960, 850, "huy", 1.25)
        if q > 4.5:
            kitchen(p, 1130, 860, .52, False)
            p.text(780, 850, "0", 110, GREEN)
    elif k == 3:
        bar(p, 400, "bếp đọc", 60 * part(q, 5.1, 5.35), 75, GREEN, "60" if q > 5.35 else "")
        bar(p, 600, "sổ thêm", 40 * part(q, 5.5, 5.7), 75, AMBER, "40" if q > 5.7 else "")
        p.text(1060, 760, "dòng mỗi giây", 48, FADE)
        if q > 5.85:
            p.tick(1060, 880, 46)
    elif k == 4:
        t = interp(q, (6.08, 0), (6.9, run.end))
        red = q > 7.05
        cells(p, lambda n: (RED if red else AMBER) if run.lit(n, t) else None)
        if q < 7.05:
            p.text(960, 850, f"{comma(t)} giây", 60)
        else:
            p.text(960 if q < 8 else 420, 860, len(run.open), 120, RED)
        if q > 8.1:
            f = part(q, 8.1, 8.6)
            for i in range(5):
                x = 700 + i * 220
                if f * 5 > i:
                    p.bowl(x, 870, 1.05)
                    p.steam(x, 835, p.t * .5 + i)
    elif k == 5:
        if q < 10.08:
            f = part(q, 9.1, 9.6)
            for i in range(3):
                n = len(run.rows[i])
                x = 400 + i * 560
                strokes(p, x, 250, i, int(n * f))
            if f > .1:
                p.text(960, 930, int(720 * f), 90, GREEN if f == 1 else INK)
            if f == 1:
                p.tick(1130, 930, 40)
        else:
            for i in range(12):
                g = part(q, 10.05 + i * .05, 10.25 + i * .05)
                if g:
                    x, y = 560 + i % 4 * 270 + 14 * math.sin(i * 5), 330 + i // 4 * 180 - 200 * (1 - g)
                    p.box(x - 115, y - 60, 230, 120, mix(AMBER, WHITE, .8), 8, FADE, 4)
                    p.line([(x - 80, y - 20), (x + 70, y - 20)], FADE, 7)
                    p.line([(x - 80, y + 18), (x + 10, y + 18)], FADE, 7)
            if q > 10.5:
                p.text(960, 900, "bỏ qua", 80, RED)
    elif k == 6:
        for i, (n, at) in enumerate(((len(run.open), 0), (26, 11.35))):  # Lượt hai: artifacts/keys-run2.json.
            x = 480 + i * 960
            p.text(x, 280, f"lượt {i + 1}", 60)
            p.box(x - 260, 350, 520, 330, INK, 22)
            for j in range(n if q > at else 0):
                if i and j > n * part(q, 11.35, 11.6):
                    break
                p.box(x - 236 + j % 10 * 48, 374 + j // 10 * 72, 38, 60, RED, 6)
            if q > at and (not i or q > 11.6):
                p.text(x, 790, n, 120, RED)
        if q > 12.1:
            p.text(960, 510, "≠", 120, INK, count=False)
    else:
        g = part(q, 13.25, 13.7)
        if g < 1:
            cells(p, lambda n: (RED if n == 38 else mix(RED, INK, .75 * part(q, 13.1, 13.3))) if n in run.open else None, ring=38)
        x, y = 390 + 13 * 48 + 20 + (960 - 1034) * g, 215 + 48 + 20 + 290 * g
        if g:
            p.ticket(x, y, 38, .5 + 3 * g, WHITE)


def strokes(p, x, y, k, n, per=6):
    """Sổ chi chít: mỗi nét ngắn là một dòng đã ghi, đủ n nét."""
    p.box(x - 220, y, 440, 600, WHITE, 18, BOOKS[k], 8)
    p.box(x - 220, y - 22, 440, 40, BOOKS[k], 10, INK, 4)
    p.text(x, y - 3, k, 28, WHITE, count=False)
    rows = 54
    for i in range(n):
        a, b = x - 200 + i // rows * 68, y + 34 + i % rows * 10.2
        p.d.rectangle([v * diner.S for v in (a, b, a + 56, b + 5)], mix(BOOKS[k], INK, .25))


def scene_order_38(p, v, u, L):
    q, run = p.q, L.runs[ONE]
    k = p.stage(1, 5, 13, 14, 17)
    dat, huy = run.place[38, "dat"][1], run.place[38, "huy"][1]
    them = run.place[38, "them"][1]
    if k == 0:
        man(p, 620, 500, AMBER, 1.3, look=1)
        p.ticket(1230, 540, 38, 3.2 + .1 * math.sin(p.t * 3), WHITE)
    elif k == 1:
        t = interp(q, (1, 2.5), (1.6, run.sent[38, "dat"]), (2.5, run.sent[38, "them"]), (3.5, 3.6), (4.45, run.sent[38, "huy"]), (5, 3.802))
        small_phone(p, 230, 540, 1.0, "fail" if 3.3 < q else "ok" if q > 1.2 else None)
        now = bisect_right(run.dones[0], t)
        rows = [(now, None), None, (dat - 1, None)]
        if q > 1.6:
            rows.append((dat, "dat"))
        if q > 2.5:
            rows += [None, (them, "them")]
        pages(p, 560, 270, 0, rows, 470, 7, .5)
        seen = min(3, bisect_right(run.sents[1], t))
        pages(p, 1270, 270, 1, [(r, "huy" if r == huy else None) for r in range(seen)], 470, 7, None if not seen else 0)
        for a, start, goal in (("dat", 1.15, (840, 530)), ("them", 2.1, (840, 660)), ("huy", 4.0, (1540, 465))):
            f = (q - start) / .45
            if 0 < f < 1:
                f = ease(f)
                act(p, 330 + (goal[0] - 330) * f, 560 + (goal[1] - 560) * f - 90 * math.sin(math.pi * f), a, .9)
    elif k == 2:
        read, late = run.done[38, "huy"], run.done[38, "dat"]
        t = interp(q, (5, 3.802), (7, 3.83), (7.9, 3.89), (8.4, read + .001), (12.05, read + .02), (12.6, late + .001), (13, late + .05))
        marks = {}
        if t < late:
            marks[38, "dat"] = GREEN
        if t < read:
            marks[38, "huy"] = RED
        spot = flow(p, run, t, (0, 1), 60, 265, 195, marks=marks, clock=None, tail=True, hold=q < 12)
        for a in spot and marks or ():
            if (38, a[1]) in spot:
                cx, cy = spot[a]
                act(p, min(cx, 1305), cy, a[1], .6)
        cells(p, lambda n: RED if n == 38 and q > 12.6 else AMBER if run.lit(n, t) else None, 390, 610, 30, 24, 38)
        p.text(1340, 900, f"{comma(t)} giây", 76 if q < 11 or q > 12.6 else 76 + 12 * abs(math.sin(p.t * 2)), RED if 11 < q < 12 or q > 12.6 else INK)
        for i, y in enumerate((225, 420)):  # Hai người bếp, mỗi người nhìn vào quyển của mình.
            hop = 12 * abs(math.sin(p.t * 4)) if q < 6 or i == 0 and q < 7 or i == 1 and 7 < q < 8.4 else 0
            man(p, 1770, y + 25 - hop, WHITE, .4, hat=True, look=-2 if i == 1 and 9.05 < q < 10.05 else -1)
        if 6.08 < q < 8.05:
            i = int(q > 7.08)
            p.box(316, 166 + i * 195, 1078, 198, None, 28, RED, 6 + round(3 * abs(math.sin(p.t * 3))))
        if 8.4 < q < 12.05:
            f = part(q, 8.4, 8.65)
            drop = clamp((q - 10.1) / .4)
            act(p, 1580 + 60 * f, 470 + 220 * f + 260 * drop * drop, "huy", 1.0, drop > .5)
            if drop == 1:
                p.tick(1775, 950, 30, False)
        if 9.05 < q < 12.05:
            p.slot(1250, 610, 180, 140)
            p.text(1340, 680, "38?", 64, RED)
        if 9.05 < q < 10.05:  # Mắt người bếp lần xuống bảng.
            g = part(q, 9.1, 9.5)
            a, b = (1735, 450), (390 + 13 * 30 + 12, 610 + 30 + 12)
            for j in range(int(26 * g)):
                p.disc(a[0] + (b[0] - a[0]) * j / 25, a[1] + (b[1] - a[1]) * j / 25, 5, RED)
        if 12.6 < q:
            p.ticket(1340, 680, 38, 1.7, RED)
    elif k == 3:
        t = interp(q, (13.1, run.done[38, "dat"] + .05), (13.9, run.end))
        cells(p, lambda n: RED if n == 38 else AMBER if run.lit(n, t) else None, ring=38)
        p.text(700, 860, f"{comma(t)} giây", 60)
        p.ticket(1200, 860, 38, 1.5, RED)
    elif k == 4:
        for i, speed in enumerate((1.2, 2.9)):
            x = 330 + i * 760
            row = clamp((q - 14) * speed, .2, 6.8)
            pages(p, x, 250, i, [(r, None) for r in range(7)], 480, 7, row)
            for r in range(int(row)):
                p.tick(x + 420, 250 + 28 + 66 * (r + .5), 20)
        if q > 16.1:
            p.text(985, 520, "?", 130, RED, count=False)
        elif q > 15:
            for x in (270, 1650):
                p.line([(x, 330), (x, 640)], GREEN, 12)
                p.poly([(x, 690), (x - 32, 630), (x + 32, 630)], GREEN)
    else:
        g = part(q, 17.25, 17.7)
        torn(p, 960, 420, 38, g, 1.5, ("dat", "huy"))
        book(p, 560, 780, 0, 1.15)
        book(p, 1360, 780, 1, 1.15)
        if g == 1:
            link(p, (650, 540), (590, 645), BOOKS[0], 10)
            link(p, (1270, 565), (1330, 645), BOOKS[1], 10)
            p.text(960, 760, "ai?", 110, RED)


def scene_empty_key(p, v, u, L):
    q, run = p.q, L.runs[ONE]
    k = p.stage(1, 3, 6, 7, 10, 13, 14, 17)
    if k == 0:
        small_phone(p, 420, 540, 1.15, "ok")
        goal = [0, 2, 1, 1][min(3, int(q * 4))]
        for i in range(3):
            y = 320 + i * 220
            book(p, 1420, y, i, .95)
            link(p, (570, 540), (1310, y), BOOKS[i] if i == goal else mix(FADE, PAPER, .5), 11 if i == goal else 5)
    elif k == 1:
        if q < 2.05:
            slip(p, 960, 500, None, "dat", 1.5, q > 1.4)
            if q > 1.4:
                p.text(710, 700, "key", 90, RED)
        else:
            for i in range(3):
                book(p, 1520, 320 + i * 220, i, .95)
            for i in range(5):
                f = part(q, 2.1 + i * .13, 2.45 + i * .13)
                a = i % 2 == 0
                goal = 320 + (220 if a else 440)
                x, y = 330 + 1000 * f, 280 + i * 140
                y += (goal - y + (i // 2 - 1) * 22) * f
                p.ticket(x, y, "A" if a else "B", 1.2, WHITE if a else AMBER)
    elif k == 2:
        slip(p, 960, 520, "mã đơn" if 4.1 < q < 5.05 else None, "dat", 1.5, q > 5.05)
        if 4.1 < q < 5.05:
            p.text(710, 330, "bài trước", 60, FADE)
        if q > 5.05:
            p.text(710, 520, "trống", 76, RED)
        elif q < 4:
            lens(p, 1500 - 760 * part(q, 3.2, 3.8), 520, 120)
    elif k == 3:
        for i in range(3):
            book(p, 1400, 330 + i * 220, i, .95)
        n = min(9, int((q - 6.1) * 11))
        for j in range(max(0, n)):
            p.box(1180 - j // 3 * 90, 298 + j % 3 * 220, 74, 60, AMBER, 8, INK, 4)
        man(p, 420, 560, YOU, 1.1, look=1)
        p.box(720, 200, 830, 700, None, 80, FADE, 7)
        for i, r in enumerate((26, 16)):
            p.disc(660 - i * 62, 400 + i * 34, r, WHITE, FADE, 5)
    elif k == 4:
        stop = run.sents[0][-1]
        t = interp(q, (7.1, 0), (8, 1.2), (8.85, stop + .001))
        for i in range(3):
            n = bisect_right(run.sents[i], t)
            strokes(p, 400 + i * 560, 240, i, n)
            if i == 0 and q > 8:
                p.text(400, 920, n, 100, BOOKS[0])
            if i and q > 9.05:
                p.text(400 + i * 560, 920, 0, 100, RED)
    elif k == 5:
        # Một cỡ xe: đầy chuyến cho quyển 0 rồi mũi tên mới chuyển sang quyển 1.
        moved = q > 11.75
        goal = int(moved)
        n = int(interp(q, (10.1, 0), (11, 45), (11.6, 132), (11.75, 132))) if not moved else int(interp(q, (11.8, 0), (12.1, 10), (12.85, 132)))
        for i in range(3):
            book(p, 1560, 320 + i * 220, i, .95)
        small_phone(p, 230, 540, .85, "ok")
        p.box(470, 330, 740, 410, WHITE, 16, INK, 7)
        for j in range(n):
            p.box(490 + j % 12 * 58.5, 346 + j // 12 * 34.5, 48, 23, AMBER, 5)
        for wx in (620, 1060):
            p.disc(wx, 785, 44, NIGHT, INK, 7)
        if n < 132:  # Từng dòng ngắn ngủn chạy lên xe.
            for j in range(3):
                f = (p.t * 1.3 + j / 3) % 1
                p.box(330 + 110 * f, 528, 34, 23, AMBER, 5)
        if q > 11.05:
            link(p, (1230, 535), (1450, 320 + goal * 220), BOOKS[goal], 11)
    elif k == 6:
        top = run.peak(1)
        flow(p, run, interp(q, (13.1, 7), (13.75, top)), cap=150, hold=True)
    elif k == 7:
        a, b = run.line.index((38, "dat")), run.line.index((38, "huy"))
        lo, n = a - 4, b - a + 11
        seen = n * part(q, 14.05, 14.5)
        at = lambda i: 200 + (i - lo) * 1520 / n
        for i in range(lo, lo + n):
            if i - lo > seen:
                break
            c = BOOKS[run.place[run.line[i]][0]]
            special = i == a and q > 15.05 or i == b and q > 16.05
            h = 190 if special else 110
            p.box(at(i), 560 - h / 2, 1520 / n - 7, h, c, 6, INK if special else None, 5 if special else 0)
        cut = next(i for i in range(lo, lo + n) if run.place[run.line[i]][0] == 1)
        if seen >= n:
            p.line([(at(cut) - 3, 440), (at(cut) - 3, 680)], RED, 8)
            book(p, (at(lo) + at(cut)) / 2, 820, 0, .9)
            book(p, (at(cut) + at(lo + n)) / 2 + 20, 820, 1, .9)
        for i, a_, when in ((a, "dat", 15.05), (b, "huy", 16.05)):
            if q > when:
                x = at(i) + 10
                act(p, x, 330, a_, 1.1)
                p.line([(x, 390), (x, 455)], INK, 7)
    else:
        g = part(q, 18.1, 18.5)
        for i in (0, 2, 1):
            if i == 1 or g:
                machine(p, 960 + (i - 1) * 480 * g, 540, 1.9)


def scene_three_machines(p, v, u, L):
    q, run = p.q, L.runs[MANY]
    k = p.stage(3, 6, 8, 9, 11, 14)
    if k == 0:
        t = (q - 2) * 12
        for i, name in enumerate(sorted(run.apps)):
            y = 320 + i * 220
            if q > .2 + i * .22:
                machine(p, 800, y, 1.05)
            book(p, 1500, y, i, .95)
            if q > 2.05:
                sent = run.apps[name]  # Quyển mà máy này đang bám ở giây t của lượt chạy thật.
                goal = sent[max(0, bisect_right(sent, (t, 9)) - 1)][1]
                link(p, (915, y), (1390, 320 + goal * 220 + (i - 1) * 26), BOOKS[goal], 10)
        man(p, 260, 500, AMBER, 1.0, look=1)
        if 1.05 < q:
            for a, at, i in (("dat", 1.1, 0), ("huy", 1.55, 2)):
                f = part(q, at, at + .35)
                if f:
                    link(p, (385, 540 + (i - 1) * 40), (680, 320 + i * 220), ACT[a][1], 7)
                    act(p, 400 + 140 * f, 540 + (i - 1) * (60 + 110 * f), a, .8)
    elif k == 1:
        n = int(len(run.split) * part(q, 3.1, 3.7))
        w = int(len(run.wrong) * part(q, 4.1, 4.6))
        torn_, bad = set(run.split[:n]), set(run.wrong[:w])
        beat = .35 + .35 * math.sin(p.t * 4) if q > 5 else 0
        cells(p, lambda m: RED if m in bad else mix(AMBER, WHITE, beat) if m in torn_ else None)
        p.text(560, 860, f"{n} bị xé", 72, "#B87A1E")
        if q > 4.1:
            p.text(1000, 860, f"{w} sai", 72, RED)
        if q > 5.1:
            p.text(1360, 860, f"{n - w}?", 72, "#B87A1E")
    elif k == 2:
        book(p, 460, 340, 1, 1.0)
        book(p, 460, 720, 2, 1.0)
        kitchen(p, 1000, 345, .62, 6.45 < q < 6.8)
        kitchen(p, 1000, 725, .62, 7.6 < q < 7.9)
        p.arrow(570, 850, 340)
        p.arrow(570, 850, 720)
        p.box(1300, 330, 430, 430, INK, 22, WOOD, 12)
        f = interp(q, (6.1, 0), (6.45, 1), (6.75, 1), (6.95, 2))
        if q < 7.75:
            x, y = interp(f, (0, 180), (1, 850), (2, 1515)), interp(f, (0, 340), (1, 340), (2, 545))
            act(p, x, y, "dat", 1.0)
        g = interp(q, (7.15, 0), (7.6, 1), (7.75, 1), (7.9, 2))
        if g:
            act(p, interp(g, (0, 180), (1, 850), (2, 1515)), interp(g, (0, 720), (1, 720), (2, 545)), "huy", 1.0)
        if q > 7.88:
            p.tick(1515, 680, 44)
    elif k == 3:
        g = part(q, 8.1, 8.45)
        torn(p, 420, 500, None, .45 * g, 1.1)
        p.text(420, 740, "bị xé", 64)
        if q > 8.5:
            p.text(740, 500, "+", 110, INK, count=False)
            for i in range(int(18 * part(q, 8.5, 8.8))):
                p.box(860 + i % 3 * 110, 625 - i // 3 * 48, 98, 38, AMBER, 6, INK, 3)
            p.text(1020, 740, "đang ứ", 64)
        if q > 8.85:
            p.text(1290, 500, "=", 110, INK, count=False)
            p.tick(1520, 500, 100, False)
    elif k == 4:
        p.line([(420, 420), (1500, 420)], INK, 9)
        act(p, 420, 320, "dat", 1.1)
        x = 1500 if q < 10 else 420 + 500
        act(p, x, 320, "huy", 1.1)
        p.disc(420, 420, 18, GREEN, INK, 5)
        p.disc(x, 420, 18, RED, INK, 5)
        if q < 10.05:
            p.text(960, 700, "!", 260, RED, count=False)
        else:
            p.text(670, 480, "1 giây", 60)
            for i in range(int(30 * part(q, 10.2, 10.8))):
                p.tick(370 + i % 10 * 130, 640 + i // 10 * 120, 38, False)
    elif k == 5:
        busy = q > 12.05
        for i in range(30):
            x, y = 510 + i % 10 * 100, 250 + i // 10 * 130
            if i / 30 > (q - 11.1) / .7:
                break
            p.box(x - 42, y - 48, 84, 96, WHITE, 10, INK, 4)
            p.box(x - 42, y - 48, 84, 22, RED if busy and i == 29 else NIGHT, 8)
            if i < 29 or not busy:
                p.tick(x, y + 14, 22)
            else:
                p.tick(x, y + 14, 22, False)
        if q < 12.05:
            act(p, 520, 720, "dat", 1.1)
            p.line([(650, 720), (1270, 720)], INK, 9)
            act(p, 1400, 720, "huy", 1.1)
            p.text(960, 790, "vài phút", 60)
        else:
            table(p, 960, 800, 760)
            for i in range(3):
                dish(p, 740 + i * 220, 745, 1.0, ("phở", "cơm tấm", "phở")[i])
                p.steam(740 + i * 220, 690, p.t * .5 + i)
            if q > 13.1:
                f = part(q, 13.1, 13.6)
                p.box(510 - 52, 250 - 58, 104, 116, None, 14, RED, 8)
                for i in range(int(30 * f)):
                    x, y = 510 + i % 10 * 100, 250 + i // 10 * 130
                    p.poly([(x + 42, y + 6), (x + 42, y + 48), (x, y + 48)], RED)
    else:
        small_phone(p, 360, 520, 1.1, "ok")
        book(p, 960, 520, 0, 1.6)
        kitchen(p, 1540, 530, .95, False)
        p.arrow(500, 810, 520)
        p.arrow(1110, 1350, 520)
        i = int((q - 14) * 6) % 3
        p.text((360, 960, 1540)[i], 860, "?", 150, RED, count=False)


def scene_order_key(p, v, u, L):
    q, run = p.q, L.runs[ORDER]
    k = p.stage(2, 5, 8, 9, 10, 13, 17)
    if k == 0:
        man(p, 420, 480, WHITE, 1.2, hat=True, look=1)
        kitchen(p, 1580, 560, .8, False)
        g = part(q, .3, .65)
        p.box(800, 330 + 80 * (1 - g), 460, 380, mix(AMBER, WHITE, .75), 12, INK, 6)
        p.line([(850, 390), (1130, 390)], FADE, 8)
        if q > .55:
            act(p, 1030, 510, "huy", 1.3)
        if q > .75:
            p.text(1030, 645, "ghi tạm", 60)
        if q > 1.15:
            p.tick(1270, 330, 44)
    elif k == 1:
        many = q > 4.05
        for i in range(3):
            y = 320 + i * 220
            book(p, 1330, y, i, .9)
            kitchen(p, 1660, y + 6, .5, many)
            p.arrow(1420, 1550, y)
            if many:
                machine(p, 480, y, .9)
        if not many:
            machine(p, 200, 540, .9)
            slip(p, 720, 540, "mã đơn" if q > 3.5 else None, "dat", 1.15, q > 2.3)
            if q < 3:
                p.poly([(530, 420), (495, 355), (565, 355)], RED)
                p.line([(530, 270), (530, 350)], RED, 14)
            if q > 3.6:
                p.arrow(1110, 1230, 540)
        else:
            goal = 1
            for i, a in enumerate(ACT):  # Ba việc của một đơn vào ba máy khác nhau, ra cùng một quyển.
                y = 320 + i * 220
                f = clamp(p.t * .45 % 1.7 - i * .22)
                act(p, 620 + 570 * f, y + (320 + goal * 220 - y) * ease(f), a, .75)
            small_phone(p, 190, 540, .8, "ok")
            for x, at in ((190, 4.2), (480, 4.45), (1660, 4.75)):
                if q > at:
                    p.tick(x, 930, 40)
    elif k == 2:
        t = interp(q, (5.08, 0), (5.75, run.end))
        two = part(q, 7.1, 7.4)
        if q < 7.08:
            cells(p, lambda n: AMBER if run.lit(n, t) else None)
            if q < 5.8:
                p.text(960, 850, f"{comma(t)} giây", 60)
            else:
                for i, (word, at) in enumerate((("bị xé", 6.1), ("nấu oan", 6.5))):
                    if q > at:
                        p.text(560 + i * 640, 850, "0", 100, GREEN)
                        p.text(620 + i * 640, 850, word, 60, INK, "lm")
        else:
            for i in range(2):
                if i and two < .05:
                    break
                x = 480 + i * 960
                cells(p, lambda n: None, x - 336, 330, 28)
                p.text(x, 260, f"lượt {i + 1}", 60)
                p.text(x, 740, "0", 120, GREEN)
    elif k == 3:
        flow(p, run, interp(q, (8.05, 9), (9, 17.5)), cap=60, apps=3)
    elif k == 4:
        f = part(q, 9.1, 9.6)
        for i in range(3):
            n = len(run.rows[i])
            strokes(p, 400 + i * 560, 240, i, int(n * f))
            if f == 1:
                p.text(400 + i * 560, 930, n, 90, BOOKS[i])
    elif k == 5:
        if q < 12.08:
            for j in range(26):
                x = 190 + j * 60
                g = part(q, 11.05 + j * .01, 11.25 + j * .01)
                p.box(x, 500 + (j % 3 - 1) * 90 * (1 - g), 46, 62, AMBER, 7, INK, 3)
            if q > 11.55:
                p.tick(960, 720, 70, False)
        else:
            f = part(q, 12.1, 12.5)
            for i, a in enumerate(ACT):
                act(p, 960 + (i - 1) * (480 - 230 * f), 560, a, 1.1)
            if f > .9:
                p.line([(500, 470), (960, 250), (1420, 470)], BOOKS[1], 14)
                p.box(560, 470, 800, 200, None, 16, BOOKS[1], 12)
                p.text(960, 790, "đi cùng nhau", 72, BOOKS[1])
    elif k == 6:
        glad = 10 * abs(math.sin(p.t * 4)) if q < 14.05 else 0
        nod = 20 * abs(math.sin(p.t * 5)) if 15.1 < q < 15.9 else 0
        regret = part(q, 16.1, 16.4)
        man(p, 330, 440 - glad, CHI, .95, True, 1)
        man(p, 740, 440 - glad * .7, WOOD, .95, mood=1, look=1 if q > 14 else 0)
        man(p, 1590, 440 + nod, YOU, .95, mood=1 if q < 16.08 else -1, look=-1)
        if 14.1 < q < 16.08:
            message(p, 880, 200, 560, ["thêm một quyển", "nữa nhé?"], size=56)
        if 15.3 < q < 16.08:
            p.tick(1760, 330, 40)
        slide = part(q, 14.4, 14.85)
        for i in range(3):
            book(p, 600 + i * 240, 860, i, .95)
        if slide:
            book(p, 1320 + 760 * (1 - slide), 860, 3, .95)
        if regret:
            p.im = Image.blend(p.im, Image.new("RGB", p.im.size, INK), .5 * regret)
            p.d = ImageDraw.Draw(p.im)
            shake = 5 * math.sin(p.t * 45) if q < 16.6 else 0
            book(p, 1320 + shake, 860, 3, .95 + .25 * regret)
            zig = [(1330, 742), (1296, 790), (1340, 832), (1300, 880), (1345, 925), (1310, 978)]
            c = part(q, 16.35, 16.65)
            if c:
                p.line([(x + shake, y) for x, y in zig[:max(2, round(6 * c))]], RED, 10)
    else:
        building(p, 520, 580, s=1.0)
        shake = 10 * math.sin(p.t * 40)
        p.phone(1300 + shake, 560, None)
        for i in range(1 + int(p.t * 4) % 3):
            for s in (-1, 1):
                x = 1300 + s * (150 + i * 40)
                p.line([(x, 500 - i * 20), (x + s * 14, 560), (x, 620 + i * 20)], RED, 8)


def scene_company(p, v, u, L):
    q, run = p.q, L.runs[COMPANY]
    k = p.stage(3, 6, 7, 10, 12)
    if k == 0:
        building(p, 370, 580, range(1, 1 + int(1 + 5 * part(q, .05, .5))), s=1.05)
        if q < 1.05:
            n = int(100 * part(q, .3, .9))
            for i in range(n):
                p.box(700 + i % 10 * 58, 290 + i // 10 * 50, 46, 38, AMBER, 6)
            if n == 100:
                p.text(985, 860, "100 suất", 72)
            kitchen(p, 1600, 560, .7, False)
        elif q < 2.05:
            for i in range(5):
                x = 780 + i * 190
                p.ticket(x, 480, i + 1, 1.35, GREEN if q > 1.4 + i * .1 else WHITE)
            p.arrow(1560, 760, 620)
            p.text(1160, 730, "trước ra trước", 68)
        else:
            man(p, 900, 460, BLUE, 1.0, mood=-1, look=1)
            man(p, 1420, 460, RED, 1.0, mood=1, look=-1)
            p.ticket(900, 860, 1, 1.4, WHITE)
            p.ticket(1420, 860, 2, 1.4, WHITE)
            if q > 2.3:
                p.bowl(1580, 620, 1.1)
                p.steam(1580, 580, p.t * .5)
            if q > 2.6:
                p.bubble(1080, 280, "!")
    elif k == 1:
        if q < 4.05:
            man(p, 960, 480, YOU, 1.4, mood=1)
            p.tick(1230, 380, 60)
        elif q < 5.05:
            for i, a in enumerate(("dat", "huy")):
                f = part(q, 4.1 + i * .15, 4.4 + i * .15)
                slip(p, 960, 400 + i * 260 - 300 * (1 - f), "A", a, 1.3)
            if q > 4.65:
                p.line([(590, 480), (590, 580)], RED, 14)
        else:
            n = int(100 * part(q, 5.1, 5.7))
            for i in range(n):
                c, r = i % 20, i // 20
                c = 19 - c if r % 2 else c
                x, y = 250 + c * 75, 330 + r * 100
                if i:
                    pc, pr = (i - 1) % 20, (i - 1) // 20
                    pc = 19 - pc if pr % 2 else pc
                    p.line([(x + 26, y + 24), (276 + pc * 75, 354 + pr * 100)], INK, 6)
            for i in range(n):
                c, r = i % 20, i // 20
                c = 19 - c if r % 2 else c
                p.box(250 + c * 75, 330 + r * 100, 52, 48, AMBER, 7, INK, 3)
    elif k == 2:
        slip(p, 460, 330, "mã công ty" if q > 6.15 else None, None, 1.05)
        for i in range(3):
            kitchen(p, 1600, 405 + i * 220, .5, i == 0 and q > 6.65)
        n = int(36 * part(q, 6.35, 6.7))
        for i in range(n):
            f = clamp((q - 6.35 - i * .012) / .3)
            x, y = 300 + i % 9 * 56, 560 + i // 9 * 60
            p.box(x + (1090 - x) * ease(f), y + (385 - y) * ease(f), 46, 40, AMBER, 6, INK, 3)
        for i in range(3):
            book(p, 1130, 400 + i * 220, i, .9)
        p.arrow(1220, 1480, 400, q > 6.65)
        if q > 6.65:
            f = p.t * .8 % 1
            p.box(1230 + 210 * f, 380, 46, 40, AMBER, 6, INK, 3)
    elif k == 3:
        # Mỗi cột là một phần tư giây của lượt chạy thật.
        x0, w = 330, 1260
        g = interp(q, (7.2, 0), (7.95, .5), (8.6, 6.01))
        show = part(q, 9.1, 9.45)
        p.line([(x0, 800), (x0 + w, 800)], INK, 8)
        count = [[0, 0] for _ in range(24)]
        for n in run.floor:
            t = run.sent[n, "dat"]
            if t <= g:
                c = count[min(23, int(t * 4))]
                firm = bool(run.floor[n])
                c[firm] += 1
        for i, (walk, firm) in enumerate(count):
            x = x0 + i * w / 24 + 5
            for j in range(walk + firm):
                hot = j >= walk
                p.box(x, 776 - j * 40, w / 24 - 10, 33, mix(FADE, AMBER, show) if hot else FADE, 5)
        if q > 8.1:
            p.text(x0 + w, 860, "6 giây", 60)
        if 8.6 < q:
            p.text(x0 + 100, 860, "240 suất", 60)
        if q > 9.45:
            p.text(850, 280, "100 của công ty", 60, "#B87A1E")
    elif k == 4:
        ok = q > 11.05
        row = (q - 10) * 2.6
        pages(p, 200, 270, 0, [(r, None) for r in range(7)], 460, 7, min(6.9, row + .5))
        p.arrow(760, 920, 540)
        kitchen(p, 1110, 550, .85, True)
        for i in range(min(5, int(row))):
            p.box(1370, 270 + i * 128, 330, 112, WHITE, 16, INK, 4)
            p.text(1440, 326 + i * 128, i + 1, 56, INK, count=False)
            p.bowl(1540, 320 + i * 128, .62)
            if ok:
                p.tick(1640, 326 + i * 128, 28)
    else:
        table(p, 960, 760, 1300)
        man(p, 700, 470, LAN, 1.0, True, -1 if q > 12.5 else 0, 1)
        kitchen(p, 1450, 590, .85, True)
        if q > 12.4:
            p.bubble(900, 300, "…")


def scene_hot_partition(p, v, u, L):
    q, run = p.q, L.runs[COMPANY]
    lan, phu = 171, 172
    k = p.stage(5, 9, 10, 11, 12, 13, 14)
    if k == 0:
        lw, pw = run.wait(lan), run.wait(phu)
        gap = run.sent[phu, "dat"] - run.sent[lan, "dat"]
        t = interp(q, (1.1, -.01), (1.3, 0), (1.8, gap), (2.1, gap), (2.5, gap + pw), (3.05, gap + pw + .01), (3.75, lw))
        for x, color, name, at, w, hair in ((430, LAN, "chị Lan", 0, lw, True), (1110, PHU, "anh Phú", gap, pw, False)):
            fed = t >= at + w
            man(p, x, 370, color, .85, hair, 1 if fed and x > 900 else -1 if q > 3.4 and x < 900 else 0)
            if q < 4.08:
                p.text(x, 660, name, 52, color)
            small_phone(p, x + 215, 440, .62, "ok" if q > 1.1 and t >= at else None)
            if fed:
                p.bowl(x + 400, 450, 1.1)
                p.steam(x + 400, 410, p.t * .5)
        if q > 1.3:
            for y, at, w, c in ((790, 0, lw, LAN), (900, gap, pw, PHU)):
                p.box(330, y - 34, 1000, 68, mix(PAPER, INK, .08), 14)
                if t >= at:
                    p.box(330 + at / 3 * 1000, y - 34, max(16, (min(t - at, w)) / 3 * 1000), 68, c, 8)
            if q > 2.5:
                p.text(1360, 900, "dưới 0,1 giây", 54, PHU, "lm")
            if q > 3.75:
                p.text(1360, 790, f"{comma(lw)} giây", 54, LAN, "lm")
        if q > 4.1:
            p.box(530, 176, 430, 112, WHITE, 40, INK, 6)
            p.text(745, 230, "chị làm gì sai?", 48)
    elif k == 1:
        peak = run.peak(0)
        t = interp(q, (5.08, 0), (6, 1.0), (6.75, peak), (8.05, peak), (8.95, 6.2))
        firm = lambda x: AMBER if run.floor[x[0]] else FADE
        flow(p, run, t, cap=60, color=firm, hold=6.75 < q < 8.05, clock=960)
        for x, word, c, at in ((560, "khách lẻ", FADE, 5.15), (1160, "công ty", AMBER, 6.1)):
            if at < q < 7.05:
                p.box(x, 838, 44, 44, c, 6)
                p.text(x + 62, 858, word, 48, INK, "lm")
        if 7.1 < q < 8.05:
            for y in (490, 695):
                p.text(960, y, "≤ 6", 80, GREEN)
    elif k == 2:
        man(p, 380, 480, LAN, 1.1, True, 0, 1)
        for i in range(3):
            book(p, 1480, 320 + i * 220, i, 1.05)
        f = part(q, 9.2, 9.75)
        if f == 1:
            p.box(1380, 200, 200, 240, None, 20, RED, 9)
        p.ticket(interp(f, (0, 700), (1, 1270)), interp(f, (0, 560), (1, 320)), lan, 1.7, WHITE)
    elif k == 3:
        t = run.sent[lan, "dat"] + .001
        line = run.waiting(0, t)
        book(p, 1430, 330, 0, 1.0)
        kitchen(p, 1700, 340, .5, True)
        p.arrow(1520, 1600, 330)
        for i, x in enumerate(line):  # Đúng những người đang đứng trước chị Lan lúc chị bấm.
            c, y = i % 14, 290 + i // 14 * 150
            c = 13 - c if i // 14 % 2 else c
            if i / len(line) < (q - 10.05) / .4:
                head(p, 1290 - c * 82, y, 25, LAN if x[0] == lan else AMBER if run.floor[x[0]] else FADE)
                if x[0] == lan:
                    p.box(1290 - c * 82 - 40, y - 34, 80, 112, None, 16, RED, 6)
        if q > 10.5:
            p.text(560, 940, "công ty", 60, "#B87A1E")
            p.text(1180, 940, "chị Lan", 60, LAN)
    elif k == 4:
        g = part(q, 11.15, 11.7)
        n = 0
        for i, m in enumerate(L.walkin):
            x, y = 262 + i % 20 * 74, 235 + i // 20 * 88
            bad = m in L.slow and i / len(L.walkin) < g
            n += bad
            head(p, x, y, 19, LAN if m == lan and bad else RED if bad else FADE)
        if n:
            p.text(960, 920, f"{n} khách lẻ", 80, RED)
    elif k == 5:
        for i in range(3):
            x = 400 + i * 560
            if i == 0:
                for j in range(5):
                    f = (p.t * .5 + j * .2) % 1
                    pts = [(x - 120 + j * 60 + 12 * math.sin(m / 2 + p.t * 5 + j), 360 - 110 * f - m * 9) for m in range(8)]
                    p.line(pts, mix(RED, PAPER, f), 9)
                p.box(x - 175, 395, 350, 430, mix(RED, PAPER, .55 + .15 * math.sin(p.t * 4)), 40)
            book(p, x, 610, i, 1.7)
        if q > 12.2:
            p.text(960, 930, "partition nóng", 80, RED)
    elif k == 6:
        for i in range(10):
            x = 240 + i * 160
            s = part(q, 13.05 + i * .02, 13.15 + i * .02)
            if s:
                quyen(p, x, 780, 0, .85, False, BLUE if i == 3 else mix(BLUE, PAPER, .55))
        for j in range(100):
            f = clamp((q - 13.35 - j * .003) / .25)
            x, y = 640 + j % 20 * 34, 240 + j // 20 * 46
            if f < 1:
                p.box(x + (720 - x) * ease(f), y + (720 - y) * ease(f), 27, 36, AMBER, 5)
        if q > 13.85:
            p.box(630, 670, 180, 220, None, 20, RED, 10)
    else:
        if q < 15.08:
            s = 1.2 + .5 * part(q, 14.1, 14.5)
            p.box(960 - 370 * s, 540 - 130 * s, 740 * s, 260 * s, mix(AMBER, WHITE, .4), 40, INK, 8)
            p.text(960, 535, "mã công ty", round(100 * s))
        else:
            g = part(q, 15.2, 15.7)
            for i in range(100):
                x, y = 960 + (i % 20 - 9.5) * (58 + 20 * g), 540 + (i // 20 - 2) * (78 + 34 * g)
                p.box(x - 29, y - 39, 58 - 6 * g, 78 - 12 * g, mix(AMBER, WHITE, .4), 4 + 6 * g, INK if g else None, 4 if g else 0)


def hundred(p, L, bad, x=510, y=215, size=1.0, limit=100):
    """Một trăm suất của công ty theo đúng thứ tự đặt; bad(n) trả về màu."""
    for i, n in enumerate(L.firm[:limit]):
        cx, cy = x + i % 10 * 92 * size, y + i // 10 * 62 * size
        p.box(cx, cy, 78 * size, 50 * size, bad(n), 8, INK, 3)


def scene_split_small(p, v, u, L):
    q, run = p.q, L.runs[SMALL]
    k = p.stage(1, 4, 7, 9, 11)
    if k == 0:
        slip(p, 960, 330, "mã công ty" if q < .45 else "mã đơn", None, 1.2, .4 < q)
        f = part(q, .5, .9)
        for i in range(3):
            book(p, 520 + i * 440, 830, i, .95)
        for i in range(30):
            goal = 520 + (i * 7 % 3) * 440 + (i % 5 - 2) * 34
            x, y = 640 + i % 15 * 44, 480 + i // 15 * 50
            p.box(x + (goal - x) * f, y + (640 + i // 15 * 34 - y) * f, 32, 32, AMBER, 5, INK, 3)
    elif k == 1:
        t = interp(q, (1.08, 0), (2, 3.6), (3, 4.8), (3.75, run.end))
        flow(p, run, t, cap=60, color=lambda x: AMBER if run.floor[x[0]] else FADE, clock=None, y0=270)
        p.text(560, 890, f"{comma(t)} giây", 60)
        if q > 2.2:
            p.text(1180, 890, f"lâu nhất {comma(max(run.wait(n) for n in run.floor))} giây", 60, GREEN)
        if q > 3.8:
            p.tick(760, 890, 38)
    elif k == 2:
        if q < 5.05:
            building(p, 480, 580)
            p.phone(1330 + 10 * math.sin(p.t * 40), 560, None)
            for i in range(1 + int(p.t * 4) % 3):
                for s in (-1, 1):
                    x = 1330 + s * (150 + i * 40)
                    p.line([(x, 500 - i * 20), (x + s * 14, 560), (x, 620 + i * 20)], RED, 8)
        else:
            order = [n for n in L.firm if n in L.passed]
            n = int(len(order) * part(q, 5.35, 5.8))
            bad = set(order[:n])
            glow = .3 * abs(math.sin(p.t * 2.5)) if q > 6 else 0
            hundred(p, L, lambda m: mix(RED, WHITE, glow) if m in bad else mix(AMBER, WHITE, .35), 210)
            if n:
                p.text(1430, 440, n, 200, RED)
            if q > 5.8:
                p.text(1430, 600, "bị vượt", 72)
            if q > 6.2:
                p.tick(1430, 740, 52, False)
    elif k == 3:
        for i in range(6):
            y = 230 + i * 125
            f = (p.t * (.16 + i * 37 % 5 * .05) + i * .31) % 1
            p.line([(330, y), (1500, y)], mix(FADE, PAPER, .3), 6)
            p.ticket(330 + 1080 * f, y, None, .95, AMBER)
            quyen(p, 1590, y, 0, .5, False, BOOKS[i * 2 % 3])
        if q > 8.1:
            man(p, 180, 480, YOU, .8, look=1)
            p.tick(180, 800, 44)
    elif k == 4:
        p.line([(960, 230), (960, 900)], FADE, 6)
        if q > 9.1:
            p.box(250, 240, 500, 150, mix(AMBER, WHITE, .4), 24, INK, 6)
            p.text(500, 312, "key to", 76)
            for i in range(24):
                g = part(q, 9.15 + i * .01, 9.3 + i * .01)
                if g:
                    p.box(230 + i % 8 * 70, 500 + i // 8 * 62, 58, 48, RED, 7)
            p.text(500, 780, "kẹt", 80, RED)
        if q > 9.5:
            for i in range(5):
                p.box(1200 + i * 85, 270, 68, 90, mix(AMBER, WHITE, .4), 10, INK, 5)
            p.text(1420, 440, "key nhỏ", 76)
            for i, n in enumerate((2, 1, 4, 3)):
                p.ticket(1210 + i * 140, 600 + 20 * math.sin(p.t * 3 + i * 2), n, 1.05, WHITE)
            p.text(1420, 780, "loạn", 80, RED)
        if q > 10.1:
            man(p, 960, 480, YOU, .9, mood=-1, look=math.sin(p.t * 3))
            p.box(860, 860, 200, 100, PAPER, 10)
    else:
        man(p, 420, 500, YOU, 1.1, look=1)
        small_phone(p, 640, 620, .5, "ok")
        building(p, 1500, 580, s=.95)
        p.arrow(740, 1260, 620, False)
        p.bubble(960, 420, "?")


def scene_ask_again(p, v, u, L):
    q, run = p.q, L.runs[FLOOR]
    k = p.stage(2, 5, 8, 10, 11, 12, 13, 16)
    size = {f: sum(run.floor[n] == f for n in L.firm) for f in range(1, 6)}
    if k == 0:
        laugh = 14 * abs(math.sin(p.t * 6)) if 1.15 < q < 1.75 else 0
        man(p, 330, 560, YOU, 1.1, look=1)
        man(p, 1590, 560 - laugh, NIGHT, 1.1, True, 0 if q < 1.1 else 1, -1)
        small_phone(p, 520, 680, .45, "ok")
        small_phone(p, 1400, 680, .45, "ok")
        for i in range(5):  # Tiếng nói chạy qua đường dây, tới lượt ai thì chạy từ phía người đó.
            f = (p.t * .6 + i / 5) % 1
            p.disc(600 + 720 * (f if q < 1.08 else 1 - f), 680, 6 + 9 * math.sin(math.pi * f), GREEN if q < 1.08 else NIGHT)
        if q < 1.08:
            message(p, 560, 240, 800, ["cần đúng thứ tự", "để làm gì ạ?"][:1 + (q > .45)], mix(GREEN, WHITE, .7), 60)
        else:
            p.box(1130, 270, 260, 130, WHITE, 50, INK, 6)
            for i in range(3):
                p.disc(1200 + i * 60, 335 - 12 * abs(math.sin(p.t * 5 + i)), 13, INK)
    elif k == 1:
        here = 1 + min(4, int((q - 2.05) * 5.2)) if q < 3 else None
        lit = (here,) if here else (2,) if q < 4.05 else (2, 5)
        ys = building(p, 700, 590, lit, 1.05, True, 3)
        if here:
            y = ys[here]
            p.box(980, y - 40, 150, 84, WHITE, 10, INK, 5)
            for i in range(3):
                p.box(992 + i * 44, y - 30, 38, 28, AMBER, 5)
                p.box(992 + i * 44, y + 4, 38, 28, AMBER, 5)
            for wx in (1010, 1100):
                p.disc(wx, y + 56, 14, NIGHT)
        elif q < 4.05:
            link(p, (930, ys[2]), (1090, 500), INK, 6)
            for x, n, fed, c in ((1210, 1, False, BLUE), (1530, 2, True, RED)):
                man(p, x, 420, c, .8, mood=1 if fed else -1, look=-1 if fed else 1)
                p.ticket(x, 730, n, 1.15, WHITE)
                if fed and q > 3.4:
                    p.box(x + 70, 500, 120, 80, AMBER, 10, INK, 5)
                    p.steam(x + 130, 485, p.t * .5)
        else:
            p.line([(1130, ys[2]), (1130, ys[5])], FADE, 8)
            for f in (2, 5):
                p.line([(940, ys[f]), (1130, ys[f])], FADE, 8)
            p.tick(1130, (ys[2] + ys[5]) / 2, 60, False)
            if q > 4.4:
                man(p, 1480, 480, NIGHT, 1.0, True, 1)
    elif k == 2:
        p.cuts.append(5.6)
        if q < 5.6:  # Một cặp mẫu: suất đặt sau nhảy qua đầu suất đặt trước.
            mine, over = next(x for x in L.passed.values() if x[0] != x[1])
            f = part(q, 5.2, 5.45)
            p.arrow(420, 1500, 720)
            for x, y, f_, c in ((1080, 540, mine, AMBER), (interp(f, (0, 700), (1, 1440)), 540 - 230 * math.sin(math.pi * f), over, WHITE)):
                p.box(x - 150, y - 80, 300, 160, c, 20, INK, 6)
                p.text(x, y - 2, f"tầng {f_}", 72)
            return
        same = q > 6.1
        rest = part(q, 7.1, 7.5)
        shown = 29 * part(q, 5.62, 5.9)
        n = 0
        for i, (m, (mine, over)) in enumerate(L.passed.items()):
            if i >= shown:
                break
            x, y = 300 + i % 10 * 147, 300 + i // 10 * 185
            hit = mine == over and same and i < 29 * part(q, 6.1, 6.6)
            n += hit
            c = RED if hit else mix(AMBER, GREEN if mine != over else AMBER, rest * .75)
            p.ticket(x - 14, y, mine, .95, c)
            p.disc(x + 48, y - 40, 29, WHITE, INK, 4)
            p.text(x + 48, y - 42, over, 32, count=False)
        if q > 6.6:
            p.text(700 if q > 7.4 else 960, 880, f"{n} cùng tầng", 72, RED)
        elif q < 6:
            p.text(960, 880, "29 suất bị vượt", 64)
        if q > 7.4:
            p.text(1290, 880, "20 khác tầng", 64, GREEN)
    elif k == 3:
        g = part(q, 9.1, 9.6)
        seat = {f: 0 for f in size}
        for i, n in enumerate(L.firm):
            f = run.floor[n]
            x0, y0 = 220 + i * 14.8, 540
            x1, y1 = 430 + seat[f] * 56, 850 - (f - 1) * 140
            seat[f] += 1
            p.box(x0 + (x1 - x0) * g, y0 + (y1 - y0) * g - 25, 12 + 32 * g, 50, AMBER, 4 + 3 * g, INK if g > .5 else None, 3 if g > .5 else 0)
        if g > .9:
            for f in size:
                p.text(330, 850 - (f - 1) * 140, f"tầng {f}" if f == 5 else f, 52)
        elif q > 8.4 and q < 9.05:
            p.tick(960, 720, 60, False)
    elif k == 4:
        slip(p, 960, 400, "mã công ty" if q < 10.4 else "công ty·T2", None, 1.6, q > 10.4)
        if q > 10.6:
            for i in range(5):
                g = part(q, 10.6 + i * .05, 10.75 + i * .05)
                p.box(420 + i * 220, 700 + 200 * (1 - g), 190, 100, mix(AMBER, WHITE, .5), 14, INK, 5)
                p.text(515 + i * 220, 748 + 200 * (1 - g), f"T{i + 1}", 56)
    elif k == 5:
        # Từng tầng ra đúng thứ tự: đọc lại thứ tự làm xong của lượt chạy thật.
        t = interp(q, (11.1, .9), (11.75, 5))
        for f in size:
            y = 850 - (f - 1) * 140
            p.text(330, y, f"tầng {f}" if f == 5 else f, 52)
            mine = [n for n in L.firm if run.floor[n] == f]
            for i, n in enumerate(mine):
                done = run.done[n, "dat"] <= t
                p.box(430 + i * 52, y - 28, 42, 56, GREEN if done else mix(AMBER, WHITE, .4), 7, INK, 3)
            if q > 11.78:
                p.tick(430 + len(mine) * 52 + 40, y, 28)
    elif k == 6:
        t = interp(q, (12.08, 0), (12.9, run.end))
        flow(p, run, t, cap=60, color=lambda x: AMBER if run.floor[x[0]] else FADE, clock=None, y0=270)
        p.text(560, 890, f"{comma(t)} giây", 60)
        if q > 12.4:
            p.text(1180, 890, f"lâu nhất {comma(max(run.wait(n) for n in run.floor))} giây", 60, GREEN)
    elif k == 7:
        home = {f: next(run.place[n, "dat"][0] for n in L.firm if run.floor[n] == f) for f in size}
        for i in range(3):
            book(p, 1130, 320 + i * 220, i, .95)
            p.arrow(1230, 1450, 320 + i * 220, q > 15.05)
            kitchen(p, 1590, 326 + i * 220, .55, q > 15.05)
        for f in size:
            y = 850 - (f - 1) * 140
            g = part(q, 13.05 + f * .07, 13.25 + f * .07)
            p.box(330, y - 52, 190, 104, mix(AMBER, WHITE, .5), 14, INK, 5)
            p.text(425, y - 2, f"T{f}", 56)
            if g:
                goal = 320 + home[f] * 220
                link(p, (530, y), (530 + 490 * g, y + (goal - y) * g), BOOKS[home[f]], 9)
        if 13.6 < q < 15:
            p.box(1030, 200, 200, 236, None, 20, RED, 8)
        if 14.1 < q < 15:
            p.text(800, 270, "?", 150, RED, count=False)
        if q > 15.3:
            for i in range(3):
                p.tick(1740, 326 + i * 220, 34)
    else:
        nod = 14 * abs(math.sin(p.t * 4)) if q > 16.45 else 0
        man(p, 480, 500, YOU, 1.15, mood=1, look=1)
        p.box(660, 560, 190, 230, WHITE, 12, INK, 5)
        for i, h in enumerate((50, 90, 130)):
            p.box(690 + i * 46, 760 - h, 34, h, GREEN, 5)
        man(p, 1330, 500 + nod, WOOD, 1.15, mood=1, look=-1)
        if q > 16.45:
            p.box(1500, 190, 240, 260, WHITE, 50, INK, 6)
            book(p, 1620, 320, 3, .9)


def scene_smallest_group(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 3, 6, 8, 10)
    if k == 0:
        man(p, 400, 520, WOOD, 1.2, mood=1, look=1)
        for i in range(4):
            x = 800 + i * 270
            if i < 3:
                book(p, x, 540, i, 1.15)
            elif q < .45:
                p.slot(x - 86, 425, 172, 230)
            else:
                book(p, x, 540 - 300 * (1 - part(q, .45, .65)), 3, 1.15)
    elif k == 1:
        man(p, 400, 520, WOOD, 1.2, look=1)
        man(p, 1520, 520, YOU, 1.2, look=-1)
        if q > 1.4:
            p.text(960, 500, "key = ?", 130, RED)
    elif k == 2:
        man(p, 330, 520, YOU, 1.1, look=1)
        g = part(q, 2.35, 2.65)
        for i, a in enumerate(("dat", "huy")):
            x = 800 + (i if g < .5 else i) * 340 + (340 * g if i == 0 else -340 * g)
            act(p, x, 480 + (90 if i else -90) * math.sin(math.pi * g), a, 1.35)
        p.arrow(680, 1270, 640)
        if g == 1:
            man(p, 1580, 480, AMBER, 1.0, mood=-1, look=-1)
            p.tick(970, 760, 54, False)
    elif k == 3:
        a = part(q, 3.1, 3.5)
        ring(p, 960, 570, 700, 370, INK if q < 4 else FADE, mix(NIGHT, WHITE, .85), 8)
        p.text(960, 260, "công ty", 60, INK if q < 4 else FADE)
        hot = q > 5.05
        ring(p, 960, 625, 480, 265, "#B87A1E" if hot else FADE, mix(AMBER, WHITE, .45 if hot else .85), 14 if hot else 6)
        p.text(960, 420, "một tầng", 64 if hot else 56, INK if hot else FADE)
        mid = 4.05 < q < 5.05
        ring(p, 960, 700, 330, 150, GREEN if mid or q < 4 else FADE, mix(GREEN, WHITE, .55 if mid else .85), 14 if mid else 6)
        p.text(960, 610 if q > 3.5 else 610, "một đơn", 56, INK if mid else FADE)
        for i, x in enumerate((-1, 1)):
            far = (1 - a) * 260
            act(p, 960 + x * (110 + far), 715, ("dat", "huy")[i], .85)
    elif k == 4:
        move = part(q, 6.45, 6.85)
        ys = building(p, 480, 580, (2, 5), 1.0, True, 2)
        x = interp(move, (0, 610), (.25, 780), (.75, 780), (1, 610))
        y = interp(move, (0, ys[2]), (.25, ys[2]), (.75, ys[5]), (1, ys[5]))
        head(p, x, y - 10, 30, "#B5561C")
        if q > 7.08:
            for i, (word, a, at) in enumerate((("T2", "dat", 7.1), ("T5", "huy", 7.3))):
                if q > at:
                    y = 360 + i * 300
                    slip(p, 1080, y, word, a, .8)
                    g = part(q, at + .15, at + .35)
                    if g > .05:
                        link(p, (1360, y), (1360 + 190 * g, y), BOOKS[i], 9)
                    quyen(p, 1650, y, 0, .95, False, BOOKS[i])
            p.text(1080, 880, "chưa thử", 56, FADE)
        else:
            link(p, (860, ys[2]), (860, ys[5]), "#B5561C", 9)
    elif k == 5:
        wob = 26 * math.sin(p.t * 5)
        slip(p, 960, 380 + wob * .6, "số tầng", None, 1.3)
        for i in (-1, 1):
            p.line([(960 + i * 470, 350 + wob * .6), (960 + i * 500, 380 + wob * .6), (960 + i * 470, 410 + wob * .6)], RED, 9)
        p.disc(1560, 380, 46, AMBER)
        p.text(1560, 377, "?", 64, WHITE, count=False)
        if q > 9.05:
            slip(p, 960, 720, "mã đơn", None, 1.3)
            p.tick(1560, 720, 46)
        elif q > 8.1:
            act(p, 620, 720, "dat", 1.2)
            p.line([(770, 720), (770 + 380 * (.3 + .25 * math.sin(p.t * 2)), 720)], INK, 9)
            p.slot(1180, 662, 250, 116)
    else:
        slip(p, 960, 320, "mã đơn", None, 1.2)
        for i in range(4):
            x = 420 + i * 360
            if i < 3:
                book(p, x, 700, i, 1.25)
            else:
                p.slot(x - 95, 575, 190, 250)
                g = part(q, 10.4, 10.8)
                if g:
                    book(p, x, 700 - 60 * (1 - g), 3, 1.25)
        if q > 10.7:
            p.text(1720, 520, "?", 150, RED, count=False)


def four(p, run, t, clock=930, **more):
    """Buổi có bốn bếp đứng sẵn: quyển 3 chỉ hiện sau khi thêm, bếp thứ tư chỉ có việc sau khi được giao sổ."""
    grown = t >= run.marks["GROWN"]
    flow(p, run, t, (0, 1, 2, 3) if grown else (0, 1, 2), 150, 255, 165, 140, clock=clock, off=() if t >= run.marks["ASSIGNED"] else (3,), apps=3, **more)
    if not grown:
        kitchen(p, 1580, 752, .42, False)


def scene_fourth_book(p, v, u, L):
    q, run = p.q, L.runs[GROW]
    k = p.stage(2, 3, 8, 9, 11, 12, 13)
    if k == 0:
        kitchen(p, 960, 380, .95, True)
        for i in range(4):
            x = 420 + i * 360
            g = part(q, .35, .7) if i == 3 else 1
            if g:
                book(p, x + 500 * (1 - g), 790, i, 1.1)
        if q > 1.1:
            man(p, 330, 400, WOOD, .85, mood=1, look=1)
            p.tick(480, 330, 40)
    elif k == 1:
        slip(p, 960, 280, "mã đơn", None, 1.1)
        book(p, 1480, 660, 1, 1.4)
        for i, a in enumerate(ACT):
            f = part(q, 2.2 + i * .15, 2.55 + i * .15)
            act(p, interp(f, (0, 380), (1, 1180)), 530 + i * 130, a, 1.05)
        if q > 2.85:
            p.tick(1650, 500, 44)
    elif k == 2:
        grown, given = run.marks["GROWN"], run.marks["ASSIGNED"]
        t = interp(q, (3.08, 0), (4, 4.4), (4.95, 4.95), (5.35, grown), (6, 5.6), (7, 8.6), (7.65, given), (8, given + .7))
        four(p, run, t)
        if 4.1 < q and t < grown:
            p.box(1480, 672, 200, 156, None, 24, RED, 8)
            p.slot(330, 685, 1050, 134)
        elif t < grown + 1.2 and q > 5:
            p.box(318, 673, 1074, 154, None, 28, RED, 8)
        elif grown < t < given + .5 and q > 6:
            p.box(1480, 672, 200, 156, None, 24, GREEN if t >= given else RED, 8)
    elif k == 3:
        a, b = L.runs[KEEP].end, run.end
        for y, name, value, c, at in ((430, "ba quyển", a, BLUE, 8.1), (640, "thêm quyển", b, BOOKS[3], 8.45)):
            bar(p, y, name, value * part(q, at, at + .3), 15.9, c, f"{comma(value)} giây" if q > at + .3 else "", w=800)
            if q > at + .3:
                p.text(1690, y, "lượt 1", 46, NIGHT, "lm")
    elif k == 4:
        t = interp(q, (9.08, run.marks["ASSIGNED"] + .7), (9.45, run.end))
        over = t >= run.end
        cells(p, lambda n: (RED if over else AMBER) if run.lit(n, t) else None)
        if not over:
            p.text(960, 850, f"{comma(t)} giây", 60)
        elif q > 9.5:
            p.text(300 if q > 10 else 960, 870, len(run.open), 130, RED)
            if q > 10.1:
                for i in range(8):
                    if part(q, 10.1, 10.7) * 8 > i:
                        p.bowl(480 + i * 160, 880, .95)
                        p.steam(480 + i * 160, 848, p.t * .5 + i)
    elif k == 5:
        for i, n in enumerate(sorted(run.open)):
            g = part(q, 11.05 + i * .05, 11.2 + i * .05)
            if g:
                x, y = 560 + i % 2 * 800, 290 + i // 2 * 165
                p.box(x - 270, y - 58, 540, 116, WHITE, 18, INK, 5)
                p.box(x - 252, y - 42, 230, 84, mix(AMBER, WHITE, .5), 12, FADE, 4)
                p.text(x - 137, y - 2, n, 52)
                p.line([(x + 20, y - 14), (x + 150, y - 14)], INK, 8)
                p.line([(x + 20, y + 18), (x + 100, y + 18)], INK, 8)
                p.tick(x + 215, y, 28)
    elif k == 6:
        for i, (r, name) in enumerate(((L.runs[GROW], "thêm quyển"), (L.runs[KEEP], "giữ ba quyển"))):
            if i and q < 12.2:
                break
            x = 480 + i * 960
            cells(p, lambda n: RED if n in r.open else None, x - 336, 330, 28)
            p.text(x, 260, name, 60)
            if not i or q > 12.5:
                p.text(x, 750, len(r.open), 130, RED if r.open else GREEN)
    else:
        torn(p, 620, 480, None, .5 + .05 * math.sin(p.t * 3), 1.5, ("dat", "huy"))
        man(p, 1400, 480, YOU, 1.2, mood=-1, look=-1)
        if q > 13.3:
            p.bubble(1600, 290, "?")


def scene_order_151(p, v, u, L):
    q, run = p.q, L.runs[GROW]
    n = 151
    (old, dat), (_, them), (new, huy) = (run.place[n, a] for a in ACT)
    k = p.stage(3, 5, 6, 7, 8, 9, 12, 13, 15)
    if k == 0:
        t = interp(q, (.1, 5.0), (1.1, 5.4), (1.55, run.sent[n, "dat"]), (2, 5.9), (2.15, run.sent[n, "them"]), (2.55, run.sent[n, "huy"]), (2.95, run.done[n, "huy"] + .03))
        if q < 1.05:
            p.ticket(250, 250, n, 1.6, WHITE)
        small_phone(p, 230, 580, 1.0, "fail" if q > 2.2 else "ok" if q > 1.15 else None)
        now = bisect_right(run.dones[old], t)
        rows = [(now, None), None, (dat - 1, None)]
        if t >= run.sent[n, "dat"]:
            rows.append((dat, "dat"))
        if t >= run.sent[n, "them"]:
            rows += [None, (them, "them")]
        pages(p, 1270, 280, old, rows, 470, 7, .5)
        read = bisect_right(run.dones[new], t)
        seen = bisect_right(run.sents[new], t)
        top = min(huy - 3, seen - 5)
        pages(p, 560, 280, new, [(r, "huy" if r == huy else None) for r in range(top, min(seen, top + 7))], 470, 7, clamp(read - top, 0, 6.5))
        for a, start, goal in (("dat", 1.1, (1550, 540)), ("huy", 2.1, (840, 540))):
            f = (q - start) / .43
            if 0 < f < 1:
                f = ease(f)
                act(p, 330 + (goal[0] - 330) * f, 600 + (goal[1] - 600) * f - 100 * math.sin(math.pi * f), a, .9)
        if q > 2.96:
            p.tick(1140, 280 + 28 + 66 * (huy - top + .5), 28)
    elif k == 1:
        for i in range(4):
            x = 420 + i * 360
            g = part(q, 4.15, 4.5) if i == 3 else 1
            if g:
                book(p, x, 540 - 300 * (1 - g), i, 1.5)
        if q < 4.1:
            p.box(420 + 360 - 135, 370, 270, 340, None, 24, RED, 9)
            p.text(780, 810, "?", 130, RED, count=False)
        elif q > 4.55:
            p.line([(300, 760), (1260, 760)], INK, 10)
            p.text(780, 840, "y nguyên?", 72, RED)
    elif k == 2:
        for i, (word, at) in enumerate((("key", 5.1), ("số to", 5.35), ("chia", 5.6), ("phần dư", 5.8))):
            x = 330 + i * 420
            if q > at:
                p.box(x - 165, 410, 330, 190, WHITE if i < 3 else mix(GREEN, WHITE, .6), 26, INK, 6)
                p.text(x, 500, word, 70)
                if i:
                    p.arrow(x - 250, x - 172, 505)
        if q > 5.85:
            for i in range(3):
                book(p, 1410 + i * 170, 770, i, .75)
            link(p, (1590, 610), (1580, 680), INK, 7)
    elif k == 3:
        for i, (books, left) in enumerate(((3, 1), (4, 2))):
            if q < 6.15 + i * .4:
                break
            y = 370 + i * 330
            p.ticket(330, y, 10, 1.9, AMBER)
            p.text(610, y, f": {books}", 100)
            p.text(960, y, f"dư {left}", 90, BOOKS[left])
            for j in range(books):
                s = 1.05 if j == left else .7
                quyen(p, 1230 + j * 170, y, 0, s, False, BOOKS[j] if j == left else mix(BOOKS[j], PAPER, .55))
    elif k == 4:
        f = (q - 7.12) / .5

        def color(m):
            i = m - 1
            if i / TOTAL > f:
                return BOOKS[L.home3[i]]
            return BOOKS[L.home4[i]] if L.home3[i] != L.home4[i] else mix(BOOKS[L.home3[i]], INK, .72)
        cells(p, color)
        n = sum(i / TOTAL <= f for i in L.moved)
        if n:
            p.text(700, 870, f"{n} đổi chỗ", 80, RED)
        for i in range(4):
            if i < 3 or f > 0:
                book(p, 1130 + i * 120, 870, i, .55)
    elif k == 5:
        for i in range(3):
            pages(p, 130 + i * 440, 270, i, [(120 + r, None) for r in range(6)], 370)
            p.box(265 + i * 440, 730, 100, 78, NIGHT, 14, INK, 5)
            ring(p, 315 + i * 440, 728, 30, 34, INK, None, 7)
            p.box(265 + i * 440, 730, 100, 78, NIGHT, 14, INK, 5)
        pages(p, 1450, 270, 3, [(r, None) for r in range(1 + int(3.9 * part(q, 8.2, 8.9)))], 370, 6)
    elif k == 6:
        cut = 960
        p.line([(cut, 260), (cut, 860)], RED, 10)
        for i in range(3):
            book(p, 360 + i * 130, 250, i, .5)
        for i in range(4):
            book(p, 1210 + i * 130, 250, i, .5)
        for i, (a, b, at) in enumerate(((330, 800, 9.1), (1130, 1600, 10.1), (640, 1280, 11.1))):
            if q > at:
                y = 440 + i * 180
                g = part(q, at, at + .4)
                p.line([(a, y), (a + (b - a) * g, y)], INK, 10)
                act(p, a, y, "dat", .95)
                if g == 1:
                    act(p, b, y, "huy", .95)
                    p.tick(1770, y, 40, i < 2)
    elif k == 7:
        for i, m in enumerate(sorted(run.open)):
            if q > 12.05 + i * .07:
                x, y = 480 + i % 4 * 320, 420 + i // 4 * 270
                a, b = run.place[m, "dat"][0], run.place[m, "huy"][0]
                p.ticket(x, y, m, 1.5, WHITE)
                book(p, x - 65, y + 130, a, .42)
                p.arrow(x - 28, x + 28, y + 130)
                book(p, x + 65, y + 130, b, .42)
    elif k == 8:
        split = part(q, 14.6, 14.85)
        for i in range(3):
            book(p, 1330, 280 + i * 190, i, .85)
        if q > 14.2:
            book(p, 1330 + 700 * (1 - part(q, 14.2, 14.55)), 850, 3, .85)
        for i, y in enumerate((370, 640)):
            slip(p, 480, y, "A", None, 1.0)
            goal = 470 + (850 - 470) * split if i else 470
            link(p, (825, y), (1240, goal + (0 if i and split else 22 * (2 * i - 1))), RED if i and split else BOOKS[1], 11)
        if q < 14.05 or split == 0:
            p.tick(1510, 470, 46)
        elif split == 1:
            p.tick(1510, 850, 54, False)
    else:
        for i in range(3):
            y = 330 + i * 200
            p.box(300, y - 75, 760, 150, WHITE, 22, BOOKS[i], 7)
            book(p, 370, y, i, .55)
            for j in range((9, 5, 8)[i]):
                p.box(980 - j * 62, y - 26, 52, 52, AMBER, 8)
        book(p, 1400, 530 - 14 * math.sin(p.t * 3), 3, 1.5)
        p.text(1660, 520, "?", 200, RED, count=False)


def scene_drain_first(p, v, u, L):
    q, run = p.q, L.runs[DRAIN]
    k = p.stage(2, 5, 7, 8, 10, 11, 12, 13)
    if k == 0:
        left = 7 if q < 1.1 else round(7 * (1 - part(q, 1.15, 1.8)))
        book(p, 330, 400, 2, 1.0)
        p.box(450, 320, 900, 160, WHITE, 22, BOOKS[2], 7)
        for i in range(left):
            p.box(1240 - i * 116, 360, 100, 80, AMBER, 10)
        if left == 7:
            act(p, 1240 - 6 * 116 + 50, 400, "dat", .75)
        kitchen(p, 1580, 405, .6, left > 0)
        p.arrow(1365, 1455, 400, left > 0)
        if q < 1.08:
            book(p, 330, 730, 1, 1.0)
            p.box(450, 650, 900, 160, WHITE, 22, BOOKS[1], 7)
            kitchen(p, 1580, 735, .6, q > .6)
            f = part(q, .3, .7)
            act(p, 560 + 710 * f, 730, "huy", .75)
            if q > .8:
                p.tick(1750, 730, 36, False)
        elif left == 0:
            p.tick(900, 400, 44)
    elif k == 1:
        m = run.marks
        t = interp(q, (2.08, 0), (3, 3), (3.3, m["PAUSED"]), (3.92, m["GROWN"] - .1), (4.12, m["GROWN"] - .05), (4.2, m["GROWN"]), (4.75, m["RESUMED"]), (5, 11.4))
        four(p, run, t, shut=m["PAUSED"] <= t < m["RESUMED"])
    elif k == 2:
        n = next(x for x in run.split if run.place[x, "dat"][0] != run.place[x, "huy"][0] and run.sent[x, "huy"] > run.marks["RESUMED"])
        a, b = run.place[n, "dat"][0], run.place[n, "huy"][0]
        at = lambda t: 330 + (t - 4) * 1260 / 8.4
        p.ticket(960, 270, n, 1.5, WHITE)
        f = part(q, 5.15, 5.6)
        book(p, 700, 270, a, .8)
        if f > .05:
            p.arrow(1060, 1060 + 90 * f, 270)
        if f == 1:
            book(p, 1230, 270, b, .8)
        if q > 6.05:
            now = interp(q, (6.1, 4), (6.85, 12.4))
            shut, open_ = run.marks["PAUSED"], run.marks["RESUMED"]
            p.box(at(shut), 560, at(open_) - at(shut), 120, mix(PAPER, INK, .1), 12)
            p.line([(at(4), 620), (at(now), 620)], INK, 10)
            for word, t, y in (("dat", run.done[n, "dat"], 480), ("huy", run.sent[n, "huy"], 480)):
                if now >= t:
                    p.disc(at(t), 620, 20, ACT[word][1], INK, 5)
                    act(p, at(t), y, word, 1.0)
                    if word == "dat":
                        p.tick(at(t), 740, 34)
                        p.text(at(t), 820, "đã chép", 52, GREEN)
            if q > 6.88:
                p.tick(at(run.sent[n, "huy"]), 740, 34)
    elif k == 3:
        cost = run.marks["RESUMED"] - run.marks["PAUSED"]
        t = cost * part(q, 7.1, 7.75)
        p.phone(560, 560, "fail" if t < cost else "ok")
        for i in range(4):
            head(p, 330 - i * 90, 830, 32, (BLUE, AMBER, RED, GREEN)[i])
        p.disc(1180, 500, 220, WHITE, INK, 9)
        p.d.pieslice([w * diner.S for w in (980, 300, 1380, 700)], -90, -90 + 360 * t / 6, mix(RED, WHITE, .35))
        p.disc(1180, 500, 12, INK)
        p.text(1180, 830, f"{comma(t)} giây", 90, RED)
    elif k == 4:
        long_ = q > 9.05
        p.kafka(960, 460, w=380, h=320)
        small_phone(p, 330, 480, .9, "ok")
        kitchen(p, 1580, 480, .8, False)
        f = p.t / (2 if not long_ else 9) % 1
        for a, b in ((450, 760), (1430, 1165)):
            p.arrow(a, b, 480, False)
            if f < .5:
                x = a + (b - a) * min(1, f * 2)
                p.disc(x, 480, 30, AMBER, INK, 5)
                p.text(x, 479, "?", 38, INK, count=False)
        if not long_:
            p.text(960, 800, "2 giây một lần", 72)
        else:
            p.text(960, 780, "mặc định: 5 phút", 72, RED)
            if q > 9.5:
                p.text(960, 880, "chưa thử", 56, FADE)
    elif k == 5:
        for i in range(3):
            book(p, 420 + i * 300, 560, i, 1.3)
        g = part(q, 10.1, 10.45)
        book(p, 1650 - 250 * g, 560, 3, 1.3)
        if q > 10.5:
            p.tick(1400, 560, 90, False)
    elif k == 6:
        p.box(180, 330, 420, 440, WHITE, 24, INK, 7)
        p.box(180, 330, 420, 90, RED, 24, INK, 7)
        p.text(390, 540, "năm sau", 64)
        for i in range(5):
            h = (40, 60, 50, 80, 130)[i] * part(q, 11.05, 11.4)
            p.box(230 + i * 66, 745 - h, 50, max(4, h), RED if i == 4 else FADE, 5)
        for i in range(6):
            g = 1 if i < 3 else part(q, 11.45 + (i - 3) * .13, 11.6 + (i - 3) * .13)
            if g:
                x, y = 860 + i % 3 * 300, 400 + i // 3 * 330 + 200 * (1 - g)
                quyen(p, x, y, i, 1.2, True, BOOKS[i] if i < 4 else NIGHT)
    elif k == 7:
        for i in range(3):
            x = 400 + i * 560
            kitchen(p, x, 760, .8, True)
            for j in range(2):
                b = i * 2 + j
                g = part(q, 12.05 + b * .06, 12.2 + b * .06)
                if g:
                    quyen(p, x - 100 + j * 200, 350, b, .95, True, BOOKS[b] if b < 4 else NIGHT)
                    link(p, (x - 100 + j * 200, 455), (x - 40 + j * 80, 610), BOOKS[b] if b < 4 else NIGHT, 7)
    else:
        for i in range(3):
            y = 290 + i * 190
            p.box(560, y - 75, 860, 150, WHITE, 22, BOOKS[i], 7)
            book(p, 630, y, i, .55)
            kitchen(p, 1600, y + 4, .48, True)
            for j in range(int(51 * part(q, 13.1, 13.7))):
                p.box(1370 - j // 3 * 38, y - 62 + j % 3 * 43, 31, 36, RED, 5)
        for i in range(int(18 * part(q, 13.1, 13.7))):
            head(p, 440 - i % 6 * 72, 330 + i // 6 * 190, 28, (BLUE, AMBER, GREEN)[i % 3])
        if q > 13.75:
            p.slot(920, 815, 140, 170)
            p.text(990, 900, "?", 100, RED, count=False)


def scene_before_that(p, v, u, L):
    q = p.q
    k = p.stage(1, 3, 4, 5, 7, 9, 10, 13)
    if k == 0:
        table(p, 960, 760, 900)
        man(p, 560, 480, YOU, 1.1, look=1)
        man(p, 1360, 480, CHI, 1.1, True, 0, -1)
        for x in (860, 1060):
            p.box(x - 35, 690, 70, 70, WHITE, 12, INK, 5)
            p.steam(x, 675, p.t * .4)
        p.disc(960, 330, 90, WHITE, INK, 8)  # Năm giờ chiều.
        p.line([(960, 330), (960, 265)], INK, 7)
        p.line([(960, 330), (985, 373)], INK, 10)
    elif k == 1:
        kitchen(p, 1580, 340, .7, False)
        book(p, 330, 330, 1, .95)
        p.arrow(430, 1420, 330)
        f = part(q, 1.15, 1.6)
        act(p, 540 + 720 * f, 330, "huy", 1.1)
        if f == 1:
            p.tick(1580, 540, 44)
        if q > 2.05:
            kitchen(p, 1580, 740, .7, True)
            book(p, 330, 730, 0, .95)
            p.box(450, 645, 940, 170, WHITE, 22, BOOKS[0], 7)
            for i in range(8):
                p.box(1270 - i * 88, 690, 72, 80, AMBER, 8)
            act(p, 1270 - 7 * 88 - 60, 730, "dat", .95)
    elif k == 2:
        f = part(q, 3.35, 3.65)
        for i, a in enumerate(("dat", "huy")):
            slip(p, 700, 400 + i * 230 + (30 - 60 * i) * f, "mã đơn" if q > 3.3 else None, a, 1.2, q < 3.3)
        for i in range(2):
            if q > 3.65:
                link(p, (1110, 430 + i * 170), (1370, 490 + i * 50), BOOKS[1], 9)
        book(p, 1500, 515, 1, 1.4)
        if q > 3.8:
            p.tick(1690, 360, 46)
    elif k == 3:
        man(p, 420, 500, WOOD, 1.15, mood=1, look=1)
        book(p, 760 + 30 * math.sin(p.t * 4), 600, 3, 1.1)
        p.disc(1330, 520, 200, WHITE, INK, 9)
        p.line([(1330, 520), (1330, 370)], INK, 8)
        p.line([(1330, 520), (1330, 420)], INK, 16)
        if q > 4.45:
            p.tick(1330, 520, 110, False)
    elif k == 4:
        man(p, 330, 520 + (16 * abs(math.sin(p.t * 5)) if q < 5.35 else 0), CHI, 1.1, True, -1 if q > 5.5 else 0, 1)
        for i in range(3):
            if q > 5.4 + i * .13:
                x = 780 + i * 280
                p.box(x - 90, 260, 180, 130, WHITE, 14, INK, 5)
                p.box(x - 90, 260, 180, 38, RED, 14, INK, 5)
                p.text(x, 340, f"−{3 - i}", 52, INK, count=False)
                p.box(x - 105, 620, 210, 32, WOOD, 10, INK, 5)
                p.bowl(x, 560, .9)
                p.text(x, 760, "?", 110, RED, count=False)
        if q > 6.05:
            man(p, 1640, 520, YOU, 1.0, look=-1)
    elif k == 5:
        for i in range(3):
            x = 420 + i * 260
            g = part(q, 7.1 + i * .15, 7.35 + i * .15)
            if g:
                for b in range(3):
                    p.box(x - 100 + b * 8, 760 - b * 56 - 300 * (1 - g), 200, 50, BOOKS[b], 8, INK, 5)
                p.box(x - 80, 500 - 300 * (1 - g), 160, 110, WHITE, 14, INK, 5)
                p.text(x, 562 - 300 * (1 - g), f"−{3 - i}", 50, INK, count=False)
        if q > 7.7:
            pages(p, 1200, 260, 0, [(r, None) for r in range(7)], 460, 7, interp(q, (8.1, .4), (8.7, 6.7)))
            if q > 8.75:
                p.tick(1130, 510, 44)
    elif k == 6:
        # Ứng dụng mới lật lại từ trang đầu, dải xanh dương là của riêng nó.
        row = interp(q, (9.08, 0), (9.75, 6))
        for i, (b, at, a) in enumerate(((0, 4, "dat"), (1, 1, "huy"))):
            pages(p, 480 + i * 560, 260, b, [(r, a if r == at and row > at else None) for r in range(7)], 420, 7, row, BLUE)
        p.app(230, 520, 1.1)
        if row > 4:
            link(p, (905, 260 + 28 + 66 * 4.5), (1145, 260 + 28 + 66 * 1.5), RED, 9)
        if q > 9.78:
            small_phone(p, 1700, 520, .85, "ok")
            for i in range(2):
                p.line([(1600 - i * 30, 480 - i * 15), (1588 - i * 30, 520), (1600 - i * 30, 560 + i * 15)], RED, 8)
    elif k == 7:
        back = part(q, 12.2, 12.6)
        pages(p, 700, 250, 0, [(r, None) for r in range(8)], 460, 8, 6.5 * (1 - back), GREEN)
        if q < 11.05:
            p.box(170, 520, 330, 210, NIGHT, 16, INK, 6)
            p.box(130, 730, 410, 34, FADE, 12, INK, 5)
            p.app(335, 624, .8)
            p.tick(335, 860, 44, False)
            p.arrow(560, 680, 624, False)
        else:  # Ứng dụng mới ở trên, bếp ở dưới; dải xanh lá là của bếp.
            ry = 278 + 66 * 6.5 * (1 - back)
            p.app(1580, 290, .95)
            kitchen(p, 1580, 700, .72, back == 1)
            if q < 12.08:
                p.arrow(1440, 1240, 290, False)
                link(p, (1430, 700), (1245, ry), GREEN, 9)
            else:
                link(p, (1450, 300), (1245, ry), RED, 11)
            if back == 1:
                p.text(1580, 890, "nấu lại hết?", 64, RED)
            elif 11.4 < q:
                p.text(1580, 890, "dải của bếp", 56, GREEN)
    else:
        if q < 14.05:
            pages(p, 740, 260, 0, [(r, None) for r in range(8)], 440, 8, 6.5 * (1 - part(q, 13.2, 13.8)), GREEN)
            p.bubble(1420, 420, "?")
        else:
            torn(p, 960, 460, None, part(q, 14.1, 14.4) * .6, 1.6, ("dat", "huy"))
            p.text(960, 830, "Hướng dẫn ở phần mô tả", 72, BLUE)


NEW = {name[6:]: f for name, f in list(globals().items()) if name.startswith("scene_")}
if clash := NEW.keys() & diner.SCENES.keys():
    raise ValueError(f"Trùng tên hình với bài khác: {clash}")
diner.SCENES.update(NEW)
