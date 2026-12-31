"""Hình bài 04: đọc lại dữ liệu, trùng tên nhóm, ai phải nhường quyển. Dùng bộ nét của diner.py, party.py, which_key.py.

Số đơn, quyển, dòng, khách sai điểm đều đọc từ evidence.json (lượt chạy thật); cảnh tưởng tượng thì không gắn mã đơn.
Số của lượt 2 không có trong evidence.json được ghi rõ nguồn ngay tại chỗ dùng.
"""
import math
from bisect import bisect_right
from collections import Counter

import diner
from diner import AMBER, BLUE, FADE, GREEN, INK, NIGHT, PAPER, RED, WHITE, WOOD, clamp, ease, interp, mix, part
from party import dish, head, kitchen
from which_key import BOOKS, CHI, DARK, TOTAL, YOU, book, cells, ghost, lens, man, strap

BEP, TICH, NHAP = GREEN, AMBER, "#D64F8C"  # Dải đánh dấu của bếp, của tích điểm, của tên mới dùng để đọc lại hoặc tính nháp.
THINH, VO, DONG, SEP = "#B5703C", "#C9A3B4", "#7A8B3C", WOOD
SKIN, GREY = "#F0C9A0", "#8D949B"
NGUOI = {"ban": YOU, "chi": CHI, "sep": SEP, "thinh": THINH, "vo": VO, "dong": DONG, "son": WHITE, "khoa": "#BFD7EA", "tho": WHITE}
GIAY = mix(AMBER, WHITE, .82)
DUNG = "#9CC3E6"  # Khách đúng điểm.
KHACH = ("#6C9BD2", "#D98BA0", "#5E8C8A", "#8E7CC3", "#D9825B", "#7F8FA3")  # Khách vô danh, không trùng áo nhân vật nào.
LUOT_HAI = 81  # Đơn tối không ai nấu ở lượt 2: labs/04-same-name/artifacts/replay-run2.json.
NGUOI_MOI_NGOI = 3  # Trong mười lần của hai lượt, chỉ lần thứ tư của lượt 1 người mới là người tay không.


# ---- Dữ liệu ----------------------------------------------------------------

class Doc:
    """Một nhóm đọc: mỗi quyển đã đọc bao nhiêu dòng ở mili giây t."""

    def __init__(self, events):
        self.when = {int(e["order"][3:]): e["ms"] for e in events}
        self.t = [sorted(e["ms"] for e in events if e["partition"] == k) for k in range(3)]
        self.first = [min((e["offset"] for e in events if e["partition"] == k), default=0) for k in range(3)]
        self.a, self.z = min(self.when.values()), max(self.when.values())

    def rows(self, k, t):
        return bisect_right(self.t[k], t)

    def total(self, t):
        return sum(self.rows(k, t) for k in range(3))


class Same:
    def __init__(self, events):
        by = {}
        for e in events:
            by.setdefault(e["round"], []).append(e)
        pick = lambda name, event, *who: [e for e in by[name] if e["event"] == event and (not who or e["who"] in who)]
        holds = lambda name: [e["holding"] for e in pick(name, "SNAPSHOT")]
        # Kéo dải của bếp.
        r = "keo-dai-cua-bep"
        self.cook, self.again = Doc(pick(r, "COOKED", "bep-1", "bep-2")), Doc(pick(r, "COOKED", "bep-1b", "bep-2b"))
        assert set(self.cook.when) == set(self.again.when) and len(self.cook.when) == TOTAL
        # Tên mới đọc lại lúc bếp đang nấu; điểm chỉ giữ 1/20 đơn nên nội suy theo số dòng.
        r = "co-nguoi-doc-lai"
        self.busy, self.guests = Doc(pick(r, "COOKED")), Doc(pick(r, "SENT"))
        read = [[(e["ms"], e["offset"] + 1) for e in pick(r, "POINT") if e["partition"] == k] for k in range(3)]
        self.size = [self.guests.first[k] + len(self.guests.t[k]) for k in range(3)]
        start = pick(r, "ASSIGNED", "tich-diem")[0]["ms"]
        self.read = [[(start, 0)] + read[k] + [(self.busy.z, self.size[k])] for k in range(3)]
        assert sum(self.size) == 3480 and sum(self.guests.first) == 3000
        # Trùng tên.
        r = "trung-ten"
        self.place = {int(e["order"][3:]): (e["partition"], e["offset"]) for e in pick(r, "SENT")}
        self.noon = [sum(1 for n, x in self.place.items() if n <= 240 and x[0] == k) for k in range(3)]
        cooked = {int(e["order"][3:]): e["ms"] for e in pick(r, "COOKED")}
        self.kitchen = {n - 240: ms for n, ms in cooked.items() if 240 < n <= 480}
        self.late = {n - 480: ms for n, ms in cooked.items() if n > 480}
        taken = pick(r, "POINT", "tich-diem-trung-ten")
        self.taken = {int(e["order"][3:]) - 240: e["ms"] for e in taken}
        self.taken_rows = sorted(e["offset"] for e in taken)
        assert len(self.taken) == 62 and {e["partition"] for e in taken} == {2} and len(self.kitchen) == 178 and len(self.late) == 30
        assert not self.taken.keys() & self.kitchen.keys()
        assert {247 - 240, 249 - 240} <= self.taken.keys() and 248 - 240 in self.kitchen
        self.dusk = min(e["ms"] for e in pick(r, "SENT", "khach-toi")), max(cooked[n + 240] for n in self.kitchen)
        self.midnight = min(self.late.values()), max(self.late.values())
        self.own = Doc(pick(r, "POINT", "tich-diem-ten-rieng"))
        self.night = [len([1 for x in self.place.values() if x[0] == k]) for k in range(3)]
        two, three, back = holds(r)
        self.two, self.three = two, three
        assert two == back == {"bep-1": [2], "bep-2": [0, 1]} and three["tich-diem-trung-ten"] == [2]
        # Người thứ tư.
        self.hands = holds("vao-dan-1")
        assert self.hands[2] == {"bep-1": [1], "bep-2": [2], "bep-3": [0]} and self.hands[3]["bep-2"] == [] and self.hands[4]["bep-2"] == [2]
        # Tính lại điểm.
        r = "tinh-lai"
        self.sent = [(e["ms"], e["partition"], int(e["order"][3:])) for e in pick(r, "SENT")]
        first = pick(r, "POINT", "ban-dung", "ban-loi")
        self.main = Doc(first)
        self.start, self.stop, self.up = self.sent[0][0], *(pick(r, "MARKS")[0][k] for k in ("stop_old_at", "new_up_at"))
        self.gap = {int(e["order"][3:]) for e in first if self.stop <= e["sent_at"] < self.up}
        assert len(self.gap) == 70 and all(e["who"] == "ban-loi" for e in first if int(e["order"][3:]) in self.gap)
        self.length = [sum(1 for s in self.sent if s[1] == k) for k in range(3)]
        self.short_at = {}
        for e in first:
            if not e["points"]:
                self.short_at.setdefault(e["customer"], e["ms"])
        redo = pick(r, "POINT", "tua-tai-cho")
        draft, late = pick(r, "POINT", "tinh-rieng-tu-dau"), pick(r, "POINT", "tinh-rieng-moc-muon")
        self.redo, self.draft, self.late_draft = Doc(redo), Doc(draft), Doc(late)
        self.back = [self.redo.first[k] for k in range(3)]
        truth = Counter(e["customer"] for e in draft)
        add = lambda rows: sum((Counter({e["customer"]: e["points"]}) for e in rows), Counter())
        self.people = sorted(truth)
        now, piled = add(first), add(first + redo)
        self.short = {c for c in truth if now[c] < truth[c]}
        self.over = {c for c in truth if piled[c] > truth[c]}
        ids = {e["order"] for e in late}
        missed = add([e for e in first if e["order"] not in ids] + late)
        self.still = {c for c in truth if missed[c] != truth[c]}
        assert (len(self.short), len(self.over), len(self.still)) == (52, 58, 18) and not any(piled[c] < truth[c] for c in truth)
        me = "KH-36"  # Chú Thịnh.
        assert (truth[me], now[me], piled[me]) == (18, 15, 29) and me in self.short and me in self.over
        self.buzz = [e["dish"].lower().replace(" bò", "") for e in redo if e["customer"] == me]
        self.buzz_new = [i for i, d in enumerate(self.buzz) if d == "bún chả"]
        assert len(self.buzz) == 14 and len(self.buzz_new) == 3
        stack = Counter()
        for e in first + redo:
            if e["customer"] == me:
                stack[int(e["order"][3:])] += e["points"]
        self.stack = [stack[n] for n in sorted(stack)]  # 18 đơn của chú, mỗi đơn đang có mấy điểm.
        assert sum(self.stack) == 29 and self.stack.count(2) == 11

    def reader(self, k, t):
        return interp(t, *self.read[k])


def load(events):
    return Same(events)


# ---- Đồ vật -----------------------------------------------------------------

def A(p, a, d=.3):
    """Tiến độ một động tác bắt đầu ở vị trí câu a, kéo dài d câu."""
    return part(p.q, a, a + d)


def go(a, b, f):
    return a + (b - a) * f


def nguoi(p, ten, x, y, s=1.0, mood=0, look=0):
    """Mỗi người một màu áo, một dáng, giữ suốt bài."""
    w = max(3, round(5 * s))
    man(p, x, y, NGUOI[ten], s, ten in ("chi", "vo"), mood, look, ten in ("son", "khoa", "tho"))
    if ten == "thinh":  # Tóc bạc, ria mép.
        p.d.pieslice([v * diner.S for v in (x - 80 * s, y - 82 * s, x + 80 * s, y + 68 * s)], 180, 360, GREY)
        p.line([(x - 26 * s, y + 36 * s), (x, y + 30 * s), (x + 26 * s, y + 36 * s)], GREY, max(5, round(10 * s)))
    elif ten == "dong":  # Kính.
        for i in (-1, 1):
            p.disc(x + i * 28 * s + look * 14 * s, y + 14 * s, 21 * s, None, INK, w)
        p.line([(x - 8 * s + look * 14 * s, y + 14 * s), (x + 8 * s + look * 14 * s, y + 14 * s)], INK, w)
    elif ten == "sep":  # Cà vạt.
        p.poly([(x - 14 * s, y + 96 * s), (x + 14 * s, y + 96 * s), (x + 22 * s, y + 170 * s), (x, y + 196 * s), (x - 22 * s, y + 170 * s)], RED)
    elif ten in ("son", "khoa"):  # Khăn quàng.
        p.poly([(x - 62 * s, y + 92 * s), (x + 62 * s, y + 92 * s), (x, y + 150 * s)], RED if ten == "son" else BLUE)


def mon(p, x, y, s, kind):
    if kind == "bún chả":
        p.bowl(x, y, s, "#4F7F5A")
        for i, (dx, dy) in enumerate(((-24, 0), (6, 8), (30, -2))):
            p.disc(x + dx * s, y + dy * s, 13 * s, "#8A4B2A", INK, 2)
    else:
        dish(p, x, y, s, kind)


def xu(p, x, y, r=26, empty=False):
    """Một điểm: đồng xu có dấu cộng. empty là chỗ đáng lẽ có điểm."""
    if empty:
        for i in range(8):
            a = i * math.pi / 4
            p.line([(x + r * math.cos(a), y + r * math.sin(a)), (x + r * math.cos(a + .4), y + r * math.sin(a + .4))], RED, 5)
        return
    p.disc(x, y, r, TICH, INK, max(3, round(r / 7)))
    w = max(3, round(r / 4))
    p.line([(x - r * .45, y), (x + r * .45, y)], WHITE, w)
    p.line([(x, y - r * .45), (x, y + r * .45)], WHITE, w)


def the(p, x, y, kind, s=1.0, coins=0, missing=False, edge=INK, fill=WHITE):
    """Thẻ một đơn: hình món, góc dưới là số xu đã cộng."""
    w, h = 170 * s, 150 * s
    p.box(x - w / 2 + 5, y - h / 2 + 7, w, h, mix(PAPER, INK, .2), 16 * s)
    p.box(x - w / 2, y - h / 2, w, h, fill, 16 * s, edge, 4 if edge == INK else 8)
    if kind:
        mon(p, x - 6 * s, y - 16 * s, .82 * s, kind)
    for i in range(coins):
        xu(p, x + (56 - 40 * i) * s, y + 62 * s, 25 * s)
    if missing:
        xu(p, x + 56 * s, y + 62 * s, 25 * s, True)


def rung(p, x, y, s=1.0, color=RED):
    k = .5 + .5 * math.sin(p.t * 22)
    for side in (-1, 1):
        for i in range(2):
            r = (150 + i * 34 + 8 * k) * s
            a = 0 if side > 0 else 180
            p.d.arc([v * diner.S for v in (x - r, y - r, x + r, y + r)], a - 22, a + 22, color, 8 * diner.S)


def dt(p, x, y, s=1.0, kind=None, coins=0, ring=False, off=False, badge=None, mute=False, big=1.0, hard=False):
    """Điện thoại: màn hình trống, một món, hoặc một tin cộng điểm; ring là đang rung."""
    if ring:
        rung(p, x, y, s)
        if hard:
            rung(p, x, y, s * 1.45)
        x += (15 if hard else 6) * math.sin(p.t * 41)
    p.box(x - 105 * s, y - 190 * s, 210 * s, 380 * s, INK, 34 * s)
    p.box(x - 90 * s, y - 160 * s, 180 * s, 316 * s, NIGHT if off else WHITE, 16 * s)
    if kind:
        mon(p, x, y - 40 * s, .95 * s, kind)
    if coins:
        xu(p, x, y + 86 * s, 36 * s)
    if badge:
        p.disc(x + 100 * s, y - 180 * s, 44 * s * big, RED, INK, 4)
        p.text(x + 100 * s, y - 182 * s, badge, round(46 * s * big), WHITE)
    if mute:
        chuong(p, x, y, .8 * s, True)


def chuong(p, x, y, s=1.0, off=False):
    c = FADE if off else TICH
    p.disc(x, y + 52 * s, 15 * s, c, INK, 4)
    p.d.pieslice([v * diner.S for v in (x - 46 * s, y - 62 * s, x + 46 * s, y + 62 * s)], 180, 360, c, INK, 8)
    p.box(x - 46 * s, y - 4 * s, 92 * s, 40 * s, c, 4)
    p.box(x - 62 * s, y + 30 * s, 124 * s, 20 * s, c, 9 * s, INK, 4)
    if off:
        p.line([(x - 66 * s, y - 60 * s), (x + 66 * s, y + 72 * s)], RED, round(14 * s))


def bang(p, x, y, name, s=1.0, color=None):
    """Bảng tên nhóm; mỗi tên giữ một màu."""
    color = color or {"bếp": BEP, "tích điểm": TICH}.get(name, NHAP)
    w = max(150, len(name or "") * 25 + 60) * s
    p.box(x - w / 2, y - 34 * s, w, 68 * s, color if name else WHITE, 14 * s, INK, 4)
    if name:
        p.text(x, y - 2 * s, name, round(44 * s), INK if color == TICH else WHITE)


def may(p, x, y, s=1.0, ten=None, on=True, color=TICH, mood=1, coin=True):
    """Ứng dụng: máy tính có mắt, xu trên màn hình, đeo bảng tên nhóm; viền là màu dải của nó."""
    p.box(x - 135 * s, y - 120 * s, 270 * s, 180 * s, color if on else FADE, 22 * s, INK, 5)
    p.box(x - 117 * s, y - 104 * s, 234 * s, 148 * s, WHITE if on else NIGHT, 12 * s)
    c = INK if on else FADE
    for i in (-1, 1):
        if on:
            p.disc(x + i * 42 * s, y - 60 * s, 10 * s, c)
        else:
            p.line([(x + i * 42 * s - 12 * s, y - 58 * s), (x + i * 42 * s + 12 * s, y - 58 * s)], c, 5)
    if on:
        p.line([(x - 22 * s, y + (-24 - 6 * mood) * s), (x, y + (-24 + 6 * mood) * s), (x + 22 * s, y + (-24 - 6 * mood) * s)], c, 5)
        if coin:
            xu(p, x + 84 * s, y + 14 * s, 26 * s)
    p.box(x - 165 * s, y + 60 * s, 330 * s, 30 * s, mix(NIGHT, WHITE, .35), 12 * s, INK, 5)
    if ten is not None:
        bang(p, x, y + 142 * s, ten, s)


def lap(p, x, y, s=1.0, on=True, mark=None):
    """Máy tính của bạn."""
    p.box(x - 150 * s, y - 100 * s, 300 * s, 190 * s, NIGHT, 16 * s, INK, 6)
    if on:
        p.box(x - 132 * s, y - 84 * s, 264 * s, 158 * s, WHITE, 8 * s)
    p.box(x - 190 * s, y + 88 * s, 380 * s, 26 * s, FADE, 10 * s, INK, 5)
    if mark is not None:
        p.tick(x, y - 5 * s, round(48 * s), mark)


def noi(p, x, y, w, h, tx, ty):
    """Bong bóng lời, đuôi chỉ về (tx, ty)."""
    edge = y + h / 2 if ty > y else y - h / 2
    bx = clamp(tx, x - w / 2 + 60, x + w / 2 - 60)
    p.poly([(bx - 28, edge), (bx + 28, edge), (tx, ty)], WHITE)
    p.line([(bx - 28, edge), (tx, ty), (bx + 28, edge)], INK, 6)
    p.box(x - w / 2, y - h / 2, w, h, WHITE, 36, INK, 6)
    p.box(bx - 24, edge - 8, 48, 16, WHITE, 0)


def hoi(p, x, y, size=120, color=RED):
    p.text(x, y + 8 * math.sin(p.t * 3), "?", size, color)


def cot(p, x, y, k, w=150, h=560, ribbons=(), bands=(), n=20):
    """Một quyển kéo dài thành cột; ribbons: (tỉ lệ đã đọc, màu), dải thứ hai nằm mép trái để không che nhau; bands: (từ, tới, màu)."""
    top, body = y + 50, h - 50
    p.box(x + 8, y + 10, w, h, mix(PAPER, INK, .22), 14)
    p.box(x, y, w, h, WHITE, 14, INK, 5)
    for a, b, color in bands:
        if body * (b - a) > 6:
            p.d.rectangle([v * diner.S for v in (x + 6, top + body * a, x + w - 6, top + body * b - 4)], color)
    for i in range(n):
        cy = top + body * (i + .5) / n
        p.d.line([v * diner.S for v in (x + 20, cy, x + w - 20 - (i * 37 + k * 23) % 40, cy)], mix(INK, WHITE, .55), 5 * diner.S)
    p.box(x, y, w, 48, BOOKS[k], 14, INK, 5)
    p.text(x + w / 2, y + 22, k, 32, WHITE, count=False)
    for i, (f, color) in enumerate(ribbons):
        cy = top + body * clamp(f)
        if i:
            p.poly([(x + 30, cy - 17), (x - 66, cy - 17), (x - 66, cy + 17), (x + 30, cy + 17), (x + 12, cy)], color)
        else:
            strap(p, x + w, cy, color)


def giay(p, x, y, w=300, h=360, name=None, extra=None, s=1.0, rows=3, color=GIAY, cross=False):
    """Tờ cấu hình: vài nét chữ và đúng một dòng tên nhóm. (x, y) là tâm."""
    w, h = w * s, h * s
    p.box(x - w / 2 + 8, y - h / 2 + 10, w, h, mix(PAPER, INK, .22), 10)
    p.box(x - w / 2, y - h / 2, w, h, color, 10, INK, 5)
    for i in range(rows):
        cy = y - h / 2 + (44 + i * 34) * s
        p.line([(x - w / 2 + 34 * s, cy), (x + w / 2 - (50 + i * 43 % 70) * s, cy)], FADE, max(4, round(8 * s)))
    if name is not None:
        bang(p, x, y + 24 * s, name, s)
        if cross:
            p.line([(x - 90 * s, y + 24 * s), (x + 90 * s, y + 24 * s)], RED, 10)
    if extra:
        p.text(x, y + 118 * s, extra, round(44 * s))


def lich(p, x, y, name, s=1.0, tilt=0, hot=False):
    w, h = 340 * s, 300 * s
    p.box(x - w / 2 + 8, y - h / 2 + 12, w, h, mix(PAPER, INK, .22), 20)
    p.box(x - w / 2, y - h / 2, w, h, WHITE, 20, INK, 6)
    p.box(x - w / 2, y - h / 2, w, 74 * s, RED if hot else NIGHT, 20, INK, 6)
    p.text(x, y + 34 * s, name, round(76 * s))


def ban_an(p, x, y, w=1000):
    dark = mix(WOOD, INK, .35)
    for side in (-1, 1):
        p.box(x + side * (w / 2 - 78) - 18, y + 30, 36, 190, dark, 8, INK, 5)
    p.box(x - w / 2, y, w, 46, WOOD, 14, INK, 6)


def nha(p, x, y, s=1.0, lit=True):
    p.box(x - 170 * s, y - 60 * s, 340 * s, 250 * s, mix(WOOD, WHITE, .3), 8, INK, 6)
    p.poly([(x - 215 * s, y - 50 * s), (x, y - 220 * s), (x + 215 * s, y - 50 * s)], RED)
    p.line([(x - 215 * s, y - 50 * s), (x, y - 220 * s), (x + 215 * s, y - 50 * s), (x - 215 * s, y - 50 * s)], INK, 6)
    p.box(x - 60 * s, y - 10 * s, 120 * s, 100 * s, mix(AMBER, WHITE, .4) if lit else NIGHT, 6, INK, 5)


def trang(p, x, y, r=60):
    p.disc(x, y, r, mix(AMBER, WHITE, .5), INK, 5)
    p.disc(x + r * .5, y - r * .2, r * .8, PAPER)


def nang(p, x, y, r=60):
    for i in range(8):
        a = i * math.pi / 4 + p.t * .2
        p.line([(x + (r + 16) * math.cos(a), y + (r + 16) * math.sin(a)), (x + (r + 42) * math.cos(a), y + (r + 42) * math.sin(a))], AMBER, 9)
    p.disc(x, y, r, AMBER, INK, 5)


def dam(p, L, color, x=400, y=240, cols=12, gx=100, gy=128, r=30):
    """60 khách, mỗi khách một hình; color(mã khách) là màu áo."""
    for i, c in enumerate(L.people):
        head(p, x + i % cols * gx, y + i // cols * gy, r, color(c) or mix(PAPER, INK, .14))


def nut(p, x, y, w, h, color):
    p.box(x, y, w, h, color, 8)


def may_chu(p, x, y, s=1.0, mood=0, sweat=False):
    """Kafka: hộp có mặt để thấy nó gật, lắc hay làm thinh."""
    p.kafka(x, y, True, 420 * s, 330 * s)
    for i in (-1, 1):
        p.disc(x + i * 56 * s, y + 24 * s, 13 * s, INK)
    p.line([(x - 40 * s, y + (92 - 8 * mood) * s), (x, y + (92 + 8 * mood) * s), (x + 40 * s, y + (92 - 8 * mood) * s)], INK, 7)
    if sweat:
        for i in range(2):
            f = (p.t * .6 + i * .5) % 1
            p.disc(x + (120 + 24 * i) * s, y + (-20 + 120 * f) * s, 10 * s, BLUE)


def so(p, x, y, w, h, color, name=None):
    """Một bảng điểm; màu viền cho biết là bảng thật hay nháp."""
    p.box(x - w / 2 + 9, y - h / 2 + 12, w, h, mix(PAPER, INK, .22), 18)
    p.box(x - w / 2, y - h / 2, w, h, WHITE, 18, color, 9)
    if name:
        bang(p, x, y - h / 2, name, .9, color)


def khoa_so(p, x, y, s=1.0):
    p.d.arc([v * diner.S for v in (x - 30 * s, y - 66 * s, x + 30 * s, y + 6 * s)], 180, 360, INK, round(12 * s) * diner.S)
    p.line([(x - 24 * s, y - 32 * s), (x - 24 * s, y - 8 * s)], INK, round(11 * s))
    p.line([(x + 24 * s, y - 32 * s), (x + 24 * s, y - 8 * s)], INK, round(11 * s))
    p.box(x - 46 * s, y - 16 * s, 92 * s, 74 * s, NIGHT, 12 * s, INK, 4)
    p.disc(x, y + 18 * s, 10 * s, WHITE)


def tay_keo(p, x, y, s=1.0):
    """Mũi tên kéo ngược lên."""
    p.line([(x, y + 90 * s), (x, y - 40 * s)], RED, round(14 * s))
    p.poly([(x, y - 90 * s), (x - 40 * s, y - 30 * s), (x + 40 * s, y - 30 * s)], RED)


def khuc(p, q0, hole=None):
    """Câu của bài đầu, còn khuyết một khúc."""
    f = part(p.q, q0, q0 + .3)
    p.box(300, 430, 480 * f + 20, 170, WHITE, 24, INK, 6)
    if f == 1:
        p.text(550, 512, "đếm sai", 76)
        p.arrow(800, 900, 515)
        p.box(920, 430, 400, 170, WHITE, 24, INK, 6)
        p.text(1120, 512, "đọc lại", 76)
    if hole is None:
        return
    if hole <= 0:
        p.slot(1360, 430, 300, 170)
        if hole == 0:
            hoi(p, 1510, 510, 100)
    else:
        p.box(1360, 430 + 300 * (1 - hole), 340, 170, mix(RED, WHITE, .7), 24, INK, 6)
        p.text(1530, 512 + 300 * (1 - hole), "làm lại", 76, RED)


# ---- Từng cảnh ----------------------------------------------------------------

def bua_toi(p, ring=False, look=1, mood=0, badge=None, wife=0, hard=False):
    """Mâm cơm tối nhà chú Thịnh."""
    nguoi(p, "thinh", 600, 420, 1.05, mood, look)
    nguoi(p, "vo", 1330 - 130 * wife, 420, 1.05, 0, -1)
    dt(p, 960, 560 if hard else 600, .7 if hard else .5, "cơm tấm" if ring else None, ring, ring, badge=badge, big=2.5, hard=hard)
    ban_an(p, 960, 690, 1240)
    for x, k in ((470, "cơm tấm"), (740, "cơm tấm"), (1200, "cơm tấm"), (1430, "cơm tấm")):
        mon(p, x, 652, .85, k)


def scene_fourteen_pings(p, v, u, L):
    q = p.q
    k = p.stage(1, 7, 8, 9, 10, 11, 12, 15, 16)
    if k == 0:
        trang(p, 1700, 300)
        bua_toi(p, q > .55)
    elif k == 1:  # Bốn tin đầu, đúng thứ tự thật của chú Thịnh.
        n = 1 + (q > 4.08) + (q > 5.08) + (q > 6.08)
        nod = 10 * math.sin(p.t * 7) if 2 < q < 3 else 0
        nguoi(p, "thinh", 420, 470 + nod, 1.25, 1 if q < 3 else 0, 1)
        dt(p, 860, 560, 1.25, L.buzz[n - 1], 1, q > 3.05 or q < 1.4, badge=n)
        for i in range(n):
            f = A(p, (1.2, 4.1, 5.1, 6.1)[i])
            if f:
                the(p, go(860, 1230 + i % 2 * 300, f), go(560, 380 + i // 2 * 290, f), L.buzz[i], 1.4, 1)
    elif k == 2:
        nang(p, 960, 330, 80)
        p.text(960, 520, "buổi trưa", 64)
        for i in range(4):
            the(p, 510 + i * 300, 760 - 26 * abs(math.sin(p.t * 1.6 + i)), L.buzz[i], 1.35)
    elif k == 3:
        nguoi(p, "thinh", 330, 480, 1.15, 1, 1)
        for i in range(6):  # Tổ thợ, mỗi người một phần cơm.
            x, y, f = 860 + i % 3 * 330, 380 + i // 3 * 330, A(p, 8.25 + i * .09)
            head(p, x, y, 56, NIGHT)
            p.d.pieslice([w * diner.S for w in (x - 62, y - 72, x + 62, y + 44)], 180, 360, TICH, INK, 8)
            if f:
                mon(p, go(480, x + 128, f), go(650, y + 60, f), .7, L.buzz[i])
    elif k == 4:
        for x, name, a in ((560, "trưa", 9.1), (1360, "tối", 9.5)):
            f = A(p, a)
            if f:
                p.text(x, 270, name, 64)
                dt(p, x, 590, 1.35, "phở", 1, name == "tối")
                if name == "trưa":
                    p.tick(x + 180, 350, 44)
        if q > 9.75:
            p.text(960, 590, "=", 160, RED)
    elif k == 5:
        n = min(14, 1 + int(14 * part(q, 10.1, 10.7)))
        dt(p, 300, 590, 1.2, L.buzz[n - 1], 1, True)
        for i in range(n):
            the(p, 720 + i % 5 * 220, 330 + i // 5 * 225, L.buzz[i], 1.15, 1)
        p.text(1700, 790, n, 150, RED)
    elif k == 6:
        bua_toi(p, False, 1, 0, 14, A(p, 11.15))
        if q > 11.35:
            noi(p, 1250, 260, 150, 120, 1240, 350)
            p.text(1250, 258, "?", 84, RED)
    elif k == 7:
        g = go(.3, 1, A(p, 12.1, .45))  # Chú mở ứng dụng: điện thoại phóng to dần.
        p.box(580 - 280 * g, 600 - 380 * g, 560 * g, 760 * g, INK, 56 * g)
        p.box(580 - 250 * g, 600 - 338 * g, 500 * g, 676 * g, WHITE, 32 * g)
        if q < 13:
            nguoi(p, "thinh", 1330, 480, 1.3, 0, -1)
        if q > 13:
            for i in range(18):
                f = A(p, 13.1 + i * .025, .1)
                if f:
                    x, y = 1010 + i % 6 * 130, 350 + i // 6 * 130
                    xu(p, x, y + 30 * (1 - f), 40)
            if q > 13.55:
                p.text(1335, 790, "18 đơn", 100, GREEN)
        if q > 14.1:
            f = A(p, 14.1, .4)
            xu(p, 580, 420, 60)
            p.text(580, 640, round(29 * f), 260, RED if f == 1 else INK)
        elif g == 1:
            xu(p, 580, 420, 60)
            for i in range(3):
                p.disc(530 + i * 50, 640 + 12 * math.sin(p.t * 6 - i), 14, FADE)
    elif k == 8:
        nguoi(p, "thinh", 960, 480, 1.4, 1, 0)
        dt(p, 1130, 540, .5)
        for i in range(16):
            f = (p.t * .28 + i * .37) % 1
            x = 180 + i * 104
            if not 720 < x < 1220:
                xu(p, x, 200 + 760 * f, 34)
    else:
        nguoi(p, "thinh", 520, 480, 1.25, 1, 1)
        rest = A(p, 16.45)
        dt(p, 1250, 560, 1.3, None if rest else "phở", not rest, not rest, rest > .5, badge=14)
        if rest:
            chuong(p, 1250, 560, 1.1, True)


def scene_just_fixed(p, v, u, L):
    q = p.q
    k = p.stage(2, 3, 5, 6, 8, 9, 10)
    if k == 1:  # Vừa sửa xong: dòng đỏ thành xanh, rồi dấu đạt.
        nguoi(p, "ban", 420, 470, 1.25, 1, 1)
        lap(p, 1200, 520, 2.3)
        f = A(p, 2.3, .25)
        for i in range(5):
            w = 360 - i * 53 % 170
            p.line([(940, 390 + i * 62), (940 + w, 390 + i * 62)], FADE if i != 2 else RED, 14)
            if i == 2 and f:
                p.line([(940, 390 + i * 62), (940 + w * f, 390 + i * 62)], GREEN, 14)
        if q > 2.65:
            p.tick(1410, 520, round(40 + 28 * A(p, 2.65, .12)))
        return
    k = max(0, k - 1)
    if k == 0:  # Câu thứ hai: điện thoại lùi ra xa, bạn chiếm khung.
        f = A(p, 1.05, .35)
        nguoi(p, "ban", go(420, 860, f), go(450, 440, f), go(1.2, 1.75, f), -f, 1)
        if f < 1:
            lap(p, 700 - 900 * f, 740, .95)
            if f == 0:
                p.arrow(930, 1290, 560, False)
        dt(p, go(1500, 1640, f), go(560, 340, f), go(1.2, .45, f), "phở", 1, True)
        if f == 1:
            hoi(p, 1130, 300, 160)
    elif k == 1:
        n = 15 if q < 4.08 else round(15 + 14 * A(p, 4.12, .4))
        nguoi(p, "thinh", 420, 470, 1.2, -1 if n < 18 else 0, 1)
        base, one = 920, 21
        p.box(980, base - n * one, 250, n * one, RED if n > 18 else AMBER, 14, INK, 6)
        p.line([(900, base - 18 * one), (1310, base - 18 * one)], GREEN, 10)
        p.text(1340, base - 18 * one, "18", 80, GREEN, "lm")
        p.text(1105, base - 60, n, 84, INK)
        if q < 4.08 and q > 3.4:
            p.text(1340, base - 13 * one, "thiếu 3", 76, mix(AMBER, RED, .4), "lm")
        if q > 4.6:
            p.text(1340, base - 26 * one, "dư 11", 76, RED, "lm")
    elif k == 2:
        n = int(1 + 49 * A(p, 5.1, .5))
        for i in range(n):  # Chú Thịnh ở góc đầu, rồi tới mấy chục khách khác.
            x, y = 240 + i % 10 * 160, 270 + i // 10 * 160
            sway = 5 * math.sin(p.t * 40 + i * 2)
            p.box(x - 32 + sway, y - 56, 64, 112, INK, 12)
            p.box(x - 26 + sway, y - 46, 52, 92, WHITE, 6)
            xu(p, x + sway, y, 18)
            for side in (-1, 1):
                p.line([(x + side * 48, y - 18), (x + side * 48, y + 18)], RED, 5)
    elif k == 3:
        nguoi(p, "ban", 420, 470, 1.25, -1, 1)
        f = interp(q, (6.1, 0), (6.45, 1), (6.7, 1), (6.95, .1), (7.2, .1), (7.9, 1))
        for i in range(3):
            cot(p, 860 + i * 300, 240, i, 170, 660, [(f, TICH)])
        if q > 7.1:
            p.tick(620, 330, 54)
    elif k == 4:
        khuc(p, 8.02, 0 if q > 8.5 else -1)
    elif k == 5:
        for i, name in enumerate(("Hai", "Ba", "Tư", "Năm")):
            lich(p, 330 + i * 420, 470, name, 1.0, hot=i == 3)
            f = A(p, 9.2 + i * .15, .15)
            if f:
                p.slot(210 + i * 420, 700, 240, 120)
    else:
        days = ("Năm", "Tư", "Ba", "Hai")
        f = interp(q, (10.1, 0), (10.6, 3))
        i = min(3, int(f + .001))
        nguoi(p, "ban", 420, 470, 1.2, 0, 1)
        lich(p, 1150, 540, "thứ " + days[i], 1.9)
        if f < 3 and f % 1 > .1:
            g = f % 1  # Tờ lịch lật ngược.
            p.box(1150 - 323, 255 - 40 * g, 646, 570 * (1 - g), GIAY, 20, INK, 6)
        if q > 10.7:
            p.tick(1510, 280, 40)


def quan_nho(p, L, t, again=False, on=True, ribbon=None, staff=True, busy=None, pull=0, shown=True):
    """Quán thu nhỏ của lượt kéo dải: ba quyển, hai bếp, lưới 240 đơn. Bếp trên cầm quyển 2, bếp dưới cầm quyển 0 và 1."""
    run = L.again if again else L.cook
    size = [len(x) for x in run.t]
    for k in range(3):
        f = run.rows(k, t) / size[k] if ribbon is None else ribbon
        cot(p, 100 + k * 240, 250, k, 150, 620, [(f - pull, BEP)])
    now = lambda ks: any(run.rows(k, t) < size[k] and run.rows(k, t + 120) > run.rows(k, t - 60) for k in ks)
    for i, ks in enumerate(((2,), (0, 1))):
        y = 370 + i * 300
        kitchen(p, 1010, y, .62, bool(on and busy is not False and now(ks)), on)
        if staff:
            head(p, 1165, y + 20, 32, WHITE)
            p.box(1140, y - 34, 50, 34, WHITE, 12, INK, 4)
        for j, b in enumerate(ks):
            book(p, 870 - 2 * j, y - 40 + j * 90 if len(ks) > 1 else y, b, .42)
    if shown:
        lit = (lambda n: RED if run.when[n] <= t else None) if again else (lambda n: GREEN if run.when[n] <= t else None)
        cells(p, lit, 1290, 330, 28, 20)
    return run.total(t)


def scene_kitchen_reset(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 4, 5, 10, 14, 16, 17)
    done, again = L.cook, L.again
    if k == 0:
        nguoi(p, "chi", 330, 450, 1.15, 0, 1)
        nguoi(p, "ban", 1590, 450, 1.15, 0, -1)
        for i in range(3):
            cot(p, 640 + i * 230, 260, i, 170, 600)
        lens(p, 760 + 420 * (.5 + .5 * math.sin(p.t * .9)), 560 + 130 * math.sin(p.t * 1.7), 84)
    elif k == 1:
        nguoi(p, "ban", 960, 400, 1.3, 0)
        lap(p, 960, 780, 1.1)
        if q > 1.45:
            p.text(1240, 330, "!", 200, RED)
    elif k == 2:
        f = 1 if q < 3.1 else 1 - A(p, 3.15, .25)
        for i in range(3):
            cot(p, 260 + i * 250, 250, i, 160, 620, [(f, BEP)])
        kitchen(p, 1420, 480, 1.1, q > 3.4)
        if q < 3.1:
            p.arrow(1230, 1070, 640)
        if q > 3.1:
            tay_keo(p, 180, 560, 1.4)
        if q > 3.4:
            for i in range(int(18 * A(p, 3.42, .45))):
                p.bowl(1130 + i % 9 * 84, 800 + i // 9 * 90, .55)
    elif k == 3:
        f = A(p, 4.15, .4)
        s = go(1.0, .62, f)
        p.box(960 - 760 * s, 560 - 330 * s, 1520 * s, 660 * s, mix(PAPER, WHITE, .5), 30, INK, 7)
        for i in range(3):
            book(p, 960 + (-520 + i * 230) * s, 560, i, 1.25 * s)
        for i in range(2):
            kitchen(p, 960 + (240 + i * 310) * s, 560, .75 * s, False)
        if f == 1:
            lens(p, 1420, 790, 80)
    elif k == 4:  # Bếp đang mở: 240 đơn vừa nấu xong, lệnh kéo dải bị từ chối.
        t = interp(q, (5.05, done.a + (done.z - done.a) * .7), (5.45, done.z + 200))
        tug = .035 * abs(math.sin(p.t * 9)) if 6.15 < q < 7.05 else 0
        n = quan_nho(p, L, t, staff=q < 9.05, pull=tug)
        p.text(1570, 760, n, 110, GREEN)
        if 6.1 < q < 7.3:
            tay_keo(p, 415, 560, 1.4 + tug * 4)
        if 7.1 < q < 9:
            p.tick(415, 560, 84, False)
        if 7.4 < q < 8.1:
            p.text(415, 940, "từ chối", 60, RED)
        if 8.1 < q < 9:
            p.tick(1010, 520, 44)
        if q > 9.05:
            hoi(p, 1165, 520, 130)
    elif k == 5:  # Bếp tắt, lệnh được nhận, mở lại thì nấu lại đủ 240.
        t = interp(q, (12.9, again.a - 400), (13.05, again.a - 60), (13.85, again.z + 200))
        on = q > 12.1
        up = 1 - A(p, 11.2, .45)
        n = quan_nho(p, L, t, q > 12.1, on, None if q > 12.1 else up, q > 12.1, shown=q > 12.1) if q > 12.1 else quan_nho(
            p, L, done.z + 200, False, False, up, False)
        if q < 11.2 and q > 10.4:
            tay_keo(p, 415, 560, 1.4)
        if 11.5 < q < 12.05:
            p.tick(415, 560, 84)
        if q > 13:
            p.text(1570, 760, n, 110, RED)
        elif q < 11.1:
            trang(p, 1165, 250, 44)
    elif k == 6:
        for x, on in ((520, True), (1400, False)):
            hot = q > 15.1
            if hot and not on:
                p.box(x - 370, 230, 740, 620, mix(RED, WHITE, .75), 30, RED, 8)
            kitchen(p, x - 130, 540, .95, False, on)
            f = 1 if on else 1 - A(p, 15.15, .3)
            cot(p, x + 130, 300, 0, 150, 470, [(f, BEP)])
            if hot:
                p.tick(x, 910, 52, not on)
        if q < 15.08:
            hoi(p, 960, 540, 200)
    elif k == 7:
        trang(p, 300, 320, 90)
        kitchen(p, 560, 620, 1.2, False, False)
        nguoi(p, "ban", 1240, 470, 1.15, 0)
        lap(p, 1240, 800, .95)
        for i, y in enumerate((330, 420)):
            p.box(1500, y - 28, 56, 56, WHITE, 10, INK, 5)
            if q > 16.4 + i * .25:
                p.tick(1528, y, 24)
            p.line([(1590, y), (1740 - i * 40, y)], FADE, 10)
    else:
        for i, name in enumerate(("Hai", "Ba", "Tư", "Năm")):
            lich(p, 330 + i * 420, 480, name, 1.0, hot=i == 3 and q > 18.5)
        f = A(p, 18.15, .4)
        x, y = go(330, 1590, f), 780 - 90 * math.sin(math.pi * f)
        p.box(x - 90, y - 80, 180, 190, GIAY, 12, INK, 5)
        strap(p, x + 10, y + 70, BEP)
        tay_keo(p, x - 40, y + 15, .75)


def scene_new_name(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 4, 5, 10, 12, 14, 15)
    if k == 0:
        nguoi(p, "ban", 330, 470, 1.15, 0, 1)
        for i in range(3):
            cot(p, 640 + i * 240, 260, i, 160, 600, [(.8, BEP)])
        kitchen(p, 1610, 540, .9)
        lens(p, 820 + 300 * (.5 + .5 * math.sin(p.t)), 430, 74)
        if q > .5:
            hoi(p, 520, 320)
    elif k == 1:  # Tới đọc sổ thì phải xưng tên.
        may_chu(p, 960, 520, 1.1)
        kitchen(p, 320, 500, .85)
        may(p, 1590, 510, .95, "" if q < 1.7 else None, color=NHAP, coin=False)
        if q > 1.25:
            bang(p, 320, 730, "bếp", 1.1)
        if q > 1.6:
            p.text(960, 880, "consumer group", 80, BLUE)
        if q > 1.7:
            hoi(p, 1590, 670, 100)
    elif k == 2:
        cot(p, 800, 240, 0, 320, 680, [(.8, BEP)] + ([(.3 + .1 * math.sin(p.t), NHAP)] if q > 2.45 else []), n=15)
        kitchen(p, 1560, 790, .62)
        if q > 2.45:
            may(p, 1560, 460, .75, color=NHAP, coin=False)
        if q > 3.15:
            khoa_so(p, 1260, 830, 1.1)
            nguoi(p, "ban", 400, 470, 1.15, 1, 1)
    elif k == 3:
        f = A(p, 4.15)
        may(p, 520, 480, 1.35, "" if f < 1 else "lật sổ", color=NHAP, coin=False)
        cot(p, 1080, 240, 0, 320, 680, [(.8, BEP)] + ([(0, NHAP)] if q > 4.5 else []), n=15)
        if q > 4.6:
            p.arrow(760, 1000, 295)
    elif k == 4:  # Phát lại: 3.000 đơn cũ, 480 đơn mới, ba bếp vẫn nấu.
        t = interp(q, (5, L.guests.a), (7.12, L.guests.a + 160), (8, 55600), (8.55, 60200), (8.92, L.busy.z + 60))
        seen = q > 7.1
        kitchens = L.guests.first
        for i in range(3):
            size = L.size[i]
            old = kitchens[i] / size
            come = (kitchens[i] + L.guests.rows(i, t)) / size
            cook = (kitchens[i] + L.busy.rows(i, t)) / size
            bands = []
            if q > 6.05:
                bands.append((0, old * A(p, 6.1, .4), mix(NIGHT, WHITE, .72)))
            bands.append((old, come, mix(BEP, WHITE, .6)))
            cot(p, 130 + i * 270, 240, i, 180, 660, [(cook, BEP)] + ([(L.reader(i, t) / size, NHAP)] if seen else []), bands)
            busy = t < L.busy.z
            kitchen(p, 1090 + i * 290, 420, .58, busy)
            if q > 9.1:
                p.tick(1090 + i * 290 + 95, 330, 28)
        if 6.45 < q < 7.05:
            p.text(480, 965, "3.000 đơn cũ", 60, NIGHT)
        if seen:
            may(p, 1230, 720, .95, "lật sổ", color=NHAP, coin=False)
            n = round(sum(L.reader(i, t) for i in range(3)))
            p.text(1600, 720, f"{n:,}".replace(",", "."), 100, NHAP)
            if q > 8.92:
                p.tick(1600, 830, 40)
    elif k == 5:
        if q < 11.08:
            for i in range(3):
                cot(p, 620 + i * 250, 330, i, 170, 460, [(1, BEP), (1, NHAP)])
            may(p, 1560, 520, 1.1, "lật sổ", color=NHAP, coin=False)
            kitchen(p, 330, 560, .8)
        else:
            rows = int(9 * A(p, 11.1, .4)) + 1
            for j in range(rows):
                for i in range(4):
                    p.box(260 + i * 190, 880 - j * 70, 170, 56, BOOKS[(i + j) % 3], 8, INK, 4)
            may_chu(p, 1400, 560, 1.15, -1, True)
            if q > 11.6:
                hoi(p, 1720, 420, 160)
    elif k == 6:
        nguoi(p, "chi", 420, 470, 1.2, 0 if q < 13 else -.5, 1)
        p.box(720, 260, 420, 620, WHITE, 16, INK, 6)
        for i in range(6):
            f = A(p, 12.15 + i * .08, .1)
            if f:
                head(p, 790, 318 + i * 98, 22, KHACH[i])
                p.line([(850, 335 + i * 98), (850 + (120 + i * 37 % 90) * f, 335 + i * 98)], INK, 9)
            if q > 13.15 + i * .1:
                p.tick(1090, 330 + i * 98, 24)
        if q > 13.08:
            dt(p, 590, 560, .42)
            f = A(p, 13.3)
            if f:
                nguoi(p, "sep", 1580 + 500 * (1 - f), 470, 1.15, 1, -1)
                for i in range(4):
                    g = (p.t * .5 + i / 4) % 1
                    xu(p, 1430 - 270 * g, 600 - 140 * math.sin(math.pi * g), 30)
    elif k == 7:
        for i in range(8):
            x = 330 + i % 4 * 420
            y = 330 + i // 4 * 330 - 24 * abs(math.sin(p.t * 3 + i))
            man(p, x, y, KHACH[i % 6], .62, i in (1, 5), 1)
            xu(p, x + 100, y + 20, 32)
    else:
        nguoi(p, "sep", 960, 600, 1.3, 1)
        f = A(p, 15.3)
        if f:  # Bóng đèn sáng lên, bên trong là một điểm thưởng.
            p.disc(960, 350, 84 * f, mix(AMBER, WHITE, .35), INK, 6)
            xu(p, 960, 350, 40 * f + 1)
            for i in range(5):
                a = math.pi + i * math.pi / 4
                p.line([(960 + 110 * math.cos(a), 350 + 110 * math.sin(a)), (960 + 145 * math.cos(a), 350 + 145 * math.sin(a))], AMBER, 10)


def scene_copied_file(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 3, 5, 6, 7, 8, 9, 12)
    if k == 0:
        nguoi(p, "sep", 330, 460, 1.15, 1, 1)
        nguoi(p, "ban", 640, 460, 1.15, 0, -1)
        for i in range(int(12 * A(p, .3, .5))):
            x, y = 960 + i % 4 * 220, 330 + i // 4 * 220
            head(p, x, y, 46, KHACH[i % 6])
            xu(p, x + 70, y + 10, 28)
    elif k == 1:
        f, g = A(p, 1.12), A(p, 1.5)
        the(p, 380, 540, "phở", 1.9)
        if f:
            p.arrow(580, 780, 540)
            xu(p, 930, 540, 105 * f + 1)
        if g:
            p.arrow(1080, 1280, 540)
            dt(p, 1510, 540, 1.3, "phở", 1, q > 1.65)
    elif k == 2:
        n = interp(q, (2.15, 0), (2.7, 24))
        for i in range(3):
            cot(p, 460 + i * 380, 260, i, 200, 620)
            for j in range(8):
                if j * 3 + i < n:
                    xu(p, 460 + i * 380 + 235, 350 + j * 68, 27)
    elif k == 3:  # Ba mươi ngày, sổ chỉ còn giữ bảy ngày cuối.
        gone = A(p, 3.2, .4)
        for i in range(30):
            x, y = 180 + i % 15 * 106, 320 + i // 15 * 190
            keep = i >= 23
            c = NIGHT if keep else mix(NIGHT, PAPER, .25 + .68 * gone)
            p.box(x, y, 82, 130, mix(WHITE, PAPER, 0 if keep else gone), 10, c, 5)
            p.box(x, y, 82, 32, c, 10)
        if q > 3.55:
            p.box(1014, 494, 768, 162, None, 18, GREEN, 8)
            p.text(1398, 720, "7 ngày", 72, GREEN)
        if q > 4.1:
            f = A(p, 4.45, .35)
            p.text(221, 760, "từ đây?", 60, NHAP)
            x, y = go(221, 1055, f), go(480, 690, f)
            if f == 0 or f == 1:
                p.poly([(x, y - 22), (x - 26, y + 22), (x + 26, y + 22)], NHAP)
            if 0 < f < 1:
                p.disc(x, 480, 18, NHAP)
            if f == 1:
                may_chu(p, 960, 880, .7)
    elif k == 4:
        f = (q - 5.08) / .92
        x = go(1240, 1750, f)
        y = 300 + 420 * f * f
        if y < 640:
            nang(p, x, y, 62)
        nguoi(p, "ban", 720, 450, 1.25, 0)
        lap(p, 720, 800, 1.05)
        for i in range(4):
            g = clamp(f * 5 - i)
            if g:
                p.line([(620, 748 + i * 32), (620 + (110 + i * 53 % 90) * g, 748 + i * 32)], INK, 9)
    elif k == 5:
        nguoi(p, "ban", 420, 470, 1.15, 0, 1)
        nguoi(p, "dong", 900, 470, 1.15, 1, -1)
        f = A(p, 6.3)
        if f:
            kitchen(p, 1580, 380, .7, True)
            giay(p, go(1580, 1255, f), 640, name="bếp", s=1.15)
        if q > 6.6:
            p.tick(1580, 640, 60)
    elif k == 6:
        kitchen(p, 330, 520, .85)
        may(p, 1590, 520, 1.0, mood=1)
        f, g = A(p, 7.35, .15), A(p, 7.6, .15)
        if f:
            may_chu(p, 960, 380, .8, 1)
        if g:
            for i in range(3):
                book(p, 790 + i * 170, 740, i, .95)
        if f:
            p.arrow(510, 760, 400)
            p.arrow(1420, 1160, 400)
        if g:
            p.arrow(510, 700, 740)
            p.arrow(1420, 1220, 740)
    elif k == 7:  # Chép nguyên tờ, tên nhóm cũng đi theo.
        f = A(p, 8.15, .35)
        giay(p, 560, 560, name="bếp", s=1.6)
        if f:
            giay(p, go(560, 1300, f), 560, name="bếp", extra="từ đầu" if q > 8.6 else None, s=1.6)
        kitchen(p, 180, 330, .45, False)
        if f == 1:
            may(p, 1690, 330, .5, color=TICH)
    elif k == 8:
        trang(p, 1720, 300)
        on = q > 9.4
        may(p, 520, 520, 1.5, None, on)
        if q > 10.1:
            for i in range(7):
                p.disc(340 + i * 60, 800, 19, GREEN if q > 10.12 + i * .05 else FADE, INK, 4)
        if q > 11.05:
            for i in range(5):
                f = (p.t * .3 + i / 5) % 1
                y = 960 - 780 * f
                if 235 < y < 940:
                    the(p, 1140, y, ("phở", "cơm tấm", "bún chả", "bánh mì", "phở")[i], .85)
                    p.arrow(1240, 1340, y)
                    xu(p, 1400, y, 38)
    else:
        f = A(p, 12.35, .5)
        trang(p, 1720, 300)
        if f < .05:
            lap(p, 560, 700, 1.1)
        else:
            p.box(560 - 165, 786, 330, 26, NIGHT, 10, INK, 5)
            p.box(560 - 209, 812, 418, 28, FADE, 10, INK, 5)
        nguoi(p, "ban", go(900, 1500, f), 470 + 8 * math.sin(p.t * 8) * (0 < f < 1), 1.2, 1, 1)
        p.line([(120, 842), (820, 842)], WOOD, 14)
        giay(p, 230, 730, name="bếp", s=.55, rows=2)


def ghe_ban(p, x, kind=None, who=None, mood=-1, left=1.0, want=None):
    """Một bàn khách: có món thì ăn, chưa có thì ngồi nhìn bàn trống."""
    if who:
        nguoi(p, who, x, 470, .95, mood)
    else:
        man(p, x, 470, KHACH[0 if x < 1200 else 3], .95, False, mood)
    p.box(x - 210, 700, 420, 36, WOOD, 12, INK, 5)
    p.box(x - 20, 736, 40, 170, mix(WOOD, INK, .35), 6, INK, 4)
    if kind:
        mon(p, x, 660, 1.0, kind)
        if left < .5:
            p.d.ellipse([v * diner.S for v in (x - 48, 654, x + 48, 672)], "#A5562E")
    if want:
        noi(p, x + 60, 265, 210, 140, x + 20, 372)
        mon(p, x + 60, 260, .85, want)


def don(p, x, y, n, kind, s=1.0, fade=False):
    """Tờ đơn có mã và món."""
    w, h = 340 * s, 150 * s
    p.box(x - w / 2 + 7, y - h / 2 + 9, w, h, mix(PAPER, INK, .2), 16)
    p.box(x - w / 2, y - h / 2, w, h, mix(WHITE, PAPER, .6) if fade else WHITE, 16, FADE if fade else INK, 5)
    p.text(x - 70 * s, y - 4, n, round(74 * s), FADE if fade else INK)
    mon(p, x + 85 * s, y - 4, .75 * s, kind)


BA_DON = ((247, "bánh mì", False), (248, "phở", True), (249, "bún chả", False))


def scene_missing_food(p, v, u, L):
    q = p.q
    k = p.stage(1, 5, 9, 13, 14, 15, 16)
    if k == 0:
        trang(p, 260, 310, 74)
        nha(p, 420, 680, 1.15)
        nguoi(p, "ban", 780, 610, .62, 1)
        kitchen(p, 1450, 620, 1.15, False)
        for i in range(3):
            if q > .45 + i * .15:
                x, y = 1160 + i * 270, 330 - 14 * math.sin(p.t * 3 + i)
                noi(p, x, y, 170, 100, x + 40, 430)
                for j in range(3):
                    p.disc(x - 36 + j * 36, y, 9, INK)
    elif k == 1:
        ghe_ban(p, 380, None, "thinh", 0 if q < 2 else -1, want="bún chả" if q > 1.4 else None)
        if q > 3.08:
            ghe_ban(p, 960, None, None, -1, want="bánh mì" if q > 3.3 else None)
        elif q > 2.08:
            p.clock(960, 520, 130, 4 * ((q - 2.08) * 1.0 % 1))
        if q > 4.08:
            ghe_ban(p, 1540, "phở", None, 1, 1 - A(p, 4.2, .4))
    elif k == 2:
        nguoi(p, "chi", 330, 470, 1.15, -1 if q < 7 else 0, 1)
        for i, x in enumerate((1000, 1500)):
            nguoi(p, "tho", x, 470, 1.0, 0, -1)
            kitchen(p, x + 215, 690, .5, False)
            if q > 6.1:  # Khoanh tay đứng không.
                p.line([(x - 90, 640), (x + 60, 600)], INK, 22)
                p.line([(x - 90, 640), (x + 60, 600)], SKIN, 13)
                p.line([(x + 90, 640), (x - 60, 600)], INK, 22)
                p.line([(x + 90, 640), (x - 60, 600)], SKIN, 13)
        if 5.3 < q < 6.05:
            p.text(560, 330, "!", 170, RED)
        if 7.05 < q < 8.05:
            noi(p, 820, 260, 250, 150, 925, 360)
            mon(p, 780, 254, .8, "bún chả")
            p.text(885, 258, "?", 84, RED)
        if q > 8.1:
            for i in range(5):
                f = A(p, 8.15 + i * .1, .12)
                if f:
                    p.ticket(640 + i * 60, 880 - 6 * i, None, .9)
                    p.tick(640 + i * 60, 880 - 6 * i, 20)
    elif k == 3:  # Đơn thật: 247 và 249 không tới bếp, 248 thì có.
        kitchen(p, 1590, 560, .95, 11.35 < q < 12.05)
        for i, (n, kind, ok) in enumerate(BA_DON):
            y, at = 330 + i * 240, 10 + i
            if q < 9.15 + i * .15:
                continue
            f = A(p, at + .15, .35)
            x = 480
            if ok:
                p.arrow(700, 1360, y, f == 1)
                don(p, x, y, n, kind, 1.1)
                if f:
                    don_x = go(700, 1290, f)
                    if f < 1:
                        p.ticket(don_x, y - 50, None, .8)
                    p.tick(x + 240, y - 60, 40) if f == 1 else None
            else:
                p.arrow(700, 1360, y, False)
                don(p, x, y, n, kind, 1.1)
                if f:
                    p.tick(go(700, 1000, f), y, 50, False)
        if q < 10:
            lens(p, 420 + 60 * math.sin(p.t * 2), go(330, 810, clamp(q - 9.2)), 90)
        if q > 12.3:
            nguoi(p, "thinh", 175, 760, .62, -1, 1)
    elif k == 4:
        for i in range(5):
            x = 330 + i * 315
            dt(p, x, 560, 1.0, ("phở", "bánh mì", "phở", "bún chả", "cơm tấm")[i])
            if q > 13.15 + i * .1:
                p.tick(x, 660, 36)
    elif k == 5:
        for i in range(3):
            cot(p, 420 + i * 420, 250, i, 260, 560, n=9)
        for i, (n, kind, ok) in enumerate(BA_DON):  # Quyển và thứ tự lấy từ lượt chạy.
            b = L.place[n][0]
            f = A(p, 14.15 + i * .2, .2)
            if f:
                y = 470 + (120 if n == 249 else 0)
                p.box(420 + b * 420 + 16, y - 46, 228, 92, mix(AMBER, WHITE, .55), 12, INK, 5)
                p.text(420 + b * 420 + 100, y - 2, n, 58)
                p.tick(420 + b * 420 + 200, y, 26)
    elif k == 6:
        for i, x in enumerate((430, 960, 1490)):
            if i == 0:
                may_chu(p, x, 520, 1.0)
            else:
                kitchen(p, x, 500, .95, False)
            for j in range(3):
                on = q > 15.15 + (i * 3 + j) * .05
                p.disc(x - 60 + j * 60, 790, 22, GREEN if on else FADE, INK, 5)
    else:
        p.box(1240, 230, 560, 700, mix(WOOD, INK, .3), 14, INK, 7)
        p.box(1290, 280, 460, 650, mix(AMBER, WHITE, .6), 6, INK, 5)
        kitchen(p, 1530, 640, .8, False)
        hand = 1090, 350
        for i in range(6):
            f = (p.t * .16 + i / 6) % 1
            x = 120 + 1200 * f
            if i % 3 == 1 and x > 850:  # Tay thò ra, chộp tờ đơn rồi rút lên.
                if x < 960:
                    p.ticket(x, 620, None, .95, mix(AMBER, WHITE, .3))
                    g = ease((x - 850) / 110)
                    hand = go(1090, x + 20, g), go(350, 585, g)
                else:
                    g = clamp((x - 960) / 190)
                    if g < 1:
                        hand = go(980, 1090, g), go(585, 350, g)
                        p.ticket(hand[0] - 20, hand[1] + 35, None, .95, mix(AMBER, WHITE, .3))
            elif x < 1300:
                p.ticket(x, 620, None, .95, mix(AMBER, WHITE, .3) if i % 3 == 1 else WHITE)
        p.line([(1240, 250), hand], INK, 70)
        p.disc(*hand, 48, INK)


def scene_third_member(p, v, u, L):
    q = p.q
    k = p.stage(1, 3, 4, 5, 7, 8, 10, 12, 14, 16, 19, 22)
    if k == 0:
        nguoi(p, "chi", 420, 450, 1.15, -1, 1)
        dt(p, 620, 560, .5)
        nguoi(p, "ban", 1400, 450, 1.15, 0, -1)
        lap(p, 1400, 800, .95)
        for i in range(3):
            if (p.t * 2) % 4 > i:
                p.disc(800 + i * 110, 560, 15, INK)
    elif k == 1:
        may_chu(p, 960, 400, .95, 0)
        nguoi(p, "ban", 250, 470, 1.0, 0, 1)
        if q < 2.05:
            noi(p, 530, 330, 390, 130, 380, 440)
            p.text(530, 326, "nhóm bếp?", 58)
        else:
            for i, who in enumerate(("bep-1", "bep-2", "tich-diem-trung-ten")):
                f = A(p, 2.15 + i * .13, .15)
                if f:  # Ai cầm quyển nào: đúng bản chụp của lượt chạy.
                    x = 640 + i * 340
                    head(p, x, 740, 58, NIGHT)
                    book(p, x + 110, 830, L.three[who][0], .75)
            if q > 2.6:
                p.text(1520, 400, "3", 200, RED)
    elif k == 2:
        p.box(260, 230, 1400, 700, mix(PAPER, WHITE, .6), 24, INK, 7)
        for x in (520, 960):
            nguoi(p, "tho", x, 450, 1.05, 0)
            kitchen(p, x, 838, .48, False)
        ghost(p, 1400, 450, 86)
        p.slot(1290, 550, 220, 180)
        hoi(p, 1400, 450, 110)
    elif k == 3:
        cot(p, 480, 240, 2, 380, 680, n=11)
        p.poly([(830, 610), (1500, 610), (1500, 760), (830, 760), (880, 685)], BEP)
        p.text(1190, 682, "bếp", 100, WHITE)
        if q > 4.45:
            for i, x in enumerate((1040, 1190, 1340)):
                head(p, x, 420, 44, FADE)
            hoi(p, 1500, 440, 110)
    elif k == 4:
        f = A(p, 6.08, .25)
        if f < 1:
            head(p, 960, 480, 150 * (1 - f) + 2, NIGHT)
        if f > 0:
            may(p, 960, 500, 1.7 * f + .05, "bếp" if f > .9 else None)
        if q < 6:
            lens(p, 960 + 220 * math.cos(p.t * 1.5), 520 + 60 * math.sin(p.t * 2), 130)
            if q > 5.5:
                p.text(1420, 420, "!", 220, RED)
        else:
            nguoi(p, "ban", 330, 480, 1.05, -1, 1)
    elif k == 5:
        kitchen(p, 260, 480, .7, False)
        giay(p, 620, 560, name="bếp", s=1.5)
        p.arrow(890, 1030, 560)
        giay(p, 1290, 560, name="bếp", extra="từ đầu", s=1.5)
        may(p, 1690, 450, .7)
        if q > 7.4:
            p.box(1290 - 150, 560 - 34, 300, 140, None, 24, RED, 9)
    elif k == 6:
        may(p, 520, 600, 1.35, "bếp")
        may_chu(p, 1400, 560, 1.25, 1 if q > 9.5 else 0)
        if q < 9.05:
            if q > 8.3:
                noi(p, 720, 280, 460, 130, 600, 425)
                p.text(720, 276, "tôi là bếp", 66)
        else:  # Kafka chỉ thấy cái bảng tên, không thấy thiếu cái chảo.
            chao(p, 900, 360, 1.1, FADE)
            p.tick(900, 360, 44, False)
            hoi(p, 1745, 300, 120)
    elif k == 7:
        for i, x in enumerate((400, 960, 1520)):
            if i < 2:
                nguoi(p, "tho", x, 470, 1.0, 0)
            else:
                may(p, x, 520, 1.05)
            bang(p, x, 800, "bếp")
        p.line([(400, 300), (1520, 300)], BEP, 12)
        for x in (400, 960, 1520):
            p.line([(x, 300), (x, 340 if x < 1500 else 385)], BEP, 12)
        if q > 11.1:
            for i in range(9):
                f = A(p, 11.12 + i * .06, .25)
                x = (400, 960, 1520)[i % 3]
                if f:
                    p.ticket(go(960, x - 60 + i // 3 * 60, f), 925 + 60 * (1 - f), None, .62)
    elif k == 8:  # Hai người giữ ba quyển, thu lại, chia cho ba: đúng quyển của lượt chạy.
        xs = {"bep-1": 420, "bep-2": 960, "tich-diem-trung-ten": 1500}
        nguoi(p, "son", 420, 430, 1.0, 0 if q < 13.7 else -1)
        nguoi(p, "tho", 960, 430, 1.0, 0)
        f = A(p, 13.12, .22)
        if f:
            may(p, 1500 + 600 * (1 - f), 480, 1.0, "bếp")
        for b in range(3):
            a = next(w for w, h in L.two.items() if b in h)
            z = next(w for w, h in L.three.items() if b in h)
            x0 = xs[a] + (len(L.two[a]) > 1) * (-75 + 150 * L.two[a].index(b))
            g, h = A(p, 13.35, .2), A(p, 13.6, .2)
            mid = 800 + b * 160
            x = go(go(x0, mid, g), xs[z], h)
            y = 850 - 60 * math.sin(math.pi * (g if g < 1 else h))
            book(p, x, y, b, .85)
    elif k == 9:
        if q < 15.08:
            nguoi(p, "tho", 1560, 330, .62, 0)
            nguoi(p, "son", 1560, 600, .62, 0)
            may(p, 1560, 880, .6)
            for j, b in enumerate((L.three["bep-2"][0], L.three["bep-1"][0], 2)):
                y = 370 + j * 250
                book(p, 330, y, b, .85)
                p.line([(420, y), (1400, y)], mix(BOOKS[b], WHITE, .5), 5)
                for i in range(3):
                    f = (p.t * .3 + i / 3 + j * .13) % 1
                    x = 440 + 940 * f
                    if j == 2 and x > 1240:
                        xu(p, x, y, 34)
                    else:
                        p.ticket(x, y, None, .75, AMBER if j == 2 else WHITE)
        else:
            nguoi(p, "thinh", 700, 470, 1.25, -1)
            p.box(420, 790, 560, 44, WOOD, 12, INK, 6)
            for i in range(10):
                a = i * math.pi / 5
                p.line([(700 + 90 * math.cos(a), 735 + 36 * math.sin(a)), (700 + 90 * math.cos(a + .3), 735 + 36 * math.sin(a + .3))], FADE, 6)
            dt(p, 1330, 560, 1.25, "bún chả", 1)
    elif k == 10:
        a, z = L.dusk
        t = interp(q, (16.1, a - 50), (17, z + 100))
        cells(p, lambda n: GREEN if L.kitchen.get(n, 1e12) <= t else RED if q > 17.1 and n in L.taken else None, 390, 215)
        if 17.1 < q < 18.05:
            for n in L.taken:  # Viền nhấp để mắt bắt được ô bị lấy.
                if math.sin(p.t * 6) > 0:
                    x, y = 390 + (n - 1) % 24 * 48, 215 + (n - 1) // 24 * 48
                    p.d.rectangle([w * diner.S for w in (x, y, x + 39, y + 39)], None, WHITE, 6)
        if q < 17.08:
            p.text(960, 850, f"{sum(m <= t for m in L.kitchen.values())} đã nấu", 72, GREEN)
        elif q > 17.45:
            p.text(700 if q > 18.1 else 960, 850, len(L.taken), 120, RED)
            if q > 18.1:
                p.text(960, 850, "lượt sau", 56, FADE)
                p.text(1220, 850, LUOT_HAI, 120, RED)
    elif k == 11:
        if q < 20.08:
            may_chu(p, 960, 560, 1.5, 0)
            hoi(p, 1400, 400, 180)
        elif q < 21.08:
            may_chu(p, 960, 560, 1.5, 1)
            for i in range(3):
                if q > 20.2 + i * .15:
                    p.tick(660 + i * 300, 890, 44)
        else:
            f = A(p, 21.12, .6) * TOTAL
            cells(p, lambda n: None if n > f else GREEN if n in L.kitchen else TICH, 390, 215)
            if q > 21.75:
                p.tick(960, 850, 56)
    else:
        may(p, 700, 470, 1.6, "bếp", mood=-1)
        x = 700
        p.box(x - 90, 195 - 6, 180, 84, WHITE, 34, INK, 6)
        chao(p, 1330, 600, 2.0)
        if q > 22.4:
            hoi(p, 1330, 400, 170)


def chao(p, x, y, s=1.0, color=INK):
    p.d.pieslice([v * diner.S for v in (x - 80 * s, y - 60 * s, x + 80 * s, y + 60 * s)], 0, 180, color)
    p.box(x + 70 * s, y - 6 * s, 110 * s, 18 * s, color, 8)


def quyen_hai(p, L, x, y, f, color=BEP, late=1.0, w=300, h=680):
    """Quyển 2 của buổi tối thật: 77 dòng trưa, 62 dòng bị lấy, 12 dòng khuya. f là số dòng dải đã đi qua."""
    size, noon, gone = L.night[2], L.noon[2], L.noon[2] + 62
    bands = [(0, noon / size, mix(GREEN, WHITE, .65)), (noon / size, gone / size, mix(TICH, WHITE, .35))]
    if late > 0:
        bands.append((gone / size, (gone + 12 * late) / size, mix(GREEN, WHITE, .65)))
    cot(p, x, y, 2, w, h, [(f / size, color)], bands, 26)


def scene_no_catch_up(p, v, u, L):
    q = p.q
    k = p.stage(2, 6, 9, 10, 11, 13, 15, 16, 17, 19, 20, 21)
    size, noon, gone = L.night[2], L.noon[2], L.noon[2] + 62
    if k == 0:
        on = q < .4
        may(p, 1480, 500, 1.3, "bếp", on)
        nguoi(p, "son", 480, 430, 1.1, -1 if q < 1.4 else 0, 1)
        kitchen(p, 760, 640, .6, False)
        f = A(p, 1.15, .4)
        book(p, go(1480, 480, f), go(850, 830, f) - 160 * math.sin(math.pi * f), 2, 1.0)
    elif k == 1:
        a, z = L.midnight
        t = interp(q, (2.15, a - 50), (2.85, z + 50))
        lost = q > 3.1
        cells(p, lambda n: GREEN if n in L.kitchen else None, 250, 230, 46)
        if lost and q < 5:
            pulse = 3 + 3 * math.sin(p.t * 5)
            p.box(224 - pulse, 204 - pulse, 1148 + 2 * pulse, 504 + 2 * pulse, None, 24, RED, 6)
        n = sum(m <= t for m in L.late.values())
        for i in range(30):
            nut(p, 250 + i % 15 * 46, 770 + i // 15 * 46, 38, 38, GREEN if L.late[i + 1] <= t else mix(PAPER, INK, .14))
        p.text(1010, 812, n, 100, GREEN)
        busy = a - 40 < t < z
        for i in range(2):
            kitchen(p, 1620, 370 + i * 400, .62, busy)
        if 3.4 < q < 5.05:
            p.text(1290, 812, len(L.taken), 100, RED)
            if q < 4:
                hoi(p, 1420, 812, 90)
        if 4.08 < q < 5.05:
            f = clamp((q - 4.1) / .8)
            p.disc(1620, 565, 70, WHITE, INK, 7)
            p.d.pieslice([w * diner.S for w in (1562, 507, 1678, 623)], -90, -90 + 360 * f, mix(AMBER, WHITE, .2))
            p.text(1620, 562, round(15 * f), 60)
        if q > 5.1:
            p.text(1290, 812, len(L.taken), 100, RED)
            p.tick(1430, 812, 44, False)
    elif k == 2:  # Dải chung: ứng dụng kéo từ dòng 77 xuống hết 62 dòng, bếp cầm lại thì đi tiếp bên dưới.
        f = interp(q, (7.1, noon), (7.8, gone), (8.6, gone), (8.9, size))
        quyen_hai(p, L, 800, 240, f, late=clamp((f - gone) / 12))
        if q < 7.05:
            nguoi(p, "son", 380, 460, 1.0, 0, 1)
            may(p, 1560, 500, 1.0)
            bang(p, 380, 800, "bếp")
            bang(p, 1560, 720, "bếp")
        elif q < 8.05:
            may(p, 1560, 480, 1.15, "bếp")
            p.arrow(1350, 1190, 240 + 50 + 630 * f / size)
        else:
            nguoi(p, "son", 1560, 470, 1.15, 0, -1)
            y = 290 + 630 * (noon + 31) / size
            p.tick(700, y, 46)
            if q > 8.55:
                p.arrow(620, 780, 290 + 630 * (gone + 6) / size)
    elif k == 3:
        may(p, 420, 540, 1.3)
        p.box(860, 230, 720, 720, WHITE, 16, TICH, 9)
        for i in range(7):
            f = A(p, 9.2 + i * .08, .1)
            if f:
                y = 296 + i * 98
                mon(p, 950, y - 6, .5, ("bánh mì", "bún chả", "cơm tấm", "phở", "phở", "bún chả", "phở")[i])
                p.line([(1030, y), (1030 + (280 + i * 53 % 160) * f, y)], INK, 10)
    elif k == 4:
        nguoi(p, "ban", 240, 440, .95, -1, 1)
        dt(p, 400, 520, .42)
        x = go(700, 1250, clamp((q - 10.1) / .85))
        for i in range(3):
            tx = 760 + i * 250
            if i == 1:
                nguoi(p, "thinh", tx, 700, .53)
            else:
                head(p, tx, 700, 44, KHACH[i])
            p.box(tx - 90, 790, 180, 26, WOOD, 8, INK, 4)
            if x > tx - 20:
                mon(p, tx, 860, .7, ("bánh mì", "bún chả", "cơm tấm")[i])
        nguoi(p, "chi", x, 360, .8, -1, 1)
        kitchen(p, 1640, 560, .9, True)
    elif k == 5:
        may(p, 1450, 480, 1.25, "bếp", mood=-1)
        cot(p, 560, 240, 2, 320, 680, [(noon / size, BEP)], [(0, noon / size, mix(FADE, WHITE, .4)), (noon / size, gone / size, mix(TICH, WHITE, .35))], 26)
        if q > 12.1:
            p.text(330, 380, "trưa", 64)
            if q > 12.5:
                p.text(330, 480, "0", 130, RED)
            f = (p.t * .5) % 1
            y = go(290 + 630 * noon / size, 330, min(1, f * 1.4))
            tay_keo(p, 1010, 420, 1.1)
            p.tick(1010, 590, 40, False)
    elif k == 6:
        cot(p, 330, 330, 2, 260, 560, [(A(p, 13.3, .5) * .5, NHAP)] if q > 13.2 else [], n=16)
        bang(p, 460, 260, "tên mới")
        if q > 13.5:
            p.tick(700, 380, 44)
        if q > 14.08:
            f = go(noon, gone, A(p, 14.4, .4)) / size
            cot(p, 1220, 330, 2, 260, 560, [(f, BEP)], [(0, noon / size, mix(FADE, WHITE, .4))], 16)
            bang(p, 1350, 260, "bếp")
            p.arrow(1700, 1580, 380 + 510 * noon / size)
    elif k == 7:
        f = A(p, 15.7, .25)
        giay(p, 560, 560, name="bếp" if f < .5 else "tích điểm", s=1.7, cross=15.58 < q and f < .5)
        may(p, 1450, 500, 1.2, on=False)
        if q > 15.12:
            for i in range(3):
                g = A(p, 15.2 + i * .06, .15)
                if g < 1:
                    xu(p, 1240 + i * 100, 830 + 160 * g, 34 * (1 - g) + 2)
        if q > 15.48:
            chuong(p, 1450, 840, .9, True)
    elif k == 8:
        t = interp(q, (16.1, L.own.a - 20), (16.85, L.own.z + 20))
        for i in range(3):
            cot(p, 200 + i * 280, 250, i, 190, 650, [(1, BEP), (L.own.rows(i, t) / L.night[i], TICH)])
        may(p, 1390, 450, 1.2, "tích điểm")
        if t > L.own.z:
            p.tick(1390, 790, 70)
    elif k == 9:
        may_chu(p, 960, 430, 1.0)
        if q < 18.08:
            may(p, 420, 500, 1.1, "tích điểm")
            nguoi(p, "tho", 1520, 440, 1.0)
            bang(p, 1520, 760, "bếp")
            p.arrow(620, 740, 440)
            p.arrow(1370, 1185, 440)
        else:
            may(p, 420, 500, 1.1, "bếp")
            nguoi(p, "son", 1520, 440, 1.0, -1)
            bang(p, 1520, 760, "bếp")
            f = A(p, 18.3, .4)
            book(p, go(1520, 420, f), 905 - 130 * math.sin(math.pi * f), 2, .85)
    elif k == 10:
        for x, name in ((480, "bếp"), (1440, "tích điểm")):
            if name == "bếp":
                nguoi(p, "tho", x, 400, .9)
            else:
                may(p, x, 440, .95)
            bang(p, x, 700, name, 1.1)
            for i in range(3):
                book(p, x + (i - 1) * 150, 860, i, .8)
        if q > 19.3:
            p.text(960, 700, "≠", 170, GREEN)
    elif k == 11:
        may(p, 960, 500, 1.6, "tích điểm")
        p.tick(1330, 340, 56)
        for i in range(3):
            xu(p, 520 - i * 90, 560 + 14 * math.sin(p.t * 2 + i), 34)
    else:
        nguoi(p, "son", 960, 460, 1.4, -1)
        for i in range(2):
            p.line([(790 + i * 340, 250 + 8 * math.sin(p.t * 5)), (750 + i * 420, 210 + 8 * math.sin(p.t * 5))], RED, 9)
        p.slot(885, 850, 150, 130)
        hoi(p, 960, 915, 90)


CHO = {"bep-3": 300, "bep-1": 740, "bep-2": 1180, "bep-4": 1620}  # Chỗ đứng: hai bếp cũ, anh Sơn, Khoa.


def dan_bep(p, hands, move=1.0, before=None, four=True, gone=0.0, busy=True):
    """Bốn người và ba quyển; move: 0 sổ còn ở tay cũ, .5 ở giữa bàn, 1 đã phát theo bản chụp mới."""
    owner = lambda h, b: next(w for w, x in h.items() if b in x)
    for who, x in sorted(CHO.items(), key=lambda c: c[0] != "bep-1"):  # Người nghỉ đi ngang phía sau rồi ra khỏi khung.
        if who == "bep-4" and not four:
            continue
        x, y = x - 940 * gone * (who == "bep-1"), 400
        ten = {"bep-2": "son", "bep-4": "khoa"}.get(who, "tho")
        full = bool((hands if move >= 1 else before if move <= 0 else {}).get(who))
        if gone < 1 or who != "bep-1":
            nguoi(p, ten, x, y, .9, 0 if full else -1 if move >= 1 else 0)
            if full and busy:
                chao(p, x - 20, y + 225, .6)
                p.steam(x - 20, y + 215, p.t * .5)
    for b in range(3):
        x0 = CHO[owner(before or hands, b)]
        x1, mid = CHO[owner(hands, b)], 800 + 160 * b
        x = go(x0, mid, ease(move * 2)) if move < .5 else go(mid, x1, ease(move * 2 - 1))
        book(p, x, 800 + 90 * math.sin(math.pi * clamp(move)), b, .85)


def scene_handover(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 4, 5, 9, 10, 11, 12, 14, 15, 16)
    three, four, after = L.hands[2:5]
    if k == 3:  # Nhìn gần: ba quyển đã có chủ, chỗ thứ tư trống.
        for b in range(3):
            book(p, 260 + b * 240, 600, b, 1.25)
            p.tick(320 + b * 240, 460, 28)
        g = 6 + 6 * math.sin(p.t * 4)
        p.slot(885 - g, 475 - g, 190 + 2 * g, 250 + 2 * g)
        nguoi(p, "khoa", 1430 - 60 * A(p, 4.15, .5), 450, 1.5, -1 if q > 4.6 else 0, -1)
        if q > 4.6:
            hoi(p, 980, 600, 140)
        return
    k = k if k < 3 else k - 2
    if k == 0:
        nguoi(p, "son", 480, 470, 1.25, 0)
        p.text(480, 890, "Sơn", 72)
        f = A(p, .5, .25)
        if f:
            nguoi(p, "sep", 1080 + 900 * (1 - f), 470, 1.05, 1, 1)
            nguoi(p, "khoa", 1490 + 900 * (1 - f), 470, 1.25, 1, -1)
            if f == 1:
                p.text(1490, 890, "Khoa", 72)
    elif k == 1:
        nguoi(p, "son", 620, 520, 1.25, -1, 1)
        nguoi(p, "ban", 1330, 520, 1.25, 0, -1)
        if q > 1.35:
            noi(p, 800, 270, 430, 130, 690, 400)
            p.text(800, 266, "anh bị nghỉ?", 62)
    elif k == 2:  # Phát lại lần 1: ai cầm quyển nào đúng theo bản chụp.
        come = A(p, 3.12, .3)
        dealing = q > 6.1
        move = interp(q, (6.15, 0), (6.45, .5), (7.1, .5), (7.4, 1))
        if move <= 0:
            for who, x in CHO.items():
                if who == "bep-4":
                    if come:
                        nguoi(p, "khoa", x + 500 * (1 - come), 400, .9, 0)
                    continue
                b = three[who][0]
                f = A(p, 2.12 + b * .15, .2)  # Từng quyển bay tới tay từng người.
                nguoi(p, "son" if who == "bep-2" else "tho", x, 400, .9)
                if f == 1:
                    chao(p, x - 20, 625, .6)
                    p.steam(x - 20, 615, p.t * .5)
                if f:
                    book(p, go(960, x, f), go(960, 800, f), b, .85)
            if 5.1 < q < 6:
                i = int((q - 5.1) / .9 * 7.99) % 4
                hoi(p, 300 + 440 * i, 250, 130)
        else:
            dan_bep(p, four, move, three)
            if q > 7.45:
                p.box(CHO["bep-4"] - 80, 698, 160, 204, None, 18, RED, 8)
            if q > 8.1:
                p.slot(CHO["bep-2"] - 65, 715, 130, 170)
                hoi(p, CHO["bep-2"], 800, 100)
        if k == 2 and 2.7 < q < 3.05:
            for i in range(3):
                p.tick(300 + i * 440 + 100, 300, 32)
    elif k == 3:
        shown = int(10 * A(p, 9.12, .55) + .001)
        for i in range(shown):
            x, y = 330 + i % 5 * 260, 360 + i // 5 * 290
            new = i == NGUOI_MOI_NGOI
            nguoi(p, "khoa" if new else "tho", x, y, .55, -1)
            p.tick(x + 72, y - 20, 24, False)
        if q > 9.7:
            p.text(1710, 480, "9", 230, RED)
            p.text(1710, 660, "người cũ", 56)
    elif k == 4:
        may_chu(p, 960, 480, 1.4, .3)
        for i, who in enumerate(("tho", "tho", "son", "khoa")):
            nguoi(p, who, 270 + i * 460, 880, .5)
    elif k == 5:  # Xếp hàng theo mã ngẫu nhiên: ai đứng cuối thì hết phần.
        orders = ((0, 1, 2, 3), (3, 0, 2, 1), (1, 3, 0, 2), (0, 1, 3, 2))  # Lượt cuối đúng kết quả lần 1: Khoa quyển 2, anh Sơn hết phần
        f = clamp((q - 11.05) / .6) * 3
        i, g = min(2, int(f)), ease((f - min(2, int(f))) * 1.6)
        for j, who in enumerate(("tho", "tho", "son", "khoa")):
            x = go(orders[i].index(j), orders[i + 1].index(j), g) * 400 + 360
            y = 420 - 70 * math.sin(math.pi * clamp(g)) * (j % 2 * 2 - 1)
            last = q > 11.7 and orders[3][3] == j
            nguoi(p, who, x, y, .85, -1 if last else 0)
        for b in range(3):
            book(p, 360 + b * 400, 830, b, .9)
        p.slot(1495, 740, 130, 180)
        if q > 11.7:
            p.tick(1560, 830, 44, False)
    elif k == 6:
        if q < 13.05:
            dan_bep(p, four)
            for i in range(3):  # Tiền lương vẫn trả đều.
                f = clamp((p.t * .5 + i / 3) % 1 * 1.6)
                x, y = 1120 + i * 60, 190 + 55 * f
                p.disc(x, y, 26, mix(GREEN, WHITE, .35), INK, 4)
                p.text(x, y - 2, "đ", 30, INK, count=False)
        else:
            f = A(p, 13.1, .32)
            dan_bep(p, after, interp(q, (13.3, 0), (13.45, .5), (13.6, 1)), four, gone=f)
            if q > 13.62:
                p.text(740, 520, "chưa tới", 56, FADE)
                p.text(740, 620, "1 giây", 90, GREEN)
                p.box(CHO["bep-2"] - 80, 698, 160, 204, None, 18, GREEN, 8)
    elif k == 7:
        f = (p.t * .22) % 3
        i, g = int(f), ease((f % 1 - .5) * 2)
        for j in range(3):
            x = 420 + j * 540
            lap(p, x, 430, .95)
            p.disc(x, 420, 26, GREEN)
            a, b = (j + i) % 3, (j + i + 1) % 3
            book(p, go(420 + a * 540, 420 + b * 540, g), 790 - 70 * math.sin(math.pi * g) * (1 if b > a else -1), j, 1.0)
    elif k == 8:
        lich(p, 330, 420, "thứ Tư", .95)
        may(p, 960, 500, 1.4, "tích điểm")
        for i in range(4):
            if q > 15.2 + i * .15:
                p.tick(1370 + i * 110, 480, 38)
    else:
        nang(p, 330, 330, 84)
        nguoi(p, "ban", 560, 520, 1.15, 1, 1)
        p.text(330, 500, "trưa", 60)
        f = A(p, 16.4, .4)
        y = go(-60, 520, f)
        may(p, 1300, 520, 1.3, on=q < 16.4 or q > 16.82)
        if f:
            p.box(1105, 215 + 175 * f - 175, 390, 90, WHITE, 18, INK, 5)
            p.text(1300, 257 + 175 * f - 175, "bản mới", 60)


MON = ("phở", "cơm tấm", "bánh mì", "bún chả")


def danh_sach(p, x, y, done, s=1.0, state=None):
    """Danh sách món được tích điểm; state[i]: None chưa soát, True có, False mất."""
    p.box(x - 260 * s, y, 520 * s, 640 * s, WHITE, 18, INK, 6)
    for i, kind in enumerate(MON):
        cy = y + (90 + i * 154) * s
        mark = (state or {}).get(i)
        if i:
            p.line([(x - 230 * s, cy - 77 * s), (x + 230 * s, cy - 77 * s)], mix(BLUE, WHITE, .72), 3)
        if mark is False:
            p.slot(x - 200 * s, cy - 56 * s, 200 * s, 112 * s)
            p.tick(x + 150 * s, cy, round(34 * s), False)
        elif i < done:
            mon(p, x - 100 * s, cy - 6 * s, 1.0 * s, kind)
            if mark:
                p.tick(x + 150 * s, cy, round(34 * s))


def scene_forgotten_dish(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 3, 4, 7, 9, 10, 11, 13, 14, 15)
    if k == 0:
        dt(p, 560, 570, 1.5, "phở", 1)
        f = A(p, .25)
        if f:  # Tin nhắn thêm trái tim.
            x, y, r = 700, 340, 34 * f
            p.disc(x - r * .8, y, r, RED)
            p.disc(x + r * .8, y, r, RED)
            p.poly([(x - 1.7 * r, y + r * .45), (x + 1.7 * r, y + r * .45), (x, y + 2.3 * r)], RED)
        p.box(1130, 250, 460, 640, WHITE, 18, INK, 6)
        for i in range(6):
            p.line([(1200, 330 + i * 95), (1400 + i * 61 % 130, 330 + i * 95)], INK, 11)
        if q > .55:  # Cây chổi dọn danh sách.
            x = 1360 + 160 * math.sin(p.t * 5)
            p.line([(x + 120, 380), (x, 640)], WOOD, 18)
            p.poly([(x - 14, 620), (x + 26, 640), (x + 10, 740), (x - 90, 700)], AMBER)
    elif k == 1:
        for x, name, on in ((520, "bản cũ", q < 1.45), (1400, "bản mới", q > 1.72)):
            may(p, x, 500, 1.45, on=on)
            p.text(x, 760, name, 66, INK if on else FADE)
        p.arrow(790, 1130, 520, q > 1.72)
    elif k == 2:
        may(p, 960, 480, 1.2)
        for i in range(4):
            f = (p.t * .24 + i / 4) % 1
            kind = ("phở", "cơm tấm", "phở", "bánh mì")[i]
            if f < .42:
                the(p, go(160, 660, f / .42), 520, kind, .95)
            elif f > .58:
                the(p, go(1270, 1550, (f - .58) / .42), 520, kind, .95, 1)
        dt(p, 1740, 520, .85, None, 1)
        if q > 2.6:
            p.tick(960, 780, 52)
    elif k == 3:
        man(p, 520, 480, "#D9825B", 1.2, True, -1, 1)
        noi(p, 960, 380, 420, 230, 640, 480)
        mon(p, 880, 372, 1.2, "bún chả")
        if q > 3.45:
            xu(p, 1070, 372, 50, True)
        nguoi(p, "ban", 1480, 480, 1.2, 0, -1)
    elif k == 4:
        state = {i: True for i in range(3) if q > 5.15 + i * .25}
        if q > 6.15:
            state[3] = False
        danh_sach(p, 960, 260, 3, 1.05, state)
        if q < 6.1:
            lens(p, 1330, interp(q, (4.1, 330), (4.9, 700), (5.1, 350), (5.9, 660)), 84)
        else:
            nguoi(p, "ban", 390, 470, 1.15, -1, 1)
            f = A(p, 6.3, .4)
            mon(p, 1360 + 160 * f, 560 + 330 * f * f, 1.3, "bún chả")
    elif k == 5:  # Phát lại: 60 khách, bản cũ tắt, bản lỗi lên, rồi mới tô vàng ai thiếu điểm.
        t = interp(q, (7.05, L.start), (7.35, L.stop), (7.45, L.up), (7.97, L.main.z + 50))
        full = q > 8.08
        order = {c: i for i, c in enumerate(L.people)}
        seen = 60 * A(p, 8.12, .4)
        dam(p, L, lambda c: None if order[c] >= seen else TICH if c in L.short else DUNG, 400, 270, 12, 100, 118, 28)
        x0, x1 = 380, 1540
        px = lambda ms: go(x0, x1, (ms - L.start) / (L.main.z - L.start))
        p.box(x0, 915, x1 - x0, 26, mix(PAPER, INK, .12), 10)
        p.box(x0, 915, max(20, px(min(t, L.stop)) - x0), 26, GREEN, 10)
        if t > L.up:
            p.box(px(L.up), 915, max(20, px(t) - px(L.up)), 26, RED, 10)
        if q < 8.05:
            p.text(px(L.start) + 150, 975, "bản cũ", 44, GREEN)
            if t > L.up:
                p.text(px(L.main.z) - 330, 975, "bản mới", 44, RED)
        if full:
            f = A(p, 8.12, .4)
            p.text(1700, 500, sum(order[c] < seen for c in L.short), 170, mix(TICH, RED, .35))
            if f == 1:
                p.text(1700, 640, "thiếu", 60)
    elif k == 6:
        for i in range(24):
            x, y = 260 + i % 8 * 200, 330 + i // 8 * 230
            f = A(p, 9.05 + (i * 7 % 24) * .025, .12)
            if f:
                mon(p, x, y - 60 * (1 - f), 1.15 * f + .02, "bún chả")
    elif k == 7:
        nguoi(p, "thinh", 420, 480, 1.25, 0 if q < 10.5 else -1, 1)
        for i in range(3):
            f = A(p, 10.15 + i * .12, .15)
            if f:
                the(p, 830 + i * 330, 540, "bún chả", 1.75 * f + .01, missing=q > 10.6)
    elif k == 8:
        for x, name, bowl, at in ((520, "thứ Ba", False, 11), (1400, "thứ Năm", True, 12)):
            if q < at + .08:
                continue
            p.text(x, 270, name, 68)
            for y, item in ((480, "xu"), (760, "bún")):
                p.box(x - 190, y - 120, 380, 240, WHITE, 24, INK, 5)
                if item == "xu":
                    xu(p, x, y, 74, bowl)
                elif bowl:
                    mon(p, x, y - 6, 1.6, "bún chả")
                else:
                    p.slot(x - 110, y - 70, 220, 140)
        if q < 12:
            nguoi(p, "thinh", 1400, 500, 1.2, -1, -1)
    elif k == 9:
        f = A(p, 13.3, .4)
        danh_sach(p, 960, 260, 4 if f == 1 else 3, 1.05, {i: True for i in range(4 if q > 13.75 else 3)})
        if 0 < f < 1:
            mon(p, go(1500, 855, f), go(500, 260 + 1.05 * 552 - 6, f), 1.05, "bún chả")
    elif k == 10:
        nguoi(p, "thinh", 330, 480, 1.15, -1, 1)
        for i in range(18):
            xu(p, 720 + i % 6 * 175, 360 + i // 6 * 190, 56, i >= 15 and math.sin(p.t * 5) > -.6 or i >= 15)
    else:
        for i in range(3):
            f = 1 if q < 15.5 else 1 - .55 * A(p, 15.55, .4)
            cot(p, 560 + i * 290, 250, i, 200, 660, [(f, TICH)])
        nguoi(p, "ban", 280, 480, 1.05, 1, 1)
        if q > 15.5:
            tay_keo(p, 1500, 560, 1.4)


def so_khach(p, L, color, value=None, name=None, tint=RED):
    dam(p, L, color, 400, 290, 12, 100, 128, 30)
    if value is not None:
        p.text(1700, 500, value, 170, tint)
        if name:
            p.text(1700, 640, name, 60)


def scene_rewind_in_place(p, v, u, L):
    q = p.q
    k = p.stage(1, 3, 6, 7, 8, 10, 11, 11.32)
    if k == 0:
        kitchen(p, 1450, 540, 1.1, False)
        cot(p, 800, 240, 0, 260, 680, [(.8, BEP)], n=15)
        p.tick(930, 600, 90, False)
        nguoi(p, "ban", 380, 480, 1.15, 0, 1)
    elif k == 1:
        cot(p, 800, 240, 0, 260, 680, [(.95, TICH)], n=15)
        may(p, 1500, 480, 1.25, "tích điểm" if q > 2.1 else None)
        nguoi(p, "ban", 380, 480, 1.15, 1 if q > 2.4 else 0, 1)
    elif k == 2:  # Tua thật: dải lùi về đúng dòng 72, 74, 69.
        off, on = q > 5.15, q > 5.75
        f = A(p, 5.35, .3)
        tug = .03 * abs(math.sin(p.t * 9)) if 3.4 < q < 4.05 else 0
        for i in range(3):
            cot(p, 170 + i * 270, 250, i, 180, 650, [(go(1, L.back[i] / L.length[i], f) - tug, TICH)])
        may(p, 1420, 500, 1.35, "tích điểm", not off or on)
        if 3.2 < q < 4.1 or 5.3 < q < 5.7:
            tay_keo(p, 1010, 560, 1.4)
        if 4.12 < q < 5.1:
            p.tick(1010, 560, 84, False)
            if q > 4.45:
                p.text(1420, 840, "đang chạy", 64, RED)
        if on:
            p.tick(1680, 340, 46)
    elif k == 3:
        t = interp(q, (6.1, L.redo.a - 10), (6.95, L.redo.z - 200))
        for i in range(3):
            cot(p, 130 + i * 230, 250, i, 150, 650, [((L.back[i] + L.redo.rows(i, t)) / L.length[i], TICH)])
        may(p, 1040, 520, 1.05)
        n = clamp((q - 6.08) / .87) * 9
        for j in range(9):
            f = n - j
            if 0 < f < 3.6:
                kind = L.buzz[(j * 3 + 1) % 14] if j % 3 else "bún chả"
                the(p, 1290 + 195 * f, 520, kind, 1.05, 1, edge=GREEN if kind == "bún chả" else INK)
    elif k == 4:
        nguoi(p, "ban", 560, 520, 1.3, 1, 1)
        f = clamp((q - 7.1) / .8)
        p.box(900, 640, 130, 200, mix(BLUE, WHITE, .85), 14, INK, 6)
        p.box(908, 832 - 150 * f, 114, 150 * f, mix(BLUE, WHITE, .45), 8)
        if f < 1:
            p.line([(965, 420), (965, 825 - 150 * f)], mix(BLUE, WHITE, .45), 16)
        p.poly([(965, 440), (1120, 330), (1180, 430), (1010, 470)], FADE)
        if q > 7.4:
            for i in range(3):
                p.disc(690 + i * 34, 400 - i * 44, 9 + 5 * i, WHITE, INK, 4)
            p.box(1240, 220, 440, 190, WHITE, 60, INK, 6)
            for i in range(4):
                head(p, 1310 + i * 100, 290, 30, DUNG)
    elif k == 5:
        f, g = A(p, 8.2, .5), A(p, 9.2, .4)
        order = {c: i for i, c in enumerate(L.people)}
        def color(c):
            if order[c] < 60 * g:
                return RED if c in L.over else DUNG
            return None if order[c] < 60 * f else TICH if c in L.short else DUNG
        so_khach(p, L, color)
        if f == 1 and q < 9.08:
            p.text(1700, 500, "0", 170, GREEN)
            p.text(1700, 640, "thiếu", 60)
        if g:
            p.text(1700, 500, sum(order[c] < 60 * g for c in L.over), 170, RED)
            if g == 1:
                p.text(1700, 640, "sai điểm", 60)
    elif k == 6:
        for x, n, c, name, d in ((620, len(L.short), TICH, "chưa sửa", A(p, 10.1)), (1300, len(L.over), RED, "sửa xong", 1)):
            h = n * 9 * d
            p.box(x - 130, 850 - h, 260, max(h, 4), c, 16, INK, 6)
            p.text(x, 905, name, 58)
            if d == 1:
                p.text(x, 850 - h - 60, n, 110)
    else:
        if k == 7:
            nguoi(p, "ban", 560, 500, 1.35, -1, 1)
            for i in (-1, 1):
                p.disc(560 + i * 40 + 6 * math.sin(p.t * 12), 520, 26, SKIN, INK, 5)
            p.box(1050, 330, 560, 400, NIGHT, 26, INK, 6)
            p.text(1330, 525, len(L.over), 240, WHITE)
        else:
            trang(p, 1700, 300)
            bua_toi(p, True, 1, hard=True)


def scene_replay_repeats(p, v, u, L):
    q = p.q
    k = p.stage(2, 3, 6, 7, 8, 9, 10, 13, 15, 16, 18, 19, 20)
    if k == 0:  # Mười bốn tin thật của chú Thịnh, đúng thứ tự.
        new = q > .3
        second = clamp((q - 1.35) / .5) * 14
        for i, kind in enumerate(L.buzz):
            fresh = i in L.buzz_new
            coins = 1 if fresh else 1 + (i < second and q > 1.35)
            the(p, 330 + i % 7 * 210, 380 + i // 7 * 250, kind, 1.15, coins if q > .3 or not fresh else 0,
                edge=GREEN if fresh and new else RED if coins == 2 else INK)
        if q > .35:
            p.text(620, 830, "3", 130, GREEN)
            p.text(700, 838, "đáng nhận", 56, INK, "lm")
        if q > 1.75:
            p.text(1180, 830, "11", 130, RED)
            p.text(1280, 838, "lặp", 56, INK, "lm")
    elif k == 1:
        nguoi(p, "ban", 380, 500, 1.2, 0, 1)
        noi(p, 900, 370, 640, 240, 500, 470)
        for i in range(5):
            miss = i in (1, 3)
            xu(p, 660 + i * 120, 370, 42, miss and q < 2.45 + i * .1)
        may(p, 1560, 560, 1.15, "tích điểm")
    elif k == 2:
        may(p, 960, 420, 1.1)
        for i in range(5):
            f = (p.t * .16 + i / 5) % 1
            x = 100 + 1720 * f
            the(p, x, 780, L.buzz[(i * 3) % 14], 1.15, int(x > 960 and q > 4.1))
            if q > 5.1 and 1000 < x < 1500:
                dt(p, x, 480 + 0 * f, .5, None, 1) if x > 1230 else None
        if q > 4.1:
            p.line([(960, 600), (960, 690)], TICH, 10)
    elif k == 3:
        p.box(420, 230, 1080, 640, INK, 24)
        for i in range(12):
            for y in (252, 806):
                p.box(446 + i * 88, y, 50, 40, PAPER, 8)
        f = interp(q, (6.1, 0), (6.45, 1), (6.55, 1), (6.62, 0), (6.95, 1))
        p.box(450, 312, 1020, 474, mix(BLUE, WHITE, .78), 8)
        nguoi(p, "thinh", go(640, 860, f), 460, .8, 1, 1)
        p.box(450, 700, 1020, 86, mix(WOOD, INK, .1), 0)
        mon(p, 1160, 650, 1.1, "phở")
        for i in (0, 1):
            x = 900 + i * 60
            p.poly([(x, 930), (x + 56, 895), (x + 56, 965)], RED)
        if 6.5 < q < 6.62:
            for i in range(3):
                p.line([(470, 380 + i * 130), (1450, 380 + i * 130)], WHITE, 8)
    elif k == 4:
        cot(p, 330, 240, 0, 300, 680, [((p.t * .22) % 1, TICH)], n=12)
        i = int(p.t * .22 * 12)
        g = p.t * .22 * 12 % 1
        for j in range(4):
            f = min(1, (g + j) / 3)
            x = 700 + 750 * (g + j) / 3
            y = 300 + ((i - j) % 12) * 40 * (1 - f) + 300 * f
            the(p, x, y, L.buzz[(i - j) % 14], go(.6, 1.2, f), int(f > .5))
    elif k == 5:
        t = interp(q, (8.05, L.again.a), (8.85, L.again.z + 60))
        n = quan_nho(p, L, t, True, True, staff=False)
        p.text(1570, 760, n, 110, RED)
    elif k == 6:
        may(p, 480, 520, 1.3, "tích điểm")
        the(p, 960, 540, "phở", 1.8, 1 + (q > 9.35))
        dt(p, 1450, 540, 1.3, "phở", 1, q > 9.55, badge=2 if q > 9.55 else 1)
    elif k == 7:
        may_chu(p, 420, 520, 1.15)
        cot(p, 840, 240, 0, 260, 680, [(interp(q, (10.2, .85), (10.6, .4), (11.2, .4), (11.7, .9)), TICH)], n=14)
        if q > 12.1:
            the(p, 1400, 390, "phở", 1.35, 1)
            dt(p, 1690, 390, .75, None, 1)
            hoi(p, 1545, 640, 170)
    elif k == 8:
        f = A(p, 13.25, .5)
        cot(p, 420, 240, 0, 260, 680, [(1 - .65 * f, TICH)], n=15)
        tay_keo(p, 860, 560, 1.4)
        base = 880
        p.box(1200, base - 29 * 20, 300, 29 * 20, RED, 14, INK, 6)
        p.text(1350, base - 29 * 20 + 80, "29", 120, WHITE)
        if q > 14.1:
            khoa_so(p, 1350, 640, 1.6)
    elif k == 9:
        dt(p, 1250, 560, 1.4, "phở", 1)
        pull = 60 * abs(math.sin(p.t * 2.2))
        nguoi(p, "ban", 430, 500, 1.2, -1, 1)
        p.line([(545, 740), (1010 - pull, 600)], SKIN, 40)
        p.disc(1020 - pull, 598, 32, SKIN, INK, 5)
        if q > 15.5:
            p.tick(1250, 850, 54, False)
    elif k == 10:
        hole = None if q < 16.5 else -1 if q < 16.6 else 0 if q < 17.4 else max(.01, A(p, 17.4, .3))
        khuc(p, 16.1, hole)
        if 16.62 < q < 17.4:
            lens(p, 1510 + 30 * math.cos(p.t * 2), 515 + 22 * math.sin(p.t * 2), 118)
    elif k == 11:  # Ý tưởng để dành: ứng dụng nhớ mã đơn đã cộng.
        may(p, 620, 500, 1.25)
        p.box(430, 700, 380, 240, WHITE, 16, TICH, 8)
        for i in range(3):
            p.tick(490, 750 + i * 70, 22)
            p.line([(540, 750 + i * 70), (720 - i * 30, 750 + i * 70)], INK, 9)
        f = clamp((q - 18.2) / .7)
        x = go(1700, 960, min(1, f * 2)) if f < .5 else go(960, 1500, f * 2 - 1)
        y = 480 if f < .5 else go(480, 850, f * 2 - 1)
        the(p, x, y, "phở", 1.3, 1)
        if f >= .5:
            p.text(1500, 480, "bỏ qua", 76, GREEN)
    elif k == 12:
        p.box(560, 780, 800, 40, WOOD, 10, INK, 5)
        f = A(p, 19.15, .4)
        g = A(p, 19.6, .35)  # Bỏ vào hộp, đậy nắp, đẩy sang một bên.
        for x in (1190, 1240):
            p.box(x + 60, 640, 40, 140, KHACH[2 if x < 1200 else 3], 6, INK, 5)
        x = 820 - 200 * g
        p.box(x, 600, 280, 180, mix(WOOD, WHITE, .3), 10, INK, 6)
        if f < 1:
            p.box(860, go(250, 620, f), 200, 140, WHITE, 14, TICH, 8)
            p.tick(960, go(320, 690, f), 34)
        p.box(x, 690, 280, 90, mix(WOOD, WHITE, .3), 10, INK, 6)
        h = A(p, 19.5, .12)
        if h:
            p.box(x - 14, 574 - 120 * (1 - h), 308, 36, WOOD, 8, INK, 6)
    else:
        bua_toi(p, False, 1, 0, 14)
        trang(p, 1700, 300)


def hai_so(p, L, sync=0.0, hot=False):
    """18 đơn thật của chú Thịnh: trên là bảng thật, dưới là nháp; mỗi đơn mấy xu."""
    for y, c in ((420, TICH), (760, NHAP)):
        p.box(190, y - 140, 1290, 280, WHITE, 18, c, 9)
    for i, n in enumerate(L.stack):
        x = 250 + i * 68
        real = 1 if i < sync * 18 else n
        if hot and real != 1:
            for y in (296, 636):
                p.box(x - 32, y, 64, 248, mix(RED, WHITE, .72), 14)
        for j in range(real):
            xu(p, x, 470 - j * 66, 27)
        xu(p, x, 810, 27)


def scene_draft_ledger(p, v, u, L):
    q = p.q
    k = p.stage(1, 3, 4, 5, 6, 7, 8, 11, 12, 13, 14, 15, 16, 17)
    if k == 0:
        so(p, 640, 560, 560, 560, TICH, "tích điểm")
        for i in range(12):
            xu(p, 460 + i % 4 * 120, 420 + i // 4 * 140, 38)
        dt(p, 1390, 560, 1.25, off=True)
        if q > .5:
            hoi(p, 1040, 560, 170)
    elif k == 1:
        f = A(p, 2.35)
        nguoi(p, "ban", 280, 500, 1.1, 0, 1)
        so(p, 780, 580, 460, 560, TICH, "tích điểm")
        for i in range(9):
            xu(p, 660 + i % 3 * 120, 440 + i // 3 * 140, 36)
        if q < 2.05:
            lens(p, 780 + 110 * math.sin(p.t * 1.6), 560 + 110 * math.cos(p.t * 1.1), 80)
        else:
            khoa_so(p, 780, 580, 1.8)
        if f:
            so(p, 1430 + 600 * (1 - f), 580, 460, 560, NHAP, "nháp")
    elif k == 2:
        for i in range(3):
            cot(p, 200 + i * 270, 250, i, 180, 650, [(1, TICH)] + ([(interp(q, (3.5, 0), (3.95, .12)), NHAP)] if q > 3.4 else []))
        may(p, 1420, 480, 1.35, "tính lại" if q > 3.25 else "", color=NHAP)
    elif k == 3:
        may(p, 380, 500, 1.1, "tính lại", color=NHAP)
        so(p, 960, 580, 460, 560, NHAP, "nháp")
        n = int(9 * clamp((q - 4.1) / .5))
        for i in range(9):
            f = clamp((q - 4.1 - i * .055) / .12)
            if f:
                xu(p, go(560, 840 + i % 3 * 120, f), go(560, 440 + i // 3 * 140, f), 36)
        if q > 4.6:  # Khách ở phía bên kia bức vách.
            p.box(1290, 220, 34, 740, NIGHT, 8, INK, 5)
            for i in range(4):
                head(p, 1450 + i % 2 * 190, 420 + i // 2 * 260, 56, KHACH[i])
    elif k == 4:
        off = q > 5.3
        chuong(p, 960, 430, 2.2, off)
        for i in range(3):  # Tắt chuông xong, từng máy im theo.
            dt(p, 690 + i * 270, 820, .55, None, 0, not off, q > 5.45 + i * .12)
    elif k == 5:
        nguoi(p, "ban", 400, 500, 1.2, -1, 1)
        chuong(p, 720, 620, 1.1)
        for i in range(3):
            dt(p, 1040 + i * 300, 560, .74, None, 1, q > 6.3 + i * .12)
    elif k == 6:
        t = interp(q, (7.1, L.draft.a - 20), (7.85, L.draft.z + 20))
        for i in range(3):
            cot(p, 200 + i * 270, 250, i, 180, 650, [(1, TICH), (L.draft.rows(i, t) / L.length[i], NHAP)])
        may(p, 1420, 460, 1.2, "tính lại", color=NHAP)
        p.text(1420, 770, L.draft.total(t), 150, NHAP)
        p.text(1420, 890, "đơn trưa", 64)
    elif k == 7:
        f = A(p, 8.1)
        if q < 10.05:
            for x, c, name, n, tint, at in ((go(500, 620, f), TICH, "tích điểm", 29, RED, 9.12), (go(1420, 1300, f), NHAP, "nháp", 18, GREEN, 9.5)):
                so(p, x, 580, 560, 560, c, name)
                if q > at:
                    p.text(x, 600, n, 250, tint)
                else:
                    for i in range(5):
                        p.line([(x - 190, 420 + i * 85), (x + 90 + i * 47 % 90, 420 + i * 85)], FADE, 11)
        else:
            sync = clamp((q - 10.55) / .38)
            hai_so(p, L, sync, q > 10.15)
            total = sum(1 if i < sync * 18 else n for i, n in enumerate(L.stack))
            p.text(1650, 420, total, 130, GREEN if total == 18 else RED)
            p.text(1650, 760, "18", 130, GREEN)
    elif k == 8:
        f = A(p, 11.12, .5)
        order = {c: i for i, c in enumerate(L.people)}
        left = sum(order[c] >= 60 * f for c in L.over)
        so_khach(p, L, lambda c: RED if c in L.over and order[c] >= 60 * f else DUNG, left, "sai điểm" if f == 1 else None, GREEN if f == 1 else RED)
    elif k == 9:
        dt(p, 760, 560, 1.5, off=True)
        chuong(p, 1280, 520, 1.8, True)
        p.text(1280, 780, "0 tin", 90, GREEN)
        for i in range(3):  # Máy ngủ yên.
            f = (p.t * .25 + i / 3) % 1
            x, y, w = 985 + 90 * f, 420 - 150 * f, 16 + 22 * f
            p.line([(x - w, y - w), (x + w, y - w), (x - w, y + w), (x + w, y + w)], mix(NIGHT, PAPER, f), 7)
    elif k == 10:
        if q < 13.45:
            n = round(15 + 3 * A(p, 13.2, .2))
            p.text(560, 540, "15", 200, TICH)
            p.arrow(740, 1060, 545)
            if n == 18:
                p.text(1280, 540, "18", 240, GREEN)
        else:
            trang(p, 1700, 300)
            bua_toi(p, False, 0, 1)
    elif k == 11:
        s = 1 + .03 * math.sin(p.t * 3)
        so(p, 560, 570, 500 * s, 560 * s, TICH, "tích điểm")
        so(p, 1360, 570, 500 * s, 560 * s, NHAP, "nháp")
        for x in (560, 1360):
            for i in range(5):
                p.line([(x - 160, 430 + i * 80), (x + 60 + i * 47 % 90, 430 + i * 80)], FADE, 11)
        lens(p, 960, 540 + 40 * math.sin(p.t * 2), 96)
    elif k == 12:
        nguoi(p, "ban", 420, 500, 1.2, 0, 1)
        f, g = A(p, 15.25, .25), A(p, 15.55, .35)
        p.poly([(1370, 640), (1650, 640), (1610, 940), (1410, 940)], FADE)
        if f < 1:
            w = go(420, 130, f)
            so(p, 860, 540, w, w * 1.15, NHAP)
        elif g < 1:
            x, y = go(860, 1510, g), 540 - 260 * math.sin(math.pi * g) + 130 * g
            p.disc(x, y, 62, WHITE, NHAP, 8)
            for a in (.4, 2.2, 4.1):
                p.line([(x, y), (x + 42 * math.cos(a + g * 4), y + 42 * math.sin(a + g * 4))], FADE, 5)
        else:
            p.tick(1510, 790, 50)
    elif k == 13:
        so(p, 400, 570, 440, 540, TICH, "tích điểm")
        f = (p.t * .4) % 1
        for i in range(4):
            y = 400 + i * 120
            p.line([(260, y), (480 - i * 20, y)], RED if i % 2 else INK, 11)
        for i in range(6):
            x, y = 1000 + i % 3 * 280, 390 + i // 3 * 360
            dt(p, x, y, .62, None, 0, q > 16.35)
            if q > 16.35:
                p.tick(x, y, 40, False)
        p.arrow(660, 830, 570)
        p.disc(go(660, 830, f), 570, 16, RED)
    else:
        if q < 18.05:
            for i in range(3):
                cot(p, 560 + i * 290, 250, i, 200, 660, [((p.t * .2) % 1, NHAP)])
        else:
            for i in range(int(3 + 11 * A(p, 18.1, .5))):
                p.box(560 + 8 * math.sin(i * 2.1), 920 - i * 48, 620, 42, BOOKS[i % 3], 8, INK, 4)
            hoi(p, 1440, 560, 260)


def truc(p, L, lo, hi, come=None, red=False, wait=False, y=430, gap=130):
    """600 đơn thật trên trục giờ ghi, ba quyển ba hàng; cửa sổ nhìn từ lo tới hi (mili giây).

    come: 70 đơn trong khoảng trống để nhạt, tới giờ come mới hiện là đang đợi."""
    x0, x1 = 200, 1800
    px = lambda ms: x0 + (x1 - x0) * (ms - lo) / (hi - lo)
    w = 9 if hi - lo < 14000 else 5
    for k in range(3):
        cy = y + k * gap
        p.line([(x0, cy), (x1, cy)], mix(BOOKS[k], WHITE, .55), 5)
        book(p, 120, cy, k, .48)
    for ms, k, n in L.sent:
        x = px(ms)
        if not x0 <= x <= x1:
            continue
        cy = y + k * gap
        if n in L.gap:
            c = RED if wait else mix(NIGHT, WHITE, .35) if come is None else AMBER if ms <= come else mix(PAPER, INK, .13)
        else:
            c = RED if red and ms >= L.up else mix(NIGHT, WHITE, .35)
        p.d.rectangle([v * diner.S for v in (x, cy - 32, x + w, cy + 32)], c)
    return px


def moc(p, x, y0=330, y1=790, color=NHAP, shade=True, right=1800):
    if shade:
        for i in range(int((right - x) // 26)):
            p.d.line([v * diner.S for v in (x + i * 26, y1 + 18, x + i * 26 + 14, y1 + 18)], color, 9 * diner.S)
    p.line([(x, y0), (x, y1 + 18)], color, 10)
    p.poly([(x, y0 - 8), (x + 76, y0 + 26), (x, y0 + 60)], color)


def scene_which_moment(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 3, 4, 7, 8, 12, 15, 16, 17, 19)
    whole, near = (L.start - 200, L.main.z + 200), (178900, 188400)
    if k == 0:
        t = interp(q, (.2, 0), (.85, 1))
        for i in range(3):
            cot(p, 480 + i * 290, 250, i, 200, 660, [(t, NHAP)])
        if q > .5:
            p.text(1580, 580, "600", 130)
    elif k == 1:
        for j in range(int(3 + 12 * A(p, 1.05, .35))):
            for i in range(6):
                p.box(200 + i * 200, 930 - j * 46, 184, 40, BOOKS[(i + j) % 3], 6, INK, 3)
        if q > 1.55:  # Chỗ hỏng nằm gần cuối chồng.
            p.box(790, 326, 200, 90, None, 14, RED, 9)
            p.arrow(1700, 1420, 370)
    elif k == 2:
        p.disc(330, 560, 150, WHITE, INK, 9)
        p.line([(330, 560), (330, 460)], INK, 10)
        p.line([(330, 560), (410, 600)], RED, 9)
        for i in range(3):
            f = A(p, 2.45 + i * .15, .2)
            cot(p, 760 + i * 330, 250, i, 200, 660, [((.42, .55, .36)[i], NHAP)] if f == 1 else [])
            if f:
                x = go(500, 740 + i * 330, f)
                if f < 1:
                    p.disc(x, go(560, 300 + 610 * (.42, .55, .36)[i], f), 22, NHAP, INK, 4)
    elif k == 3:
        a = p.t * 1.4
        p.disc(960, 580, 270, WHITE, INK, 13)
        for i in range(12):
            c, s = math.cos(i * math.pi / 6), math.sin(i * math.pi / 6)
            p.line([(960 + 226 * c, 580 + 226 * s), (960 + 246 * c, 580 + 246 * s)], INK, 8)
        p.line([(960, 580), (960 + 190 * math.cos(a), 580 + 190 * math.sin(a))], NHAP, 14)
        p.disc(960, 580, 18, INK)
        hoi(p, 1400, 560, 200)
    elif k == 4:
        f = A(p, 6.15, .7)
        px = truc(p, L, *whole, red=q > 4.3)
        if q > 4.25:
            p.text(px(L.up) + 420, 300, "bản lỗi", 60, RED)
        if q > 4.6:
            moc(p, px(L.up), shade=q > 6.1)
        if 5.15 < q < 6.05:
            p.box(200, 340, px(L.up) - 240, 420, None, 24, GREEN, 8)
            p.tick(px(L.up) / 2 + 80, 860, 44)
        if q > 6.1:
            x = go(px(L.up), 1800, f)
            p.disc(x, 808, 26, NHAP, INK, 5)
            may(p, 960, 930, .42, color=NHAP)
    elif k == 5:
        so_khach(p, L, lambda c: TICH if c in L.still and q > 7.3 else DUNG, len(L.still) if q > 7.35 else None, "thiếu" if q > 7.35 else None, RED)
    elif k == 6:  # Phóng to lúc thay bản: gần ba giây không ai đọc, 70 đơn vẫn vào sổ.
        z = A(p, 8.25, .6)
        lo, hi = go(whole[0], near[0], z), go(whole[1], near[1], z)
        come = None if q < 9.15 else interp(q, (10.1, L.stop - 1), (11.3, L.up))
        px = truc(p, L, lo, hi, come, True, q > 11.6)
        if z < 1:  # Khung ngắm quanh lúc thay bản, nở ra theo lúc phóng to.
            a, b = max(186, px(near[0])), min(1814, px(near[1]))
            p.box(a, 350, b - a, 420, None, 20, NHAP, 9)
        else:
            a, b = px(L.stop), px(L.up)
            for x, name, c, at in ((a, "tắt", NIGHT, 8.87), (b, "bật", RED, 8.95)):
                if q > at:
                    p.line([(x, 330), (x, 760)], c, 8)
                    p.text(x, 290, name, 54, c)
            if q > 9.2:
                f = A(p, 9.2, .35)
                p.line([(a, 820), (go(a, b, f), 820)], INK, 9)
                if f == 1:
                    p.text((a + b) / 2, 880, "gần 3 giây", 60)
            if 10.05 < q < 11.2:
                for i in range(3):
                    dt(p, a + 95 + i * 110, 240, .3, "phở")
            if q > 11.3:
                p.text(1500, 890, f"{len(L.gap)} đơn", 90, RED if q > 11.6 else AMBER)
    elif k == 7:  # Một đơn, hai cái giờ: giờ ghi và giờ đọc.
        x0, x1 = 480, 1440
        p.line([(260, 640), (1660, 640)], INK, 10)
        for i in range(4):
            p.line([(x0 + 320 * i, 615), (x0 + 320 * i, 665)], INK, 8)
        the(p, x0, 470, "bún chả", 1.4, edge=INK)
        p.text(x0, 740, "ghi", 64)
        if q > 13.15:
            p.text(x0, 830, "12:00:00", 56, NIGHT)
        if q > 12.5:
            f = 1 if q < 13.1 else A(p, 13.35, .35)
            p.disc(go(x0, x1, f), 640, 24, RED, INK, 5)
            if f == 1:
                may(p, x1, 500, .8)
                p.text(x1, 740, "đọc", 64, RED)
                if q > 13.7:
                    p.text(x1, 830, "12:00:03", 56, RED)
        if q > 14.15:
            moc(p, x1, 260, 650, right=1660)
            if q > 14.45:
                p.tick(x0 + 130, 390, 46, False)
    elif k == 8:
        px = truc(p, L, *near, red=True, wait=True)
        a, b, c = px(L.up), px(L.stop), px(L.stop - 1000)
        for x, name, col in ((b, "tắt", NIGHT), (a, "bật", RED)):
            p.line([(x, 390), (x, 760)], col, 8)
            p.text(x, 830 + 30, name, 54, col)
        x = interp(q, (15.15, a), (15.4, b), (15.55, b), (15.75, c))
        moc(p, x)
        if q > 15.75:
            p.text((b + c) / 2 - 10, 930, "1 giây", 56, NHAP)
    elif k == 9:
        so_khach(p, L, lambda c: DUNG, 0 if q > 16.3 else None, "thiếu" if q > 16.3 else None, GREEN)
    elif k == 10:  # Nháp ghi theo từng đơn: số mới thay số cũ.
        so(p, 1240, 590, 860, 620, NHAP, "nháp")
        for i in range(8):
            x, y = 930 + i % 4 * 205, 470 + i // 4 * 250
            p.box(x - 78, y - 92, 156, 184, mix(PAPER, WHITE, .5), 16, INK, 4)
            f = clamp((q - 18.12 - i * .09) / .28) if i < 6 else 0
            if f > 0:
                p.box(x - 78, y - 92, 156, 184, None, 16, NHAP, 7)
            if f <= 0 or f >= 1:
                xu(p, x, y, 48)
            elif f < .4:  # Số cũ đi hẳn rồi số mới mới vào.
                xu(p, x, y + 60 * f, 48 * (1 - f / .4) + 1)
            elif f > .5:
                xu(p, x, y - 90 * (1 - ease((f - .5) * 2)), 48)
        may(p, 420, 560, 1.15, "tính lại", color=NHAP)
        if q > 17.5:
            p.tick(620, 400, 44)
    else:
        so(p, 1240, 590, 860, 620, TICH, "tích điểm")
        for i in range(8):
            x, y = 930 + i % 4 * 205, 520 + i // 4 * 250
            n = 2 if i < 6 and q > 19.3 + i * .07 else 1
            p.box(x - 78, y - 122, 156, 200, mix(RED, WHITE, .72) if n == 2 else mix(PAPER, WHITE, .5), 16, INK, 4)
            for j in range(n):
                xu(p, x, y + 20 - j * 72, 38)
        dt(p, 480, 570, 1.2, None, 1, q > 19.35)


def scene_call_back(p, v, u, L):
    q = p.q
    k = p.stage(2, 3, 5, 6, 7, 8, 10, 11, 12, 13, 14)
    if k == 0:
        nang(p, 960, 300, 64)
        nguoi(p, "ban", 420, 470, 1.25, 0 if q < 1 else -1, 1)
        nguoi(p, "thinh", 1500, 470, 1.25, 0, -1)
        dt(p, 610, 530, .45)
        dt(p, 1310, 530, .45)
        for i in range(5):
            f = (p.t * .5 + i / 5) % 1
            p.disc(go(720, 1200, f if q > .5 else 1 - f), 560 - 50 * math.sin(math.pi * f), 12, YOU if q > .5 else FADE)
    elif k == 1:
        f = (q - 2.08) / .92
        cot(p, 480, 240, 0, 300, 680, [(f, TICH)], n=12)
        for i in range(6):
            if f > (i + .5) / 6.5:
                x, y = 1100 + i % 3 * 270, 380 + i // 3 * 370
                dt(p, x, y, .66, None, 1, f < (i + 3.2) / 6.5)
    elif k == 2:
        if q < 4.08:
            p.box(1140, 220, 460, 720, INK, 56)
            p.box(1168, 262, 404, 636, WHITE, 32)
            xu(p, 1370, 390, 58)
            if q > 3.4:
                p.text(1370, 610, "18", 230, GREEN)
                p.tick(1370, 800, 48)
            nguoi(p, "thinh", 620, 480, 1.35, 0 if q < 3.5 else 1, 1)
        else:
            nguoi(p, "thinh", 760, 480, 1.45, 1, 1)
            f = A(p, 4.5)
            if f:
                mon(p, 1330, go(200, 600, f), 2.2, "bún chả")
                if f == 1:
                    p.steam(1330, 540, p.t * .4)
    elif k == 3:
        nguoi(p, "dong", 1430, 480, 1.25, 0, -1)
        nguoi(p, "ban", 480, 480, 1.25, 0, 1)
        giay(p, 955, 600, name="bếp", s=1.05)
    elif k == 4:
        f = A(p, 6.5)
        nguoi(p, "ban", 380, 480, 1.15, 0, 1)
        giay(p, 1080, 570, name="bếp" if f < .5 else "tên mới", s=1.75, cross=q > 6.3 and f < .5)
        if f == 1:
            p.tick(1400, 340, 50)
    elif k == 5:
        for i, at in enumerate((7.1, 7.35, 7.52, 7.68)):
            f = A(p, at, .15)
            if not f:
                continue
            x, y = 330 + i * 420, 560 + 60 * (1 - f)
            p.box(x - 175, y - 190, 350, 380, WHITE, 26, INK, 6)
            if i == 0:
                bang(p, x, y, "tên mới", 1.25)
            elif i == 1:
                so(p, x, y + 14, 220, 250, NHAP)
                for j in range(4):
                    xu(p, x - 46 + j % 2 * 92, y - 34 + j // 2 * 92, 30)
            elif i == 2:
                chuong(p, x, y - 6, 1.6, True)
            else:
                so(p, x - 78, y, 124, 220, TICH)
                so(p, x + 78, y, 124, 220, NHAP)
                lens(p, x, y, 48)
    elif k == 6:
        nguoi(p, "dong", 420, 480, 1.25, -.4 if q < 9 else 0, 1)
        if q < 9.05:
            if q > 8.2:
                p.text(610, 320, "!", 170, RED)
            may(p, 1330, 460, 1.3, "bếp" if q > 8.5 else None, color=DONG, coin=False)
        else:
            f = A(p, 9.3)
            giay(p, 960, 560, name="bếp" if f < .5 else "tên mới", s=1.35)
            if q > 9.6:
                p.tick(1150, 370, 40)
            may(p, 1540, 500, 1.1, on=q > 9.8, color=DONG, coin=False)
    elif k == 7:  # Tình huống giả sử, chưa chạy thử.
        f = A(p, 10.45, .35)
        may(p, go(560, 1330, f), 480, 1.35, "" if f < 1 else "bếp", color=DONG, coin=False)
        giay(p, 480, 560, name="tên mới", s=1.6)
        if q > 10.8:
            hoi(p, 1680, 420, 200)
    elif k == 8:
        giay(p, 480, 560, name="tên mới", s=1.6)
        may(p, 1430, 480, 1.35, "bếp", color=DONG, coin=False)
        p.text(930, 560, "≠", 200, RED)
    elif k == 9:
        for x, name in ((480, "tên mới"), (1440, "bếp")):
            bang(p, x, 480, name, 2.0)
        x = 960 + 480 * math.sin(p.t * 1.1)
        lens(p, x, 500, 130)
        hoi(p, 960, 800, 200)
    elif k == 10:
        f = A(p, 13.1)
        for i in range(3):
            p.box(700 + i * 34, 330 + i * 34, 460, 420, WHITE if i == 2 else GIAY, 26, INK, 6)
        p.text(998, 600, "bài sau", 96, BLUE)
        p.arrow(1290, 1290 + 60 + 160 * f, 600)
    else:
        lap(p, 500, 560, 1.5)
        p.poly([(450, 480), (450, 620), (570, 550)], GREEN)
        nguoi(p, "thinh", 1300, 500, 1.3, 1, -1)
        for i in range(9):
            f = (p.t * .3 + i * .37) % 1
            x = 980 + i * 80
            if not 1130 < x < 1470:
                xu(p, x, 220 + 720 * f, 34)


NEW = {name[6:]: scene for name, scene in list(globals().items()) if name.startswith("scene_")}
if clash := NEW.keys() & diner.SCENES.keys():
    raise ValueError(f"Trùng tên cảnh: {clash}")
diner.SCENES.update(NEW)
