"""Hình bài 05: giá trị nào đang có hiệu lực. Dùng bộ nét của diner.py, party.py, which_key.py, same_name.py.

Hai hình ẩn dụ đi suốt bài: file là cái tủ nhiều ngăn, cùng một con số khai nhiều nơi là xấp giấy dán chồng;
giới hạn kích thước là khe ở hai cánh cửa, khe và phong bì vẽ đúng tỉ lệ byte.
Số đơn, giây chờ, đơn bị chặn đều phát lại từ evidence.json (lượt chạy thật).
"""
import math
from bisect import bisect_right

import diner
from diner import AMBER, BLUE, FADE, GREEN, INK, NIGHT, PAPER, RED, WHITE, WOOD, clamp, ease, interp, mix
from party import comma, head, kitchen
from same_name import (A, BEP, GIAY, GREY, KHACH, NGUOI, SKIN, TICH, bang, chao, giay, go, hoi, khoa_so, lap,
                       may, may_chu, mon, nang, nguoi, noi, trang)
from which_key import BOOKS, DARK, book, ghost, lens, man

S = diner.S
TO_FILE, TO_MAY, TO_CODE = mix(AMBER, WHITE, .62), "#B9C7D3", mix(GREEN, WHITE, .62)  # Giấy của file, của máy, của chỗ nhận đơn.
APP = "#DE7B5C"  # Ứng dụng đặt món.
AO_BA, HANH, BROKER = "#B23A48", "#4E9A97", "#5B4B8A"
TRIEU = 60  # Số điểm ảnh cho một triệu byte ở khe cửa và phong bì.
TIEC = (5, 11, 17)


# ---- Dữ liệu ----------------------------------------------------------------

class Batch:
    """Một buổi 400 đơn dồn sẵn, tính bằng giây từ lúc anh Sơn bắt đầu nấu."""

    def __init__(self, events):
        cooked = [e for e in events if e["event"] == "COOKED"]
        zero = cooked[0]["ms"] - 50
        sec = lambda e: (e["ms"] - zero) / 1000
        self.done = {w: sorted(sec(e) for e in cooked if e["who"] == w) for w in ("bep-1", "bep-2")}
        self.arrive = sec(next(e for e in events if e["event"] == "ARRIVED"))
        self.got = sec(next(e for e in events if e["event"] == "ASSIGNED" and e["who"] == "bep-2"))
        self.end = max(sec(e) for e in cooked)
        self.wait = self.got - self.arrive

    def count(self, who, t):
        return bisect_right(self.done[who], t)

    def left(self, t):
        return 400 - self.count("bep-1", t) - self.count("bep-2", t)


class Orders:
    """Một buổi 20 khách: ai được trả lời gì, đơn nào vào sổ."""

    def __init__(self, events):
        num = lambda e: int(e["order"][3:])
        said = [e for e in events if e["event"] == "REPLIED"]
        zero = said[0]["ms"]
        self.said = {num(e): ((e["ms"] - zero) / 1000, "ok" if e["reply"] == "da-nhan" else "fail") for e in said}
        self.read = {num(e) for e in events if e["event"] == "READ"}
        self.bytes = {num(e): e["bytes"] for e in said}
        self.end = max(t for t, _ in self.said.values()) + .05
        self.ok = {n for n, (_, s) in self.said.items() if s == "ok"}

    def state(self, n, t):
        at, s = self.said[n]
        return s if t >= at else None


class Settings:
    def __init__(self, events):
        by = {}
        for e in events:
            by.setdefault(e["round"], []).append(e)
        self.none, self.env, self.ten = (Batch(by[r]) for r in ("khong-ghi", "bien-moi-truong", "dung-cho"))
        assert [round(b.wait, 1) for b in (self.none, self.env, self.ten)] == [18.5, 18.5, 1.1]
        assert (len(self.ten.done["bep-1"]), len(self.ten.done["bep-2"]), len(self.none.done["bep-2"])) == (181, 219, 0)
        # Tên nhóm: bếp thật nấu những đơn nào.
        pick = lambda r, kind: [e for e in by[r] if e["event"] == kind]
        self.cooked = {int(e["order"][3:]) for e in pick("ten-theo-id", "COOKED")}
        self.taken = {int(e["order"][3:]) for e in pick("ten-theo-id", "POINT")}
        assert (len(self.cooked), len(self.taken)) == (45, 75) and len(pick("ten-tach-id", "COOKED")) == 120
        group = {e["group"]: e["members"] for e in pick("ten-theo-id", "MEMBERS")}
        self.mine, self.theirs = group["bep"]["bep-that"][0], group["bep"]["consumer-bep-1"][0]
        assert (self.mine, self.theirs) == (0, 1) and not group["tich-diem"]
        # Danh sách 120 giá trị lúc khởi động, đúng thứ tự in ra.
        names = next(e for e in pick("khong-ghi", "CONFIG"))["values"]
        self.names = sorted(names)
        self.bars = [(min(300, 9 * len(k)), min(230, 14 + 9 * len(names[k]))) for k in self.names]
        assert len(self.names) == 120 and names["max.poll.records"] == "500" and names["enable.auto.commit"] == "false"
        self.row = {k: i for i, k in enumerate(self.names)}
        # Đặt tiệc.
        self.old, self.app, self.topic, self.waited, self.both = (
            Orders(by[r]) for r in ("nhu-cu", "chi-noi-ung-dung", "chi-noi-so", "doi-tra-loi", "bo-rieng-cua-so"))
        assert [(len(o.ok), len(o.read)) for o in (self.old, self.app, self.topic, self.waited, self.both)] == [
            (17, 17), (20, 17), (17, 17), (17, 17), (20, 20)]
        assert tuple(n for n in range(1, 21) if n not in self.app.read) == TIEC
        assert tuple(n for n, b in self.app.bytes.items() if b > 1_000_000) == TIEC
        self.four = len(pick("dia-chi-dung", "READ"))


def load(events):
    return Settings(events)


# ---- Đồ vật -----------------------------------------------------------------

def lich(p, x, y, name, s=1.0, hot=False):
    w, h = 350 * s, 300 * s
    p.box(x - w / 2 + 8, y - h / 2 + 12, w, h, mix(PAPER, INK, .22), 20)
    p.box(x - w / 2, y - h / 2, w, h, WHITE, 20, INK, 6)
    p.box(x - w / 2, y - h / 2, w, 74 * s, RED if hot else NIGHT, 20, INK, 6)
    p.text(x, y + 34 * s, name, round(64 * s))


def tay(p, ten, x, y, s=1.0, f=1.0):
    """Hai tay: f = 0 buông thõng, 1 là khoanh trước ngực."""
    color = NGUOI.get(ten, ten)
    for side, hand, lift in ((1, (-42, 206), 0), (-1, (42, 176), 0)):
        pts = [(x + side * 98 * s, y + 132 * s), (x + side * 112 * s, y + 200 * s),
               (x + go(side * 112, hand[0], f) * s, y + go(262, hand[1], f) * s)]
        p.line(pts, INK, round(46 * s))
        p.line(pts, color, round(34 * s))
        p.disc(pts[2][0], pts[2][1], 21 * s, SKIN, INK, max(2, round(4 * s)))


def khoa(p, x, y, s=1.0, f=1.0, mood=0, look=0):
    nguoi(p, "khoa", x, y, s, mood, look)
    tay(p, "khoa", x, y, s, f)


def son(p, x, y, s=1.0, busy=True, mood=0, wet=0.0, look=0):
    """Anh Sơn và cái chảo; có việc thì chảo bốc khói và tay lắc."""
    dy = 7 * math.sin(p.t * 9) if busy else 0
    nguoi(p, "son", x, y + dy * .5, s, mood, look)
    if wet:
        for dx, dy2, r in ((-62, 190, 26), (58, 200, 30), (0, 228, 34)):
            p.disc(x + dx * s, y + dy2 * s, r * s * wet, mix(BLUE, WHITE, .68))
    chao(p, x + 40 * s, y + 262 * s + dy, .95 * s)
    if busy:
        p.steam(x + 40 * s, y + 236 * s, p.t * .8)
        if wet:
            for i in range(4):
                g = (p.t * .9 + i * .27) % 1
                side = -1 if i % 2 else 1
                p.disc(x + side * (86 + 50 * g) * s, y + (-50 + 150 * g * g) * s, 9 * s, BLUE)


def chong(p, x, y, n, w=30, h=13, cols=20):
    """Mẻ thẻ xếp thành cột, đủ từng tờ; y là mặt bàn, vơi đều từ trên xuống."""
    for i in range(cols):
        for j in range((n + cols - 1 - i) // cols):
            a, b = x + i * (w + 4), y - (j + 1) * h
            p.d.rectangle([v * S for v in (a, b, a + w, b + h - 2)], WHITE if (i + j) % 7 else mix(AMBER, WHITE, .5), mix(INK, WHITE, .35), 2)
    p.box(x - 20, y, cols * (w + 4) + 36, 20, mix(WOOD, INK, .3), 8, INK, 4)


def vong(p, x, y, r, t, run, wait=True, hand=True):
    """Đồng hồ của cả buổi: đúng một vòng là lúc xong đơn cuối của buổi chậm. Phần đỏ là lúc Khoa đứng chờ."""
    total = 20.5
    p.disc(x, y, r, WHITE, INK, 9)
    box = [v * S for v in (x - r + 16, y - r + 16, x + r - 16, y + r - 16)]
    deg = lambda s: s / total * 360 - 90
    p.d.pieslice(box, -90, deg(clamp(t, 0, total)), mix(PAPER, INK, .13))
    if wait and t > run.arrive:
        p.d.pieslice(box, deg(run.arrive), deg(min(t, run.got)), RED)
    for i in range(20):
        a = math.radians(deg(i))
        k = 34 if i % 5 == 0 else 24
        p.line([(x + (r - 8) * math.cos(a), y + (r - 8) * math.sin(a)), (x + (r - k) * math.cos(a), y + (r - k) * math.sin(a))], INK, 4)
    if hand:
        a = math.radians(deg(clamp(t, 0, total)))
        p.line([(x, y), (x + (r - 34) * math.cos(a), y + (r - 34) * math.sin(a))], INK, 9)
    p.disc(x, y, 12, INK)


def to(p, x, y, val=None, color=TO_FILE, s=1.0, tape=True, ink=INK, w=230, h=200, size=92):
    """Một tờ giấy nhắn có băng dính. (x, y) là tâm."""
    w, h = w * s, h * s
    p.box(x - w / 2 + 7 * s, y - h / 2 + 9 * s, w, h, mix(PAPER, INK, .25), 6)
    p.box(x - w / 2, y - h / 2, w, h, color, 6, INK, max(3, round(5 * s)))
    if tape:
        p.box(x - 42 * s, y - h / 2 - 16 * s, 84 * s, 32 * s, mix(WHITE, AMBER, .25), 3, FADE, 2)
    if val is not None:
        p.text(x, y, val, max(20, round(size * s)), ink)


def bieu(p, i, x, y, s=1.0):
    """Hình nhỏ dán trước mỗi ngăn."""
    if i == 0:  # Đọc sổ.
        for side in (-1, 1):
            p.poly([(x, y - 22 * s), (x + side * 48 * s, y - 32 * s), (x + side * 48 * s, y + 24 * s), (x, y + 34 * s)], WHITE)
            p.line([(x, y - 22 * s), (x + side * 48 * s, y - 32 * s), (x + side * 48 * s, y + 24 * s), (x, y + 34 * s), (x, y - 22 * s)], INK, 4)
    elif i == 1:  # Nhận đơn.
        p.ticket(x, y, None, .8 * s)
        p.bowl(x, y - 6 * s, .38 * s)
    elif i == 2:  # Chuyển nguyên văn cho Kafka.
        p.arrow(x - 60 * s, x + 14 * s, y)
        p.box(x + 20 * s, y - 28 * s, 50 * s, 56 * s, BLUE, 8, INK, 4)
    elif i == 3:  # Gửi đi.
        thu(p, x, y, 1.0, False, .5 * s)
    elif i == 4:
        p.disc(x, y, 28 * s, WHITE, INK, 4)
        p.line([(x, y - 16 * s), (x, y), (x + 14 * s, y)], INK, 4)
    else:
        khoa_so(p, x, y + 6 * s, .55 * s)


def tu(p, x, y, s=1.0, opens=None, notes=None, glow=None, empty=(), lit=None):
    """File là cái tủ sáu ngăn, ngăn 0 (đọc sổ) nằm sát ngăn 1 (nhận đơn). Trả về tâm từng ngăn."""
    opens, notes, glow = opens or {}, notes or {}, glow or {}
    cw, ch, spot = 290 * s, 196 * s, {}
    w, h = 2 * cw + 60 * s, 3 * ch + 80 * s
    p.box(x - w / 2 + 10, y - h / 2 + 14, w, h, mix(PAPER, INK, .25), 16)
    p.box(x - w / 2, y - h / 2, w, h, mix(WOOD, INK, .32), 16, INK, 6)
    for i in range(6):
        cx = x + (i % 2 * 2 - 1) * (cw / 2 + 8 * s)
        top = y - h / 2 + 24 * s + i // 2 * (ch + 16 * s)
        spot[i] = (cx, top + ch / 2)
        f = opens.get(i, 0)
        a, b = cx - cw / 2, top
        if f:
            p.box(a, b, cw, ch, mix(NIGHT, INK, .6), 8, INK, 4)
            if i in empty and f > .8:
                p.box(cx - 62 * s, b + 12 * s, 124 * s, 70 * s, None, 6, mix(FADE, INK, .3), 4)
            if i in notes:
                to(p, cx, b + 56 * s, notes[i], TO_FILE, .56 * s, False)
        drop = 104 * f * s
        front = mix(WOOD, WHITE, .25) if lit is None or i in lit else mix(WOOD, INK, .18)
        p.box(a + 3, b + drop, cw - 6, ch - drop, front, 8, glow.get(i, INK), 9 if i in glow else 4)
        my = b + drop + (ch - drop) / 2
        bieu(p, i, cx - (62 * s if f else 0), my - (0 if f else 24 * s), (1 - .25 * f) * s)
        if f:
            p.box(cx + 24 * s, my - 9 * s, 84 * s, 18 * s, NIGHT, 8 * s)
        else:
            p.box(cx - 42 * s, b + ch - 50 * s, 84 * s, 18 * s, NIGHT, 8 * s)
    return spot


def ds(p, L, x, y, w, h, pos, name=None, value=None, color=RED, dim=0.0, hot=None, pitch=54, size=50):
    """Danh sách giá trị in lúc khởi động: độ dài vạch theo tên thật. pos là dòng đang ở giữa khung, hot là dòng được soi."""
    p.box(x + 9, y + 12, w, h, mix(PAPER, INK, .25), 20)
    p.box(x, y, w, h, DARK, 20, INK, 7)
    mid, k = y + h / 2, w / 760
    for i in range(max(0, int(pos - h / pitch)), min(120, int(pos + h / pitch) + 2)):
        cy = mid + (i - pos) * pitch
        if not y + 26 < cy < y + h - 26 or i == hot:
            continue
        a, b = L.bars[i]
        if hot is not None and abs(i - hot) * pitch < 100:
            continue
        c = mix(mix(FADE, DARK, .25), DARK, max(dim, .72 if hot is not None else 0))
        p.d.rectangle([v * S for v in (x + 44, cy - 7, x + 44 + a * k, cy + 7)], c)
        p.d.rectangle([v * S for v in (x + w * .56, cy - 7, x + w * .56 + b * k, cy + 7)], mix(c, BLUE, .45))
    if hot is not None:
        cy = mid + (hot - pos) * pitch
        if y + 44 < cy < y + h - 44:
            p.box(x - 30, cy - 70, w + 60, 140, WHITE, 16, color if value is not None else AMBER, 9)
            if name:
                p.text(x + 10, cy - 2, name, size, INK, "lm")
            else:
                p.line([(x + 50, cy), (x + 50 + L.bars[hot][0] * k, cy)], INK, 13)
            if value is not None:
                p.text(x + w - 8, cy - 2, value, round(size * 1.5), color, "rm")


def coi_may(p, x, y, s=1.0, on=True):
    """Cái máy chạy ứng dụng."""
    p.box(x - 130 * s + 8, y - 220 * s + 10, 260 * s, 440 * s, mix(PAPER, INK, .25), 18)
    p.box(x - 130 * s, y - 220 * s, 260 * s, 440 * s, NIGHT, 18 * s, INK, 6)
    for i in range(3):
        p.box(x - 100 * s, y + (60 + i * 46) * s, 200 * s, 24 * s, mix(NIGHT, INK, .5), 6)
        p.disc(x + 80 * s, y + (72 + i * 46) * s, 8 * s, GREEN if on else FADE)


def thu_vien(p, x, y, s=1.0):
    """Thư viện Kafka: hộp đồ nghề nằm trong ứng dụng, không có mặt như máy chủ Kafka."""
    p.box(x - 60 * s, y - 118 * s, 120 * s, 60 * s, None, 20 * s, INK, round(12 * s))
    p.box(x - 190 * s + 8, y - 80 * s + 10, 380 * s, 190 * s, mix(PAPER, INK, .25), 16)
    p.box(x - 190 * s, y - 80 * s, 380 * s, 190 * s, mix(BLUE, WHITE, .72), 16 * s, INK, 6)
    p.text(x, y - 32 * s, "thư viện", round(56 * s))
    p.text(x, y + 48 * s, "Kafka", round(72 * s), BLUE)


def spring(p, x, y, s=1.0, mood=0, name="Spring Boot"):
    w, h = 420 * s, 330 * s
    p.box(x - w / 2 + 9, y - h / 2 + 12, w, h, mix(PAPER, INK, .25), 26)
    p.box(x - w / 2, y - h / 2, w, h, WHITE, 26, INK, 7)
    p.box(x - w / 2, y - h / 2, w, 74, GREEN, 26, INK, 7)
    p.text(x, y - h / 2 + 36, name, 40, WHITE)
    for i in (-1, 1):
        p.disc(x + i * 56 * s, y + 24 * s, 13 * s, INK)
    p.line([(x - 40 * s, y + (92 - 8 * mood) * s), (x, y + (92 + 8 * mood) * s), (x + 40 * s, y + (92 - 8 * mood) * s)], INK, 7)


def dat_mon(p, x, y, s=1.0, mood=1, on=True):
    """Ứng dụng đặt món."""
    may(p, x, y, s, None, on, APP, mood, False)
    if on:
        p.bowl(x + 76 * s, y + 6 * s, .36 * s)


def so_do(p, x, y, s=1.0, seats=False):
    """Tấm ảnh sơ đồ bàn."""
    p.box(x - 90 * s, y - 70 * s, 180 * s, 140 * s, WHITE, 8 * s, INK, max(2, round(5 * s)))
    p.box(x - 78 * s, y - 58 * s, 156 * s, 116 * s, mix(BLUE, WHITE, .82), 4 * s)
    for i in range(6):
        cx, cy = x + (i % 3 - 1) * 50 * s, y + (i // 3 * 2 - 1) * 28 * s
        p.disc(cx, cy, 15 * s, AO_BA if seats and i == 0 else WOOD, INK, max(1, round(3 * s)))


def may20(p, state, y0=395, ys=300, s=.62, plan=TIEC, nums=False, dim=None, x0=204, dx=168):
    """Hai mươi điện thoại; máy của nhà đặt tiệc có tấm sơ đồ. Trả về tâm từng máy."""
    spot = {}
    for n in range(1, 21):
        x, y = x0 + (n - 1) % 10 * dx, y0 + (n - 1) // 10 * ys
        spot[n] = (x, y)
        st = state(n)
        if st == "none":
            continue
        soft = (lambda c: mix(c, PAPER, .68)) if dim and n not in dim else (lambda c: c)
        p.box(x - 105 * s, y - 190 * s, 210 * s, 380 * s, soft(INK), 34 * s)
        p.box(x - 90 * s, y - 160 * s, 180 * s, 316 * s, soft(WHITE if st is None else mix({"ok": GREEN, "fail": RED}[st], WHITE, .74)), 14 * s)
        if n in plan:
            so_do(p, x, y - 66 * s, .82 * s)
        else:
            p.bowl(x, y - 62 * s, .85 * s, soft(RED))
        if st:
            if soft(GREEN) == GREEN:
                p.tick(x, y + 72 * s, round(44 * s), st == "ok")
            else:
                p.disc(x, y + 72 * s, 44 * s, soft(GREEN if st == "ok" else RED))
        else:
            p.box(x - 60 * s, y + 48 * s, 120 * s, 48 * s, AMBER, 22 * s)
        if nums and n in plan:
            p.text(x, y + 236 * s, n, 46, RED)
    return spot


def so20(p, x, y, has, upto=20, s=1.0, marks=False, hot=None, w=600):
    """Bộ sổ nhận đơn của 20 khách, mỗi khách một dòng; dòng không có đơn để trống. Trả về chỗ từng dòng."""
    rh, spot = 56 * s, {}
    h = rh * 10 + 50 * s
    p.box(x - w * s / 2 + 9, y + 12, w * s, h, mix(PAPER, INK, .25), 16)
    p.box(x - w * s / 2, y, w * s, h, WHITE, 16, INK, 6)
    p.line([(x, y + 14), (x, y + h - 14)], mix(BLUE, WHITE, .6), 5)
    for n in range(1, 21):
        cx = x + ((n - 1) // 10 * 2 - 1) * w * s / 4
        cy = y + 25 * s + rh * ((n - 1) % 10 + .5)
        spot[n] = (cx, cy)
        if n > upto:
            continue
        a, b = cx - w * s / 4 + 24 * s, cx + w * s / 4 - 24 * s
        if n in has:
            p.box(a, cy - rh * .3, b - a - (n * 37 % 60) * s, rh * .6, mix(GREEN, WHITE, .35), 8 * s)
        elif marks is True or marks and n in marks:
            p.box(a, cy - rh * .42, b - a, rh * .84, mix(RED, WHITE, .82) if hot != n else AMBER, 8 * s, RED, 5)
    return spot


def thu(p, x, y, mb=0.0, photo=True, s=1.0, color=WHITE):
    """Phong bì; bề dày đúng tỉ lệ byte (phong bì thường mỏng, phong bì có ảnh 1,5 triệu)."""
    w, h = 190 * s, max(24, TRIEU * mb) * s
    p.box(x - w / 2 + 5, y - h / 2 + 7, w, h, mix(PAPER, INK, .25), 8 * s)
    p.box(x - w / 2, y - h / 2, w, h, color, 8 * s, INK, max(3, round(5 * s)))
    if photo:
        so_do(p, x, y, .52 * s)
    elif h > 30:
        p.line([(x - w / 2 + 6, y - h / 2 + 6), (x, y + 2), (x + w / 2 - 6, y - h / 2 + 6)], INK, max(2, round(4 * s)))


def cua(p, x, y, mb, color, name=None, h=600, shake=0.0, glow=None):
    """Cánh cửa nhìn ngang; khe ở giữa rộng đúng tỉ lệ byte. y là tâm khe."""
    x += shake * math.sin(p.t * 40)
    gap, w = TRIEU * mb, 104
    for a, b in ((y - h / 2, y - gap / 2), (y + gap / 2, y + h / 2)):
        p.box(x - w / 2 + 8, a + 8, w, b - a, mix(PAPER, INK, .22), 12)
        p.box(x - w / 2, a, w, b - a, color, 12, INK, 6)
    for yy in (y - gap / 2 - 13, y + gap / 2 - 5):
        p.box(x - w / 2 - 12, yy, w + 24, 18, glow or WHITE, 6, INK, 4)
    if name:
        p.text(x, y - h / 2 - 40, name, 50, color)


def ba_cu(p, x, y, s=1.0, mood=0, look=0):
    man(p, x, y, AO_BA, s, False, mood, look)
    p.d.pieslice([v * S for v in (x - 84 * s, y - 86 * s, x + 84 * s, y + 64 * s)], 180, 360, "#D9D9D6", INK, max(2, round(4 * s)) * S)
    p.disc(x, y - 92 * s, 30 * s, "#D9D9D6", INK, max(2, round(4 * s)))
    p.box(x - 84 * s, y - 28 * s, 168 * s, 18 * s, AMBER, 8 * s, INK, max(1, round(3 * s)))
    p.line([(x - 34 * s, y + 92 * s), (x, y + 122 * s), (x + 34 * s, y + 92 * s)], AMBER, max(3, round(9 * s)))
    p.line([(x, y + 122 * s), (x + 60 * s, y + 176 * s)], AMBER, max(2, round(6 * s)))


def ong_broker(p, x, y, s=1.0, mood=0, look=0):
    man(p, x, y, BROKER, s, False, mood, look)
    p.d.arc([v * S for v in (x - 92 * s, y - 96 * s, x + 92 * s, y + 80 * s)], 180, 360, GREY, round(12 * s) * S)
    p.box(x - 104 * s, y - 20 * s, 30 * s, 58 * s, GREY, 10 * s, INK, 4)


def banh_kem(p, x, y, s=1.0):
    p.box(x - 60 * s, y - 20 * s, 120 * s, 56 * s, mix(RED, WHITE, .72), 10 * s, INK, 4)
    p.box(x - 60 * s, y - 24 * s, 120 * s, 20 * s, WHITE, 9 * s, INK, 4)
    for i in (-1, 0, 1):
        p.line([(x + i * 28 * s, y - 28 * s), (x + i * 28 * s, y - 50 * s)], BLUE, max(3, round(6 * s)))
        p.disc(x + i * 28 * s, y - (58 + 3 * math.sin(p.t * 8 + i)) * s, 6 * s, AMBER)


def coc(p, x, y, s=1.0, full=1.0, color="#C9C765", hot=False):
    p.box(x - 34 * s, y - 60 * s, 68 * s, 110 * s, WHITE, 10 * s, INK, 5)
    if full > .05:
        p.box(x - 27 * s, y + (43 - 92 * full) * s, 54 * s, 92 * full * s, color, 6 * s)
    if hot:
        p.steam(x, y - 72 * s, p.t * .5)
    elif full > .05:
        p.line([(x + 8 * s, y - 10 * s), (x + 26 * s, y - 92 * s)], RED, max(3, round(8 * s)))


def ban_nho(p, x, y, w=240, dish_=None):
    p.box(x - w / 2, y, w, 26, WOOD, 10, INK, 5)
    p.box(x - 12, y + 26, 24, 110, mix(WOOD, INK, .35), 4, INK, 4)
    if dish_:
        mon(p, x, y - 26, .6, dish_)


def may_nghi(p, x, y, w, h, tx, ty):
    """Bong bóng nghĩ: điều mình mong."""
    p.box(x - w / 2, y - h / 2, w, h, WHITE, h / 2, FADE, 7)
    for i, r in enumerate((16, 10)):
        f = (i + 1) / 3
        a = (clamp(tx, x - w / 2 + 40, x + w / 2 - 40), y + (h / 2 if ty > y else -h / 2))
        p.disc(go(a[0], tx, f), go(a[1], ty, f), r, WHITE, FADE, 5)


def o120(p, color, x=480, y=230, cell=64, cols=15):
    p.box(x - 20, y - 20, cols * cell + 32, 120 // cols * cell + 32, INK, 20)
    for i in range(120):
        a, b = x + i % cols * cell, y + i // cols * cell
        p.d.rectangle([v * S for v in (a, b, a + cell - 9, b + cell - 9)], color(i + 1) or DARK)


def dots(p, x, y, on, n=6, gap=64, r=19):
    for i in range(n):
        p.disc(x + (i - (n - 1) / 2) * gap, y, r, GREEN if i < on else FADE, INK, 4)


def nhan(p, x, y, name, s=1.0, color=BEP):
    """Cái nhãn dán trong code: hình mác có lỗ xỏ dây."""
    w, h = (90 + 30 * len(name)) * s, 84 * s
    p.poly([(x - w / 2 - 42 * s, y), (x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)], color)
    p.line([(x - w / 2 - 42 * s, y), (x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2), (x - w / 2 - 42 * s, y)], INK, 5)
    p.disc(x - w / 2 - 6 * s, y, 9 * s, WHITE, INK, 3)
    p.text(x + 10 * s, y - 2, name, round(50 * s), WHITE)


def mat_me(p, x, y, n=10, s=1.0, done=0):
    """Một mẻ nhỏ, từng thẻ."""
    for i in range(n):
        p.ticket(x + (i - (n - 1) / 2) * 104 * s, y, None, .8 * s, GREEN if i < done else WHITE)


# ---- Từng cảnh ----------------------------------------------------------------

def quay(p, run, t, arms=1.0, kx=1330, mood=0, wet=0.0, look=0, left=True, sx=940):
    """Góc bếp: chồng thẻ, anh Sơn, Khoa. Phát lại đúng giây t của buổi run."""
    n = run.left(t)
    if left:
        chong(p, 130, 860, n)
    if left:
        p.text(470, 930, n, 76, RED if n else GREEN)
    son(p, sx, 450, 1.1, 0 < t < run.end, -1 if wet else 0, wet)
    if kx < 2050:
        khoa(p, kx, 450, 1.1, arms, mood, look)


def scene_folded_arms(p, v, u, L):
    q, run = p.q, L.none
    k = p.stage(2, 3, 4, 5, 12, 15, 16)
    if k == 0:
        if q > 1.1:
            lich(p, 330, 420, "thứ Bảy", 1.0, hot=True)
        kitchen(p, go(960, 1330, A(p, .95, .2)), 600, 1.35 * go(.8, 1, A(p, .05)), q > 1.1)
        x = go(960, 1330, A(p, .95, .2))
        if q > .45:  # Treo bảng quán mới.
            y = go(120, 306, A(p, .45, .25))
            p.box(x - 200, y - 44, 400, 92, WHITE, 16, INK, 6)
            p.text(x, y, "quán hai", 60)
        for i in range(14):
            f = clamp(((q - 1.2) * 1.5 - i * .06) / .35)
            if f:
                p.ticket(go(520, 760 + i % 7 * 34, f), go(760, 890 - i * 17, f) - 120 * math.sin(math.pi * f), None, .75)
    elif k == 1:
        t = interp(q, (2.35, 0), (3, .9))
        chong(p, 130, 860, int(400 * ease((q - 1.95) / .3)) if q < 2.3 else run.left(t))
        if q > 2.2:
            p.text(470, 930, run.left(t), 76, RED)
        son(p, 1240, 440, 1.3, True, -1, .5)
    elif k == 2:
        f = A(p, 3.1)
        nguoi(p, "sep", go(300, 560, f), 460, 1.2, 1, 1)
        if q > 3.3:
            noi(p, 860, 270, 300, 130, 680, 400)
            p.text(860, 266, "Khoa ơi!", 62)
        x = go(1900, 1400, A(p, 3.55, .35))
        nguoi(p, "khoa", x, 460, 1.2, 1, -1)
    elif k == 3:
        nguoi(p, "khoa", 960, 440 + 6 * math.sin(p.t * 2.5), 1.55, 1)
        f = A(p, 4.25)
        if f:
            p.box(1240, 330 - 40 * (1 - f), 210, 110, AMBER, 24, INK, 6)
            p.text(1345, 383 - 40 * (1 - f), "mới", 62)
    elif k == 4:
        t = interp(q, (5, .9), (5.75, run.arrive), (10.12, run.end - .4), (10.35, run.end + .1))
        f = A(p, 5.62, .3)
        fold = A(p, 6.15, .45) * (1 - A(p, 10.4, .25))
        quay(p, run, t, fold, go(1700, 1330, f), -1 if q > 11.2 else 0, 1.0 if 9 < q < 10.35 else .4 if t < run.end else 0, 0, q < 11)
        if q < 5.62:  # Rửa tay, đeo tạp dề.
            for i in range(5):
                g = (p.t * 1.3 + i * .2) % 1
                p.disc(1700 + (i - 2) * 26, 700 + 130 * g, 9, BLUE)
            if q > 5.3:
                p.box(1640, 600, 120, 140, WHITE, 14, INK, 5)
        g = clamp((q - 7.05) / .85) if q < 8.05 else 0
        if 7.05 < q < 8:
            nguoi(p, "chi", go(2100, 1700, ease(g * 2.5)) + 420 * ease((g - .82) / .18), 470, .95, 1, -1)
            if .4 < g < .82:
                noi(p, 1650, 270, 330, 110, 1700, 385)
                p.text(1650, 267, "tập quen?", 52)
        elif 8.05 < q < 10:
            nguoi(p, "chi", go(2100, 1700, A(p, 8.05)), 470, .95, -1, -1)
        if q > 10.4:
            p.tick(470, 930, 40) if q < 11 else None
        if q > 11.1:
            p.text(960, 890, 400, 110, GREEN)
            p.text(1330, 890, 0, 120, RED)
            p.text(600, 888, "đã nấu", 70)
    elif k == 5:
        nguoi(p, "sep", 330, 470, 1.1, 0, 1)
        nguoi(p, "chi", 680, 470, 1.1, 0 if q < 13 else -1, 1 if q < 13 else -1)
        nguoi(p, "khoa", 1530, 490, 1.05, 0 if q < 14.3 else -1, -1 if q > 14.1 else 1)
        if 13.25 < q < 14.95:
            noi(p, 620, 270, 340, 120, 660, 380)
            p.text(620, 266, "hơi lười…", 58, RED)
        if q > 14.08:
            for i in range(4):
                g = (p.t * .7 + i / 4) % 1
                x = go(850, 1380, g)
                p.d.arc([w * S for w in (x - 40, 430, x + 40, 570)], -50, 50, mix(RED, PAPER, g * .6), 8 * S)
    elif k == 6:
        khoa(p, 960, 440, 1.5, 0, 0)
        f = A(p, 15.4, .45)
        y = go(760, 1010, f)
        if f < .9:
            p.box(830 + 90 * f, y - 48, 260, 96, mix(WHITE, PAPER, f), 14, RED, 6)
            p.text(960 + 90 * f, y - 2, "lười", 64, mix(RED, PAPER, f * .7))
            if q > 15.25:
                p.line([(840 + 90 * f, y + 40), (1080 + 90 * f, y - 40)], INK, 12)
    else:
        f = A(p, 16.05, .35)
        giay(p, 960, go(1300, 580, f), 480, 600, rows=0)
        if f == 1:
            for i in range(7):
                if i != 3:
                    p.line([(780, 350 + i * 76), (1010 + i * 61 % 120, 350 + i * 76)], FADE, 12)
            r = 1 + .06 * math.sin(p.t * 5)
            p.box(960 - 170 * r, 578 - 58 * r, 340 * r, 116 * r, mix(RED, WHITE, .82), 20, RED, 8)
            p.text(960, 576, "?", 100, RED)


def scene_already_written(p, v, u, L):
    q, run = p.q, L.none
    k = p.stage(1, 3, 4, 7, 9, 11, 12, 14, 15, 17)
    if k == 0:  # Quán thu nhỏ trên mặt bàn, mỗi nhịp một giây là một hàng hai mươi thẻ.
        p.box(180, 800, 1560, 34, WOOD, 12, INK, 6)
        kitchen(p, 560, 650, .85, True)
        nguoi(p, "ban", 220, 470, .8, 1, 1)
        n = int(20 * (p.t % 1.4) / 1.0) if p.t % 1.4 < 1 else 20
        for i in range(20):
            p.ticket(900 + i % 10 * 84, 480 + i // 10 * 110, None, .62, GREEN if i < n else WHITE)
        if q > .55:
            p.text(1278, 700, "≈ 20 đơn mỗi giây", 62)
    elif k == 1:
        t = interp(q, (1.05, 0), (1.3, run.arrive), (1.9, run.got), (2.4, 20.5))
        vong(p, 660, 580, 320, t, run)
        khoa(p, 1420, 420, 1.15, A(p, 1.35, .15) * (1 - A(p, 2.1, .2)))
        if 1.3 < q < 2.08:
            p.text(1420, 850, f"{comma(clamp(t - run.arrive, 0, run.wait))} giây", 92, RED)
        elif q > 2.4:
            p.text(1420, 830, "18,5", 92, RED)
            p.line([(1310, 890), (1530, 890)], INK, 7)
            p.text(1420, 940, "20,5", 92)
    elif k == 2:
        khoa(p, 960, 440, 1.5, 0, 0)
        p.box(790, 740, 340, 100, WHITE, 16, RED, 6)
        p.text(960, 788, "lười", 64, RED)
        if q > 3.4:
            p.line([(800, 830), (1120, 750)], INK, 14)
    elif k == 3:
        may_chu(p, 420, 500, 1.05, 1 if q < 5 else 0)
        if q < 5.05:
            nguoi(p, "tho", 1400, 460, 1.15, 1 if q > 4.6 else 0, -1)
            f = A(p, 4.25, .35)
            book(p, go(420, 1400, f), go(810, 830, f) - 90 * math.sin(math.pi * f), 0, 1.0)
            if f == 1:
                p.steam(1560, 700, p.t * .5)
        else:
            khoa(p, 1400, 440, 1.15, A(p, 6.45, .35), 0 if q > 6 else 1, -1)
            if q < 6.05:
                if q > 5.2:
                    bang(p, 1400, 880, "bếp", 1.2)
                if q > 5.4:
                    p.tick(1530, 880, 36)
            else:
                p.slot(820, 500, 190, 250)
                hoi(p, 915, 630, 130)
            if q > 5.6:
                p.arrow(660, 780, 620, False)
    elif k == 4:
        nguoi(p, "ban", 760, 430, 1.35, -1, 1)
        lap(p, 760, 830, 1.05)
        if q > 8.15:
            f = A(p, 8.15)
            noi(p, 1130, 285, 360 * f + 10, 150, 880, 400)
            if f == 1:
                p.text(1100, 281, "lo rồi", 72)
                p.tick(1250, 283, 34)
    elif k == 5:
        lich(p, 330, 400, "hôm qua", .95)
        nguoi(p, "ban", 330, 720, .85, 0, 1)
        f = A(p, 9.4, .3)
        giay(p, 1000, go(1400, 590, f), 520, 640, rows=0)
        if f == 1:
            for i in range(3):
                p.line([(790, 340 + i * 62), (1080 + i * 47 % 90, 340 + i * 62)], FADE, 12)
            if q > 10.2:
                p.text(1000, 640, "10" if q > 10.5 else "1" if q > 10.4 else "", 190, GREEN)
            if q < 10.6 and int(p.t * 2.5) % 2 == 0:
                x = 1000 if q < 10.4 else 1070
                p.line([(x, 560), (x, 715)], INK, 8)
            if q > 10.5:
                for i in range(10):
                    if q > 10.52 + i * .02:
                        p.ticket(1420 + i % 2 * 130, 440 + i // 2 * 100, None, .85)
    elif k == 6:
        on = q < 11.35 or q > 11.65
        kitchen(p, 960, 580, 1.5, False, on)
        p.disc(1500, 560, 70, GREEN if on else NIGHT, INK, 7)
        p.line([(1500, 520), (1500, 560)], WHITE, 12)
        giay(p, 400, 580, 280, 330, rows=1)
        p.text(400, 600, "10", 110, GREEN)
    elif k == 7:
        nguoi(p, "ban", 420, 470, 1.15, 0 if q < 13 else -1, 1)
        giay(p, 1180, 580, 520, 640, rows=0)
        for i in range(3):
            p.line([(970, 340 + i * 62), (1260 + i * 47 % 90, 340 + i * 62)], FADE, 12)
        p.text(1180, 640, "10", 190, GREEN)
        if q < 13:
            lens(p, go(1500, 1180, A(p, 12.2, .5)), go(400, 640, A(p, 12.2, .5)), 150)
        else:
            r = 10 * math.sin(p.t * 5)
            p.box(1030 - r, 530 - r, 300 + 2 * r, 215 + 2 * r, None, 26, GREEN, 9)
            p.tick(1420, 540, 48)
    elif k == 8:
        khoa(p, 960, 450, 1.35, 1, 0)
        p.slot(1240, 560, 170, 220)
    elif k == 9:
        lich(p, 330, 400, "tuần sau", 1.0, hot=True)
        f = A(p, 15.1, .3)
        if q > 15.25:
            giay(p, 330, 760, 240, 270, rows=1)
            hoi(p, 330, 770, 100)
        if 15.4 < q < 16:
            nguoi(p, "ban", go(2150, 1100, A(p, 15.4, .25)), 470, 1.3, 1, -1)
            if q > 15.75:
                p.tick(480, 660, 42)
        if q > 16.1:
            for i in range(2):
                ban_nho(p, 820 + i * 800, 760, 230, "phở")
                head(p, 820 + i * 800, 610, 50, KHACH[i])
            ba_cu(p, 1220, 450, 1.25, -1)
            ghost(p, 1220, 880, 60)
    else:
        nguoi(p, "ban", 560, 520, 1.2, -1, 1)
        nguoi(p, "dong", 1360, 520, 1.2, -1, -1)
        if q < 18:
            if q > 17.5:
                noi(p, 1120, 280, 400, 130, 1290, 430)
                p.text(1120, 276, "anh cũng vậy", 56)
            for i in range(3):  # Thở dài.
                g = (p.t * .5 + i / 3) % 1
                if q < 17.5:
                    p.disc(1240 - 160 * g, 560 - 20 * g, 10 + 16 * g, mix(FADE, PAPER, g))
        else:
            to(p, 560, 300, "10", TO_FILE, .9)
            if q > 18.45:
                to(p, 1360, 300, None, TO_FILE, .9, w=330)
                bang(p, 1360, 305, "tích điểm", .9)


def scene_name_in_file(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 4, 5, 6, 8, 9, 12, 13, 14, 16, 17)
    if k == 0:
        p.box(660, 215, 600, 100, WHITE, 16, INK, 6)
        p.text(960, 263, "quán hai", 64)
        for i in range(2):
            f = A(p, .3 + i * .2)
            if f:
                book(p, 790 + i * 340, 640 + 200 * (1 - f), i, 1.8)
    elif k == 1:
        lich(p, 330, 420, "thứ Sáu", 1.0)
        son(p, 1050, 430, 1.35, True)
        for i in range(2):
            f = A(p, 1.4 + i * .15)
            book(p, go(620, 1400 + i * 190, f), go(840, 620, f), i, 1.05)
    elif k == 2:
        nguoi(p, "dong", 440, 460, 1.25, 1 if q < 3 else -1, 1)
        may(p, 1010, 560, 1.35, None)
        if q < 3:
            for i in range(3):  # Món nào nấu xong cũng thành điểm.
                g = (p.t * .35 + i / 3) % 1
                p.disc(1230 + 480 * g, 540, 30, TICH, INK, 5)
                p.line([(1230 + 480 * g - 14, 540), (1230 + 480 * g + 14, 540)], WHITE, 8)
                p.line([(1230 + 480 * g, 526), (1230 + 480 * g, 554)], WHITE, 8)
        if q > 3.1:
            p.text(600, 320, "!", 150, RED)
        if q > 3.35:
            kitchen(p, 1660, 330, .55, False)
            giay(p, go(1660, 1420, A(p, 3.35)), go(400, 640, A(p, 3.35)), name="bếp", s=1.0)
    elif k == 3:
        may_chu(p, 960, 400, .95, 1)
        kitchen(p, 330, 560, .8, True)
        bang(p, 330, 790, "bếp", 1.1)
        may(p, 1590, 560, 1.0, "bếp")
        for i in range(4):
            g = (p.t * .45 + i / 4) % 1
            side = 1 if i % 2 else -1
            p.ticket(960 + side * (200 + 260 * g), 640 + 50 * g, None, .7, AMBER if side > 0 else WHITE)
    elif k == 4:
        lich(p, 480, 520, "bài trước", 1.1)
        nguoi(p, "ban", 1050, 470, 1.3, -1, 1)
        may(p, 1530 + 8 * math.sin(p.t * 6), 540, .95, "bếp")
    elif k == 5:
        f = A(p, 6.5, .2)
        name = "bếp" if f < .5 else "tích điểm"
        away = A(p, 7.65, .35)
        nguoi(p, "dong", go(360, -260, away), 470 + 8 * math.sin(p.t * 9) * (0 < away < 1), 1.15, 1, 1 if away == 0 else -1)
        giay(p, 960, 580, 460, 580, name=name, s=1.0, rows=3, cross=6.3 < q < 6.6)
        if q > 6.7:
            p.tick(1190, 310, 46)
        if q > 6.5:
            may(p, 1560, 520, 1.1, None, q > 6.85)
            bang(p, 1560, 690, "", 1.1)
        if 7.05 < q < 7.65:
            lens(p, 880 + 90 * math.sin(p.t * 2.4), 604, 120)
    elif k == 6:
        n = int(120 * A(p, 8.1, .6))
        o120(p, lambda i: mix(AMBER, WHITE, .3) if i <= n else None, y=215)
        if q > 8.5:
            p.text(960, 830, "120 đơn", 84)
    elif k == 7:  # Đơn nào tới bếp, đơn nào không: đúng lượt chạy.
        got = 45 * A(p, 10.1, .5)
        cooked = sorted(L.cooked)
        lit = set(cooked[:int(got)])
        flip = A(p, 11.2, .4) * 120
        o120(p, lambda i: GREEN if i in lit else TICH if i in L.taken and i <= flip else mix(AMBER, WHITE, .3) if q < 10.08 else None, 760, 215)
        son(p, 360, 400, 1.05, q < 10.7, -1 if q > 10.7 else 0)
        if q < 10.08:
            for i in range(2):
                book(p, 290 + i * 170, 860, i, .85)
        if q > 10.2:
            p.text(1000, 830, int(got), 120, GREEN)
        if q > 11.6:
            p.text(1470, 830, 75, 120, TICH)
    elif k == 8:  # Mỗi bữa đơn rơi một kiểu.
        for i in range(2):
            book(p, 620 + i * 680, 760, i, 1.35)
        for i in range(9):
            g = (p.t * .4 + i / 9) % 1
            n = int(p.t * .4 + i / 9) * 9 + i
            b = int("011010011101000101"[n % 18])
            p.ticket(620 + b * 680 + (i % 3 - 1) * 60, go(215, 600, g * g), None, .8)
    elif k == 9:
        for i, who in enumerate((0, 3, 5)):
            x = 420 + i * 540
            man(p, x, 460, KHACH[who], 1.0, i == 1, -1)
            p.box(x - 190, 720, 380, 34, WOOD, 12, INK, 5)
            p.box(x - 16, 754, 32, 160, mix(WOOD, INK, .35), 6, INK, 4)
            ghost(p, x, 685 - 4 * math.sin(p.t * 3 + i), 28)
    elif k == 10:
        shake = 14 * math.sin(p.t * 9) if q < 15 else 0
        nguoi(p, "dong", 420 + shake, 470, 1.2, -1, 1)
        nguoi(p, "ban", 1540, 470, 1.2, 0, -1)
        lap(p, go(840, 980, A(p, 15.1)), 620, go(1.0, 1.6, A(p, 15.1)))
        if q > 15.4:
            bang(p, 980, 610, "tích điểm", 1.35)
        if q > 15.65:
            p.tick(1190, 520, 36)
    elif k == 11:
        may(p, 960, 480, 1.6, "")
        dots(p, 960, 850, 7 * A(p, 16.1, .5) + .01, 7, 90, 26)
        if q > 16.6:
            for x in (460, 1460):  # Chuông im re.
                p.disc(x, 520, 80, WHITE, INK, 6)
                p.text(x, 516, 0, 90, GREEN)
    else:
        giay(p, 440, 560, name="tích điểm", s=1.35)
        if q > 18:
            son(p, 1480, 420, 1.15, False, -1)
            for i in range(6):
                (p.ticket if i < 2 else lambda *a: p.slot(a[0] - 38, a[1] - 28, 76, 54))(1290 + i * 80, 860, None, .6)
        if q > 19:
            hoi(p, 960, 540, 330)


def nhom(p, x, y, w, h, name, color):
    p.box(x - w / 2, y - h / 2, w, h, mix(color, WHITE, .82), 26, color, 9)
    bang(p, x, y - h / 2, name, 1.1)


def scene_real_name(p, v, u, L):
    q = p.q
    k = p.stage(1, 6, 9, 10, 11, 12, 13, 16, 17, 18)
    row = L.row["group.id"]
    if k == 0:
        may(p, 560, 560, 1.4, "")
        if q > .5:
            may_chu(p, 1360, 560, 1.2)
        p.text(960, 540, "?", 200, RED)
    elif k == 1:
        shake = 5 * math.sin(p.t * 45) if 2.1 < q < 4 else 0
        may(p, 420 + shake, 520, 1.35, "" if q < 5.3 else "bếp")
        if q > 1.6:
            f = A(p, 1.6, .35)
            pos = interp(q, (1.95, -3), (3.95, 118), (4.05, 118), (4.75, row))
            if q > 4.05:
                pos = go(118, row, ease((q - 4.05) / .65))
            ds(p, L, 800, 250 + 640 * (1 - f) / 2, 900, max(60, 660 * f), pos if q > 1.95 else -3, "tên nhóm" if q > 4.7 else None,
               "bếp" if q > 5.3 else None, BEP, .45 if 3 < q < 4 else 0, row if q > 4.7 else None, size=62)
        if 3.05 < q < 4:
            for i in range(3):
                r = 60 + (p.t * 60 + i * 40) % 120
                p.d.arc([w * S for w in (640 - r, 420 - r, 640 + r, 420 + r)], -40, 40, FADE, 8 * S)
        if 4.1 < q < 5.2:
            lens(p, 1250 + 60 * math.sin(p.t * 2), 580, 130)
    elif k == 2:
        if q < 7.05:
            may_chu(p, 960, 560, 1.5)
        else:
            may_chu(p, 960, 330, .72, 0)
            nhom(p, 560, 740, 760, 400, "bếp", BEP)
            if q > 7.35:
                kitchen(p, 330, 700, .55, False)
                book(p, 480, 740, L.mine, .85)
            if q > 7.6:
                may(p, 690, 700, .68, None)
                book(p, 850, 740, L.theirs, .85)
            if q > 8.05:
                nhom(p, 1430, 740, 620, 400, "tích điểm", TICH)
                if q > 8.4:
                    ghost(p, 1430, 750, 90)
                    p.text(1430, 750, 0, 100, RED)
    elif k == 3:
        may(p, 960, 480, 1.9, "bếp")
        if q > 9.4:
            p.tick(1250, 745, 60)
    elif k == 4:
        may(p, 420, 560, 1.15, "bếp")
        may_chu(p, 1400, 560, 1.2, 1)
        g = (p.t * .5) % 1
        if q < 10.5:
            noi(p, 640, 290, 380, 130, 500, 420)
            p.text(640, 286, "tôi là bếp", 64)
            p.disc(go(640, 1120, g), 600, 16, BEP)
        else:
            giay(p, 900, 590, name="tích điểm", s=1.05)
            p.arrow(1070, 1130, 590, False)
            p.tick(1100, 480, 40, False)
    elif k == 5:
        nguoi(p, "dong", 620, 560, 1.3, 0, 1)
        may_nghi(p, 1230, 400 + 10 * math.sin(p.t * 2), 560, 220, 790, 540)
        bang(p, 1230, 400 + 10 * math.sin(p.t * 2), "tích điểm", 1.6)
    elif k == 6:
        giay(p, 380, 560, name="tích điểm", s=1.3)
        p.arrow(620, 780, 560)
        hoi(p, 940, 550, 230)
        p.arrow(1090, 1240, 560)
        may(p, 1520, 510, 1.2, "bếp")
    elif k == 7:
        f = A(p, 13.35, .45)
        kitchen(p, 270, 420, .75, False)
        if q < 15.05:
            giay(p, go(270, 720, f), go(520, 560, f), name="tích điểm" if f > .7 else "bếp", s=1.2)
            g = A(p, 13.55, .4)
            x, y = go(270, 1200, g), go(520, 560, g)
            if g:
                giay(p, x, y, 340, 420, s=1.1, rows=4, color=WHITE)
                if q > 14.1:
                    nhan(p, x + 20, y + 70, "bếp", 1.25)
                    if q > 14.55:
                        p.box(x - 170, y, 370, 140, None, 24, AMBER, 9)
            if q > 13.9:
                may(p, 1650, 480, .75, "")
        else:  # Cái nhãn đè lên tên ghi trong file.
            giay(p, 720, 560, name="tích điểm", s=1.2)
            h = A(p, 15.4, .35)
            may(p, 1450, 480, 1.35, "tích điểm" if h < .95 else "")
            nhan(p, go(1000, 1450, h), go(780, 672, h) - 120 * math.sin(math.pi * h), "bếp", 1.35)
    elif k == 8:
        giay(p, 560, 560, 340, 440, s=1.3, rows=4, color=WHITE)
        nhan(p, 580, 660, "bếp", 1.35)
        if q > 16.4:
            f = A(p, 16.4)
            to(p, 1120, go(300, 560, f), None, TO_CODE, 1.5, w=330)
            p.text(1120, go(300, 560, f) - 40, "không phải", 60)
            p.text(1120, go(300, 560, f) + 40, "tên nhóm", 60)
        if q > 16.75:
            p.disc(1560, 560, 80, GREEN, INK, 6)
            p.poly([(1535, 515), (1535, 605), (1612, 560)], WHITE)
    elif k == 9:
        may(p, 330, 370, 1.0, "tích điểm")
        n = 120 * A(p, 17.4, .45)
        o120(p, lambda i: GREEN if i <= n else None, 760, 215)
        son(p, 330, 700, .68, 0 < n < 120)
        if q > 17.4:
            p.text(1235, 840, round(n), 120, GREEN)
    else:
        nguoi(p, "ban", 560, 520, 1.3, -1 if q > 19 else 0, 1)
        f = A(p, 19.15, .4)
        if f < .5:
            giay(p, 1280, 560, 400, 500, rows=2)
            p.text(1280, 610, "10", 170, GREEN)
        else:
            may_nghi(p, 1230, 400 + 10 * math.sin(p.t * 2), 420, 230, 730, 510)
            p.text(1230, 396 + 10 * math.sin(p.t * 2), "10", 150, FADE)


def tu_do(p, x, y, who, s=1.0, f=0.0):
    """Tủ đồ riêng của một người."""
    p.box(x - 170 * s, y - 320 * s, 340 * s, 640 * s, mix(BLUE, WHITE, .55), 12, INK, 6)
    for i in range(3):
        p.line([(x - 70 * s, y + (20 + i * 30) * s), (x + 70 * s, y + (20 + i * 30) * s)], NIGHT, 7)
    head(p, x, y - 200 * s, 54 * s, NGUOI.get(who, who))
    if who == "son":
        p.poly([(x - 36 * s, y - 138 * s), (x + 36 * s, y - 138 * s), (x, y - 104 * s)], RED)
        p.box(x - 50 * s, y - 284 * s, 100 * s, 54 * s, WHITE, 18, INK, 4)
    p.box(x - 90 * s, y + 160 * s, 180 * s, 22 * s, INK, 8)


def scene_wrong_section(p, v, u, L):
    q = p.q
    k = p.stage(1, 3, 4, 5, 9, 10, 12, 15, 16)
    row = L.row["max.poll.records"]
    if k == 0:
        nguoi(p, "ban", 620, 460, 1.3, 0, 1)
        f = A(p, .35, .4)
        giay(p, go(1050, 1640, f), 600, 300, 380, rows=2)
        p.text(go(1050, 1640, f), 640, "10", 110, mix(GREEN, FADE, f))
    elif k == 1:
        kitchen(p, 330, 560, .9, True)
        pos = go(2, row, ease((q - 1.1) / .5))
        ds(p, L, 640, 230, 1120, 680, pos, "max.poll.records" if q > 1.5 else None, 500 if q > 2.3 else None, RED, 0, row if q > 1.5 else None, size=66)
        if q < 1.55:
            lens(p, 1150, 560, 130)
    elif k == 2:
        thu_vien(p, 560, 560, 1.35)
        f = A(p, 3.2)
        to(p, go(700, 1300, f), 540, 500, mix(BLUE, WHITE, .7), 1.6, False, BLUE)
        if q > 3.4:
            p.text(1300, 790, "mặc định", 70, BLUE)
    elif k == 3:
        son(p, 1480, 430, 1.25, True)
        f = (q - 4.1) / .5
        g = clamp((q - 4.6) / .35)
        x = go(420, 1060, clamp(f)) - 130 * g
        to(p, x, 560 - 120 * math.sin(math.pi * clamp(f)) + 270 * g * g, "10", TO_FILE, 1.0)
        for i in range(8):
            p.line([(1180, 300 + i * 78), (1180, 336 + i * 78)], FADE, 9)
        if q > 4.6:
            hoi(p, 1700, 300, 130)
    elif k == 4:
        f = A(p, 5.1, .4)
        nguoi(p, "ban", 300, 520, 1.1, 0, 1)
        o, notes, glow, empty, lit = {}, {}, {}, (), None
        if q < 6:
            giay(p, 1130, 580, 440, 560, rows=4)
            lens(p, 1130 + 130 * math.cos(p.t * 2), go(380, 720, clamp(q - 5)), 120)
        else:
            if q < 7.05:
                for i in range(6):
                    g = clamp((q - 6.15) / .8) * 6 - i
                    o[i] = max(0, math.sin(math.pi * clamp(g / 1.6)))
            else:
                o[0], glow[0], empty = A(p, 7.2), GREEN, (0,)
                lit = (0,) if q < 8 else (0, 1)
                if q > 8.05:
                    o[1], glow[1] = A(p, 8.1), RED
                    if q > 8.2:
                        notes[1] = "10"
            spot = tu(p, 1130, 580, 1.08, o, notes, glow, empty, lit)
            if q > 7.3:
                p.text(756, spot[0][1], "đọc sổ", 52, GREEN, "rm") if q < 8.05 or q > 8.6 else None
            if q > 8.5:
                p.text(1506, spot[1][1], "nhận đơn", 52, RED, "lm")
    elif k == 5:
        nguoi(p, "ban", 300, 480, 1.05, 1, 1)
        tu_do(p, 960, 570, "son")
        tu_do(p, 1480, 570, KHACH[3])
        f = A(p, 9.4, .5)
        x = go(470, 1480, f)
        y = go(650, 742, f) - 330 * math.sin(math.pi * f)
        if f < .97:
            to(p, x, y, "10", TO_FILE, .7, False)
        else:
            p.box(1420, 742, 120, 40, TO_FILE, 4, INK, 4)
            p.tick(1480, 900, 40, False)
    elif k == 6:
        if q < 11.05:
            kitchen(p, 960, 600, 1.4, True)
            p.disc(1430, 400, 90, WHITE, INK, 6)
            for i in range(3):
                p.disc(1395 + i * 35, 400, 9, FADE)
            nguoi(p, "ban", 420, 520, 1.1, -1, 1)
        else:
            ds(p, L, 420, 230, 1080, 680, interp(q, (11.05, 0), (11.95, 119)))
            if q > 11.6:
                p.disc(1640, 560, 100, WHITE, INK, 7)
                p.text(1640, 556, 0, 120, RED)
    elif k == 7:
        o, notes = {}, {}
        if q > 13.08:
            o[2] = A(p, 13.1, .25)
        if q > 14.3:
            notes[2] = "10"
        spot = tu(p, 560, 580, 1.08, o, notes, {2: AMBER} if q > 13.08 else {}, (), (2,) if q > 13.08 else None)
        if 13.3 < q < 14.05:
            p.arrow(920, 1230, 580)
            thu_vien(p, 1470, 580, 1.15)
        if q < 13.08:
            hoi(p, 1350, 560, 260)
        if q > 14.5:
            p.text(1290, 570, "record", 150)
            p.text(1608, 570, "s", 150, mix(RED, PAPER, .55 + .3 * math.sin(p.t * 4)))
            for a in range(5):
                for yy in (490, 660):
                    p.line([(1556 + a * 24, yy), (1566 + a * 24, yy)], RED, 6)
            for a in range(7):
                for xx in (1550, 1668):
                    p.line([(xx, 498 + a * 25), (xx, 508 + a * 25)], RED, 6)
    elif k == 8:
        pos = interp(q, (15.05, 34), (16, 60))
        ds(p, L, 640, 230, 1080, 680, pos)
        cy = 570 + (48 - pos) * 54
        glow = .85 * math.exp(-((cy - 570) / 220) ** 2)
        if 262 < cy < 878:  # Dòng nhắc sáng nhẹ một nhịp rồi chìm lại giữa đám dòng.
            p.d.rectangle([w * S for w in (684, cy - 9, 1400, cy + 9)], mix(mix(FADE, DARK, .25), AMBER, glow))
        nguoi(p, "ban", 320, 480, 1.1, 1, -1)
    else:
        for i in range(2):
            x = 520 + i * 880
            p.box(x - 370, 240, 740, 680, mix(PAPER, WHITE, .55), 24, INK, 6)
            son(p, x - 170, 410, .85, True)
            khoa(p, x + 170, 410, .85, 1, -1 if q > 17.3 else 0)
            if q < 17.05:
                chong(p, x - 330, 850, 400 - int(300 * clamp((q - 16) / 1.9)), 28, 7)
            else:
                p.box(x - 330, 840, 660, 30, WOOD, 10, INK, 5)
                for j, kind in enumerate(("phở", "cơm tấm", "bún chả", "phở")):
                    if q > 17.1 + j * .08:
                        mon(p, x - 240 + j * 160, 800, .75, kind)
        p.text(960, 570, "=", 130, RED)


def scene_one_big_batch(p, v, u, L):
    q, run = p.q, L.none
    k = p.stage(1, 2, 13, 14)
    if k == 0:
        son(p, 520, 430, 1.25, True)
        chong(p, 760, 780, 400, 22, 13, 16)
        khoa(p, 1550, 440, 1.2, 1)
        if q > .4:
            hoi(p, 1720, 300, 150)
    elif k == 1:
        f = ease(clamp(q - 1.1) / .8)
        s = go(.75, 1.5, f)
        kitchen(p, 960, 600, s, True)
        nguoi(p, "ban", go(260, 330, f), 540, .95, 0, 1)
    elif k == 2:
        t = interp(q, (4.45, 0), (5.2, run.arrive), (7, 6), (11, run.end - .3), (11.12, run.end), (11.35, run.got), (12, run.got + .1))
        n = run.left(t)
        son(p, go(-200, 330, A(p, 2.05)), 400, 1.1, 0 < t < run.end, 0)
        # Mẻ thẻ: nằm trong sổ, rồi anh ôm hết về.
        g = A(p, 4.1, .35)
        if q > 3.3 and n:
            chong(p, 560, 880, n if g else int(400 * clamp((q - 3.3) / .2)), 22, 11)
            if g:
                p.box(530, 620, 570, 300, None, 24, RED, 8)
        if 3.35 < q < 4.1:
            p.text(1130, 860, 400, 100, INK, "lm")
        elif q > 4.1 and n:
            p.text(1130, 860, n, 100, RED if q > 8 else INK, "lm")
        if 3.2 < q < 4.95:
            p.text(1130, 740, "tối đa 500", 60, BLUE, "lm")
        # Hai quyển; quyển 1 về tay Kafka rồi sang Khoa đúng lúc ASSIGNED.
        up, over = A(p, 11.2, .4), A(p, 12.1, .3)
        side = A(p, 2.4)
        book(p, 610, 420 + 200 * (1 - side), 0, .95) if side else None
        x = go(go(780, 1110, up), 1745, over)
        y = go(420 + 200 * (1 - side), 640 if 0 < up else 420, up)
        if q > 6 and q < 11.2:
            p.arrow(880, 940, 420, False)
        if side:
            book(p, x, go(y, 420, over), 1, .95)
            if 7.1 < q < 11.15:
                khoa_so(p, 780, 525, .7)
        if q > 5.05:
            m = -1 if q > 13 else 1 if q > 12.35 else 0
            khoa(p, go(2050, 1500, A(p, 5.05, .3)), 400, 1.1, A(p, 5.6, .4) * (1 - A(p, 11.95, .2)), m, -1)
        if q > 6.05:
            f = A(p, 6.05)
            may_chu(p, 1110, go(100, 400, f), .72, 0 if q < 11.3 else 1)
        if 9.05 < q < 10:
            for a, b in ((930, 460), (1390, 1290)):
                h = (p.t * .8) % 1
                p.arrow(a, b + 30, 260)
        if q > 5.2:
            vong(p, 1720, 840, 115, t, run)
            if 11.3 < q < 12.95:
                p.text(1575, 840, "18,5 giây", 60, RED, "rm")
    elif k == 3:
        nguoi(p, "khoa", 420, 460, 1.25, -1, 1)
        x, y, w = 820, 260, 820
        p.box(x + 10, y + 14, w, 640, mix(PAPER, INK, .25), 18)
        p.box(x, y, w, 640, WHITE, 18, INK, 6)
        p.box(x, y - 30, w, 46, BOOKS[1], 12, INK, 5)
        n = 18 * A(p, 13.15, .5)
        for i in range(18):
            cx, cy = x + 50 + i // 9 * 400, y + 60 + i % 9 * 66
            p.line([(cx, cy), (cx + 180 + i * 47 % 90, cy)], FADE, 10)
            if i < n:
                p.tick(cx + 310, cy, 23)
    else:
        khoa(p, 960, 430, 1.55, 1, 0)
        p.slot(1300, 520, 200, 260)


def scene_still_500(p, v, u, L):
    q, run = p.q, L.env
    k = p.stage(1, 5, 6, 8, 10, 14, 15, 16, 17)
    if k == 0:
        nguoi(p, "ban", 300, 480, 1.1, 0, 1)
        f, g = A(p, .1, .2), A(p, .3, .25)
        notes = {1: "10"} if g == 0 else {0: "10"} if g == 1 else {}
        spot = tu(p, 1060, 580, 1.08, {0: f, 1: f * (1 - A(p, .6, .15))}, notes, {0: GREEN})
        if 0 < g < 1:
            to(p, go(spot[1][0], spot[0][0], g), spot[0][1] - 60 - 60 * math.sin(math.pi * g), "10", TO_FILE, .7, False)
        if q > .7:
            p.tick(1580, 360, 46)
            p.text(1650, 356, "s", 90, GREEN, "lm")
    elif k == 1:
        t = interp(q, (1.85, 0), (2.15, run.arrive), (5, 11))
        on = q < 1.2 or q > 1.38
        n = int(400 * clamp((q - 1.45) / .3)) if q < 1.85 else run.left(t)
        if q < 1.42:
            kitchen(p, 960, 580, 1.4, False, on)
            return
        chong(p, 130, 860, n)
        son(p, 940, 450, 1.1, t > 0)
        if q > 1.75:
            khoa(p, go(2250, 1330, A(p, 1.75, .4)), 450, 1.1, ease((q - 2.4) / .5), -1 if q > 4 else 0)
        if q > 3.05:
            nguoi(p, "chi", go(2100, 1700, ease((q - 3.05) / .6)), 470, .95, -1 if q > 4 else 0, -1)
        if q > 4.2:
            for i in range(3):
                p.disc(1660 + i * 40, 320, 10 + 3 * math.sin(p.t * 3 - i), FADE)
    elif k == 2:
        t = interp(q, (5.1, 0), (5.7, run.got))
        for x, r, name, tt in ((560, L.none, "trước", 20.5), (1360, run, "sau", t)):
            vong(p, x, 530, 230, tt, r)
            p.text(x, 830, name, 56)
            if name == "trước" or q > 5.7:
                p.text(x, 920, "18,5 giây", 80, RED)
    elif k == 3:
        nguoi(p, "ban", 320, 480, 1.1, 0 if q < 7 else -1, 1)
        row = L.row["max.poll.records"]
        ds(p, L, 640, 230, 1080, 680, go(0, row, ease((q - 6.1) / .6)), "max.poll.records", 500 if q > 7.1 else None, RED, 0, row if q > 6.7 else None, size=66)
    elif k == 4:
        tu(p, 560, 590, 1.0, {0: 1}, {0: "10"}, {0: GREEN})
        if q < 9.05:
            p.tick(860, 340, 40)
        to(p, 1230, 710, "10", TO_FILE, 1.7)
        if q > 8.5:  # Có tờ khác dán đè lên.
            f = A(p, 8.5)
            to(p, go(2160, 1480, f), 470, 500, TO_MAY, 1.9, False, RED)
            if q > 9.05:
                hoi(p, 1780, 330, 170)
    elif k == 5:
        nguoi(p, "ban", 260, 470, 1.0, 0, 1)
        if q < 11.05:
            spring(p, 1200, 540)
            noi(p, 600, 300, 380, 130, 370, 430)
            p.text(600, 296, "ở đâu ra?", 60)
        else:
            back, front = A(p, 11.3), A(p, 11.55)
            if back:  # Tờ sau của file, tờ trước của máy.
                to(p, go(700, 1590, back), 420, "10" if q > 13.35 else None, TO_FILE if q > 13.1 else WHITE, 1.45)
            if front:
                to(p, go(700, 1240, front), 560, 500 if q > 12.45 else None, TO_MAY if q > 12.1 else WHITE, 1.75, ink=RED)
            if q > 12.2:
                p.text(1240, 800, "biến môi trường", 56, NIGHT)
            if q > 13.1:
                p.text(1590, 620, "file", 56, "#A06A1C")
            spring(p, 700, 540, 1.0, 1)
    elif k == 6:
        tu(p, 520, 590, .95, {0: 1}, {0: "10"})
        coi_may(p, 1330, 570, 1.45)
        f = A(p, 14.4)
        if f:
            to(p, 1330, go(200, 440, f), 500, TO_MAY, 1.1, ink=RED)
    elif k == 7:  # Hồi trước có người dán rồi quên.
        coi_may(p, 1200, 570, 1.45)
        stick, leave = A(p, 15.15), A(p, 15.55, .4)
        man(p, go(780, -250, leave), 460, FADE, 1.2, False, 0, 1 if leave == 0 else -1)
        to(p, go(920, 1200, stick), 440, 500, TO_MAY, 1.1, ink=RED)
    elif k == 8:
        to(p, 560, 520, 500, mix(BLUE, WHITE, .7), 1.8, False, BLUE)
        p.text(560, 790, "mặc định", 64, BLUE)
        p.text(960, 530, "=", 190)
        to(p, 1360, 520, 500, TO_MAY, 1.8, ink=RED)
        if q > 16.4:
            p.text(1360, 790, "tờ cũ", 64, NIGHT)
    else:
        coi_may(p, 1560, 560, 1.35)
        to(p, 1560, 430, 500, TO_MAY, 1.0, ink=RED)
        tu(p, 700, 590, 1.0, {0: 1}, {0: "10"})
        nguoi(p, "ban", 190, 500, .95, -1, 1)
        lens(p, 700 + 190 * math.cos(p.t * 1.2), 590 + 200 * math.sin(p.t * 1.7), 110)


def xap(p, x, y, items, s=1.0, lift=(), top=None):
    """Xấp giấy dán chồng: tờ sau đè tờ trước, tờ trên cùng sáng viền. items: (giá trị, màu, tên)."""
    for i, (val, color, name) in enumerate(items):
        cx, cy = x + i * 84 * s, y - i * 92 * s
        if i in lift:
            cy -= lift[i]
        c = color if top is None or i == top else mix(color, PAPER, .55)
        to(p, cx, cy, val, c, 1.75 * s, ink=RED if val == 500 else INK)
        if i == top:
            p.box(cx - 201 * s - 10, cy - 175 * s - 10, 402 * s + 20, 350 * s + 20, None, 14, GREEN, 10)
        if name:
            p.text(x - 260 * s + i * 84 * s, cy - 120 * s, name, 54, INK if top is None or i == top else FADE, "rm")


def scene_top_note_wins(p, v, u, L):
    q, run = p.q, L.ten
    k = p.stage(1, 4, 5, 6, 7, 8, 9, 12, 13, 15, 16, 17, 18)
    three = [(None, TO_FILE, "file"), (None, TO_MAY, "biến môi trường"), (None, TO_CODE, "trong code")]
    if k == 0:
        for i, c in enumerate((TO_FILE, TO_MAY, TO_CODE)):
            f = A(p, .15 + i * .2)
            if f:
                to(p, go(400 + i * 560, 900 + i * 60, f), go(300, 600 - i * 60, f), "?" if i == 2 or f < .6 else None, c, 1.7)
    elif k == 1:
        n = 1 + (q > 2.08) + (q > 3.4)
        f = A(p, (1.08, 2.08, 3.4)[n - 1], .25)
        xap(p, 960, 720, three[:n], 1.0, {n - 1: 260 * (1 - f)}, n - 1)
    elif k == 2:
        nguoi(p, "dong", 340, 500, 1.15, 0, 1)
        to(p, 1000, 640, None, TO_FILE, 1.9, w=290)
        bang(p, 1000, 700, "tích điểm", 1.3)
        f = A(p, 4.4)
        if f:
            to(p, 1130, go(200, 470, f), None, TO_CODE, 1.7, w=270)
            nhan(p, 1140, go(200, 470, f), "bếp", 1.35)
    elif k == 3:
        xap(p, 760, 700, [(a, c, None) for a, c, _ in three], .85)
        for i in range(3):
            f = A(p, 5.4 + i * .12)
            if f:
                x, y = 1330 + i * 160, 700 - i * 150
                p.slot(x - 100, y - 90, 200, 180)
                p.text(x, y, "?", 90, FADE)
    elif k == 4:
        row = L.row["max.poll.records"]  # Nhìn danh sách trước, rồi mới lần ra tờ giấy.
        ds(p, L, 170, 250, 720, 640, go(row - 12, row, ease((q - 6.02) / .28)), None, "?" if q > 6.4 else None, GREEN, 0, row if q > 6.3 else None, size=70)
        f = A(p, 6.62, .2)
        if q > 6.5:
            p.arrow(950, 1060, 570)
            xap(p, 1330, 720, [(a, c, None) for a, c, _ in three], .8, {}, 2 if q > 6.8 else None)
        lens(p, go(560, 1470, f), go(620, 560, f), 125)
    elif k == 5:
        coi_may(p, 1080, 570, 1.45)
        nguoi(p, "ban", 480, 480, 1.2, 0, 1)
        f = A(p, 7.15, .35)
        if f < 1:
            to(p, go(1080, 700, f), go(440, 980, f * f), 500, TO_MAY, 1.1, ink=RED, tape=f == 0)
        if q > 7.55:
            kitchen(p, 1580, 590, .85, False)
    elif k == 6:
        nguoi(p, "ban", 320, 480, 1.1, 1 if q > 8.6 else 0, 1)
        row = L.row["max.poll.records"]
        ds(p, L, 640, 230, 1080, 680, go(row - 30, row, ease((q - 8.02) / .2)), "max.poll.records", "10" if q > 8.35 else None, GREEN, 0, row if q > 8.22 else None, size=66)
    elif k == 7:  # Phát lại buổi ghi 10 đúng ngăn.
        t = interp(q, (9.45, 0), (10.1, run.arrive), (10.6, run.got), (11.75, run.end + .05))
        n = run.left(t) if q > 9.45 else 400
        chong(p, 150, 640, n, 22, 11)
        w = t >= run.got
        son(p, 800, 400, 1.05, 0 < t < run.end)
        if q > 9.6:
            khoa(p, go(2250, 1400, ease((q - 9.6) / .5)), 400, 1.05, 0, 1 if w else 0)
        if w:
            if run.count("bep-2", t) < 219:
                p.steam(1560, 560, p.t * .7)
            chao(p, 1440, 675, 1.0)
        f = ease((t - run.got + .3) / .3)
        book(p, 1010, 520, 0, .75)
        book(p, go(1135, 1650, f), 520 + 80 * f, 1, .75)
        if q > 10.05:
            vong(p, 270, 830, 105, t, run)
            if q > 10.6:
                p.text(400, 830, "1,1 giây", 64, RED, "lm")
        if q > 11.05:
            p.text(830, 880, run.count("bep-1", t), 110, INK)
            p.text(1400, 880, run.count("bep-2", t), 110, GREEN)
    elif k == 8:
        for y, name, r, at, c in ((420, 500, L.env, 12.1, RED), (650, 10, run, 12.1, GREEN)):
            p.text(330, y, name, 80, c, "rm")
            w = 1150 * r.end / 20.5 * A(p, at, .4)
            p.box(380, y - 55, max(30, w), 110, c, 18, INK, 5)
        if q > 12.55:
            a, b = 380 + 1150 * run.end / 20.5, 380 + 1150 * L.env.end / 20.5
            p.box(a, 595, b - a, 110, None, 18, FADE, 6)
            p.text((a + b) / 2, 780, "sớm 6 giây", 62, GREEN)
    elif k == 9:
        f = A(p, 13.15, .4)
        nguoi(p, "chi", go(300, 640, f), 460, 1.2, 1 if q > 14 else 0, 1)
        nguoi(p, "khoa", 1330, 460, 1.2, 1 if q > 13.5 else 0, -1)
        coc(p, go(480, 830, f) + (260 * A(p, 13.6, .25)), 680, 1.25)
        if 13.6 < q < 14.05:
            noi(p, 760, 270, 420, 120, 670, 380)
            p.text(760, 266, "chị xin lỗi em", 54)
        if q > 14.1:  # Đỏ mặt.
            for i in (-1, 1):
                p.disc(1330 + i * 54, 500, 19, mix(RED, SKIN, .45))
    elif k == 10:
        to(p, 640, 560, "10", TO_FILE, 1.9)
        p.arrow(900, 1080, 560, False)
        to(p, 1330, 560, None, WHITE, 1.9)
        if q > 15.4:
            p.tick(1330, 560, 90, False)
    elif k == 11:  # Cân: mẻ nhỏ được gì đã thấy, mất gì chưa đo.
        a = 26 * math.sin(p.t * 1.3)
        p.box(945, 420, 30, 460, NIGHT, 8, INK, 5)
        p.box(800, 870, 320, 34, NIGHT, 12, INK, 5)
        p.line([(520, 420 + a), (1400, 420 - a)], INK, 18)
        for x, y in ((520, 420 + a), (1400, 420 - a)):
            p.line([(x - 130, y + 200), (x, y), (x + 130, y + 200)], INK, 5)
            p.box(x - 170, y + 200, 340, 26, WOOD, 10, INK, 5)
        mat_me(p, 520, 590 + a, 3, .85)
        p.text(1400, 530 - a, "?", 150, RED)
    elif k == 12:
        khoa(p, 960, 450, 1.45, 0, 1)
        if q > 17.3:
            p.tick(1230, 420, 70)
    else:
        kitchen(p, 1560, 480, .9, False)
        p.line([(200, 850), (1720, 850)], mix(WOOD, INK, .3), 12)
        ba_cu(p, go(330, 560, clamp(q - 18)), 520 + 6 * math.sin(p.t * 5), 1.15, 1, 1)
        p.arrow(860, 1240, 700, False)


def tam_thiep(p, x, y, s=1.0, home=False, color=WHITE):
    """Tấm thiệp ghi địa chỉ: một cái ghim và hình căn nhà."""
    p.box(x - 150 * s + 6, y - 95 * s + 8, 300 * s, 190 * s, mix(PAPER, INK, .25), 14)
    p.box(x - 150 * s, y - 95 * s, 300 * s, 190 * s, color, 14, INK, 5)
    p.disc(x - 80 * s, y - 22 * s, 32 * s, RED, INK, 4)
    p.poly([(x - 108 * s, y - 8 * s), (x - 52 * s, y - 8 * s), (x - 80 * s, y + 52 * s)], RED)
    p.disc(x - 80 * s, y - 22 * s, 12 * s, WHITE)
    if home:
        can_nha(p, x + 60 * s, y + 6 * s, .3 * s, APP)
    else:
        for i in range(3):
            p.line([(x - 10 * s, y + (-38 + i * 36) * s), (x + (110 - i * 25) * s, y + (-38 + i * 36) * s)], INK, max(3, round(9 * s)))


def can_nha(p, x, y, s=1.0, roof=APP, lit=True):
    p.box(x - 170 * s, y - 60 * s, 340 * s, 250 * s, mix(WOOD, WHITE, .3), 8 * s, INK, max(3, round(6 * s)))
    top = [(x - 215 * s, y - 50 * s), (x, y - 220 * s), (x + 215 * s, y - 50 * s)]
    p.poly(top, roof)
    p.line([*top, top[0]], INK, max(3, round(6 * s)))
    p.box(x - 50 * s, y + 40 * s, 100 * s, 150 * s, mix(AMBER, WHITE, .4) if lit else NIGHT, 6 * s, INK, max(3, round(5 * s)))


def tong_dai(p, x, y, s=1.0, mood=1):
    may_chu(p, x, y, s, mood)
    p.d.arc([v * S for v in (x - 150 * s, y - 70 * s, x + 150 * s, y + 150 * s)], 190, 350, INK, round(12 * s) * S)
    for i in (-1, 1):
        p.box(x + i * 150 * s - 20 * s, y + 10 * s, 40 * s, 70 * s, AMBER, 12 * s, INK, 4)


def scene_ask_directions(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 3, 5, 6, 7, 8, 9, 10)
    if k == 0:
        dat_mon(p, 960, 540, 1.7, 1)
    elif k == 1:
        giay(p, 330, 560, 300, 380, rows=5)
        p.tick(470, 380, 44)
        x = 1130 + 330 * math.sin(p.t * .9)
        p.line([(560, 760), (1700, 760)], mix(WOOD, INK, .3), 10)
        dat_mon(p, x, 640 + 6 * math.sin(p.t * 9), 1.0, -1)
        hoi(p, x + 60, 380, 150)
    elif k == 2:
        f = A(p, 2.25, .55)
        can_nha(p, 400, 620, 1.05, FADE, False)
        can_nha(p, 1500, 620, 1.05, APP, f > .95)
        if f < .97:
            dat_mon(p, go(400, 1160, f), go(780, 760, f) - 230 * math.sin(math.pi * f), .8, 1)
        else:
            dat_mon(p, 1160, 760, .8, 1)
    elif k == 3:
        dat_mon(p, 400, 560, 1.2, 1)
        if q < 4.1:
            giay(p, 700, 330, 210, 250, rows=2, s=.9)
            p.disc(700, 370, 24, RED, INK, 4)
        f = A(p, 3.2, .3)
        p.line([(600, 640), (go(600, 1130, f), 640)], INK, 7)
        if q > 3.5:
            for i in range(3):
                g = (p.t * .7 + i / 3) % 1
                p.disc(go(620, 1110, g), 640, 12, GREEN)
        (tong_dai if q > 4.1 else may_chu)(p, 1400, 560, 1.15, 1)
        if 3.5 < q < 4.1:
            p.tick(1660, 360, 46)
    elif k == 4:
        dat_mon(p, 400, 560, 1.2, 1)
        tong_dai(p, 1400, 520, 1.1)
        f = A(p, 5.3, .45)
        tam_thiep(p, go(1300, 760, f), go(700, 560, f), go(.5, 1.0, f))
    elif k == 5:
        nguoi(p, "ban", 380, 480, 1.15, 0 if q < 6.6 else -1, 1)
        tam_thiep(p, 1120, 560, 2.3, q > 6.35)
        if q < 6.4:
            lens(p, go(1500, 1250, clamp((q - 6) * 3)), 560, 160)
        else:
            p.box(1140, 410, 270, 310, None, 22, RED, 9)
    elif k == 6:
        f = A(p, 7.15, .4)
        can_nha(p, 1300, 600, 1.45, APP, False)
        dat_mon(p, go(330, 780, f), 700 + 6 * math.sin(p.t * 9) * (f < 1), .95, 1 if q < 7.65 else -1)
        if q > 7.6:
            ghost(p, 1300, 690, 62)
            hoi(p, 1660, 420, 200)
        if q < 7.6:
            tam_thiep(p, go(330, 780, f), 480, .55, True)
    elif k == 7:
        tong_dai(p, go(1300, 480, A(p, 8.02, .2)), go(380, 330, A(p, 8.02, .2)), .72, 0)  # Số cũ lùi ra sau.
        f, g = A(p, 8.12, .2), A(p, 8.5, .15)
        tong_dai(p, go(2300, 1300, f), 380, .95, 1)
        for x, c in ((480, FADE), (go(2300, 1300, f), GREEN)):
            p.disc(x + 190, 215, 34, c, INK, 5)
        dat_mon(p, 480, 780, .95, 1)
        if q > 8.3:
            for a in range(3):
                h = (p.t * .7 + a / 3) % 1
                p.disc(go(640, 1140, h), go(700, 480, h), 11, GREEN)
        if g:
            tam_thiep(p, go(1200, 760, g), go(480, 500, g), .7, False)
        if q > 8.62:
            book(p, 1300, 800, 0, 1.1)
            for i in range(L.four):
                h = A(p, 8.66 + i * .05, .1)
                if 0 < h < 1:
                    p.ticket(go(620, 1240, h), 790 - 120 * math.sin(math.pi * h), None, .7)
            if q > 8.9:
                p.tick(1500, 780, 46)
    elif k == 8:
        giay(p, 480, 560, 340, 440, rows=4)
        p.disc(480, 640, 44, RED, INK, 5)
        p.arrow(700, 900, 560)
        p.box(1235, 420, 30, 480, mix(WOOD, INK, .3), 6, INK, 5)
        p.box(1040, 400, 420, 150, WHITE, 20, INK, 6)
        p.text(1250, 472, "hỏi đường", 66)
    else:
        f = clamp((q - 10.1) / .75)
        pts = [(260, 720), (700, 420), (1180, 720), (1560, 460)]
        may_chu(p, 700, 340, .6, 1)
        for a, b in zip(pts, pts[1:]):
            for j in range(9):
                g = (j + .5) / 9
                p.disc(go(a[0], b[0], g), go(a[1], b[1], g) + (60 if b == pts[1] or a == pts[1] else 0), 7, FADE)
        i = min(2, int(f * 3))
        g = ease(f * 3 - i)
        x, y = go(pts[i][0], pts[i + 1][0], g), go(pts[i][1], pts[i + 1][1], g)
        can_nha(p, 1640, 500, .85, BLUE)
        dat_mon(p, min(x, 1380), y + 110, .72, 1)
        if f > .33:
            tam_thiep(p, min(x, 1380) - 10, y - 25, .5)


def scene_party_orders(p, v, u, L):
    q, run = p.q, L.old
    k = p.stage(1, 4, 5, 6, 8, 9, 10, 11)
    if k == 2:  # Ba nhà nhìn màn hình đỏ, biết ngay.
        for i, c in enumerate((KHACH[0], HANH, KHACH[2])):
            x, hop = 350 + i * 580, 8 * abs(math.sin(p.t * 5 + i))
            man(p, x, 460 - hop, c, .95, i == 1, -1, 1)
            may_khach(p, x + 220, 560, .75, "fail")
            if q > 4.4 + i * .1:
                p.text(x + 90, 300, "!", 110, RED, count=i == 0)
        return
    k -= k > 2
    if k == 0:
        nguoi(p, "sep", 330, 460, 1.2, 1, 1)
        f = A(p, .3, .15)
        if f:  # Khách chụp sơ đồ, quán nhìn theo mà kê.
            p.box(780 - 105 * 1.2, 540 - 230, 252, 456, INK, 40)
            p.box(780 - 90 * 1.2, 540 - 192, 216, 380, WHITE, 18)
            so_do(p, 780, 480, .98)
            p.box(720, 610, 120, 54, AMBER, 24)
        if q > .55:
            p.arrow(960, 1080, 540)
            for i in range(6):
                g = A(p, .58 + i * .05, .1)
                if g:
                    ban_nho(p, 1240 + i % 3 * 220, go(200, 400 + i // 3 * 260, g), 170)
    elif k == 1:
        t = interp(q, (2, -.01), (2.85, run.end))

        def state(n):
            if q < 1.1 + n * .03:
                return "none"
            return (None if q < 3.12 + TIEC.index(n) * .15 else "fail") if n in TIEC else run.state(n, t)
        may20(p, state, dim=TIEC if q > 3 else (1, *TIEC) if 1.72 < q < 2 else None)
        if q > 3.6:
            p.text(960, 925, 3, 100, RED)
        elif 2.85 < q < 3:
            p.text(960, 925, 17, 100, GREEN)
    elif k == 2:
        man(p, 420, 440, HANH, 1.2, True, -1 if q < 5.75 else 0, 1)
        head(p, 330, 640, 38, mix(AMBER, WHITE, .5))
        presses = 1 + (q > 5.42)
        if q < 5.62:
            x = 780
            p.box(x - 126, 330, 252, 456, INK, 40)
            p.box(x - 108, 368, 216, 380, mix(RED, WHITE, .74) if q > 5.28 else WHITE, 18)
            so_do(p, x, 480, .98)
            p.disc(x, 660, 50 - 8 * (abs(math.sin(p.t * 4)) > .8), RED if q > 5.28 else AMBER, INK, 4)
            for i in range(presses if q > 5.28 else 0):
                p.tick(1000, 440 + i * 130, 44, False)
        else:
            for i in range(3):
                g = (p.t * .8 + i / 3) % 1
                p.disc(go(640, 1080, g), 460, 12, GREEN)
            p.box(560, 420, 56, 120, INK, 14)
            nguoi(p, "chi", 1290, 440, 1.2, 1, -1)
            giay(p, 1600, 640, 260, 320, rows=1 + int(4 * A(p, 5.7, .25)))
    elif k == 3:
        nguoi(p, "ban", 300, 480, 1.1, 0, 1)
        p.box(570, 230, 1200, 690, DARK, 20, INK, 7)
        roll = interp(q, (6, 0), (7.1, 14)) if q < 7.1 else 14
        for i in range(12):
            y = 275 + i * 55
            if q > 7.1 and i in (5, 6):
                continue
            a = L.bars[int(i + roll) % 120]
            p.d.rectangle([w * S for w in (620, y - 7, 620 + a[0] * 1.6, y + 7)], mix(FADE, DARK, .3))
        if q > 7.12:
            p.box(596, 505, 1148, 150, mix(RED, WHITE, .82), 14, RED, 7)
            p.text(1170 if q < 7.62 else 860, 577, "lớn quá", 74, RED)
            if q > 7.62:
                p.text(1390, 577, "max.request.size", 60)
    elif k == 4:
        cua(p, 1060, 580, 1.05, APP, "ứng dụng")
        f = A(p, 8.55, .3)
        if q > 8.35:
            p.text(1180, 580, "1 triệu", 66, INK, "lm")
        thu(p, go(180, 895, f) + (5 * math.sin(p.t * 40) if .97 < f and q < 8.95 else 0), 580, 1.5)
        if q > 8.7:
            p.text(700, 730, "1,5 triệu", 66, RED)
    elif k == 5:
        p.box(460, 420, 1000, 300, mix(RED, WHITE, .82), 24, RED, 9)
        p.text(960, 520, "max.request.size", 88)
        nguoi(p, "ban", 250, 500, 1.0, 1, 1)
        h = A(p, 9.1, .5)
        if h:
            p.line([(610, 610), (go(610, 1310, h), 610)], RED, 12)
    elif k == 6:
        gap = go(1.05, 3.0, A(p, 10.25, .35))
        cua(p, 1060, 580, gap, APP, "ứng dụng")
        nguoi(p, "ban", 300, 480, 1.05, 1, 1)
        if q > 10.6:
            p.text(1180, 580, "3 triệu", 72, GREEN, "lm")
    else:
        nguoi(p, "ban", 300, 480, 1.1, 1 if q > 11.75 else 0, 1)
        names = L.row["max.poll.records"]
        ds(p, L, 620, 230, 1100, 680, go(20, names, ease((q - 11.3) / .35)), "max.request.size", "3 triệu" if q > 11.7 else None, GREEN, 0, names if q > 11.65 else None, size=62)
        if q > 11.8:
            p.tick(1720, 480, 42)


def so_do_lon(p, x, y, s=1.0, ink=1.0, seat=0, kids=0, paper=True):
    """Sơ đồ vẽ tay của chú Thịnh: bà ngồi xa cửa gió, mấy đứa nhỏ xa bếp."""
    if paper:
        p.box(x - 450 * s + 8, y - 320 * s + 10, 900 * s, 640 * s, mix(PAPER, INK, .25), 14)
        p.box(x - 450 * s, y - 320 * s, 900 * s, 640 * s, WHITE, 14, INK, 6)
    w = max(3, round(9 * s))
    seats = [(-250, -150), (0, -150), (250, -150), (-250, 130), (0, 130), (250, 130)]
    for i, (dx, dy) in enumerate(seats[:round(6 * ink)]):
        p.disc(x + dx * s, y + dy * s, 72 * s, mix(WOOD, WHITE, .5), INK, w // 2 + 1)
        for j in range(5):
            a = j * math.pi * .4 + i
            p.disc(x + (dx + 98 * math.cos(a)) * s, y + (dy + 98 * math.sin(a)) * s, 13 * s, FADE)
    if ink >= 1:  # Cửa gió bên phải, bếp bên trái.
        for i in range(3):
            g = 14 * math.sin(p.t * 3 + i)
            p.line([(x + (425 - 22 * j) * s, y + (-60 + i * 60 + (8 if j % 2 else -8)) * s + g * .3) for j in range(5)], BLUE, w)
        kitchen(p, x - 385 * s, y - 10 * s, .22 * s, False)
    if seat:
        p.disc(x - 250 * s, y - 150 * s, 50 * s * seat, AO_BA, INK, 4)
        p.disc(x - 250 * s, y - 150 * s, 22 * s * seat, "#D9D9D6", INK, 3)
    if kids:
        for j in range(3):
            p.disc(x + (215 + j * 36) * s, y + (130 + (j % 2) * 26) * s, 21 * s * kids, KHACH[j], INK, 3)


def scene_all_green(p, v, u, L):
    q, run = p.q, L.app
    k = p.stage(3, 4, 5, 6, 7, 8, 9, 10, 13)
    if k == 0:
        t = interp(q, (1.05, -.01), (1.85, run.end))
        may20(p, lambda n: "none" if q < .05 + n * .02 else run.state(n, t), dim=TIEC if .62 < q < 1 else None)
        if q > 1.9:
            p.text(900 if q > 2.1 else 960, 925, 20, 100, GREEN)
        if q > 2.1:
            p.text(1080, 925, 0, 100, RED)
    elif k == 1:
        nguoi(p, "thinh", 760, 450, 1.4, 1, 1)
        p.box(1100, 330, 210, 380, INK, 34)
        p.box(1115, 360, 180, 316, mix(GREEN, WHITE, .74), 16)
        p.tick(1205, 520, 56)
    elif k == 2:
        nguoi(p, "thinh", 470, 470, 1.2, 1, 1)
        ba_cu(p, 960, 470, 1.25, 1, 0)
        banh_kem(p, 1440, 650, 2.2)
        p.text(1440, 400, "80", 150, AO_BA)
        ban_nho(p, 1440, 735, 380)
    elif k == 3:
        nguoi(p, "thinh", 290, 500, 1.05, 1, 1)
        ink = clamp((q - 5.05) / .55)
        so_do_lon(p, 1030, 580, 1.0, ink)
        if ink < 1:
            a = 1030 - 250 + 500 * (ink * 3 % 1)
            b = 430 if ink < .5 else 710
            p.line([(a, b), (a + 90, b - 130)], AMBER, 20)
        else:
            f = A(p, 5.7, .2)
            r = 1 if f < 1 else 0
            p.box(560, 240, 940, 680, None, 20, INK, 18)
            if .3 < f < .9:
                p.box(570, 250, 920, 660, WHITE, 14)
    elif k == 4:
        so_do_lon(p, 960, 580, 1.1, 1, A(p, 6.12, .2), A(p, 6.55, .2))
        if q < 6.5:
            ghost(p, 685, 415, 120)
        else:
            ghost(p, 1235, 723, 120)
    elif k == 5:
        nguoi(p, "thinh", 700, 440, 1.45, 1, 0)
        f = A(p, 7.55, .35)
        x, y, s = go(1230, 800, f), go(540, 760, f), go(1.0, .42, f)
        if f < 1:
            p.box(x - 105 * s, y - 190 * s, 210 * s, 380 * s, INK, 34 * s)
            p.box(x - 90 * s, y - 160 * s, 180 * s, 316 * s, mix(GREEN, WHITE, .74) if q > 7.25 else WHITE, 16 * s)
            so_do(p, x, y - 66 * s, .82 * s)
            if q > 7.25:
                p.tick(x, y + 72 * s, round(46 * s))
            else:
                p.box(x - 60 * s, y + 48 * s, 120 * s, 48 * s, AMBER, 22 * s)
        p.box(745, 745, 120, 86, mix(NGUOI["thinh"], INK, .18), 12, INK, 5)
    elif k == 6:
        nguoi(p, "chi", 640, 460, 1.3, 1, 1)
        nguoi(p, "ban", 1280, 460, 1.3, 1, -1)
        for i in range(5):
            g = (p.t * .5 + i / 5) % 1
            x, y = 1080 + i * 100, 330 - 90 * g
            p.tick(x, y, round(12 + 14 * math.sin(math.pi * g)))
    elif k == 7:
        p.box(220, 760, 1480, 40, WOOD, 12, INK, 6)
        full = 1 - clamp((q - 9.15) / .75)
        nguoi(p, "chi", 1250, 440, 1.25, 1, 0)
        lift = max(0, math.sin(p.t * 1.6))
        coc(p, 1420 - 90 * lift, 700 - 170 * lift, 1.1, full, "#6B432B", full > .1)
        p.box(480, 660, 260, 100, NIGHT, 24, INK, 6)  # Điện thoại bàn im re.
        p.box(450, 610, 320, 56, INK, 26)
        for i in range(6):
            p.disc(550 + i % 3 * 60, 695 + i // 3 * 32, 9, FADE)
        p.box(220, 760, 1480, 40, WOOD, 12, INK, 6)
    elif k == 8:
        giay(p, 420, 500, 300, 380, rows=2)
        p.text(420, 540, "3 triệu", 62)
        if q > 10.6:
            p.tick(420, 790, 56)
        if q > 11:
            dat_mon(p, 960, 480, 1.15, 1)
        if q > 11.4:
            p.text(960, 640, "3 triệu", 62)
            p.tick(960, 790, 56)
        if q > 12:
            for i in range(3):
                man(p, 1380 + i * 150, 450, KHACH[i], .62, i == 1, 1)
        if q > 12.4:
            p.tick(1530, 790, 56)
    else:
        trang(p, 1560, 310, 84)
        p.box(420, 640, 1080, 210, mix(BLUE, WHITE, .5), 40, INK, 6)
        p.box(380, 480, 50, 420, mix(WOOD, INK, .3), 10, INK, 5)
        p.box(450, 580, 260, 110, WHITE, 40, INK, 5)
        p.disc(600, 560, 84, SKIN, INK, 6)
        p.d.pieslice([w * S for w in (516, 474, 684, 630)], 180, 360, INK)
        for i in (-1, 1):
            p.line([(600 + i * 30 - 13, 574), (600 + i * 30 + 13, 574)], INK, 6)
        p.line([(582, 606), (600, 614), (618, 606)], INK, 5)
        for i in range(3):
            g = (p.t * .35 + i / 3) % 1
            p.text(720 + 170 * g, 480 - 190 * g, "z", 40 + int(50 * g), mix(INK, PAPER, g * .7), count=False)


def doan(p, x, t, front=True):
    """Cả họ: trẻ con chạy trước, người lớn ôm bánh theo sau, bà cụ đi giữa."""
    step = lambda i: 7 * math.sin(t * 7 + i)
    man(p, x - 640, 520 + step(1), KHACH[0], .85, False, 1, 1)
    man(p, x - 420, 520 + step(2), KHACH[1], .85, True, 1, 1)
    banh_kem(p, x - 400, 700 + step(2), 1.1)
    ba_cu(p, x - 180, 540 + step(3) * .4, .95, 1, 1)
    nguoi(p, "vo", x + 60, 510 + step(4), .9, 1, 1)
    nguoi(p, "thinh", x + 310, 490 + step(5), 1.0, 1, 1)


def scene_family_arrives(p, v, u, L):
    q, run = p.q, L.app
    k = p.stage(1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 15, 18, 20)
    if k == 0:
        nang(p, 1650, 300, 64)
        lich(p, 330, 278, "Chủ nhật", .58, hot=True)
        kitchen(p, 1700, 620, .8, False)
        doan(p, go(-150, 1120, A(p, .15, .75)), p.t)
    elif k == 1:
        for i in range(3):
            g = (p.t * .22 + i * .33) % 1
            man(p, go(900, 1800, g), 700 - 40 * abs(math.sin(p.t * 6 + i)), KHACH[i + 2], .55, i == 1, 1, 1)
        for i in range(2):
            man(p, 330 + i * 330, 480 + 6 * math.sin(p.t * 5 + i), KHACH[i], 1.05, i == 1, 1, 1)
            if i == 1:
                banh_kem(p, 680, 700, 1.5)
    elif k == 2:
        for i, x in enumerate((330, 600, 1330, 1600)):
            man(p, x, 560, KHACH[i], .8, i % 2 == 1, 1, 1 if x < 960 else -1)
        ba_cu(p, 960, 430 + 5 * math.sin(p.t * 4), 1.5, 1)
    elif k == 3:
        look = math.sin(p.t * 1.6)
        for i in range(4):
            ban_nho(p, 250 + i * 190 + (i > 1) * 730, 700 + i % 2 * 90, 160, "phở" if i % 2 else None)
        nguoi(p, "thinh", 960, 440, 1.35, 0 if q < 3.6 else -1, look)
    elif k == 4:
        nguoi(p, "thinh", 420, 480, 1.2, 0, 1)
        nguoi(p, "chi", 1400, 480, 1.2, -1, -1)
        g = (p.t * .9) % 1
        p.box(1130, 690, 220, 240, WHITE, 10, INK, 5)
        for i in range(4):
            p.line([(1160, 735 + i * 44), (1290 + i * 23 % 40, 735 + i * 44)], FADE, 8)
        p.poly([(1130, 690), (1130 + 220 * math.cos(math.pi * g), 690 - 60 * math.sin(math.pi * g)),
                (1130 + 220 * math.cos(math.pi * g), 930 - 60 * math.sin(math.pi * g)), (1130, 930)], mix(PAPER, WHITE, .5))
        if q > 4.6:
            noi(p, 1030, 270, 440, 130, 1300, 400)
            p.text(1030, 266, "tiệc nào chú?", 64)
    elif k == 5:
        nguoi(p, "thinh", 420, 480, 1.2, -1 if q < 6 else 0, 1)
        nguoi(p, "chi", 1540, 480, 1.2, -1, -1)
        f, g = A(p, 6.15), A(p, 7.05)
        if f:
            x, y, s = go(500, 980, f), go(760, 560, f), go(.4, 1.15, f) + .28 * g
            p.box(x - 105 * s, y - 190 * s, 210 * s, 380 * s, INK, 34 * s)
            p.box(x - 90 * s, y - 160 * s, 180 * s, 316 * s, mix(GREEN, WHITE, .74), 16 * s)
            p.tick(x, y - 40 * s, round(52 * s))
            if q > 7.15:
                p.text(x, y + 84 * s, "đã nhận", 54, GREEN)
    elif k == 6:
        nguoi(p, "thinh", 1240, 450, 1.3, -1, -1)
        ba_cu(p, 640, 500, 1.2, 0, 1)
        if q > 8.3:
            noi(p, 700, 275, 420, 130, 650, 385)
            p.text(700, 271, "lộn quán hả?", 62)
    elif k == 7:
        f = clamp((q - 9.05) / .8)
        for i, who in enumerate(("son", "khoa", "chi", "ban")):
            nguoi(p, who, 330 + i * 420, 430 + 8 * math.sin(p.t * 8 + i), .95, 0, 1 if i < 2 else -1)
            p.box(go(130 + i * 470, 300 + i * 332, ease(f)), 740, 326, 40, WOOD, 6, INK, 6)
            for j in (30, 270):
                p.box(go(130 + i * 470, 300 + i * 332, ease(f)) + j, 780, 24, 130, mix(WOOD, INK, .35), 4, INK, 4)
    elif k == 8:
        nguoi(p, "ban", 620, 440, 1.25, -1, 1)
        lap(p, 620, 830, 1.05)
        f = A(p, 10.3)
        if f:
            lich(p, 1360, go(430, 560, f), "thứ Hai", 1.2)
    elif k == 9:
        t = interp(q, (11.05, -.01), (11.6, run.end))
        may20(p, lambda n: run.state(n, t))
        if q > 11.6:
            p.text(960, 925, 20, 100, GREEN)
    elif k == 10:
        up = 20 * A(p, 12.05, .5)
        hot = 11 if q > 14.08 else None
        so20(p, 960 if q < 14.08 else 760, 220, run.read, up, 1.18, [n for i, n in enumerate(TIEC) if q > 13.15 + i * .2], hot, 620)
        if q > 12.6 and q < 13.08:
            p.text(1580, 560, 17, 190, GREEN)
        if q > 13.6 and q < 14.08:
            p.text(1580, 560, 3, 190, RED)
        if q > 14.08:
            nguoi(p, "thinh", 1480, 470, 1.3, -1, -1)
    elif k == 11:
        sau = q > 17
        for x, r, name in ((480, L.old, "trước"), (1440, L.app, "sau")):
            p.text(x, 215, name, 58, INK if name == "trước" or sau else FADE)
            if name == "trước" and q > 16 or sau:
                so20(p, x + 170, 290, r.read, 20, .78, False, None, 520)
                p.text(x + 170, 860, 17, 100, INK)
            for i, n in enumerate(TIEC):
                st = r.said[n][1]
                y = 385 + i * 185
                if name == "sau" and not sau:
                    st = None
                s = .43
                gone = A(p, 17.45, .3)
                c = mix(WHITE, {"ok": GREEN, "fail": RED}.get(st, WHITE), .3 if st else 0)
                p.box(x - 270 - 105 * s, y - 190 * s, 210 * s, 380 * s, INK if st else FADE, 14)
                p.box(x - 270 - 90 * s, y - 160 * s, 180 * s, 316 * s, c, 7)
                if st:
                    so_do(p, x - 270, y - 26, .36)
                    p.tick(x - 270, y + 34, 22, st == "ok")
        if q < 16:
            nguoi(p, "ban", 800, 480, 1.1, -1, -1)
    elif k == 12:
        one = q < 19.05
        for x, st, on in ((520, False, True), (1400, True, not one)):
            if not on:
                continue
            if st:
                nguoi(p, "thinh", x - 60, 480, 1.2, 1, 1)
            else:
                man(p, x - 60, 480, HANH, 1.2, True, -1, 1)
            y, s = 520, .95
            p.box(x + 200 - 105 * s, y - 190 * s, 210 * s, 380 * s, INK, 34 * s)
            p.box(x + 200 - 90 * s, y - 160 * s, 180 * s, 316 * s, mix(GREEN if st else RED, WHITE, .74), 16 * s)
            p.tick(x + 200, y, 48, st)
            if not st and q > 18.4:
                for i in range(3):
                    g = (p.t * .8 + i / 3) % 1
                    p.d.arc([w * S for w in (x + 200 - 130 - 60 * g, y - 130 - 60 * g, x + 200 + 130 + 60 * g, y + 130 + 60 * g)], -35, 35, mix(GREEN, PAPER, g), 9 * S)
                p.tick(x - 60, 890, 40)
            if st and q > 19.4:
                p.tick(x - 60, 890, 40, False)
    else:
        nguoi(p, "ban", 560, 480, 1.35, -1, 1)
        if q < 21:
            f = A(p, 20.2, .5)
            cua(p, 1320, 580, go(3, 1.05, f), APP, None)
        else:
            hoi(p, 1320, 560, 330)


DX, KX, SY = 640, 1180, 560  # Cửa ứng dụng, cửa Kafka, độ cao của khe.


def hai_cua(p, app=1.05, kafka=1.05, names=True, shake=0.0, glow=None):
    cua(p, DX, SY, app, APP, "ứng dụng" if names else None, 560, 0, glow if shake == 0 else None)
    cua(p, KX, SY, kafka, BLUE, "Kafka" if names else None, 560, shake)


def so_nho(p, n, x=1640, y=330, w=300, missing=0):
    """Cuốn sổ sau hai cánh cửa: n vạch xanh."""
    p.box(x - w / 2 + 8, y + 10, w, 470, mix(PAPER, INK, .25), 14)
    p.box(x - w / 2, y, w, 470, WHITE, 14, INK, 6)
    for i in range(n):
        p.box(x - w / 2 + 28 + i // 10 * (w / 2 - 8), y + 28 + i % 10 * 42, w / 2 - 48, 26, mix(GREEN, WHITE, .3), 7)


def may_khach(p, x, y, s, st, plan=True):
    p.box(x - 105 * s, y - 190 * s, 210 * s, 380 * s, INK, 34 * s)
    p.box(x - 90 * s, y - 160 * s, 180 * s, 316 * s, WHITE if st is None else mix({"ok": GREEN, "fail": RED}[st], WHITE, .74), 16 * s)
    if plan:
        so_do(p, x, y - 66 * s, .82 * s)
    if st:
        p.tick(x, y + 72 * s, round(46 * s), st == "ok")
    else:
        for i in range(3):
            p.disc(x + (i - 1) * 40 * s, y + (72 + 10 * math.sin(p.t * 6 - i)) * s, 11 * s, FADE)


def nhat_ky(p, L, roll, reds):
    """Log của ứng dụng: ba dòng đỏ là ba đơn bị Kafka từ chối."""
    p.box(640, 230, 1100, 690, DARK, 20, INK, 7)
    for i in range(12):
        y, a = 275 + i * 55, L.bars[(i + roll) % 120]
        if i in reds:
            p.box(664, y - 25, 1052, 50, mix(RED, WHITE, .1), 8)
            thu(p, 740, y, .1, False, .5)
            p.d.rectangle([w * S for w in (820, y - 7, 820 + a[0] * 1.6, y + 7)], WHITE)
        else:
            p.d.rectangle([w * S for w in (690, y - 7, 690 + a[0] * 1.6, y + 7)], mix(FADE, DARK, .68 if reds else .3))


def scene_two_doors(p, v, u, L):
    q = p.q
    k = p.stage(3, 5, 6, 10, 12, 13, 14, 15)
    if k == 0:
        so_nho(p, min(17, int(p.t * 1.2)) if q < 2 else 12)
        if q > .3:
            cua(p, KX, SY, 1.05, BLUE, "Kafka" if q > 1.5 else None, 560)
            cua(p, DX, SY, 1.05, APP, "ứng dụng" if q > 1.08 else None, 560)
        if q < 2.35:
            for i in range(3):
                g = (p.t * .22 + i / 3) % 1
                thu(p, go(130, 1500, g), SY, .1, False)
        else:
            f = A(p, 2.45)
            thu(p, go(130, 478, f) + (4 * math.sin(p.t * 40) if f == 1 and q < 2.9 else 0), SY, 1.5)
    elif k == 1:
        hai_cua(p)
        so_nho(p, 4)
        man(p, 170, 380, HANH, .8, True, -1 if q > 4.6 else 0, 1)
        f = A(p, 3.4, .35)
        thu(p, go(200, 478, f) + (4 * math.sin(p.t * 40) if .97 < f and q < 4 else 0), SY, 1.5)
        st = "fail" if q > 4.55 else None
        may_khach(p, 170, 800, .55, st)
        if 4.1 < q < 4.6:
            g = ease((q - 4.1) / .45)
            p.tick(go(640, 190, g), go(SY + 90, 800, g), 30, False)
        if q > 4.1:
            p.box(DX - 72, SY - 291, 144, 582, None, 20, AMBER, 9)
    elif k == 2:
        f = A(p, 5.25, .45)
        hai_cua(p, go(1.05, 3.0, f), 1.05, True, 0, GREEN)
        so_nho(p, 4)
        for i in (-1, 1):
            y = SY + i * (go(1.05, 3, f) * 30 + 70)
            p.line([(DX, y), (DX, y + i * 60)], WHITE, 9)
            p.poly([(DX, y + i * 84), (DX - 22, y + i * 52), (DX + 22, y + i * 52)], WHITE)
    elif k == 3:  # Đúng thứ tự của lượt chạy: trả lời khách trước, Kafka từ chối tới sau.
        thinh_x = 170
        f = interp(q, (6.1, 0), (6.45, .45), (6.85, 1))
        stuck = f == 1
        hai_cua(p, 3.0, 1.05, True, 0)
        so_nho(p, 4)
        thu(p, go(200, KX - 162, ease(f)) + (4 * math.sin(p.t * 40) if stuck and q < 7 else 0), SY, 1.5, True, 1.0, WHITE if q < 8.3 else mix(RED, WHITE, .7))
        nguoi(p, "thinh", thinh_x, 380, .8, 1 if q > 7.5 else 0, 1)
        g = ease((q - 7.2) / .35)
        may_khach(p, thinh_x, 800, .55, "ok" if g >= 1 else None)
        if 0 < g < 1:
            p.tick(go(DX, thinh_x, g), go(SY + 180, 830, g), 32)
        h = ease((q - 8.2) / .45)
        if 0 < h:
            x = go(KX - 60, DX + 100, h)
            p.box(x - 60, 740, 120, 82, WHITE, 10, RED, 6)
            p.tick(x, 781, 26, False)
        if q > 9.1:
            p.text(410, 930, "đã nhận", 60, GREEN)
            p.box(60, 640, 220, 330, None, 24, GREEN, 8)
    elif k == 4:
        dat_mon(p, 330, 480, 1.1, 0)
        nhat_ky(p, L, int(p.t * 3) if q < 11 else 0, [r for n, r in enumerate((2, 6, 10)) if q > 11.05 + n * .15])
        if q > 11.6:
            lich(p, 330, 800, "thứ Hai", .55)
    elif k == 5:
        nguoi(p, "thinh", 620, 470, 1.35, 1, -1)
        may_khach(p, 330, 560, .8, "ok")
        p.box(1150, 300, 520, 520, DARK, 20, INK, 7)
        for i in range(8):
            red = i in (1, 4, 6)
            p.line([(1200, 355 + i * 58), (1420 + i * 67 % 190, 355 + i * 58)], RED if red else FADE, 12)
    elif k == 6:
        nguoi(p, "ban", 1000, 460, 1.35, 1, -1)
        nguoi(p, "chi", 520, 460, 1.25, 1, 1)
        for i in range(4):
            g = (p.t * .5 + i / 4) % 1
            p.tick(830 + i * 110, 320 - 70 * g, round(10 + 16 * math.sin(math.pi * g)))
        p.box(1430, 420, 340, 380, DARK, 20, INK, 7)
        for i in range(5):
            p.line([(1470, 480 + i * 64), (1590 + i * 47 % 120, 480 + i * 64)], RED if i % 2 else FADE, 12)
    elif k == 7:  # Lỗi dời chỗ: từ màn hình khách sang chỗ tối.
        f = A(p, 14.3, .35)
        nhat_ky(p, L, 0, [2] if f == 1 else [])
        may_khach(p, 330, 560, 1.25, "ok" if f > 0 else "fail")
        if 0 < f < 1:
            p.tick(go(330, 740, f), go(650, 385, f) - 160 * math.sin(math.pi * f), round(go(57, 24, f)), False)
    else:
        f = A(p, 15.2, .35)
        cua(p, 420, SY, go(1.05, 3, f), APP, None, 560, 0, GREEN)
        for i in range(3):
            g = A(p, 15.5 + i * .13, .15)
            if g:
                c = mix(BLUE, PAPER, .25 + i * .22)
                cua(p, 800 + i * 330, SY, 1.05, c, None, 560)
                p.text(800 + i * 330, 890, "?", 90, RED)


def scene_own_number(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 4, 5, 7, 8, 11, 12, 13, 14)
    if k == 0:
        nguoi(p, "ban", 520, 480, 1.25, 0, 1)
        cua(p, 1180, SY, 1.05, BLUE, "Kafka", 580)
        lens(p, 1180 + 60 * math.sin(p.t * 2), SY, 130)
    elif k == 1:
        may_chu(p, 480, 560, 1.15, -1)
        noi(p, 1150, 440, 520, 250, 730, 540)
        p.text(1150, 436, "lớn quá", 100, RED)
        if q > 1.45:
            hoi(p, 1560, 430, 170)
        if q > 1.75:
            lens(p, 1500, 760, 80)
    elif k == 2:
        nguoi(p, "ban", 330, 480, 1.15, 0, 1)
        ong_broker(p, 1530, 480, 1.15, 1 if q > 3 else 0, -1)
        coi_may(p, 1240 if q < 3 else 1240, 640, .8)
        if q > 2.5 and q < 3:
            p.text(1240, 910, "broker", 60, BLUE)
        f = A(p, 3.15)
        if f:
            giay(p, 800, go(1200, 560, f), 460, 540, rows=3)
            if q > 3.45:
                p.text(800, 610, "> 4 triệu", 88, GREEN)
    elif k == 3:
        cua(p, 1180, SY, 4.19, mix(BLUE, WHITE, .4), None, 640)
        thu(p, go(300, 760, A(p, 4.1, .4)), SY, 1.5, True, 1.0)
        p.text(560, 720, "1,5 triệu", 64)
        p.text(1290, SY, "> 4 triệu", 72, GREEN, "lm")
    elif k == 4:
        nguoi(p, "ban", 300, 480, 1.1, -1 if q > 6 else 1, 1)
        giay(p, 820, 560, 340, 440, rows=3)
        p.text(820, 600, "> 4 triệu", 60, GREEN)
        if q > 6.4:
            p.text(1130, 560, "≠", 150, RED)
            may_chu(p, 1510, 540, 1.1, 0)
            hoi(p, 1510, 830, 110)
    elif k == 5:
        nguoi(p, "ban", 400, 480, 1.2, 0, 1)
        may_chu(p, 1420, 560, 1.2, 0)
        if q > 7.2:
            noi(p, 760, 285, 460, 130, 500, 420)
            p.text(760, 281, "tối đa bao nhiêu?", 52)
        if q > 7.45:
            f = A(p, 7.45)
            book(p, 960, go(1100, 700, f), 0, 1.15, False)
    elif k == 6:  # Xấp giấy lần này dán bên phía Kafka.
        may_chu(p, 420, 560, 1.1, 1)
        low, top = A(p, 10.08), A(p, 8.15)
        if low:
            to(p, 1130 + 60 * (1 - low), 700, None, TO_FILE, 1.75, w=300)
            p.text(1130, 815, "> 4 triệu", 66)
            p.text(1130, 925, "mức chung", 56, "#A06A1C")
        if top:
            y = go(200, 460, top)
            to(p, 1300, y, None, mix(BLUE, WHITE, .68), 1.75, w=300)
            p.text(1300, y, "1 triệu", 100, RED)
        if q > 9.1:
            p.text(1300, 214, "mức riêng", 56, BLUE)
            p.box(1027, 275, 546, 370, None, 14, GREEN, 9)
    elif k == 7:
        n = 1 + int(2.9 * A(p, 11.1, .5))
        xap(p, 640, 700, [(None, TO_FILE, None), (None, TO_MAY, None), (None, TO_CODE, None)], .72, {}, 2)
        xap(p, 1340, 690, [(None, TO_FILE, None), (None, mix(BLUE, WHITE, .68), None)], .85, {}, 1)
        may_chu(p, 1700, 300, .42, 1) if n > 1 else None
        dat_mon(p, 300, 330, .6, 1)
    elif k == 8:
        f, g = A(p, 12.2, .4), A(p, 12.55, .35)
        cua(p, 1380, SY, go(1.05, 4.19, g), BLUE, "Kafka", 640, 0, GREEN if g else None)
        to(p, 640, 660, None, TO_FILE, 1.7, w=300)
        p.text(640, 660, "> 4 triệu", 72, GREEN if f == 1 else INK)
        if f < 1:
            to(p, go(730, 200, f), go(480, 1000, f * f), None, mix(BLUE, WHITE, .68), 1.6, w=300)
            p.text(go(730, 200, f), go(480, 1000, f * f), "1 triệu", 88, RED)
    elif k == 9:
        t = interp(q, (13.05, -.01), (13.6, L.both.end))
        got = sum(L.both.state(n, t) == "ok" for n in range(1, 21))
        hai_cua(p, 3.0, 4.19, False)
        g = (p.t * 1.1) % 1
        big = int(p.t * 1.1) % 3 == 0
        if got < 20:
            thu(p, go(330, 1560, g), SY, 1.5 if big else .1, big)
        so_nho(p, got)
        may_khach(p, 170, 560, .8, "ok" if got else None, False)
        p.text(170, 800, got, 100, GREEN)
        if q > 13.6:
            p.text(1640, 890, got, 100, GREEN)
    else:  # Chỉ nới cửa sau: 3 máy lại đỏ.
        if q < 15:
            hai_cua(p, 1.05, 3.0)
            so_nho(p, 17)
            f = A(p, 14.4, .35)
            thu(p, go(150, 478, f) + (4 * math.sin(p.t * 40) if f == 1 and q < 14.95 else 0), SY, 1.5)
        else:
            may20(p, lambda n: L.topic.said[n][1], dim=TIEC)
            p.text(960, 925, 3, 100, RED)
    if k == 9 and q > 13.7:
        p.tick(1810, 890, 36)


def tiec(p, q, seat=True):
    """Bàn tiệc kê theo sơ đồ: bà ngồi góc khuất gió."""
    p.box(1640, 250, 40, 620, mix(WOOD, INK, .3), 8, INK, 5)
    for i in range(3):
        g = 12 * math.sin(p.t * 3 + i)
        p.line([(1860 - 32 * j + g, 420 + i * 110 + (12 if j % 2 else -12)) for j in range(5)], BLUE, 9)


def scene_wait_then_tell(p, v, u, L):
    q, run = p.q, L.waited
    k = p.stage(1, 2, 3, 4, 5, 8, 9, 10, 11, 13, 14, 15, 16)
    if k == 0:
        hai_cua(p, 3.0, 4.19)
        so_nho(p, 20)
        thu(p, go(130, 1500, (p.t * .35) % 1), SY, 1.5)
    elif k == 1:
        hai_cua(p, 3.0, 4.19)
        so_nho(p, 20)
        f = A(p, 1.3, .5)
        g = 5 * math.sin(p.t * 40) if f == 1 else 0
        thu(p, go(-60, 470, f) + g, SY, 5.2, True)
    elif k == 2:
        may_khach(p, 330, 560, 1.15, "ok")
        doan(p, go(500, 1500, clamp((q - 2.3) / .7)), p.t) if q > 2.35 else thu(p, 960, 560, 5.2, True)
    elif k == 3:
        dat_mon(p, 1180, 580, 1.5, 0)
        noi(p, 640, 420, 440, 170, 950, 520)
        p.text(640, 416, "đã nhận", 90, GREEN)
        g = (p.t * .6) % 1
        p.disc(1560, 500, 80, WHITE, INK, 7)
        a = p.t * 5
        p.line([(1560, 500), (1560 + 52 * math.cos(a), 500 + 52 * math.sin(a))], RED, 8)
    elif k == 4:  # Gửi, đợi, rồi mới nói.
        back = A(p, 4.08, .14)
        hai_cua(p, 3.0, go(4.19, 1.05, back))
        so_nho(p, 0)
        c = clamp((q - 4.4) / .55)
        g = c * 2 % 1
        big = c * 2 >= 1
        if q > 4.4 and c < 1:
            go_ = clamp(g / .35)
            wait = .35 <= g < .7
            if not big or go_ < 1 or wait:
                x = go(300, (KX - 162) if big else 1500, ease(go_))
                if go_ < 1 or big:
                    thu(p, x, SY, 1.5 if big else .1, big)
            h = clamp((g - .45) / .25)
            if 0 < h < 1:
                p.tick(go(KX, DX, h), 780, 32, not big)
        done = c >= 1 or (big and g > .72)
        st = "fail" if done else "ok" if (.72 < g < 1 and not big) else None
        may_khach(p, 170, 560, .85, st if q > 4.4 else None, big)
        if back == 1 and q < 4.4:
            p.box(KX - 74, SY - 291, 148, 582, None, 20, AMBER, 9)
    elif k == 5:
        t = interp(q, (5.05, -.01), (5.7, run.end))

        def state(n):
            return (None if q < 6.1 + TIEC.index(n) * .12 else "fail") if n in TIEC else run.state(n, t)
        if q < 7.05:
            may20(p, state, 360, 250, .52, x0=150, dx=112)
            so20(p, 1560, 240, {i for i in run.read if run.state(i, t) == "ok"}, 20, .98, False, None, 520)
            n = sum(run.state(i, t) == "ok" for i in range(1, 21) if i not in TIEC)
            p.text(600, 900, n, 110, GREEN) if n else None
            if q > 5.8:
                p.text(1560, 900, 17, 110, GREEN)
            if q > 6.5:
                p.text(860, 900, 3, 110, RED)
        else:  # Màn hình và cuốn sổ cùng nói một câu.
            may_khach(p, 480, 660, 1.1, "fail")
            book(p, 1440, 680, 0, 1.7)
            for x, at in ((480, 7.35), (1440, 7.6)):
                if q > at:
                    noi(p, x, 300, 300, 130, x, 440)
                    p.text(x, 296, "chưa có", 66, RED)
            if q > 7.75:
                p.text(960, 640, "=", 170, GREEN)
    elif k == 6:
        may_khach(p, 960, 540, 1.35, None)
        p.disc(1400, 480, 110, WHITE, INK, 8)
        a = p.t * 2 - 1.57
        p.line([(1400, 480), (1400 + 76 * math.cos(a), 480 + 76 * math.sin(a))], RED, 9)
        man(p, 480, 470, KHACH[2], 1.15, False, 0, 1)
    elif k == 7:
        nguoi(p, "chi", 560, 450 + 10 * max(0, math.sin(p.t * 5)) * (q < 9.4), 1.4, 1, 1)
        may_khach(p, 1080, 560, 1.05, "fail")
        if q > 9.3:
            p.tick(1080, 830, 42)
        if q > 9.5:
            may_khach(p, 1480, 560, 1.05, "ok")
        if q > 9.7:
            p.line([(1360, 760), (1600, 360)], RED, 18)
    elif k == 8:
        nguoi(p, "chi", 420, 460, 1.25, 1 if q > 10.6 else 0, 1)
        p.box(560, 470, 56, 130, INK, 14)
        for i in range(2):
            y = 350 + i * 330
            f = q > 10.15 + i * .2
            if f:
                for j in range(3):
                    g = (p.t * .8 + j / 3) % 1
                    p.disc(go(660, 1120, g), go(530, y + 60, g), 11, GREEN)
            man(p, 1290, y, KHACH[3] if i == 0 else KHACH[0], .85, i == 0, 1 if f else 0, -1)
            if q > 10.6:
                p.tick(1500, y + 60, 42)
    elif k == 9:
        if q < 12:
            f = A(p, 11.1, .5)
            so_do_lon(p, 420, 560, .72, 1, 1, 1)
            p.arrow(790, 900, 560)
            for i in range(6):
                g = clamp(f * 7 - i)
                if g:
                    x, y = 1070 + i % 3 * 290, 430 + i // 3 * 300
                    p.disc(x, go(y - 260, y, ease(g)), 100, WOOD, INK, 6)
                    for j in range(5):
                        a = j * math.pi * .4 + i
                        if g == 1:
                            p.disc(x + 132 * math.cos(a), y + 132 * math.sin(a), 22, mix(WOOD, INK, .25), INK, 4)
        else:
            tiec(p, q)
            man(p, 1340, 470, KHACH[0], 1.0, False, 1, -1)
            nguoi(p, "vo", 1040, 470, 1.0, 1, -1)
            ba_cu(p, 480, go(380, 470, A(p, 12.1)), 1.25, 1, 1)
            p.box(260, 740, 1300, 46, WOOD, 14, INK, 6)
            banh_kem(p, 770, 690, 1.5)
            for x in (480, 1040, 1340):
                mon(p, x, 704, .75, "phở")
    elif k == 10:
        nguoi(p, "ban", 520, 470, 1.2, -1 if q < 13.6 else 0, 1)
        nguoi(p, "thinh", 1360, 470, 1.2, 1, -1)
        p.box(260, 780, 1400, 46, WOOD, 14, INK, 6)
        mon(p, 520, 744, .9, "cơm tấm")
        mon(p, 1360, 744, .9, "cơm tấm")
        f = A(p, 13.4, .35)
        x, y = go(1240, 545, f), go(690, 700, f) - 130 * math.sin(math.pi * f)
        p.d.pieslice([w * S for w in (x - 46, y - 34, x + 46, y + 44)], 180, 360, "#D9963F", INK, 5 * S)
        p.box(x + 34, y - 10, 46, 14, WHITE, 6, INK, 3)
        if f < 1:
            for i in (-8, 8):
                p.line([(x + 20, y - 10 + i), (x + 210, y - 80 + i * 2)], mix(WOOD, INK, .35), 7)
    elif k == 11:
        nguoi(p, "thinh", 520, 470, 1.3, 1, 1)
        may_khach(p, 1000, 560, 1.0, "ok", False)
        if q > 14.4:
            p.arrow(1160, 1300, 560)
            p.box(1340, 500, 260, 60, INK, 28)
            p.box(1370, 552, 200, 90, NIGHT, 20, INK, 6)
            for i in range(3):
                g = (p.t * .8 + i / 3) % 1
                p.d.arc([w * S for w in (1470 - 70 - 90 * g, 470 - 70 - 90 * g, 1470 + 70 + 90 * g, 470 + 70 + 90 * g)], 225, 315, mix(GREEN, PAPER, g), 9 * S)
    elif k == 12:
        nguoi(p, "ban", 960, 450, 1.5, -1, 0)
    else:
        r = 150 + 8 * math.sin(p.t * 3)
        p.tick(700, 540, round(r))
        p.arrow(920, 1060, 540, False)
        p.box(1160, 470, 340, 74, INK, 34)
        p.box(1200, 534, 260, 120, NIGHT, 24, INK, 6)
        if q > 16.5:
            p.line([(1170, 690), (1490, 430)], RED, 20)


def scene_unwritten_line(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 3, 4, 5, 6, 8, 9, 11, 14, 15, 16, 17, 19, 20)
    auto = L.row["enable.auto.commit"]

    def hai_nguoi(kx=1330, km=0, bm=0, table=True):
        nguoi(p, "ban", 700, 470, 1.15, bm, 1)
        nguoi(p, "khoa", kx, 470, 1.15, km, -1)
        if table:
            p.box(420, 780, 1160, 42, WOOD, 12, INK, 6)
            lap(p, 700, 690, .8)
    if k == 0:
        trang(p, 1650, 300)
        kitchen(p, 250, 520, .7, False, False)
        hai_nguoi(go(1900, 1330, A(p, .25, .5)), 1)
    elif k == 1:
        hai_nguoi()
        if q > 1.25:
            may_nghi(p, 1010, 320, 260, 190, 1230, 420)
            khoa(p, 1010, 288, .36, 1)
    elif k == 2:
        hai_nguoi(1330, 0, 1)
        if q > 2.4:
            hoi(p, 960, 330, 130)
    elif k == 3:
        nguoi(p, "ban", 480, 470, 1.2, 1, 1)
        giay(p, 1230, 570, 440, 560, rows=3)
        p.text(1230, 640, "10", 180, GREEN)
        if q > 3.55:
            p.tick(1500, 340, 46)
    elif k == 4:
        kitchen(p, 330, 560, .9, True)
        row = L.row["max.poll.records"]
        ds(p, L, 640, 230, 1080, 680, go(row - 20, row, ease((q - 4.1) / .4)), "max.poll.records", 500 if q > 4.6 else None, RED, 0, row if q > 4.5 else None, size=66)
    elif k == 5:
        nguoi(p, "ban", 330, 480, 1.1, 0, 1)
        for i, (at, y) in enumerate(((5.2, 390), (5.5, 730))):
            f = A(p, at, .12)
            if f:
                p.arrow(520, go(560, 1010, f), y, True)
                if i == 0:
                    dat_mon(p, 1230, y, .95, 1)
                else:
                    may_chu(p, 1230, y + 10, .72, 1)
            if q > at + .2:
                p.tick(1520, y, 50)
    elif k == 6:
        nguoi(p, "khoa", 350, 480, 1.15, 0 if q < 7.2 else 1, 1)
        ds(p, L, 700, 220, 1000, 710, interp(q, (6, 0), (7.95, 112)))
        if q > 7.3:
            hoi(p, 520, 300, 130)
    elif k == 7:
        for i, (name, at) in enumerate((("địa chỉ", 8.4), ("tên nhóm", 8.6), ("từ đầu", 8.78))):
            f = A(p, 8.1 + i * .09, .12)
            if f:
                y = go(300, 560, f)
                to(p, 440 + i * 520, y, None, TO_FILE, 1.7, w=250)
                if q > at:
                    p.text(440 + i * 520, y, name, 72)
    elif k == 8:  # Ba tờ giấy cạnh cả danh sách 120 dòng.
        for i in range(3):
            to(p, 330, 340 + i * 220, None, TO_FILE, .85)
        n = 120 * A(p, 9.1, .6)
        mine = [L.row[x] for x in ("bootstrap.servers", "group.id", "auto.offset.reset")]
        for i in range(int(n)):
            x, y = 600 + i // 30 * 235, 230 + i % 30 * 23
            c = AMBER if i in mine else mix(NIGHT, PAPER, .35 + .35 * ease((q - 10) / .4))
            p.d.rectangle([w * S for w in (x, y, x + 60 + L.bars[i][0] * .45, y + 13)], c)
        if q > 9.6:
            p.text(1700, 560, 120, 130, RED if q < 10 else FADE)
    elif k == 9:
        pos = go(auto + 26, auto, ease((q - 11.05) / .35))
        ds(p, L, 420, 210, 1080, 420, pos, "enable.auto.commit" if q > 11.45 else None, None, AMBER, 0, auto if q > 11.4 else None, size=66)
        if q > 12.05:
            thu_vien(p, 540, 810, .78)
            cong_tac(p, 800, 800, True)
            p.text(800, 900, "bật", 56, GREEN)
        if q > 13.05:
            f = A(p, 13.05)
            p.arrow(900, 1010, 800)
            spring(p, 1220, 790, .72, 0, "Spring")
            cong_tac(p, 1480, 800, q < 13.35)
            if q > 13.35:
                p.text(1480, 900, "tắt", 56, RED)
        if q > 13.6:
            ghost(p, 1680, 420, 70)
    elif k == 10:
        x, y, w = 560, 250, 560
        p.box(x + 10, y + 14, w, 640, mix(PAPER, INK, .25), 18)
        p.box(x, y, w, 640, WHITE, 18, INK, 6)
        for i in range(10):
            p.line([(x + 50, y + 50 + i * 60), (x + 330 + i * 57 % 130, y + 50 + i * 60)], FADE, 11)
        f = interp(q, (14.2, 0), (14.9, 1))
        cy = y + 80 + 360 * (.5 - .5 * math.cos(p.t * 1.5))
        p.poly([(x + w - 30, cy - 24), (x + w + 130, cy - 24), (x + w + 130, cy + 24), (x + w - 30, cy + 24), (x + w - 8, cy)], BEP)
        ghost(p, 1420, 560, 100)
        hoi(p, 1420, 560, 130)
    elif k == 11:
        off = q > 15.8
        done = min(5, int(5 * clamp((q - 15.35) / .3)))
        if off:
            p.box(60, 180, 1800, 850, mix(NIGHT, INK, .55), 40)
        nguoi(p, "khoa", 960, 400, 1.15, 0, 0)
        if not off:
            chao(p, 1010, 690, 1.05)
            if q > 15.4:
                p.steam(1010, 660, p.t * .6)
        mat_me(p, 960, 850, 10, 1.15, done)
        if q > 15.62:
            x = 960 + (5 - 4.5) * 104 * 1.15
            p.box(x - 60, 804, 120, 92, None, 12, AMBER, 8)
        if off:
            z = [(300, 300), (230, 460), (300, 460), (240, 620), (400, 420), (320, 420), (380, 300)]
            p.poly(z, AMBER)
    elif k == 12:
        nguoi(p, "khoa", 960, 400, 1.15, 0, 1 if math.sin(p.t * 2) > 0 else -1)
        mat_me(p, 960, 850, 10, 1.15)
        i = (p.t * 1.6) % 10
        x = 960 + (int(i) - 4.5) * 104 * 1.15
        p.poly([(x, 775), (x - 26, 730), (x + 26, 730)], RED)
        hoi(p, 1250, 380, 160)
    elif k == 13:
        nguoi(p, "ban", 700, 470, 1.3, 0 if q < 18 else -1, 1 if q < 18 else 0)
        nguoi(p, "khoa", 1330, 490, 1.15, 0, -1)
        if q < 17.6:
            r = 12 + 5 * math.sin(p.t * 7)
            p.disc(700, 470 + 62, r, "#7A2E2A", INK, 4)
        if q > 18:
            hoi(p, 960, 330, 130)
        elif q > 17.5:
            for i in range(3):
                p.disc(920 + i * 44, 400, 12, FADE)
    elif k == 14:
        khoa(p, 660, 420, 1.35, A(p, 19.3, .3), 0)
        kitchen(p, 1290, 520, 1.0, True)
        if q > 19.6:
            p.text(960, 900, "Hướng dẫn ở phần mô tả", 72, BLUE)
    else:
        on = q < 20.6
        if not on:
            p.box(60, 180, 1800, 850, mix(NIGHT, INK, .55), 40)
        kitchen(p, 760, 580, 1.35, on, on)
        p.box(1280, 420, 170, 260, WHITE, 24, INK, 7)
        y = go(470, 590, A(p, 20.5, .15))
        p.box(1310, 450, 110, 200, mix(FADE, WHITE, .4), 14, INK, 4)
        p.box(1318, y - 10, 94, 80, GREEN if on else RED, 12, INK, 5)


def cong_tac(p, x, y, on):
    p.box(x - 62, y - 34, 124, 68, GREEN if on else FADE, 34, INK, 5)
    p.disc(x + (28 if on else -28), y, 26, WHITE, INK, 5)


NEW = {name[6:]: scene for name, scene in list(globals().items()) if name.startswith("scene_")}
if clash := {n for n in NEW if diner.SCENES.get(n, NEW[n]) is not NEW[n]}:
    raise ValueError(f"Trùng tên cảnh: {clash}")
diner.SCENES.update(NEW)
