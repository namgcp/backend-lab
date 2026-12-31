"""Hình bài 06: bếp mở lại thì đọc tiếp từ đâu. Dùng bộ nét của diner.py, party.py, which_key.py, same_name.py, which_setting.py.

Một quyển sổ, hai cái mốc đi suốt bài: ngón tay của bếp ở mép trái (nằm trong bộ nhớ, tắt đèn là tan),
dải đánh dấu ở mép phải (Kafka giữ). Dải nằm đúng ranh giới giữa hai dòng. Cái chuông là lời báo "xong tới đây";
huy hiệu nhỏ góc phải cho biết bếp đang báo theo kiểu nào.
Số đơn, chỗ dải, chỗ đọc tiếp đều phát lại từ evidence.json (lượt chạy thật); cảnh kể chuyện thì không gắn số.
"""
import math
from bisect import bisect_right

import diner
from diner import AMBER, BLUE, FADE, GREEN, INK, NIGHT, PAPER, RED, WHITE, WOOD, clamp, ease, interp, mix
from party import head
from same_name import A, BEP, KHACH, NGUOI, SKIN, chao, chuong, go, hoi, lap, may_chu, mon, nang, nguoi, noi, trang
from which_key import DARK, chair, ghost, lens, man
from which_setting import ban_nho, cong_tac, lich, may_nghi, spring, tay, to

S = diner.S
TOI = mix(NIGHT, INK, .55)
XE, NON, AO_MUA = "#EBCB5B", "#D9622B", "#7FB7D9"  # Bác xe ôm: áo vàng, mũ bảo hiểm cam, áo mưa xanh nhạt.
PHU, THO_DIEN = "#C9E2CF", "#3F5E8C"
TU_DAU, DON_MOI, KHONG = mix(BLUE, WHITE, .68), mix(AMBER, WHITE, .5), mix(RED, WHITE, .72)  # Ba lời dặn, ba màu giấy.


# ---- Dữ liệu ----------------------------------------------------------------

class Buoi:
    """Một buổi thật: ca đầu, lúc tắt, ca sau. Giờ tính bằng mili giây từ sự kiện đầu."""

    def __init__(self, events):
        z = events[0]["ms"]
        pick = lambda who, name: [e for e in events if e["who"] == who and e["event"] == name]
        when = lambda who, name: next((e["ms"] - z for e in pick(who, name)), None)
        self.start, self.done = {}, {}
        for i, w in enumerate(("ca-1", "ca-2"), 1):
            self.start[i] = {e["order"]: e["ms"] - z for e in pick(w, "START")}
            self.done[i] = {e["order"]: e["ms"] - z for e in pick(w, "DONE")}
        self.off, self.on, self.got = when("ca-1", "CLOSED"), when("ca-2", "OPENED"), when("ca-2", "ASSIGNED")
        self.gone = when("kafka", "POSITION_GONE")
        self.sent = sorted(e["ms"] - z for e in events if e["event"] == "SENT")
        # Máy chỉ đọc chỗ dải lúc bắt đầu một đơn và lúc tắt; lệnh dời dải nằm giữa lần xong trước đó và lúc đọc.
        marks, last = [(self.gone, None)] if self.gone else [], None
        for e in events:
            if e["event"] == "DONE":
                last = e["ms"] - z
            elif e["event"] == "ASSIGNED":
                last = None
            if e["event"] in ("START", "CLOSED", "ASSIGNED") and "committed" in e:
                marks.append((e["ms"] - z if last is None else last + 1, e["committed"]))
        marks.sort(key=lambda m: m[0])
        self.mt, self.mv = [m[0] for m in marks], [m[1] for m in marks]
        self.handed = sorted(e["ms"] - z for e in events if e["event"] == "HANDED" and e["who"] == "ca-1")
        self.first = min(self.start[2]) if self.start[2] else None
        self.twice = sorted(self.done[1].keys() & self.done[2].keys())
        self.never = [n for n in range(1, len(self.sent) + 1) if n not in self.done[1] and n not in self.done[2]]

    def at(self, ca, n, f=.5):
        """Lúc ca đó đang làm đơn n, được f phần."""
        a = self.start[ca][n]
        return a + f * (self.done[ca].get(n, a + 100) - a)

    def cooked(self, t):
        c = {n: 1 for n, x in self.done[1].items() if x <= t}
        for n, x in self.done[2].items():
            if x <= t:
                c[n] = c.get(n, 0) + 1
        return c

    def cooking(self, t):
        if self.off <= t < self.on:
            return None
        i = 1 if t < self.off else 2
        return next((n for n, a in self.start[i].items() if a <= t < self.done[i].get(n, self.off)), None)

    def mark(self, t):
        i = bisect_right(self.mt, t)
        return self.mv[i - 1] if i else None

    def total(self, t):
        return bisect_right(self.sent, t)


class Resume:
    def __init__(self, events):
        by = {}
        for e in events:
            by.setdefault(e["round"], []).append(e)
        r = {k: Buoi(v) for k, v in by.items() if k != "chung"}
        self.me, self.truoc, self.don = r["mat-dien-batch"], r["mat-dien-bao-truoc"], r["mat-dien-record"]
        self.phu, self.tu = r["giao-viec-batch"], r["tat-dang-hoang-auto"]
        self.ngan = {"dau": r["nghi-ngan-earliest"], "moi": r["nghi-ngan-latest"]}
        self.dai = {"dau": r["nghi-dai-earliest"], "moi": r["nghi-dai-latest"]}
        self.don_so, self.cho, self.em = r["don-so-latest"], r["mat-dien-45-giay"], r["tat-dang-hoang"]
        look = lambda b: (b.mark(b.off + 1), b.first, b.twice, b.never)
        span = lambda a, b: list(range(a, b + 1))
        assert look(self.me) == (10, 11, span(11, 15), []) and look(self.truoc) == (16, 17, [], [16]) and look(self.don) == (15, 16, [], [])
        assert look(self.phu) == (100, 101, [], span(76, 100)) and look(self.tu) == (50, 51, span(51, 80), [])
        assert all(look(b) == (10, 11, [], []) for b in self.ngan.values())
        assert self.dai["dau"].first == 1 and self.dai["dau"].twice == span(1, 10) and not self.dai["dau"].never
        assert self.dai["moi"].first == 21 and self.dai["moi"].never == span(11, 20) and self.don_so.first == 31
        assert all(e["position"] == 20 and e["committed"] == 10 for e in by["mat-dien-batch"] if e["event"] == "START" and e["who"] == "ca-1" and e["order"] > 10)
        assert len(self.phu.handed) == 100 and self.phu.mark(self.phu.at(1, 2)) == 100
        self.wait, self.quick = (self.cho.got - self.cho.on) / 1000, (self.em.got - self.em.on) / 1000
        self.trial = (self.me.got - self.me.on) / 1000  # Lượt thử đầu, chỗ chờ đã rút ngắn.
        assert self.trial < self.wait / 2
        assert round(self.wait, 1) == 44.4 and round(self.quick, 1) == .9
        assert not r["ten-moi-none"].start[1]


def load(events):
    return Resume(events)


# ---- Đồ vật -----------------------------------------------------------------

def quan(p, x, y, s=1.0, on=True, busy=False):
    """Cái quán: on là có điện, busy là đang có việc nên mới bốc khói."""
    p.kitchen(x, y, on, p.t * .5, s, busy)


def toi(p, x=60, y=180, w=1800, h=850, bolt=None):
    """Mất điện: mảng tối; bolt là chỗ vẽ tia sét."""
    p.box(x, y, w, h, TOI, 40)
    if bolt:
        set_(p, *bolt)


def set_(p, x, y, s=1.0):
    p.poly([(x + dx * s, y + dy * s) for dx, dy in ((0, -120), (-70, 30), (-5, 30), (-55, 150), (75, -20), (10, -20), (60, -120))], AMBER)


def mua(p, x, y, w, h, n=26, color=None):
    color = color or mix(BLUE, PAPER, .45)
    for i in range(n):
        f = (p.t * 1.1 + i * .377) % 1
        a, b = x + (i * 97 % 100) / 100 * w, y + f * (h - 34)
        p.line([(a, b), (a - 9, b + 34)], color, 4)


def bac(p, x, y, s=1.0, mood=0, look=0):
    """Bác xe ôm: áo vàng có vạch phản quang, da sạm, râu mép đen."""
    man(p, x, y, XE, s, False, mood, look)
    p.box(x - 112 * s, y + 176 * s, 224 * s, 24 * s, WHITE, 4, INK, max(1, round(3 * s)))
    p.line([(x - 30 * s, y + 37 * s), (x, y + 29 * s), (x + 30 * s, y + 37 * s)], INK, max(5, round(11 * s)))


def non(p, x, y, s=1.0):
    """Mũ bảo hiểm; y là mặt bàn."""
    p.d.pieslice([v * S for v in (x - 62 * s, y - 76 * s, x + 62 * s, y + 70 * s)], 180, 360, NON, INK, max(2, round(5 * s)) * S)
    p.box(x - 70 * s, y - 14 * s, 140 * s, 16 * s, INK, 6 * s)
    p.box(x + 16 * s, y - 42 * s, 58 * s, 28 * s, mix(BLUE, WHITE, .7), 8 * s, INK, max(2, round(4 * s)))


def ao_mua(p, x, y, s=1.0, wet=True):
    """Ghế vắt áo mưa còn nhỏ nước."""
    chair(p, x, y)
    pts = [(x - 74 * s, y - 206 * s), (x + 74 * s, y - 206 * s), (x + 92 * s, y - 46 * s), (x + 50 * s, y - 62 * s), (x + 20 * s, y - 34 * s), (x - 20 * s, y - 60 * s), (x - 60 * s, y - 36 * s), (x - 92 * s, y - 54 * s)]
    p.poly(pts, AO_MUA)
    p.line([*pts, pts[0]], INK, 5)
    p.line([(x, y - 200 * s), (x, y - 60 * s)], mix(AO_MUA, INK, .4), 4)
    if wet:
        for i in range(3):
            f = (p.t * .7 + i / 3) % 1
            p.disc(x + (i - 1) * 56 * s, y - 34 * s + 130 * f, 7, BLUE)


def goc_bac(p, x=960, y=430, s=1.1, mood=0, look=0, food=None, wet=True):
    """Cái bàn sát cửa: bác ngồi, áo mưa vắt ghế bên cạnh, mũ trên bàn."""
    ao_mua(p, x + 300 * s, y + 330 * s, 1.0, wet)
    bac(p, x, y, s, mood, look)
    p.box(x - 330 * s, y + 270 * s, 520 * s, 40, WOOD, 12, INK, 6)
    for a in (-290, 120):
        p.box(x + a * s, y + 270 * s + 40, 30, 130, mix(WOOD, INK, .35), 6, INK, 5)
    non(p, x - 230 * s, y + 270 * s, .95 * s)
    if food:
        mon(p, x + 40 * s, y + 270 * s - 44, .72, food)


def bung(p, x, y, s=1.0, mood=-1, look=0, food=True, hot=True):
    """Chị quản lý, hai tay bưng tô phở."""
    nguoi(p, "chi", x, y, s, mood, look)
    if food:
        cx, cy = x + 10 * s, y + 178 * s
        p.bowl(cx, cy, 1.25 * s)
        for i in (-1, 1):
            p.disc(cx + i * 74 * s, cy + 22 * s, 22 * s, SKIN, INK, max(2, round(4 * s)))
        if hot:
            p.steam(cx, cy - 26 * s, p.t * .6, mix(FADE, INK, .25))


def like(p, x, y, s=1.0):
    """Ngón cái."""
    p.box(x - 34 * s, y - 20 * s, 68 * s, 60 * s, SKIN, 18 * s, INK, max(3, round(5 * s)))
    p.box(x - 32 * s, y - 72 * s, 30 * s, 66 * s, SKIN, 14 * s, INK, max(3, round(5 * s)))
    p.box(x - 24 * s, y - 24 * s, 30 * s, 24 * s, SKIN, 4)
    for i in range(2):
        p.line([(x + 4 * s, y + (-2 + 18 * i) * s), (x + 28 * s, y + (-2 + 18 * i) * s)], INK, max(2, round(4 * s)))


def ngon(p, x, y, f=0.0, s=1.0):
    """Ngón tay của bếp, đầu ngón ở (x, y); f là đã tan mất bao nhiêu."""
    if f >= 1:
        return
    if f > 0:
        for i in range(26):
            a, b = (i * 53 % 150) + 4, (i * 37 % 54) - 27
            r = 15 * (1 - f)
            p.disc(x - a * s - 50 * f * math.cos(i), y + b * s - (30 + i * 17 % 70) * f, r * s, SKIN if a < 96 else NGUOI["khoa"])
        return
    p.box(x - 164 * s, y - 34 * s, 70 * s, 68 * s, NGUOI["khoa"], 12 * s, INK, 5)
    p.box(x - 78 * s, y - 13 * s, 78 * s, 26 * s, SKIN, 13 * s, INK, 5)
    p.box(x - 108 * s, y - 31 * s, 60 * s, 62 * s, SKIN, 20 * s, INK, 5)
    p.box(x - 66 * s, y - 9 * s, 26 * s, 18 * s, SKIN, 0)
    for i in range(2):
        p.line([(x - 78 * s, y + (2 + 13 * i) * s), (x - 56 * s, y + (2 + 13 * i) * s)], INK, 3)


def bep(p, x, y, s=1.0, busy=True, mood=0, look=0, ten="khoa"):
    """Người đứng bếp và cái chảo; có việc thì chảo mới lắc và bốc hơi."""
    dy = 6 * math.sin(p.t * 9) if busy else 0
    if ten == "phu":
        man(p, x, y + dy * .4, PHU, s, False, mood, look, True)
        p.poly([(x - 62 * s, y + 92 * s), (x + 62 * s, y + 92 * s), (x, y + 150 * s)], AMBER)
    else:
        nguoi(p, ten, x, y + dy * .4, s, mood, look)
    chao(p, x + 30 * s, y + 262 * s + dy, .95 * s)
    if busy:
        p.steam(x + 30 * s, y + 236 * s, p.t * .8, mix(FADE, INK, .2))


def day(p, x, cy, s=1.0, color=BEP, hot=0.0):
    """Dải đánh dấu ở mép phải sổ, đúng ranh giới giữa hai dòng."""
    h = (17 + 5 * hot) * s
    p.poly([(x - 34 * s, cy - h), (x + 84 * s, cy - h), (x + 84 * s, cy + h), (x - 34 * s, cy + h), (x - 14 * s, cy)], color)


def so_dong(p, x, y, w, rh, n, top, cnt, total, labels=(), cooking=None, never=(), ribbon=None, finger=None, tan=0.0, hot=(), shade=None,
            gone=0, gutter=None, first=1):
    """Sổ một cột. top là đơn ở dòng trên cùng (lẻ được, để trượt); cnt là số lần đã nấu mỗi đơn.
    ribbon c: dải nằm giữa đơn c và c + 1. finger: ("dong", n) chỉ thẳng dòng n, ("sau", n) chỉ ranh giới sau dòng n."""
    s, h = rh / 54, rh * n + 28
    mid = lambda k: y + 14 + rh * (k - top + .5)
    p.box(x + 10, y + 14, w, h, mix(PAPER, INK, .25), 18)
    p.box(x, y, w, h, WHITE, 18)
    slide = abs(top - round(top)) > .01
    for k in range(max(first, math.floor(top)), min(total, math.ceil(top + n)) + 1):
        cy = mid(k)
        if not y - rh / 2 < cy < y + h + rh / 2 or cy - y - 14 > rh * n + .01 and not slide:
            continue
        c, a, b = cnt.get(k, 0), x + 12, x + w - 12
        if k <= gone:
            p.line([(a + 20, cy), (b - 20, cy)], mix(FADE, WHITE, .72), max(2, round(3 * s)))
            continue
        fill = None
        if k in never:
            fill = mix(RED, WHITE, .8)
        elif c == 1:
            fill = mix(GREEN, WHITE, .74)
        elif c > 1:
            fill = mix(AMBER, WHITE, .35)
        if k in hot:
            fill = mix(AMBER, WHITE, .55)
        if shade and k <= shade and k not in never:
            fill = mix(fill or WHITE, NIGHT, .3)
        line = (BLUE, 6) if k == cooking else (RED, 5) if k in never else (None, 0)
        if fill or line[0]:
            p.box(a, cy - rh / 2 + 3 * s, b - a, rh - 6 * s, fill or WHITE, 10 * s, line[0], max(3, round(line[1] * s)) if line[0] else 0)
        p.line([(x + 100 * s, cy), (x + 100 * s + (w * .24 + k * 37 % 50 * s), cy)], INK if c or k in never or k in hot else mix(INK, WHITE, .45), max(3, round(8 * s)))
        for i in range(min(c, 2)):
            p.bowl(x + w - (66 + 74 * i) * s, cy - 5 * s, .36 * s)
        if k == cooking:
            chao(p, x + w - 80 * s, cy - 2 * s, .42 * s)
            if s > .8:
                for i in (-1, 1):
                    p.line([(x + w - 80 * s + i * 12 + 4 * math.sin(p.t * 9 + j + i), cy - 8 - 6 * j) for j in range(3)], FADE, 4)
        if k in labels:
            p.text(x + 50 * s, cy - 2, k, max(27, round(34 * s)), RED if k in never else INK)
        elif gutter is not None:
            p.text(x + 50 * s, cy - 2, k - first + gutter, round(34 * s), BLUE)
    if slide:  # Che phần dòng đang trượt ra ngoài khung.
        for a in (y - rh, y + h):
            p.d.rectangle([v * S for v in (x - 2, a, x + w + 2, a + rh)], PAPER)
    p.box(x, y, w, h, None, 18, INK, 6)
    p.line([(x + 88 * s, y + 10), (x + 88 * s, y + h - 10)], mix(RED, WHITE, .45), 3)
    if ribbon is not None and top - 1 <= ribbon <= top + n - 1 + .01:
        day(p, x + w, mid(ribbon) + rh / 2, max(.62, s))
    if finger:
        yy = mid(finger[1]) + (rh / 2 if finger[0] == "sau" else 0)
        if y - 5 <= yy <= y + h + 5:
            ngon(p, x + 14, yy, tan, max(.62, s))
    return mid


def so_tram(p, r, t, x=640, y=196, cell=62, labels=(), hand=False, hot=(), never=(), ribbon="that", finger=None, rows=11, pulse=0):
    """Sổ 105 đơn, mỗi hàng là một mẻ mười đơn; dải nằm giữa hai hàng."""
    w, h, cnt, now, total = cell * 10 + 28, cell * rows + 28, r.cooked(t), r.cooking(t), r.total(t)
    given = bisect_right(r.handed, t) if hand else 0
    p.box(x + 10, y + 14, w, h, mix(PAPER, INK, .25), 18)
    p.box(x, y, w, h, WHITE, 18, INK, 6)
    for k in range(1, total + 1):
        a, b = x + 14 + (k - 1) % 10 * cell, y + 14 + (k - 1) // 10 * cell
        c = cnt.get(k, 0)
        fill = mix(PAPER, INK, .07) if not c else mix(GREEN, WHITE, .3) if c == 1 else AMBER
        if not c and k <= given:
            fill = mix(BLUE, WHITE, .62)
        if k in hot:
            fill = mix(fill, AMBER, .5)
        edge = (BLUE, 6) if k == now else (RED, 5) if k in never else (None, 0)
        if k in never:
            fill = mix(RED, WHITE, .72 - .12 * math.sin(p.t * 3))
        p.box(a + 4, b + 4, cell - 8, cell - 8, INK if k == now else fill, 9, *edge)
        if k in labels:
            p.text(a + cell / 2, b + cell / 2 - 2, k, 30 if k > 99 else 36, WHITE if k == now else INK)
    c = r.mark(t) if ribbon == "that" else ribbon
    if c:
        day(p, x + w, y + 14 + cell * c / 10, 1.0, BEP, pulse)
    if finger:
        ngon(p, x + 2, y + 14 + cell * ((finger - 1) // 10 + .5))
    return lambda k: (x + 14 + ((k - 1) % 10 + .5) * cell, y + 14 + ((k - 1) // 10 + .5) * cell)


def goi(p, value, x, y, tx, ty, size=96, color=INK):
    """Số đang nhắc, viết lớn ngoài lưới, có đường nối tới ô của nó."""
    half = diner.font(size).getlength(str(value)) / S / 2 + 12
    a = x + half if tx > x else x - half
    p.line([(a, y), (tx, ty)], color, 6)
    p.disc(tx, ty, 11, color, WHITE, 3)
    p.text(x, y - 3, value, size, color)


def xe_dau(p, x, y, w, rh, n, g=1.0):
    """Xé hẳn n dòng đầu sổ; g là mảnh giấy đã rơi đi bao nhiêu."""
    cut = y + 14 + rh * n
    p.box(x - 6, y - 8, w + 24, cut - y + 8, PAPER)
    teeth = [(x + w * i / 16, cut + (12 if i % 2 else -10)) for i in range(17)]
    p.poly([(x - 6, cut - 14), *teeth, (x + w + 18, cut - 14)], PAPER)
    p.line(teeth, INK, 6)
    if 0 < g < 1:
        a, b, k = go(x, x + w + 60, g), go(y, 900, g), 1 - .85 * g
        p.box(a, b, w * k, (cut - y) * k, WHITE, 10, INK, 5)
        for i in range(5):
            yy = b + (cut - y) * k * (i + 1) / 6
            p.line([(a + 40 * k, yy), (a + (170 + i * 47 % 90) * k, yy)], FADE, 6)


def bep_gas(p, x, y, on, s=1.0):
    """Cái chảo trên bếp; on thì có lửa."""
    chao(p, x, y, 1.25 * s)
    if on:
        for i in range(4):
            h = (46 + 12 * math.sin(p.t * 11 + i * 2)) * s
            a = x + (i - 1.5) * 38 * s
            p.poly([(a - 17 * s, y + 98 * s), (a, y + 98 * s - h), (a + 17 * s, y + 98 * s)], AMBER)
    p.box(x - 120 * s, y + 98 * s, 240 * s, 34 * s, NIGHT, 10 * s, INK, 5)


def den_tran(p, on=True):
    """Hai bóng đèn treo: đèn quán vẫn sáng."""
    for x in (330, 1590):
        d = 8 * math.sin(p.t * 1.3 + x)
        p.line([(x, 190), (x + d, 262)], INK, 6)
        p.disc(x + d, 300, 62, mix(AMBER, PAPER, .72) if on else TOI)
        p.disc(x + d, 300, 36, AMBER if on else NIGHT, INK, 5)


def kieu(p, kind, x=1600, y=265, s=1.0, k=None):
    """Bếp đang báo theo kiểu nào: xong mẻ rồi chuông, xong một tô rồi chuông, chuông rồi mới nấu, đồng hồ gõ chuông.
    k chạy 0..1 thì từng hình nảy lên theo thứ tự."""
    p.box(x - 165 * s, y - 62 * s, 330 * s, 124 * s, WHITE, 40 * s, INK, max(3, round(5 * s)))
    pop = lambda i: 14 * s * max(0, math.sin(math.pi * clamp((k * 2.4 - i) / 1))) if k is not None else 0
    order = {"me": "mb", "don": "tb", "truoc": "bt", "tu": "hb"}[kind]
    for i, c in enumerate(order):
        cx, cy = x + (-88 if i == 0 else 88) * s, y - pop(i)
        if c == "m":
            for j in range(4):
                p.box(cx + (-58 + j * 14) * s, cy + (-34 + j * 9) * s, 70 * s, 42 * s, mix(GREEN, WHITE, .5), 7 * s, INK, max(2, round(4 * s)))
        elif c == "t":
            p.bowl(cx, cy - 6 * s, .72 * s)
        elif c == "h":
            dong_ho(p, cx, cy, 44 * s, p.t % 5 / 5 if k is None else k)
        else:
            chuong(p, cx, cy - 8 * s, .62 * s)
    p.line([(x - 22 * s, y), (x + 14 * s, y)], INK, max(3, round(7 * s)))
    p.poly([(x + 28 * s, y), (x + 8 * s, y - 14 * s), (x + 8 * s, y + 14 * s)], INK)


def reng(p, x, y, s=1.0, on=True):
    """Chuông báo; on thì đang reo."""
    if on:
        x += 5 * s * math.sin(p.t * 34)
        for i in range(2):
            for a in (0, 180):
                r = (86 + 28 * i) * s
                p.d.arc([v * S for v in (x - r, y - r, x + r, y + r)], a - 26, a + 26, AMBER, max(3, round(8 * s)) * S)
    chuong(p, x, y, s)


def cong_to(p, x, y, on, s=1.0, f=None):
    """Công tắc tự lưu, cỡ lớn; f là vị trí nút khi đang gạt."""
    f = (1.0 if on else 0.0) if f is None else f
    p.box(x - 260 * s, y - 170 * s, 520 * s, 340 * s, WHITE, 34 * s, INK, 8)
    p.box(x - 160 * s, y - 88 * s, 320 * s, 176 * s, GREEN if f > .5 else FADE, 88 * s, INK, 8)
    p.disc(x + go(-72, 72, f) * s, y, 70 * s, WHITE, INK, 8)


def dong_ho(p, x, y, r, f, color=mix(AMBER, WHITE, .3), n=12):
    """Mặt đồng hồ, kim đi f vòng, chỉ đi tới."""
    p.disc(x, y, r, WHITE, INK, max(3, round(r / 14)))
    m = r * .82
    if f > 0:
        p.d.pieslice([v * S for v in (x - m, y - m, x + m, y + m)], -90, -90 + 360 * min(f, 1), color)
    if r > 60:
        for i in range(n):
            a = i * 2 * math.pi / n
            p.line([(x + r * .84 * math.sin(a), y - r * .84 * math.cos(a)), (x + r * .93 * math.sin(a), y - r * .93 * math.cos(a))], INK, max(3, round(r / 40)))
    a = 2 * math.pi * f
    p.line([(x, y), (x + m * .84 * math.sin(a), y - m * .84 * math.cos(a))], INK, max(3, round(r / 18)))
    p.disc(x, y, max(4, r / 18), INK)


def khoi(p, x, y, w, h, color=WHITE, edge=INK):
    p.box(x - w / 2 + 8, y - h / 2 + 11, w, h, mix(PAPER, INK, .22), 24)
    p.box(x - w / 2, y - h / 2, w, h, color, 24, edge, 6)


def dan(p, x, y, kind, s=1.0, name=None, tape=True, size=64):
    """Tờ lời dặn: mũi tên lên đầu sổ, mũi tên xuống cuối sổ, hoặc dấu cấm. name là chữ, chỉ hiện khi lời đọc tới."""
    color = {"dau": TU_DAU, "moi": DON_MOI, "khong": KHONG}[kind]
    to(p, x, y, None, color, s, tape, w=300, h=270)
    cy = y - (34 if name else 0) * s
    if kind == "khong":
        p.disc(x, cy, 56 * s, None, RED, max(4, round(13 * s)))
        p.line([(x - 38 * s, cy + 38 * s), (x + 38 * s, cy - 38 * s)], RED, max(4, round(13 * s)))
    else:
        k = -1 if kind == "dau" else 1
        w = max(4, round(12 * s))
        p.line([(x - 62 * s, cy + k * 64 * s), (x + 62 * s, cy + k * 64 * s)], INK, w)
        p.line([(x, cy - k * 62 * s), (x, cy + k * 24 * s)], INK, w)
        p.poly([(x, cy + k * 50 * s), (x - 32 * s, cy + k * 8 * s), (x + 32 * s, cy + k * 8 * s)], INK)
    if name:
        p.text(x, y + 88 * s, name, round(size * s))


def mam(p, x, y, n, s=1.0, cols=10, hot=True):
    """Một mâm n tô, xếp tầng; (x, y) là giữa mặt mâm."""
    rows = -(-n // cols)
    for i in reversed(range(n)):
        r, c = divmod(i, cols)
        p.bowl(x + (c - (min(cols, n) - 1) / 2) * 92 * s, y - (44 + r * 66) * s, .68 * s)
    p.box(x - (min(cols, n) * 46 + 40) * s, y, (min(cols, n) * 92 + 80) * s, 26 * s, NIGHT, 12 * s, INK, 5)
    if hot and n:
        for i in (-1, 1):
            p.steam(x + i * min(cols, n) * 22 * s, y - (70 + (rows - 1) * 66) * s, p.t * .6 + i, mix(FADE, INK, .15))


def dau_khach(p, x, y, r, i, look=0, mood=0):
    """Khách vô danh, màu áo không trùng nhân vật."""
    man(p, x, y, KHACH[i % 6], r / 82, i % 2 == 1, mood, look)


def tho(p, x, y, r):
    """Tổ thợ của chú Thịnh: áo mới, mũ công trường."""
    head(p, x, y, r, "#4C7D8C")
    p.d.pieslice([v * S for v in (x - r * 1.1, y - r * 1.25, x + r * 1.1, y + r * .75)], 180, 360, WHITE, INK, max(2, round(r / 9)) * S)
    p.box(x - r * 1.25, y - r * .32, r * 2.5, r * .2, WHITE, 4, INK, 3)


def den_long(p, x, y, s=1.0):
    dx = 9 * math.sin(p.t * 1.6 + x)
    p.line([(x, y - 90 * s), (x + dx, y - 44 * s)], INK, 4)
    p.d.ellipse([v * S for v in (x + dx - 52 * s, y - 44 * s, x + dx + 52 * s, y + 44 * s)], RED, INK, 4 * S)
    p.box(x + dx - 26 * s, y - 52 * s, 52 * s, 14 * s, AMBER, 4)
    p.box(x + dx - 26 * s, y + 38 * s, 52 * s, 14 * s, AMBER, 4)
    p.line([(x + dx, y + 52 * s), (x + dx * 1.5, y + 88 * s)], AMBER, max(3, round(7 * s)))


def mai(p, x, y, r=16):
    for i in range(5):
        a = i * 2 * math.pi / 5 - math.pi / 2
        p.disc(x + r * .8 * math.cos(a), y + r * .8 * math.sin(a), r * .62, "#F2C230")
    p.disc(x, y, r * .4, RED)


def tet(p):
    """Trang trí ngày Tết ở hai góc trên."""
    for x, y in ((150, 280), (300, 240), (1620, 240), (1770, 280)):
        den_long(p, x, y, .8)


def chu(p, x, y, value, size=60, w=None, color=INK, tail=None, h=None):
    """Lời nói ngắn trong bong bóng."""
    f = diner.font(size).getlength(value) / S
    noi(p, x, y, w or f + 80, h or size * 2, *(tail or (x, y + size * 2)))
    p.text(x, y - 3, value, size, color)


def cau(p, x, y, tail, kind="..."):
    """Bong bóng không chữ: nét gạch hoặc hình."""
    noi(p, x, y, 220, 120, *tail)
    for i in range(3):
        p.disc(x - 46 + i * 46, y + 7 * math.sin(p.t * 6 - i), 12, FADE)


def can(p, x, y, f, s=1.0, left=None, right=None, dash=False):
    """Cái cân; f > 0 nghiêng về trái."""
    p.box(x - 16 * s, y - 180 * s, 32 * s, 440 * s, NIGHT, 8, INK, 5)
    p.box(x - 130 * s, y + 250 * s, 260 * s, 36 * s, NIGHT, 14, INK, 5)
    dy = 70 * f * s
    p.line([(x - 380 * s, y - 180 * s + dy), (x + 380 * s, y - 180 * s - dy)], INK, round(20 * s))
    p.disc(x, y - 180 * s, 24 * s, AMBER, INK, 5)
    spot = []
    for side in (-1, 1):
        a, b = x + side * 380 * s, y - 180 * s - side * dy
        c = b + 230 * s
        p.line([(a, b), (a - 130 * s, c)], INK, 5)
        p.line([(a, b), (a + 130 * s, c)], INK, 5)
        p.d.pieslice([v * S for v in (a - 170 * s, c - 60 * s, a + 170 * s, c + 60 * s)], 0, 180, WOOD, INK, 5 * S)
        spot.append((a, c))
    return spot


def ban_trong(p, x, y, s=1.0):
    """Cái bàn không có gì, khung nét đứt chỗ đáng lẽ có tô phở."""
    p.box(x - 130 * s, y, 260 * s, 26 * s, WOOD, 8, INK, 5)
    for a in (-104, 80):
        p.box(x + a * s, y + 24 * s, 24 * s, 80 * s, mix(WOOD, INK, .35), 4, INK, 4)
    for i in range(9):
        a = i * math.pi / 8 + math.pi
        if i % 2 == 0:
            p.line([(x + 58 * s * math.cos(a), y - 8 * s + 56 * s * math.sin(a)), (x + 58 * s * math.cos(a + .3), y - 8 * s + 56 * s * math.sin(a + .3))], RED, 6)


def man_hinh(p, x, y, w, h, hot=None, roll=0.0, name=None, value=None, n=9, color=AMBER, size=60):
    """Màn hình của bạn: chỉ là các vạch; hot là dòng được chỉ tới."""
    p.box(x + 9, y + 12, w, h, mix(PAPER, INK, .25), 20)
    p.box(x, y, w, h, DARK, 20, INK, 7)
    rh = (h - 40) / n
    for i in range(n):
        cy, j = y + 20 + rh * (i + .5), i + int(roll)
        if i == hot:
            continue
        if hot is not None and name and abs(i - hot) == 1 and rh < 76:
            continue
        p.line([(x + 50, cy), (x + 50 + w * (.16 + j * 37 % 23 / 100), cy)], mix(FADE, DARK, .35), 11)
        p.line([(x + w * .55, cy), (x + w * (.62 + j * 53 % 27 / 100), cy)], mix(BLUE, DARK, .2), 11)
    if hot is not None:
        cy = y + 20 + rh * (hot + .5)
        p.box(x - 24, cy - 62, w + 48, 124, WHITE, 16, color, 9)
        if name:
            p.text(x + 20, cy - 2, name, size, INK, "lm")
        else:
            p.line([(x + 50, cy), (x + w * .46, cy)], INK, 13)
        if value:
            p.text(x + w - 6, cy - 2, value, size, color if color != AMBER else BLUE, "rm")
        return cy


def cham(p, x, y, s=1.0):
    """Ngón tay chị quản lý gõ lên màn hình, chỉ từ phải sang."""
    p.box(x + 90 * s, y - 36 * s, 130 * s, 72 * s, NGUOI["chi"], 14, INK, 5)
    p.box(x, y - 14 * s, 80 * s, 28 * s, SKIN, 14 * s, INK, 5)
    p.box(x + 50 * s, y - 32 * s, 62 * s, 64 * s, SKIN, 20 * s, INK, 5)


def ca_bep(p, r, t, kind=None, top=9.0, dark=False, finger=None, tan=0.0, dai=True, labels=(10, 11, 15, 16, 20), mood=0, never=(), hot=(),
           shade=None, kafka=True, khoa=True, bell=False, kmood=0, busy=None, thread=True, n=13):
    """Góc phát lại: Khoa bên trái, sổ ở giữa, Kafka bên phải. Mất điện chỉ tối phía bếp, sổ và dải vẫn sáng."""
    now = None if dark or busy is False else r.cooking(t)
    if dark:
        toi(p, 60, 196, 590, 780, (170, 370, .8))
    if khoa:
        bep(p, 330, 430, 1.1, now is not None if busy is None else busy, mood, 1)
    c = r.mark(t) if dai else None
    mid = so_dong(p, 740, 214, 520, 54, n, top, r.cooked(t), r.total(t), labels, now, never, c, finger, tan, hot, shade)
    if kafka:
        if c is not None and thread and top - 1 <= c <= top + n - 1:
            p.line([(1344, mid(c) + 27), (1400, mid(c) + 27), (1440, 700)], BEP, 6)
        may_chu(p, 1600, 720, .78, kmood)
    if bell:
        reng(p, 1600, 480, .8, True)
    if kind:
        kieu(p, kind)
    return mid


# ---- Từng cảnh ----------------------------------------------------------------

def scene_two_blackouts(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 3, 4, 5, 6, 7, 8, 10, 13, 14)
    if k == 0:  # Hai lần tắt trong cùng một câu.
        off = .4 < q < .53 or .7 < q < .83
        if off:
            toi(p)
        mua(p, 90, 200, 1740, 800, 40)
        quan(p, 960, 600, 1.5, not off, not off)
        for i, a in enumerate((.4, .7)):
            if q > a:
                set_(p, 330 + i * 1260, 520, 1.1)
    elif k == 1:
        for i, x in enumerate((330, 1590)):
            dau_khach(p, x, 560, 74, i)
            ban_nho(p, x, 740, 260, "phở")
        d = 90 * math.sin(p.t * 1.1)
        bung(p, 960 + d, 430, 1.45, 0, math.cos(p.t * 1.1))
        if q > 1.55:
            hoi(p, 1230 + d, 330, 130)
    elif k == 2:  # Người gọi tô đó đang ăn, tô vơi dần.
        dau_khach(p, 640, 440, 125, 0, 0, 1)
        p.box(330, 790, 640, 44, WOOD, 12, INK, 6)
        f = part_(q, 2.1, 2.9)
        p.bowl(640, 730, 1.3)
        p.d.ellipse([w * S for w in (640 - 72, 726 + 34 * f - 8, 640 + 72, 726 + 34 * f + 14)], mix(mix(AMBER, WHITE, .45), RED, .55 * f))
        a = abs(math.sin(p.t * 2.4))
        p.line([(690, 720 - 150 * a), (800, 660 - 150 * a)], mix(WOOD, INK, .4), 8)
        p.line([(690, 734 - 150 * a), (806, 684 - 150 * a)], mix(WOOD, INK, .4), 8)
        bung(p, 1400, 450, 1.25, -1, -1)
    elif k == 3:  # Nhìn thẳng xuống tô: mấy miếng thịt bò.
        x, y = 1230, 600
        p.disc(x, y, 300, RED, INK, 9)
        p.disc(x, y, 258, mix(AMBER, WHITE, .5), INK, 5)
        for i in range(7):
            pts = [(x - 190 + j * 32, y - 90 + i * 32 + 13 * math.sin(j * .9 + i)) for j in range(12)]
            p.line(pts, WHITE, 11)
        for i, (dx, dy) in enumerate(((-100, -60), (70, -100), (110, 50), (-60, 90))):
            f = A(p, 3.1 + i * .12, .15)
            if f:
                b = 4 * math.sin(p.t * 1.7 + i)
                p.d.ellipse([w * S for w in (x + dx - 74 * f, y + dy - 44 * f + b, x + dx + 74 * f, y + dy + 44 * f + b)], "#9A4B3C", INK, 5 * S)
                p.line([(x + dx - 40 * f, y + dy + b), (x + dx + 34 * f, y + dy - 10 + b)], mix("#9A4B3C", WHITE, .45), 6)
        nguoi(p, "chi", 470, 470, 1.5, -1, 1)
    elif k == 4:  # Lần sau: khay trống trơn.
        quan(p, 1400, 560, 1.2, True, False)
        nguoi(p, "chi", 560, 440, 1.3, 1 if q > 4.5 else 0, 1)
        p.box(330, 770, 460, 34, NIGHT, 14, INK, 5)
        if q > 4.5:
            p.tick(900, 700, 54)
    elif k == 5:
        f = 1 - A(p, 5.05, .3)
        p.box(130, 230, 250, 640, mix(WOOD, WHITE, .3), 10, INK, 7)
        p.box(156, 258, 198, 584, mix(BLUE, WHITE, .72), 6, INK, 4)
        mua(p, 165, 262, 185, 570, 9)
        goc_bac(p, 980 - 500 * f, 400, 1.2, 0, -1 if q < 5.5 else 0)
    elif k == 6:  # Gọi phở trước, rồi mới cúp điện.
        off = q > 6.6
        if off:
            toi(p, bolt=(1560, 420, 1.2))
        goc_bac(p, 640, 400, 1.15, 0, 1, wet=False)
        f = A(p, 6.1, .35)
        p.ticket(go(790, 1330, f), 480 - 100 * math.sin(math.pi * f), None, 1.7)
        p.bowl(go(790, 1330, f), 470 - 100 * math.sin(math.pi * f), .75)
    elif k == 7:
        goc_bac(p, 700, 410, 1.2, 0 if q < 7.45 else -1, 1 if q < 7.4 else 0, wet=False)
        dong_ho(p, 1520, 440, 170, interp(q, (7, .05), (7.98, .93)))
        if q > 7.62:
            chu(p, 760, 236, "quên tôi hả?", 60, tail=(705, 330))
    elif k == 8:  # Hai lần, một người đứng bếp, một đơn dở.
        for i, x in enumerate((500, 1420)):
            off = 8.62 + i * .14 < q < 9
            after = q > 9.02 + i * .4
            if off or q > 9 and not after:
                p.box(x - 400, 190, 800, 830, TOI, 40)
                set_(p, x + 290, 340, .8)
            if q < 9 or not after:
                bep(p, x, 430, 1.25, not off and q < 9)
                p.ticket(x - 260, 760, None, 1.1, AMBER)
            elif i == 0:
                bung(p, x, 400, 1.2)
                p.text(x, 920, "dư", 110, AMBER)
            else:
                bac(p, x, 400, 1.2, -1)
                ban_trong(p, x, 730, 1.0)
                p.text(x, 920, "thiếu", 110, RED)
        p.line([(960, 220), (960, 980)], FADE, 6)
    elif k == 9:  # Ở giữa hai lần có người sửa phần mềm.
        who = q > 11.08
        for x, i in ((240, 0), (1680, 1)):
            if i == 0:
                p.bowl(x, 560, 1.1)
                if q < 12.05:
                    p.steam(x, 530, p.t * .6)
            else:
                ban_trong(p, x, 560, .9)
            set_(p, x, 330, .55)
        if who:
            nguoi(p, "ban", 960, 420, 1.45, 1 if q > 12.4 else 0, -1 if q > 12 else 0)
        else:
            man(p, 960, 420, FADE, 1.45)
            p.disc(960, 420, 121, FADE, INK, 7)
            hoi(p, 960, 430, 140, WHITE)
        lap(p, 960, 760, 1.15)
        for i in range(4):
            f = (p.t * .7 + i * .22) % 1
            p.line([(830, 690 + i * 34), (830 + (110 + i * 47 % 110) * (f if i == int(p.t) % 4 else 1), 690 + i * 34)], GREEN if i == int(p.t) % 4 else FADE, 10)
        if q > 12.1:  # Để chị khỏi phải bưng tô dư.
            f = A(p, 12.1, .25)
            p.line([(150, 640), (150 + 180 * f, 640 - 170 * f)], RED, 16)
            nguoi(p, "chi", 480, 480, .85, 1 if q > 12.35 else 0, -1)
            p.arrow(1300, 1500, 600)
    elif k == 10:  # Còn một lần nữa, chưa lật.
        for i in range(3):
            f = A(p, 13.05 + i * .16, .18)
            if f:
                x, y = 480 + i * 480, go(300, 580, f)
                to(p, x, y, None, [mix(AMBER, WHITE, .62), mix(AMBER, WHITE, .62), RED][i], 1.7)
                if i < 2:
                    set_(p, x, y, .8)
                elif q > 13.6:
                    hoi(p, x, y, 190, WHITE)
    else:
        if q < 14.62:
            for i, who in enumerate(("sep", "chi", "ban", "khoa")):
                nguoi(p, who, 390 + i * 380, 460, 1.05, 1 if who == "ban" or q > 14.4 else 0, 0)
                if who == "ban" and q > 14.12:  # Chỉ bạn là người đã thử.
                    p.tick(390 + i * 380, 850, 60)
        else:
            tet(p)
            quan(p, 960, 600, 1.3, q > 14.72, False)
            if q > 14.8:
                hoi(p, 1330, 540, 190)


def part_(q, a, b):
    return ease((q - a) / (b - a))


def scene_resume_at_eleven(p, v, u, L):
    q, r = p.q, L.me
    k = p.stage(1, 2, 5, 7, 11, 12)
    if k == 0:
        nguoi(p, "ban", 620, 470, 1.3, 0, 1)
        nguoi(p, "khoa", 1300, 470, 1.3, 0, -1)
        if q > .35:
            chu(p, 1300, 238, "?", 90, w=170, h=126, color=RED, tail=(1300, 330))
    elif k == 1:
        cut = q > 1.42
        back = q > 1.68
        if cut and not back:
            toi(p, bolt=(300, 480, 1.1))
        nguoi(p, "khoa", 960, 390, 1.15, -1 if cut and not back else 0, 0)
        for i in range(10):
            x, y = 960 + (i - 4.5) * 152, 850
            f = A(p, 1.06 + i * .012, .1)
            done = i < 5 and q > 1.2 + i * .035
            p.ticket(x, y + 200 * (1 - f), None, 1.15, GREEN if done else AMBER if i == 5 and q > 1.38 else WHITE)
        if back:
            j = int(p.t * 1.8) % 10
            x = 960 + (j - 4.5) * 152
            p.poly([(x, 778), (x - 30, 728), (x + 30, 728)], RED)
            hoi(p, 1260, 390, 160)
    elif k == 2:  # Phát lại ca đầu.
        t = interp(q, (2.1, r.at(1, 1, 0)), (2.9, r.at(1, 10, .99)), (3.0, r.done[1][10] + 1), (3.9, r.done[1][10] + 2),
                   (4.0, r.at(1, 11, 0)), (4.5, r.at(1, 15, .99)), (4.55, r.at(1, 16, 0)), (4.76, r.off - 1), (4.78, r.off + 1))
        top = 1 + 8 * A(p, 3.05, .4)
        hot = range(11, 11 + int(10.2 * part_(q, 3.4, 3.8))) if q < 4 else ()
        ca_bep(p, L.me, t, None, top, q > 4.77, dai=False, kafka=False, hot=hot, busy=None if 2.1 < q else False, labels=(1, 10, 11, 16, 20),
               mood=-1 if q > 4.77 else 0)
        if 3.1 < q:  # Mẻ thứ hai nằm trong tay Khoa.
            n = int(10 * part_(q, 3.4, 3.85)) if q < 4 else 10 - len([1 for o in r.done[1] if o > 10 and r.done[1][o] <= t])
            for i in range(n):
                p.ticket(1420 + i % 5 * 92, 480 + i // 5 * 110, None, .72, AMBER if q > 4.55 and i == 0 else WHITE)
    elif k == 3:  # Quán thu nhỏ: rút phích cho tắt thật, rồi cắm lại.
        on = q < 5.62 or q > 6.45
        if not on:
            toi(p)
        p.box(560, 230, 800, 640, None, 40, FADE, 10)
        quan(p, 960, 580, 1.35, on, q < 5.62)
        f = A(p, 5.5, .15) - A(p, 6.3, .15)
        x = 1480 + 150 * f
        p.box(1400, 520, 60, 130, WHITE, 14, INK, 6)
        for dy in (-22, 22):
            p.box(x - 44, 585 + dy - 7, 52, 14, FADE if on else WHITE, 3, INK, 3)
        p.box(x, 535, 90, 100, NIGHT, 20, INK, 6)
        p.line([(x + 90, 585), (1720, 585), (1760, 760)], INK, 14)
        if 5.62 < q < 5.95:
            set_(p, 340, 520, 1.0)
        if q > 6.45:
            p.tick(330, 560, 60)
    elif k == 4:
        t = interp(q, (9.9, r.got), (10.1, r.at(2, 11, 0)), (10.75, r.at(2, 15, 1)), (10.8, r.at(2, 15, 1)))
        y_ = 16 if q < 9.1 else go(16, 11, A(p, 9.1, .4))
        guess = q < 9
        ca_bep(p, L.me, t, None, 9, False, ("dong", y_) if not guess else None, dai=False, kafka=False, labels=(10, 11, 15, 16, 20),
               mood=1 if q < 9 else -1 if q > 9.5 else 0, hot=(16,) if guess and q > 7.4 else ())
        if q < 9:
            if q > 7.35:
                chu(p, 520, 260, "16", 80, w=180, h=124, tail=(420, 350))
            f = A(p, 7.95, .25)
            if f:
                nguoi(p, "ban", go(2050, 1590, f), 470, 1.1, 1, -1)
            if q > 8.4:
                chu(p, 1600, 260, "16", 80, w=180, h=124, tail=(1590, 360))
        elif q < 10:
            nguoi(p, "ban", 1590, 470, 1.1, -1 if q > 9.5 else 0, -1)
        else:
            n = sum(1 for o in range(11, 16) if r.done[2][o] <= t)
            for i in range(n):
                p.bowl(1410 + i * 96, 560, .72)
                p.steam(1410 + i * 96, 540, p.t * .5 + i)
            p.box(1350, 610, 480, 34, WOOD, 12, INK, 5)
    elif k == 5:  # Tô trên tay chị là một trong năm.
        five = [390 + i * 100 for i in range(5)]
        f = A(p, 11.3, .4)
        p.box(320, 700, 560, 36, WOOD, 12, INK, 5)
        for i, x in enumerate(five):
            if i == 2 and f:
                continue
            p.bowl(x, 648, .74)
        bung(p, 1360, 420, 1.4, -1, -1, f >= 1)
        if 0 < f < 1:
            p.bowl(go(five[2], 1374, f), go(648, 669, f) - 180 * math.sin(math.pi * f), go(.74, 1.75, f))
    else:
        w = 7 * math.sin(p.t * 11) if q < 12.5 else 0
        nguoi(p, "khoa", 520, 460, 1.4, -1, 1)
        p.line([(680, 690), (720, 560), (610 + w, 400)], INK, 60)
        p.line([(680, 690), (720, 560), (610 + w, 400)], NGUOI["khoa"], 46)
        p.disc(610 + w, 396, 32, SKIN, INK, 5)
        x, y, b = 1080, 250, L.me
        so_dong(p, x, y, 520, 62, 10, 9, b.cooked(b.at(2, 15, 1)), 20, (11, 16), hot=(16,))
        ngon(p, x + 14, y + 14 + 62 * 2.5)
        if q > 12.45:
            may_nghi(p, 790, 290, 190, 130, 640, 380)
            p.text(790, 286, "16", 76)
        if q > 12.7:
            hoi(p, 1720, 520, 170)


def scene_two_positions(p, v, u, L):
    q, r = p.q, L.me
    k = p.stage(1, 3.62, 7, 8, 9, 10, 12, 14)
    if k == 0:  # Hai chỗ nhớ.
        nguoi(p, "khoa", 480, 560, 1.4, 0, 0)
        may_nghi(p, 480, 300, 420, 190, 480, 440)
        ngon(p, 570, 300 + 6 * math.sin(p.t * 3), 0, 1.3)
        f = A(p, .35, .25)
        if f:
            may_chu(p, go(2200, 1420, f), 640, 1.15, 0)
            p.box(go(2200, 1420, f) - 150, 250, 210, 150, WHITE, 12, INK, 6)
            for i in range(3):
                p.line([(go(2200, 1420, f) - 120, 290 + i * 36), (go(2200, 1420, f) + 20, 290 + i * 36)], FADE, 7)
            day(p, go(2200, 1420, f) + 60, 308, 1.2)
        if q > .65:
            p.text(960, 560, "≠", 210, RED)
    elif k == 1:
        t = r.at(1, 11, 0)
        grab = part_(q, 1.35, 1.8)
        move = go(10, 20, part_(q, 2.15, 2.5))
        dark = q > 3.35
        ca_bep(p, r, t if not dark else r.off + 1, "me", 9, dark, ("sau", move), part_(q, 3.38, 3.58), dai=False, kafka=False,
               hot=range(11, 11 + int(10.1 * grab)) if q < 2.05 else (), busy=False, mood=-1 if dark else 0, labels=(10, 11, 20))
        for i in range(10):  # Mẻ mười đơn rời sổ về tay bếp.
            f = part_(q, 1.4 + i * .035, 1.65 + i * .035)
            if f and not dark:
                p.ticket(go(1000, 1420 + i % 5 * 92, f), go(400 + i * 40, 560 + i // 5 * 110, f), None, .72)
    elif k == 2:
        t = interp(q, (6.02, r.at(1, 11, 0)), (6.8, r.at(1, 16, 0)), (6.98, r.off - 1))
        cook = q > 6
        mid = ca_bep(p, r, t, "me", 9, False, ("sau", 20) if q > 5 else None, busy=cook, labels=(10, 11, 20))
        if q < 5:  # Kafka giữ dải.
            x = 1260 + 60
            p.disc(x, mid(10) + 27, 62 + 6 * math.sin(p.t * 5), None, AMBER, 9)
        elif q < 6:
            lens(p, 660, mid(20) + 27, 66)
            lens(p, 1318, mid(10) + 27, 66)
        else:
            p.text(520, 905, "20", 110, INK)
            p.text(1540, 446, "10", 110, BEP)
    elif k == 3:  # Có người báo thì dải mới nhích.
        t = r.at(2, 20, .99)
        f = part_(q, 7.55, 7.85)
        mid = so_dong(p, 740, 214, 520, 54, 13, 9, {n: 1 for n in range(1, 21)}, 25, (10, 20), ribbon=10 + 10 * f)
        nguoi(p, "khoa", 330, 480, 1.15, 1, 1)
        may_chu(p, 1600, 720, .78, 1 if q > 7.5 else 0)
        yy = mid(10 + 10 * f) + 27
        p.line([(1344, yy), (1400, yy), (1440, 700)], BEP, 6)
        if q > 7.2:
            chu(p, 380, 262, "tới đây rồi", 60, tail=(340, 380))
        reng(p, 1600, 450, .95, 7.3 < q < 7.9)
    elif k == 4:
        reng(p, 560, 560, 2.2, True)
        p.arrow(760, 900, 570)
        c = go(0, 170, ease((p.t * .8) % 1.4))
        p.box(980, 330, 260, 480, WHITE, 16, INK, 6)
        for i in range(8):
            p.line([(1010, 370 + i * 56), (1160 + i * 37 % 50, 370 + i * 56)], FADE, 8)
        day(p, 1240, 482 + c, 1.5)
        if q > 8.35:
            p.text(1590, 560, "commit", 104, BEP)
    elif k == 5:  # Chỉ một dòng làm ví dụ, không đặt cạnh số đơn nào.
        j = 4 + int(2.2 * part_(q, 9.05, 9.4))  # Sổ mở giữa chừng, dòng trên cùng bị che.
        mid = so_dong(p, 860, 214, 620, 78, 9, 3.5, {}, 25, hot=(j,))
        if q > 9.42:
            goi(p, 5, 640, mid(6), 905, mid(6), 170, BLUE)
        if q > 9.6:
            p.text(430, mid(6) - 170, "offset", 110, BLUE)
    elif k == 6:  # Ai báo? Spring, đợi xong nguyên mẻ.
        if q < 11:
            nguoi(p, "ban", 560, 480, 1.35, 0, 1)
            lap(p, 1240, 600, 1.4)
            for i in range(4):
                p.line([(1080, 520 + i * 42), (1200 + i * 53 % 130, 520 + i * 42)], FADE, 10)
            if q > 10.1:
                hoi(p, 860, 330, 160)
        else:
            spring(p, 960, 470, 1.1, 1, "Spring")
            n = int(10.4 * part_(q, 11.25, 11.82))
            for i in range(10):
                x = 960 + (i - 4.5) * 150
                p.ticket(x, 830, None, 1.15, GREEN if i < n else WHITE)
                if i < n:
                    p.bowl(x, 822, .4, WHITE)
            reng(p, 1500, 480, 1.3, n >= 10)
            if n >= 10:
                kieu(p, "me", 420, 470, 1.1)
    elif k == 7:
        dark = q < 12.18
        f = A(p, 13.2, .3)
        ca_bep(p, r, r.off + 1 if q < 13.5 else r.at(2, 11, .5 * part_(q, 13.5, 13.95)), "me", 9, dark, ("dong", go(10.5, 11, f)) if q > 13.2 else None,
               labels=(10,) if q < 13.4 else (10, 11), mood=-1 if q < 13 else 0)
        if 12.4 < q < 13:
            ghost(p, 640, 214 + 14 + 54 * 12, 50)
        if q < 13:
            p.disc(1320, 214 + 14 + 54 * 2, 60 + 5 * math.sin(p.t * 5), None, AMBER, 9)
    else:
        down = A(p, 14.35, .3)
        nguoi(p, "ban", 1430, 470, 1.2, 0, -1)
        bung(p, 560, 440, 1.3, 0, 1, False)
        p.box(300, 800, 1320, 44, WOOD, 14, INK, 6)
        p.bowl(go(573, 830, down), go(671, 742, down), go(1.6, 1.0, down))
        if 15.1 < q < 16:
            chu(p, 760, 262, "đợi xong?", 64, tail=(650, 390))
            if q > 15.25:
                kieu(p, "me", 1010, 540, 1.15, (p.t * .55) % 1)
        if q > 16:  # Cầm lên là báo.
            f = part_(q, 16.15, 16.4)
            p.ticket(1080, go(770, 590, f), None, 1.3)
            reng(p, 1080, 420, 1.0, f >= 1)
            if q > 16.4:
                chu(p, 720, 262, "báo luôn!", 64, tail=(640, 390))


def scene_tell_before_cooking(p, v, u, L):
    q, r = p.q, L.truoc
    k = p.stage(1, 2, 3, 4, 5, 8, 10, 12, 13, 15, 16, 17, 18)
    if k == 0:
        nguoi(p, "ban", 1300, 470 + 10 * math.sin(p.t * 6) * (q > .4), 1.3, 0, -1)
        nguoi(p, "chi", 620, 470, 1.3, 1, 1)
        reng(p, 960, 420, 1.1, True)
    elif k == 1:
        trang(p, 1560, 330, 80)
        nguoi(p, "ban", 960, 420, 1.4, 0, 0)
        lap(p, 960, 760, 1.2)
        for i in range(4):
            g = clamp((q - 1.1 - i * .18) / .16)
            if g:
                p.line([(825, 690 + i * 36), (825 + (130 + i * 47 % 110) * g, 690 + i * 36)], GREEN, 10)
    elif k == 2:  # Cái chuông đổi chủ.
        f = A(p, 2.45, .35)
        spring(p, 480, 540, 1.1, 1 if f < 1 else 0, "Spring")
        bep(p, 1440, 420, 1.25, False, 0, -1)
        reng(p, go(800, 1130, f), 560 - 170 * math.sin(math.pi * f), 1.4, f >= 1)
    elif k == 3:  # Cầm đơn, reo chuông, rồi mới bắc chảo.
        a = (q - 3.05) / .3
        n, f = min(2, int(max(0, a))), clamp(a) if a < 3 else 1
        f = a - n if a < 3 else 1
        ring_, pan = .3 < f < .62, f > .62
        nguoi(p, "khoa", 960, 400, 1.3, 0, 0)
        for i in range(n, 3):
            if i > n:
                p.ticket(300 + (i - n) * 120, 800, None, 1.2)
        x = go(420, 690, clamp(f / .3))
        if not pan:
            p.ticket(x, 800 - 200 * clamp(f / .3), None, 1.3, WHITE if f < .3 else GREEN)
        reng(p, 960, 800, 1.3, ring_)
        chao(p, 1360, 800, 1.5)
        if pan:
            p.ticket(1340, 760, None, 1.0, GREEN)
            p.steam(1340, 720, p.t * .8)
        kieu(p, "truoc", 1620, 280, 1.0, f)
    elif k == 4:
        off = q > 4.6
        if off:
            toi(p, bolt=(400, 480, 1.2))
        mua(p, 90, 200, 1740, 800, 44)
        quan(p, 960, 600, 1.5, not off, not off)
    elif k == 5:  # Phát lại: dải luôn đi trước cái chảo một bước.
        t = interp(q, (5.05, r.at(1, 11, 0)), (5.6, r.at(1, 15, .99)), (5.64, r.at(1, 16, 0)), (5.88, r.off - 1), (5.9, r.off + 1), (7.35, r.off + 2),
                   (7.5, r.at(2, 17, 0)), (7.97, r.at(2, 20, 1)))
        dark = 5.89 < q < 6.3
        ca_bep(p, r, t, "truoc", 9, dark, ("dong", go(16.6, 17, A(p, 7.05, .2))) if 7.05 < q else None, labels=(15, 16) if q < 7 else (15, 16, 17),
               mood=-1 if dark else 0, busy=None if q > 7.5 or q < 6 else False)
        if 6.5 < q < 7:  # Vừa mở lên là nhìn chỗ dải.
            p.disc(1322, 214 + 14 + 54 * 8, go(130, 62, A(p, 6.5, .2)) + 5 * math.sin(p.t * 5), None, AMBER, 9)
    elif k == 6:
        t = r.at(2, 20, 1)
        glad = q > 9
        so_dong(p, 740, 214, 520, 54, 12, 9, r.cooked(t), 20, (10, 15, 20))
        j = 10 + int(10 * part_(q, 8.1, 8.9))
        if not glad:
            cham(p, 1250, 214 + 14 + 54 * (j - 9 + .5), 1.0)
        nguoi(p, "chi", 1580, 470, 1.25, 1, -1 if not glad else -1)
        nguoi(p, "ban", 370, 470, 1.25, 1 if glad else 0, 1)
        if glad:
            y = 640 - 30 * A(p, 9.35, .15)
            for c, w in ((INK, 58), (NGUOI["chi"], 44)):
                p.line([(1462, 650), (1440, 740), (1378, y + 60)], c, w)
            like(p, 1370, y, 1.5)
    elif k == 7:
        goc_bac(p, 620, 410, 1.15, -1, 1, wet=False)
        nguoi(p, "chi", 1560, 440, 1.25, 0 if q < 10.45 else -1, -1)
        if q > 11.1:
            f = A(p, 11.1, .3)
            p.ticket(go(1300, 1010, f), go(620, 330, f), None, 1.9)
            if f == 1:
                p.text(1010, 326, "16", 84)
                p.line([(885, 350), (790, 400)], AMBER, 10)
    elif k == 8:  # Chuông reo mà tô còn khô.
        p.bowl(700, 660, 3.2)
        for i in range(5):
            p.line([(560 + i * 60 + j * 12, 640 + 9 * math.sin(j + i)) for j in range(7)], WHITE, 9)
        reng(p, 1370, 560, 2.0, q > 12.15)
        if q > 12.4:
            p.tick(1590, 380, 60)
    elif k == 9:  # Dải dời qua, dòng 16 rơi lên phía trên.
        c = 15 + A(p, 13.35, .3)
        cnt = {n: 1 for n in range(1, 16)}
        up = q > 14.1
        if q > 14.6:
            cnt.update({n: 1 for n in range(17, 21) if q > 14.6 + (n - 17) * .09})
        mid = so_dong(p, 740, 214, 520, 54, 13, 9, cnt, 25, (15, 16, 17) if q > 14 else (15, 16), None, (16,) if up else (), c,
                      ("dong", 17 + 3.4 * part_(q, 14.55, 14.95)) if up else None, 0, () if up else (16,), 16 if up else None)
        nguoi(p, "khoa", 330, 430, 1.1, 0, 1)
        may_chu(p, 1600, 720, .78, 1 if q < 14 else 0)
        p.line([(1344, mid(c) + 27), (1400, mid(c) + 27), (1440, 700)], BEP, 6)
        reng(p, 1600, 480, .8, q < 13.6)
        kieu(p, "truoc")
    elif k == 10:
        dong_ho(p, 960, 560, 230, interp(q, (15, .1), (15.95, .32)))
        if q > 15.4:
            p.line([(740, 780), (740 + 440 * A(p, 15.4, .2), 780 - 440 * A(p, 15.4, .2))], RED, 26)
    elif k == 11:
        for n in range(11, 21):
            x, y = 400 + (n - 11) % 5 * 280, 400 + (n - 11) // 5 * 300
            if n == 16:
                ban_trong(p, x, y + 40, .9)
                p.text(x, y + 190, "16", 70, RED)
            else:
                ban_nho(p, x, y + 40, 220, "phở")
    elif k == 12:
        mid = so_dong(p, 640, 230, 640, 100, 7, 13, {n: 1 for n in range(1, 21) if n != 16}, 25, (15, 16, 17), hot=(16,))
        f = A(p, 17.1, .4)
        lens(p, go(1700, 1010, f), go(320, mid(16), f), 120)
    else:  # Quán đông vui, bác ngồi im.
        for i, x in enumerate((900, 1180, 1460, 1740)):
            dau_khach(p, x, 470 + 8 * math.sin(p.t * 5 + i * 2), 66, i, 0, 1)
            ban_nho(p, x, 640, 210, "phở")
        bac(p, 380, 460, 1.25, -1, 0)
        ban_trong(p, 380, 760, 1.2)
        if q > 18.35:
            cau(p, 480, 250, (430, 350))


def scene_extra_or_missing(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15)
    if k == 0:
        trang(p, 1640, 300, 70)
        j = 10 * math.sin(p.t * 8)
        nguoi(p, "chi", 520, 500 + max(0, j), 1.3, -1, 1)
        nguoi(p, "khoa", 1400, 500 + max(0, -j), 1.3, -1, -1)
        nguoi(p, "ban", 960, 560, 1.05, -1, math.sin(p.t * 3))
        w = q > .35 and int(p.t * 1.5) % 2
        noi(p, 640 if w else 1290, 260, 180, 130, 560 if w else 1370, 390)
        p.text(640 if w else 1290, 256, "!", 100, RED, count=False)
    elif k == 1:  # Năm phần đổ đi.
        nguoi(p, "chi", 470, 460, 1.35, -1, 1)
        p.box(1230, 640, 300, 320, NIGHT, 30, INK, 7)
        p.box(1200, 600, 360, 50, mix(NIGHT, WHITE, .2), 16, INK, 6)
        for i in range(5):
            f = part_(q, 1.1 + i * .09, 1.3 + i * .09)
            if f < 1:
                p.bowl(go(760 + i * 50, 1380, f), go(560, 640, f) - 240 * math.sin(math.pi * f), .95)
        if q > 1.55:
            p.text(1380, 800, "5", 150, AMBER)
    elif k == 2:
        nguoi(p, "khoa", 1530, 470, 1.25, -1, -1)
        goc_bac(p, 620, 420, 1.1, -1, 0, wet=False)
        dong_ho(p, 1160, 380, 120, interp(q, (2.2, .05), (2.95, .93)))
    elif k == 3:
        nguoi(p, "chi", 560, 480, 1.35, 0, 1)
        nguoi(p, "khoa", 1360, 480, 1.35, 0, -1)
        for x, a in ((560, 3.2), (1360, 3.45)):
            if q > a:
                p.tick(x, 940, 58)
    elif k == 4:  # Kafka lắc đầu.
        may_chu(p, 960 + 26 * math.sin(p.t * 5) * (q > 4.3), 560, 1.35, -1)
        p.bowl(330, 620, 1.4)
        ban_trong(p, 1590, 610, 1.3)
    elif k == 5:  # Đậy nắp: chín hay sống, nó không thấy.
        may_chu(p, 960, 480, 1.05, 0)
        p.box(790, 470, 340, 60, INK, 16)
        f = A(p, 5.12, .2)
        for x, raw in ((440, 0), (1480, 1)):
            p.bowl(x, 760, 1.9)
            if raw:
                for i in range(4):
                    p.disc(x - 60 + i * 40, 744, 15, "#C9574A", INK, 3)
            elif q < 5.3:
                p.steam(x, 720, p.t * .6)
            if q > 5.35:
                g = A(p, 5.35, .2)
                p.d.pieslice([w * S for w in (x - 130, 610 - 300 * (1 - g), x + 130, 900 - 300 * (1 - g))], 180, 360, FADE, INK, 6 * S)
                p.disc(x, 604 - 300 * (1 - g), 16, NIGHT)
                if g == 1:
                    hoi(p, x, 690, 100, WHITE)
    elif k == 6:  # Chỉ một con số, bếp gửi tới.
        bep(p, 420, 440, 1.2, True, 0, 1)
        may_chu(p, 1420, 600, 1.25, 1 if q > 6.55 else 0)
        f = A(p, 6.2, .35)
        x, y = go(620, 1420, f), 520 - 160 * math.sin(math.pi * f) - (200 * f)
        p.box(x - 80, y - 60, 160, 120, WHITE, 18, BEP, 9)
        p.text(x, y - 4, "10", 84, BEP)
    elif k == 7:  # Hai thứ tự, tia sét rơi vào giữa, hai hậu quả.
        for i, (y, a) in enumerate(((390, 7), (770, 8))):
            if q < a + .05:
                continue
            f = q - a
            hit = f > .45
            for j, x in enumerate((420, 860)):
                bell = j != i
                if f > .08 + j * .14:
                    faint = hit and j == 1
                    if bell:
                        reng(p, x, y, 1.25, not faint and i == 1 and f < .4) if not faint else chuong(p, x, y, 1.25, True)
                    elif faint:
                        ban_trong(p, x, y + 30, .9)
                    else:
                        p.bowl(x, y, 1.4)
            p.arrow(560, 700, y)
            if hit:
                set_(p, 640, y - 10, .95)
                p.arrow(1040, 1200, y)
                if f > .62:
                    if i == 0:
                        for d in (0, 170):
                            p.bowl(1340 + d, y, 1.2)
                    else:
                        ban_trong(p, 1420, y + 10, 1.1)
    elif k == 8:
        bung(p, 960, 420, 1.45, -1, 0)
        for i in range(10):
            a = i * math.pi / 5 + .2
            r0 = 330 + 26 * math.sin(p.t * 9 + i)
            if -.8 < math.sin(a) < .75:
                p.line([(960 + r0 * math.cos(a), 520 + r0 * .8 * math.sin(a)), (960 + (r0 + 100) * math.cos(a), 520 + (r0 + 100) * .8 * math.sin(a))], AMBER, 13)
    elif k == 9:
        ban_trong(p, 960, 620, 2.0)
        for i in range(3):
            p.disc(900 + i * 60, 380, 15, mix(FADE, PAPER, clamp(part_(q, 10.4, 10.9))))
    elif k == 10:
        f = .8 * math.sin(p.t * 1.3)
        a, b = can(p, 1180, 560, f, .95)
        p.bowl(a[0], a[1] - 60, 1.3)
        ban_trong(p, b[0], b[1] - 100, .85)
        nguoi(p, "ban", 370, 480, 1.25, 0, 1)
    elif k == 11:
        if q < 12.45:  # Tô dư mời anh bảo vệ.
            f = A(p, 12.1, .25)
            nguoi(p, "chi", 480, 460, 1.25, 1, 1)
            man(p, 1380, 460, "#3E6D6A", 1.25, False, 1 if f == 1 else 0, -1)
            p.box(1268, 350, 224, 50, "#2F5452", 14, INK, 6)
            p.box(1296, 316, 168, 50, "#2F5452", 20, INK, 6)
            p.box(1240, 394, 150, 18, INK, 8)
            p.bowl(go(660, 1200, f), 700, 1.3)
            p.steam(go(660, 1200, f), 670, p.t * .6)
        else:  # Người khách bỏ đi luôn.
            f = part_(q, 12.5, 12.97)
            p.box(1480, 280, 270, 560, mix(WOOD, WHITE, .3), 10, INK, 7)
            p.box(1506, 308, 218, 530, mix(BLUE, WHITE, .75), 4)
            bac(p, go(800, 1560, f), go(430, 520, f), go(1.25, .8, f), -1, 1)
            ban_trong(p, 480, 660, 1.3)
    elif k == 12:  # Trừ tiền hai lần.
        x, y = 960, 470
        p.box(x - 290, y - 170, 580, 350, BLUE, 34, INK, 8)
        p.box(x - 290, y - 100, 580, 66, INK)
        p.box(x - 240, y + 30, 110, 80, AMBER, 12, INK, 4)
        for i, a in enumerate((13.2, 13.55)):
            f = A(p, a, .2)
            if f:
                xx = x - 170 + i * 340
                p.disc(xx, 660 + 170 * f, 74, AMBER, INK, 7)
                p.line([(xx - 34, 660 + 170 * f), (xx + 34, 660 + 170 * f)], WHITE, 18)
        if q > 13.75:
            p.box(x + 60, 740, 220, 184, None, 30, RED, 10)
    elif k == 13:
        f = .25 if q < 14.4 else go(.25, 1.0, A(p, 14.4, .3))
        a, b = can(p, 1180, 560, f, .9)
        p.bowl(a[0], a[1] - 55, 1.2)
        ban_trong(p, b[0], b[1] - 90, .75)
        nguoi(p, "chi", 380, 480, 1.25, -1 if q < 14.5 else 0, 1)
        if q > 14.55:
            chu(p, 470, 262, "thà dư", 68, tail=(420, 370))
        elif q < 14.4:
            cau(p, 470, 262, (420, 370))
    else:
        nguoi(p, "chi", 400, 470, 1.25, 0, 1)
        nguoi(p, "ban", 1560, 470, 1.25, 0, -1)
        for i in range(5):
            f = part_(q, 15.3 + i * .08, 15.45 + i * .08) if i else 0
            p.bowl(780 + i * 105, 640, .85) if f < .5 else None
        p.box(700, 690, 580, 34, WOOD, 12, INK, 5)


def scene_one_by_one(p, v, u, L):
    q, r = p.q, L.don
    k = p.stage(1, 2, 5, 6, 7, 8, 9, 11, 12, 13, 14)

    def hang(y, n, each, bad=()):
        for i in range(10):
            x = 260 + i * 140
            p.ticket(x, y, None, 1.1, AMBER if i in bad else GREEN if i < n else WHITE)
            if i < n:
                p.bowl(x, y - 8, .38, WHITE)
            if each and i < n:
                chuong(p, x, y + 110, .55)
    if k == 0:
        n = int(5.2 * part_(q, .1, .4))
        hang(560, n, False, range(5) if q > .7 else ())
        chuong(p, 1745, 550, 1.2, True)
        if .45 < q:
            set_(p, 260 + 5 * 140 - 70, 380, .7)
        if q > .72:
            p.text(540, 760, "5", 150, AMBER)
    elif k == 1:
        f = part_(q, 1.15, 1.9) * 10
        hang(480, int(f), True)
        c = min(9, int(f))
        if 0 < f:
            reng(p, 260 + max(0, c - (f < 10)) * 140, 590, .55, True)
        kieu(p, "don", 960, 820, 1.2)
    elif k == 2:
        t = interp(q, (2.08, r.at(1, 11, 0)), (2.7, r.at(1, 15, .999)), (2.75, r.at(1, 16, 0)), (2.9, r.off - 1), (2.93, r.off + 1), (4.35, r.off + 2),
                   (4.4, r.at(2, 16, 0)), (4.7, r.at(2, 16, .99)), (4.97, r.at(2, 20, 1)))
        dark = 2.92 < q < 4.08
        mid = ca_bep(p, r, t, "don", 9, dark, ("dong", 16) if q > 4.15 else None, labels=(15, 16), mood=-1 if dark else 0)
        if 3.2 < q < 4:
            p.disc(1322, mid(15) + 27, 62 + 6 * math.sin(p.t * 5), None, AMBER, 9)
    elif k == 3:  # 25 đơn, mỗi đơn đúng một tô.
        n = int(25.4 * part_(q, 5.08, 5.5))
        c = r.cooked(1e9)
        for i in range(25):
            x, y = 420 + i % 5 * 270, 270 + i // 5 * 146
            p.box(x - 115, y - 58, 230, 116, mix(GREEN, WHITE, .74) if i < n else WHITE, 18, INK, 5)
            if i < n:
                for j in range(c[i + 1]):
                    p.bowl(x, y - 6, .66)
        if q > 5.6:
            p.text(1740, 560, "25", 130, GREEN)
    elif k == 4:
        nguoi(p, "chi", 960, 470 - 16 * abs(math.sin(p.t * 5)), 1.5, 1, 0)
        for c, w in ((INK, 66), (NGUOI["chi"], 52)):
            p.line([(1100, 680), (1160, 780), (1268, 740)], c, w)
        like(p, 1290, 650, 1.7)
        p.tick(620, 640, 66)
    elif k == 5:  # Bưng ra rồi, chưa kịp báo.
        nguoi(p, "khoa", 400, 450, 1.25, 0, 1)
        nguoi(p, "ban", 1620, 470, 1.15, 0 if q < 7.6 else -1, -1)
        f = A(p, 7.45, .15)
        p.bowl(go(600, 860, f), 640, 1.4)
        if f:
            p.steam(go(600, 860, f), 610, p.t * .6)
        if q > 7.62:
            chuong(p, 1260, 630, 1.2, q > 7.75)
        if q > 7.75:
            set_(p, 1060, 600, 1.1)
        if q > 7.85:
            hoi(p, 1060, 330, 150)
        kieu(p, "don", 1000, 900, .8)
    elif k == 6:
        p.bowl(720, 600, 2.0)
        f = A(p, 8.3, .3)
        if f:
            p.bowl(720 + 480 * f, 600, 2.0)
            p.steam(720 + 480 * f, 560, p.t * .6)
            p.box(720 + 480 * f - 170, 440, 340, 330, None, 30, AMBER, 10)
    elif k == 7:  # Kẽ hở hẹp giữa tô và chuông.
        g = 34 * A(p, 9.12, .3)
        if q > 9.55:
            p.box(930 - g, 420, 2 * g, 330, mix(RED, WHITE, .35 + .2 * math.sin(p.t * 6)) if q < 10 else mix(RED, WHITE, .72))
        p.box(150 - g + 34, 420, 746, 330, mix(GREEN, WHITE, .7), 20, INK, 6)
        p.box(930 + g, 420, 746, 330, mix(AMBER, WHITE, .6), 20, INK, 6)
        p.bowl(520, 570, 1.8)
        reng(p, 1310, 565, 1.7, q > 10.72)
        if q < 10:
            d = 12 * math.sin(p.t * 4)
            p.poly([(930, 400 - d), (894, 330 - d), (966, 330 - d)], RED)
            p.poly([(930, 770 + d), (894, 840 + d), (966, 840 + d)], RED)
        else:
            f = A(p, 10.2, .12)
            if f:  # Sét rơi vào lúc đang nấu, không trúng kẽ.
                set_(p, 300, go(100, 390, f), 1.0)
            h = part_(q, 10.4, 10.7)
            p.line([(300, 850), (go(300, 1310, h), 850)], BEP, 14)
            p.disc(go(300, 1310, h), 850, 24, BEP, INK, 5)
    elif k == 8:  # Mỗi đơn một chuyến chạy đi báo.
        nguoi(p, "sep", 260, 440, 1.0, -1, 1)
        may_chu(p, 1640, 560, .9, 0)
        a = p.t * .55 % 1
        x = go(640, 1330, 2 * a if a < .5 else 2 - 2 * a)
        nguoi(p, "khoa", x, 440 + 12 * abs(math.sin(p.t * 9)), .95, 0, 1 if a < .5 else -1)
        if a < .5:
            chuong(p, x + 90, 610, .7)
        n = 4 + int(14 * part_(q, 11.45, 11.95))
        for i in range(n):
            p.ticket(200 + i * 94, 900 - (i % 2) * 10, None, .8)
        kieu(p, "don", 960, 240, .8)
    elif k == 9:
        p.disc(960, 580, 250, WHITE, INK, 14)
        p.box(925, 280, 70, 60, NIGHT, 12, INK, 6)
        a = p.t * 1.3
        p.line([(960, 580), (960 + 210 * math.sin(a), 580 - 210 * math.cos(a))], mix(FADE, WHITE, .3), 14)
        hoi(p, 960, 590, 300)
    elif k == 10:
        f = A(p, 13.4, .25)
        nguoi(p, "ban", 460, 470, 1.25, 0, 1)
        if f < 1:
            kieu(p, "don", go(1250, 2300, f), 560, 1.9)
        if f > 0:
            kieu(p, "me", go(-300, 1250, f) if f < 1 else 1250, 560, 1.9)
    else:
        nguoi(p, "sep", 560, 480, 1.3, 1, 1)
        p.disc(560, 262, 48, AMBER, INK, 5)
        for i in range(5):
            a = math.pi + i * math.pi / 4
            p.line([(560 + 64 * math.cos(a), 262 + 64 * math.sin(a)), (560 + 90 * math.cos(a), 262 + 90 * math.sin(a))], AMBER, 9)
        f = A(p, 14.5, .35)
        if f:
            man(p, go(2150, 1330, f), 480, PHU, 1.3, False, 1, -1, True)
            p.poly([(go(2150, 1330, f) + dx * 1.3, 480 + dy * 1.3) for dx, dy in ((-62, 92), (62, 92), (0, 150))], AMBER)


def scene_the_helper(p, v, u, L):
    q, r = p.q, L.phu
    k = p.stage(2, 3, 5, 6, 7, 11, 12, 13, 15)

    def chuyen(y=0):
        """Khoa lật sổ, đưa đơn ra sau lưng cho người phụ."""
        a = (p.t * 1.1) % 1
        nguoi(p, "khoa", 860, 440, 1.2, 0, -1 if a < .4 else 1)
        bep(p, 1450, 440, 1.2, True, 0, -1, "phu")
        p.box(360, 560, 300, 340, WHITE, 16, INK, 6)
        for i in range(6):
            p.line([(395, 605 + i * 50), (570 + i * 31 % 50, 605 + i * 50)], FADE, 9)
        p.line([(510, 566), (510, 894)], mix(FADE, WHITE, .5), 4)
        x = go(520, 860, a / .45) if a < .45 else go(860, 1250, (a - .45) / .55)
        p.ticket(x, 700 - 60 * math.sin(math.pi * a), None, 1.1)
        n = 1 + int(5 * part_(q, 1.2, 1.95))
        for i in range(n):
            p.ticket(1210, 900 - i * 16, None, .9)
    if k == 0:
        chuyen()
    elif k == 1:  # Hàm nhận đơn giao việc rồi trả về ngay.
        khoi(p, 620, 580, 520, 520)
        p.text(620, 375, "hàm", 66)
        p.line([(400, 430), (840, 430)], FADE, 5)
        khoi(p, 1430, 580, 480, 520, mix(PHU, WHITE, .4))
        p.text(1430, 375, "luồng khác", 66)
        chao(p, 1420, 690, 1.5)
        f = part_(q, 2.15, 2.55)
        x = go(150, 620, f / .5) if f < .5 else go(620, 1410, (f - .5) / .5)
        p.ticket(x, go(560, 640, f), None, 1.3)
        if f == 1:
            p.steam(1410, 590, p.t * .8)
        if q > 2.62:
            g = part_(q, 2.62, 2.85)
            p.line([(620, 720), (620, 720 + 90 * g)], GREEN, 16)
            p.line([(620, 790), (620 - 420 * g, 790)], GREEN, 16) if g > .3 else None
            if g == 1:
                p.poly([(150, 790), (206, 754), (206, 826)], GREEN)
    elif k == 2:
        n = q < 4
        t = interp(q, (4.1, r.handed[0]), (4.32, r.handed[-1] + 1)) if not n else 1
        nguoi(p, "khoa", 330, 460, 1.15, 0, 1)
        so_tram(p, r, t, rows=11, hand=not n, ribbon=None)
        man(p, 1600, 460, PHU, 1.15, False, 0, -1, True)
        p.poly([(1600 + dx * 1.15, 460 + dy * 1.15) for dx, dy in ((-62, 92), (62, 92), (0, 150))], AMBER)
        if n:
            if q > 3.4:
                p.text(470, 900, "100", 110)
        else:
            g = bisect_right(r.handed, t)
            for i in range(g // 5):
                p.ticket(1510 + i % 3 * 90, 930 - i // 3 * 36, None, .85)
    elif k == 3:
        x, y = 960, 570
        p.box(x - 330, y - 330, 660, 640, INK, 40)
        p.box(x - 300, y - 300, 600, 580, WHITE, 24)
        for i in range(24):
            f = A(p, 5.08 + i * .022, .06)
            a, b = x - 225 + i % 6 * 90, y - 230 + i // 6 * 140
            p.ticket(a, b, None, .6)
            if f:
                p.tick(a + 22, b + 26, 24)
        for i in range(6):
            a = p.t * 1.2 + i * 1.05
            r0 = 470 + 20 * math.sin(p.t * 3 + i)
            xx, yy = x + r0 * math.cos(a), y - 20 + 300 * math.sin(a)
            p.line([(xx - 20, yy), (xx + 20, yy)], AMBER, 9)
            p.line([(xx, yy - 20), (xx, yy + 20)], AMBER, 9)
    elif k == 4:
        bep(p, 960, 430, 1.4, True, -1, 0, "phu")
        for side in (-1, 1):
            pts = [(960 + side * 140, 640), (960 + side * 190, 720), (960 + side * (60 if side > 0 else 40), 790)]
            p.line(pts, INK, 56)
            p.line(pts, PHU, 42)
            p.disc(*pts[-1], 30, SKIN, INK, 5)
        for i in range(30):
            p.ticket(330 + i % 3 * 110, 920 - i // 3 * 48, None, .95)
    elif k == 5:  # Dải ở sau đơn 100 trong lúc mới nấu đơn thứ hai.
        t = interp(q, (7.05, r.at(1, 1, 0)), (7.4, r.at(1, 2, .1)), (7.95, r.at(1, 2, .95)), (8.05, r.at(1, 3)), (8.6, r.at(1, 76, .1)), (8.8, r.off - 1), (8.82, r.off + 1),
                   (9.45, r.off + 2), (9.5, r.at(2, 101, 0)), (9.95, r.at(2, 105, 1)), (11, r.at(2, 105, 1)))
        dark = 8.81 < q < 9.12
        if dark:
            toi(p, 60, 196, 520, 780, (150, 380, .8))
        lost = r.never[:1 + int(25 * part_(q, 10.15, 10.6))] if q > 10.1 else ()
        spot = so_tram(p, r, t, hand=True, never=lost,
                       finger=101 if 9.3 < q < 10 else None, pulse=1 if 7.4 < q < 8 else 0, ribbon=100 if q >= 10 else "that")
        busy = r.cooking(t) is not None and not dark
        bep(p, 330, 430, 1.1, busy, -1 if dark else 0, 1, "phu")
        may_chu(p, 1750, 740, .62, 0)
        kieu(p, "me", 1640, 270, .9)
        c = r.mark(t)
        if c:
            yy = 196 + 14 + 62 * c / 10 if q < 10 else 830
            p.line([(1372, yy), (1520, yy), (1622, 800)], BEP, 6)
        if q < 8:
            goi(p, 2, 550, 262, *spot(2))
            if q > 7.6:
                goi(p, 100, 1400, 690, 1330, 822, 84, BEP)
        elif 8.5 < q < 8.82 or 9.1 > q > 8.82 or 10.1 < q < 11:
            goi(p, 76, 1410, 560, *spot(76), color=RED if q > 10 else INK)
        if q > 10.45:
            goi(p, 100, 1400, 690, *spot(100), 84, RED)
        if 9.5 < q < 10:
            goi(p, 101, 366, 890, 474, 868)
        if q > 10.6:
            p.text(1650, 470, "25", 150, RED)
    elif k == 6:
        for i in range(25):
            x, y = 330 + i % 7 * 210, 290 + i // 7 * 180
            f = A(p, 11.05 + i * .022, .1)
            if f:
                if i == 0:
                    bac(p, x, y, .62, -1, 0)
                else:
                    dau_khach(p, x, y + 6 * math.sin(p.t * 2 + i), 51, i, 0, -1)
    elif k == 7:  # Lật cả log, không dòng nào đỏ.
        man_hinh(p, 460, 220, 1000, 720, roll=q * 40, n=11)
        a = p.t * .9
        x, y = 960 + 300 * math.sin(a), 560 + 200 * math.sin(a * 1.7)
        lens(p, x, y, 110)
        p.disc(x, y, 110, None, WHITE, 12)
        if q > 12.6:
            p.text(1650, 560, "0", 200, RED)
    elif k == 8:
        nguoi(p, "khoa", 700, 480, 1.4, -1, 1)
        for side in (-1, 1):
            w = 10 * math.sin(p.t * 9 + side)
            pts = [(700 + side * 140, 690), (700 + side * 210, 640), (700 + side * 230 + w, 520)]
            p.line(pts, INK, 58)
            p.line(pts, NGUOI["khoa"], 44)
            p.disc(*pts[-1], 33, SKIN, INK, 5)
        if q < 14:
            chuong(p, 1380, 560, 2.0, q > 13.4)
        else:
            chu(p, 1290, 330, "nhận rồi", 84, tail=(850, 470))
            p.ticket(1290, 620 - 12 * abs(math.sin(p.t * 3)), None, 2.2)
    else:
        chu(p, 960, 480, "xong rồi", 130, tail=(960, 820))
        ghost(p, 960, 900, 70)
        hoi(p, 960, 900, 100)


def scene_return_means_done(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 3, 4, 5, 6, 8)

    def ham(x, y, w=560, h=600):
        khoi(p, x, y, w, h)
        p.box(x - w / 2, y - h / 2, w, 74, GREEN, 24, INK, 6)
        p.text(x, y - h / 2 + 35, "Spring", 46, WHITE)
        for i in range(5):
            p.line([(x - w / 2 + 60, y - h / 2 + 140 + i * 78), (x - w / 2 + 60 + 150 + i * 61 % 130, y - h / 2 + 140 + i * 78)], FADE, 12)
    if k == 0:
        nguoi(p, "ban", 960, 520, 1.6, -1 if q > .4 else 0, 0)
        f = A(p, .05, .3)
        chu(p, 960, go(180, 285, f) if f < 1 else 285, "xong rồi", 84, tail=(960, 390))
        if q > .55:
            hoi(p, 1330, 480, 180)
    elif k == 1:  # Con trỏ chạy tới dòng cuối, trả về, chuông tự reo.
        ham(720, 580)
        i = min(4, int(5 * part_(q, 1.15, 1.6)))
        y = 580 - 300 + 140 + i * 78
        p.poly([(480, y), (446, y - 24), (446, y + 24)], AMBER)
        out = q > 1.62
        if out:
            p.arrow(1010, go(1030, 1200, A(p, 1.62, .1)) + 30, 742)
        reng(p, 1400, 720, 2.0, out)
        if out:
            p.tick(1400, 470, 70)
    elif k == 2:  # Trong hàm chỉ có tay chuyền; nó nhắm mắt không thấy cái chảo.
        spring(p, 520, 560, 1.4, 1, "Spring")
        for i in (-1, 1):
            p.disc(520 + i * 78, 594, 24, WHITE)
            p.line([(520 + i * 78 - 26, 594), (520 + i * 78 + 26, 594)], INK, 8)
        man(p, 1420, 430, PHU, 1.25, False, 0, -1, True)
        p.poly([(1420 + dx * 1.25, 430 + dy * 1.25) for dx, dy in ((-62, 92), (62, 92), (0, 150))], AMBER)
        chao(p, 1440, 760, 1.3)
        f = A(p, 2.25, .4)
        p.ticket(go(880, 1420, f), go(560, 720, f) - 80 * math.sin(math.pi * f), None, 1.3)
        p.line([(1000, 260), (1000, 940)], FADE, 8)
    elif k == 3:  # Câu nói đổi nghĩa dọc đường.
        nguoi(p, "khoa", 300, 560, 1.2, 0, 1)
        may_chu(p, 1600, 640, .95, 1 if q > 3.6 else 0)
        f = part_(q, 3.25, 3.6)
        spring(p, 960, 640, .8, 1, "Spring")
        if f < .5:
            chu(p, go(330, 900, f * 2), 330, "nhận rồi", 70, tail=(go(330, 900, f * 2) - 10, 440))
        else:
            chu(p, go(900, 1500, f * 2 - 1), 330, "xong rồi", 70, color=RED, tail=(go(900, 1500, f * 2 - 1) + 20, 440))
        if q > 3.7:
            p.bowl(1600, 890, 1.0)
            hoi(p, 1740, 880, 90)
    elif k == 4:  # Đợi có tô rồi mới trả về.
        x = (300, 760, 1220, 1640)
        f = (q - 4.3) / .6
        bep(p, x[1], 420, 1.15, .1 < f < .62, 0, 0, "phu")
        nguoi(p, "khoa", x[0], 420, 1.15, 0, 1)
        if f < .1:
            p.ticket(go(x[0] + 100, x[1], clamp((q - 4.1) / .25)), 700, None, 1.2)
        elif f > .62:
            g = clamp((f - .62) / .2)
            p.bowl(go(x[1] + 60, x[2], g), 700, 1.6)
            p.steam(go(x[1] + 60, x[2], g), 670, p.t * .6)
        else:
            dong_ho(p, x[2], 420, 110, clamp(f / .62) * .9)
        reng(p, x[3], 680, 1.6, f > .86)
        if f > .86:
            p.tick(x[3], 440, 60)
        p.box(120, 860, 1680, 40, WOOD, 14, INK, 6)
    elif k == 5:
        f = part_(q, 5.35, 5.97)
        for i in range(5):
            x = 260 + i * 350
            dau_khach(p, x, 690, 62, i, 0, -1)
            ban_nho(p, x, 850, 220)
        x = go(120, 1700, f)
        nguoi(p, "chi", x, 330 + 14 * abs(math.sin(p.t * 5)), .85, -1, 0)
        if q < 5.35:
            p.tick(1700, 330, 54)
            lap(p, 1500, 330, .7)
    elif k == 6:
        nguoi(p, "ban", 620, 480, 1.2, -1, 0)
        lap(p, 620, 790, .95)
        for i in range(3):
            a = p.t * 1.5 + i * 2.1
            chuong(p, 620 + 210 * math.cos(a), 300 + 44 * math.sin(a), .5)
        nguoi(p, "dong", go(1400, 1290, A(p, 6.45, .3)), 480 + (8 * math.sin(p.t * 4) if q > 7 else 0), 1.2, 1 if q > 7 else -1 if q > 6.5 else 0, -1)
        p.box(330, 900, 1300, 40, WOOD, 12, INK, 6)
        if q > 7.1:
            chu(p, 1310, 250, "tự lưu?", 72, tail=(1300, 370))
        if q > 7.45:
            kieu(p, "tu", 960, 640, .95 * A(p, 7.45, .15) + .01)
    else:
        nguoi(p, "dong", 480, 480, 1.3, 1, 1)
        cong_to(p, 1310, 560 + 8 * math.sin(p.t * 4), False, 1.2)
        h = go(1080, 850, A(p, 8.15, .3)) + 12 * math.sin(p.t * 5)
        p.poly([(1310, h), (1270, h + 60), (1350, h + 60)], AMBER)
        if q > 8.5:
            for i in range(10):
                a = i * math.pi / 5 + .3
                p.line([(1310 + 360 * math.cos(a), 560 + 250 * math.sin(a)), (1310 + 410 * math.cos(a), 560 + 285 * math.sin(a))], AMBER, 10)


def scene_autosave(p, v, u, L):
    q, r = p.q, L.tu
    k = p.stage(1, 2, 3, 4, 5, 6, 8, 10, 11, 12)
    if k == 0:
        man_hinh(p, 380, 250, 1160, 480, hot=3, name="enable.auto.commit" if q > .25 else None, n=7, size=72)
        cong_tac(p, 960, 850, False)
        if q > .72:
            hoi(p, 1130, 850, 110)
    elif k == 1:  # Năm giây một nhịp, đúng lúc bếp quay lại lật sổ.
        cong_tac(p, 280, 260, q > 1.1)
        a = p.t * .32 % 1 if q > 1.15 else 0
        hit = a > .82
        dong_ho(p, 480, 620, 190, min(1, a / .82), n=5)
        if q > 1.3:
            p.text(480, 890, "5 giây", 70)
        nguoi(p, "khoa", 1000, 470, 1.15, 0, 1 if hit else 0)
        p.box(1240, 330, 300, 460, WHITE, 16, INK, 6)
        for i in range(7):
            p.line([(1275, 385 + i * 58), (1430 + i * 37 % 60, 385 + i * 58)], FADE, 9)
        n = int(p.t * .32) % 4
        day(p, 1540, 414 + 87 * n, 1.4, hot=1 if hit else 0)
        if hit:
            reng(p, 1390, 880, .8, True)
        kieu(p, "tu", 1640, 250, .8, a)
    elif k == 2:
        man(p, 640, 470, THO_DIEN, 1.35, False, 1, 1)
        p.d.pieslice([w * S for w in (640 - 120, 470 - 132, 640 + 120, 470 + 90)], 180, 360, AMBER, INK, 7 * S)
        p.box(500, 430, 280, 22, AMBER, 8, INK, 5)
        for d in (0, 130):
            p.line([(1150 + d, 920), (1210 + d, 250)], mix(WOOD, INK, .3), 18)
        for i in range(7):
            p.line([(1160 + i * 9, 850 - i * 90), (1290 + i * 9, 850 - i * 90)], mix(WOOD, INK, .3), 14)
        p.line([(1000, 280), (1300, 270 + 10 * math.sin(p.t * 2)), (1800, 300)], INK, 12)
        if int(p.t * 3) % 2:
            p.poly([(1310 + dx, 270 + dy) for dx, dy in ((0, -40), (12, -12), (40, 0), (12, 12), (0, 40), (-12, 12), (-40, 0), (-12, -12))], AMBER)
    elif k == 3:  # Báo trước: tắt bằng công tắc, không phải tia sét.
        on = q < 3.65
        man(p, 380, 480, THO_DIEN, 1.1, False, 1, 1)
        p.d.pieslice([w * S for w in (282, 372, 478, 554)], 180, 360, AMBER, INK, 6 * S)
        chu(p, 560, 270, "tắt nha", 64, tail=(440, 400))
        quan(p, 1010, 600, 1.2, on, False)
        p.box(1470, 440, 180, 260, WHITE, 24, INK, 7)
        y = go(480, 590, A(p, 3.55, .15))
        p.box(1505, 470, 110, 200, mix(FADE, WHITE, .4), 14, INK, 4)
        p.box(1512, y, 96, 72, GREEN if on else NIGHT, 12, INK, 5)
    elif k == 4:  # Phát lại tới đơn 80; dải nằm lại ở 50.
        t = interp(q, (4.03, r.at(1, 41, 0)), (4.55, r.at(1, 80, .99)), (4.6, r.done[1][80] + 1))
        spot = so_tram(p, r, t)
        if r.cooked(t).get(80):
            goi(p, 80, 1400, 672, *spot(80))
        if q < 4.62:
            bep(p, 330, 430, 1.1, r.cooking(t) is not None, 0, 1)
        else:
            nguoi(p, "khoa", 330, 430, 1.1, 1, 0)
            d = 26 * math.sin(p.t * 8)
            p.box(280 + d, 640, 110, 90, WHITE, 14, INK, 5)
            for i in (0, 1):
                p.disc(286 + i * 96 + d * (1 - 2 * i) * .3, 690, 25, SKIN, INK, 5)
        kieu(p, "tu", 1640, 270, .9, ((t - r.at(1, 1, 0)) / 5000) % 1)
        c = r.mark(t)
        if c:
            p.line([(1372, 210 + 6.2 * c), (1430, 210 + 6.2 * c), (1500, 720)], BEP, 6)
        may_chu(p, 1640, 740, .72, 0)
    elif k == 5:
        quan(p, 760, 600, 1.3, False, False)
        nguoi(p, "khoa", 1330, 470, 1.25, 1, -1)
        trang(p, 1660, 300, 60)
        p.tick(1040, 380, 56)
    elif k == 6:
        t = interp(q, (6.05, r.off + 1), (6.4, r.on), (6.45, r.at(2, 51, 0)), (6.8, r.at(2, 80, .99)), (6.85, r.done[2][80] + 1))
        seven = q > 7
        n = len([o for o in r.twice if r.done[2][o] <= t])
        spot = so_tram(p, r, t, finger=51 if 6.3 < q < 7 else None, pulse=1 if seven else 0)
        bep(p, 330, 430, 1.1, r.cooking(t) is not None and q > 6.35, -1 if q > 6.7 else 0, 1)
        if seven:
            p.disc(1380, 196 + 14 + 62 * 5, 78 + 6 * math.sin(p.t * 5), None, AMBER, 10)
        p.line([(1372, 520), (1430, 520), (1500, 720)], BEP, 6)
        may_chu(p, 1640, 740, .72, 0)
        kieu(p, "tu", 1640, 270, .9, 0)
        goi(p, 80, 1400, 672, *spot(80))
        if seven:
            goi(p, 50, 1420, 388, *spot(50), color=BEP)
        elif q > 6.4:
            goi(p, 51, 566, 660, *spot(51))
        if q > 6.5:
            p.text(330, 890, n, 150, AMBER)
    elif k == 7:  # Trao sổ đi rồi mới cầm tới dải: không còn chỗ kẹp.
        f = A(p, 8.25, .3)
        nguoi(p, "khoa", 480, 450, 1.35, -1 if q > 9.2 else 0, 1)
        may_chu(p, 1530, 640, 1.1, 0)
        x, y = go(900, 1530, f), go(560, 330, f) - 90 * math.sin(math.pi * f)
        if f == 1:  # Chỗ quyển sổ vừa nằm.
            for i in range(20):
                a, b = i / 20, (i + .55) / 20
                rim = lambda u: (790 + 220 * u * 4, 410) if u < .25 else (1010, 410 + 300 * (u - .25) * 4) if u < .5 else (1010 - 220 * (u - .5) * 4, 710) if u < .75 else (790, 710 - 300 * (u - .75) * 4)
                p.line([rim(a), rim(b)], FADE, 7)
        k_ = go(1, .72, f)
        p.box(x - 110 * k_, y - 150 * k_, 220 * k_, 300 * k_, WHITE, 14, INK, 6)
        for i in range(6):
            p.line([(x - 80 * k_, y + (-110 + i * 44) * k_), (x + (10 + i * 31 % 50) * k_, y + (-110 + i * 44) * k_)], FADE, 8)
        if q > 8.62:
            h = A(p, 8.62, .2)
            reach = abs(math.sin(p.t * 1.6)) if 9.15 < q else 0
            hx, hy = go(620, 730 + 110 * reach, h), go(900, 600 + 40 * reach, h)
            for c, w in ((INK, 56), (NGUOI["khoa"], 42)):
                p.line([(610, 660), (650, 760), (hx, hy)], c, w)
            day(p, hx + 34, hy - 10, 1.9)
            p.disc(hx, hy, 32, SKIN, INK, 5)
        if q > 9.5:
            hoi(p, 900, 830, 130)
    elif k == 8:
        mam(p, 960, 800, 30, 1.3)
        p.text(960, 340, "30", 170, AMBER)
        if q > 10.5:
            a = 26 * math.sin(p.t * 2.2)
            p.text(1290, 330 + a * .5, "?", 150, FADE)
    elif k == 9:  # Lưu dày và lưu thưa: tắt ở đâu thì làm lại từ vạch gần nhất.
        cut = 1370
        for i, (y, step) in enumerate(((410, 90), (720, 420))):
            if i and q < 11.35:
                continue
            p.line([(230, y), (1700, y)], INK, 12)
            last = 230
            for x in range(230, cut, step):
                p.poly([(x - 14, y - 74), (x + 14, y - 74), (x + 14, y + 4), (x, y - 12), (x - 14, y + 4)], BEP)
                last = x
            f = A(p, 11.2 + i * .35, .2)
            if f:
                p.box(cut - (cut - last) * f, y + 26, max(20, (cut - last) * f), 62, AMBER, 14, INK, 5)
            set_(p, cut, y - 60, .5)
    else:
        f = part_(q, 12.02, 12.28)
        nguoi(p, "ban", 1430, 460, 1.2, -1, -1)
        sit = A(p, 14.15, .3)
        x = go(-100, 620, f) if q < 14 else go(620, 900, sit)
        nguoi(p, "chi", x, 420 + 60 * sit, 1.25, -1, 1)
        p.box(*((1000, 830, 700) if q < 14.1 else (640, 850, 1080)), 40, WOOD, 12, INK, 6)
        if q < 14.1:
            if q > 12.9:
                mam(p, 1330, 804, 30, .62)
            else:
                mam(p, x + go(60, 650, A(p, 12.6, .3)), go(700, 804, A(p, 12.6, .3)), 30, .62)
        else:
            lap(p, 1180, 750, 1.0)
            for i in range(4):
                p.line([(1070, 690 + i * 32), (1160 + i * 47 % 110, 690 + i * 32)], FADE, 8)
        if 13.1 < q < 14:
            cau(p, 700, 220, (660, 320))


def scene_wrong_culprit(p, v, u, L):
    q = p.q
    k = p.stage(2, 3, 4, 6, 8, 9, 11)
    if k == 0:  # Chị dò từng dòng, gõ vào một dòng.
        nguoi(p, "ban", 250, 480, 1.1, -1, 1)
        nguoi(p, "chi", 1690, 480, 1.05, 0, -1)
        line = interp(q, (.1, 0), (.95, 3), (1.45, 5.4)) if q < 1.5 else 5
        found = q > 1.5
        man_hinh(p, 480, 230, 960, 690, 5 if found else None, 0, "từ đầu" if q > 1.72 else None, None, 9, RED, 80)
        cy = 230 + 20 + 650 / 9 * (line + .5)
        d = 14 * abs(math.sin(p.t * 9)) if found else 0
        cham(p, 1330 + d, cy + (0 if found else 0), .9)
    elif k == 1:  # Lý lẽ của chị: quay về đầu hoài.
        nguoi(p, "chi", 420, 470, 1.25, -1, 1)
        nguoi(p, "ban", 1600, 470, 1.15, -1, -1)
        dan(p, 1010, 420, "dau", 1.15)
        a = (p.t * .5) % 1
        for i in range(6):
            p.ticket(740 + i * 108, 800, None, .85, AMBER if a * 6 > i else WHITE)
        p.line([(1330, 720), (1330, 670), (720, 670), (720, 706)], RED, 9)
        p.poly([(720, 740), (694, 700), (746, 700)], RED)
    elif k == 2:
        man_hinh(p, 330, 290, 1260, 560, hot=3, name="auto.offset.reset" if q > 3.3 else None, n=7, size=88)
    elif k == 3:  # Hai lời dặn, hai đầu quyển sổ.
        late = q > 5.08
        so_dong(p, 820, 236, 280, 40, 16, 1, {}, 14 if q < 5.55 else 14 + int(2.9 * part_(q, 5.55, 5.9)))
        dan(p, 440, 520, "dau", 1.35, "earliest" if q > 4.25 else None)
        f = A(p, 4.5, .25)
        if f:
            ngon(p, go(620, 830, f), go(500, 270, f))
        if late:
            g = A(p, 5.1, .2)
            dan(p, go(2150, 1480, g), 520, "moi", 1.35, "latest" if q > 5.3 else None)
            h = A(p, 5.5, .25)
            if h:  # Ngón tay thứ hai chỉ từ bên phải, xuống ngay sau dòng cuối.
                x, y = go(1300, 1090, h), go(520, 236 + 14 + 40 * 14, h)
                p.box(x + 94, y - 34, 70, 68, NGUOI["khoa"], 12, INK, 5)
                p.box(x, y - 13, 78, 26, SKIN, 13, INK, 5)
                p.box(x + 48, y - 31, 60, 62, SKIN, 20, INK, 5)
    elif k == 4:  # Khoa nói nhỏ, không ai nghe.
        gone = part_(q, 7.2, 7.8)
        nguoi(p, "khoa", 330, 560, .9, 0 if q < 7.4 else -1, 1)
        nguoi(p, "chi", 1000, 470, 1.3, -1, 1)
        nguoi(p, "ban", 1500, 470, 1.3, -1, 1 if q > 7 else 0)
        if gone < 1:
            c = lambda col: mix(col, PAPER, gone)
            y = 380 - 60 * gone
            p.box(230, y - 50, 300, 100, c(WHITE), 34, c(INK), 5)
            p.text(380, y - 3, "từ đơn 11", 48, c(INK))
    elif k == 5:
        nguoi(p, "ban", 520, 480 + 8 * math.sin(p.t * 1.5), 1.3, -1, 0)
        p.line([(478, 484), (506, 490)], INK, 7)
        p.line([(536, 490), (564, 484)], INK, 7)
        nguoi(p, "chi", 1360, 380, 1.15, -1, -1)
        mam(p, 1360, 800, 30, .8, hot=False)
        if q > 8.5:
            p.text(1360, 910, "30", 110, AMBER)
    elif k == 6:
        f = A(p, 9.15, .3)
        if q < 10:
            nguoi(p, "ban", 420, 470, 1.2, 0, 1)
            nguoi(p, "chi", 1560, 470, 1.2, 1 if q > 9.5 else 0, -1)
        else:
            nguoi(p, "ban", 420, 470, 1.2, 0, 1)
        if q < 10:
            if f < 1:
                dan(p, 990, 520 + 800 * f, "dau", 1.5, "earliest" if f < .3 else None)
            if f > .5:  # Chìa ra từ phía chị, không che mặt chị.
                g = 2 * f - 1
                dan(p, go(1290, 990, g), go(760, 520, g), "moi", go(.3, 1.5, g), "latest" if f == 1 else None)
        else:
            dan(p, 900, 520, "moi", 1.3)
            on = q < 10.45
            cong_to(p, 1460, 520, on, .9, 1 - A(p, 10.4, .1))
            kieu(p, "tu" if on else "me", 1460, 800, .9)
    else:
        trang(p, 1650, 290, 60)
        dan(p, 620, 520, "moi", 1.5)
        cong_to(p, 1290, 520, False)
        for x, a in ((620, 11.2), (1290, 11.45)):
            if q > a:
                p.tick(x, 810, 60)


def quan_doi(p, r, t, x, kind, dark=False, finger=None, labels=(), never=(), hot=(), n=20, y=330, ribbon=True, tan=0.0, rh=30, name=None, gone=0, w=300, total=None, big=None):
    """Một quán thu nhỏ: tờ lời dặn dán trên quyển sổ."""
    c = r.mark(t) if ribbon is True else ribbon
    so_dong(p, x - w / 2, y, w, rh, n, 1, r.cooked(t), r.total(t) if total is None else total, labels, None if dark else r.cooking(t), never, c or None, finger, tan, hot, gone=gone)
    dan(p, x + w / 2 + 165, y + 120, kind, .72, name)
    if big and finger:
        p.text(x - w / 2 - 176, y + 14 + rh * (finger[1] - .5) - 4, big, 130, INK)
    if dark:
        quan(p, x + w / 2 + 165, y + 420, .5, False, False)
    else:
        quan(p, x + w / 2 + 165, y + 420, .5, True, r.cooking(t) is not None)


def scene_looks_the_same(p, v, u, L):
    q, a, b = p.q, L.ngan["moi"], L.ngan["dau"]
    k = p.stage(2, 6, 7, 8, 10, 11, 12, 13, 14)
    if k == 0:
        nguoi(p, "ban", 480, 470, 1.3, 0, 1)
        dan(p, 860, 560, "moi", 1.0)
        f = A(p, 1.1, .3)
        if f:
            p.box(go(2000, 1130, f), 300, 560, 560, None, 34, FADE, 9)
            quan(p, go(2280, 1410, f), 590, 1.1, True, False)
    elif k == 1:
        t = interp(q, (2.05, a.at(1, 1, 0)), (2.6, a.at(1, 10, 1)), (2.7, a.off + 1), (3.1, a.off + 2), (3.15, a.on - 1.5), (5.05, a.on), (5.2, a.got), (5.3, a.at(2, 11, 0)), (5.8, a.at(2, 20, 1)), (5.85, a.at(2, 20, 1) + 2))
        dark = 2.65 < q < 5.1
        more = 10 if q < 3.1 else 10 + int(10.2 * part_(q, 3.15, 3.8))
        if dark:
            toi(p, 100, 200, 440, 780, None)
            nguoi(p, "khoa", 320, 440, 1.05, 0, 1)
        else:
            bep(p, 320, 440, 1.05, a.cooking(t) is not None, 1 if q > 5.8 else 0, 1)
        so_dong(p, 740, 214, 460, 36, 20, 1, a.cooked(t), more, (1, 10) if q < 3.7 else (1, 10, 20) if q < 5.2 else (10, 11, 20), a.cooking(t) if not dark else None, (),
                10 if t < a.start[2][11] else a.mark(t) if a.mark(t) else None, ("dong", 11) if 5.15 < q < 5.9 else None)
        dan(p, 1560, 380, "moi", 1.05)
        if 3.1 < q < 3.9:
            for i in range(10):
                f = part_(q, 3.12 + i * .06, 3.3 + i * .06)
                if 0 < f < 1:
                    p.ticket(go(1700, 1000, f), go(800, 590 + i * 36, f), None, .8)
        if 4 < q < 5:
            lens(p, 1000, 590 + 150 * (.5 + .5 * math.sin(p.t * 1.8)), 110)
            hoi(p, 1560, 760, 160)
        if q > 5.85:
            p.tick(1560, 760, 74)
    elif k in (2, 3):  # Hai lời dặn, hai quán, từng đơn giống nhau.
        for r, x, kind, s in ((a, 480, "moi", 7.1), (b, 1410, "dau", 6.1 if q < 7.08 else 7.1)):
            t = r.at(2, 20, 1) + 2 if kind == "moi" and q < 7.08 else interp(q, (s, r.at(1, 1, 0)), (s + .25, r.at(1, 10, 1)), (s + .3, r.off + 1), (s + .38, r.on), (s + .42, r.at(2, 11, 0)), (s + .7, r.at(2, 20, 1)), (s + .72, r.at(2, 20, 1) + 2))
            dark = r.off < t < r.on
            quan_doi(p, r, t, x, kind, dark, ("dong", 11) if t >= r.got else None, (), y=300, rh=31, total=max(10, r.total(t)), big=11)
        if q > 7.85:
            p.text(940, 930, "=", 170, GREEN)
    elif k == 4:  # Mũi tên ngược nhau mà kết quả y chang.
        dan(p, 520, 420, "moi", 1.35)
        dan(p, 1400, 420, "dau", 1.35)
        if q < 9.4:
            nguoi(p, "ban", 960, 440, 1.0, 0, math.sin(p.t * 2))
        else:
            p.text(960, 420, "≠", 170, RED)
        if q > 9.45:
            for x in (520, 1400):
                for i in range(10):
                    p.bowl(x + (i % 5 - 2) * 92, 740 + i // 5 * 90, .6)
        if q > 9.65:
            p.text(960, 770, "=", 190, GREEN)
        elif 8.4 < q < 9.4:
            hoi(p, 960, 850, 170)
    elif k == 5:
        f = part_(q, 10.35, 10.95)
        nguoi(p, "ban", 960, 470 - 12 * abs(math.sin(p.t * 4)), 1.5, 1, 0)
        p.tick(520, 560, 90)
        p.text(1400 + 420 * f, 540 - 240 * f, "?", 200, mix(RED, PAPER, f))
    elif k == 6:
        f = A(p, 11.05, .3)
        quan(p, 520, 600, 1.2, True, False)
        dan(p, go(2250, 1240, f), 560, "moi", 1.7, "latest" if q > 11.35 else None)
    elif k == 7:  # Không dư phần nào, cả quán nhìn vào tờ giấy.
        dan(p, 960, 560, "moi", 1.35)
        for i, (who, x) in enumerate((("sep", 250), ("chi", 530), ("khoa", 1390), ("ban", 1670))):
            nguoi(p, who, x, 500 - 14 * abs(math.sin(p.t * 4 + i)), 1.0, 1, 1 if x < 960 else -1)
        for i in range(8):
            g = i * math.pi / 4 + p.t * .3
            p.line([(960 + 250 * math.cos(g), 560 + 240 * math.sin(g)), (960 + 285 * math.cos(g), 560 + 275 * math.sin(g))], AMBER, 9)
    elif k == 8:  # Đêm tắt, sáng mở, gần hết một năm.
        c = (q - 13) * 11
        m, day_ = min(11, int(c) + 1), c % 1 < .55
        if not day_:
            toi(p, 100, 200, 1000, 800)
            p.disc(900, 330, 60, mix(AMBER, WHITE, .5))
            p.disc(930, 318, 48, TOI)
        else:
            nang(p, 900, 330, 56)
        quan(p, 520, 610, 1.2, day_, day_)
        for i in range(12):
            x, y = 1270 + i % 4 * 140, 370 + i // 4 * 180
            p.box(x - 56, y - 64, 112, 128, WHITE if i >= m else mix(GREEN, WHITE, .5), 12, INK, 5)
            p.box(x - 56, y - 64, 112, 34, NIGHT, 12, INK, 5)
            if i < m:
                p.line([(x - 24, y + 14), (x - 6, y + 32), (x + 28, y - 6)], WHITE, 10)
    else:
        tet(p)
        nguoi(p, "sep", 480, 520, 1.25, 1, 1)
        if q > 14.35:
            lich(p, 1080, 560, "10 ngày", 1.5, hot=True)
        else:
            lich(p, 1080, 560, "Tết", 1.5, hot=True)
        quan(p, 1610, 620, .8, q < 14.6, False)
        for i in range(6):
            mai(p, 760 + i * 130, 950 - 26 * (i % 2), 20)


def scene_reopening_day(p, v, u, L):
    q = p.q
    k = p.stage(2, 3, 4, 5, 6, 7, 8, 10, 11, 14, 16, 17)

    def so_dat(x, y, n, chu_=False, w=440, seen=False, rh=54):
        """Mười đơn đặt trước, dòng của chú Thịnh ở giữa. Đây là cảnh kể, không gắn số."""
        return so_dong(p, x, y, w, rh, 12, 1, {}, 2 + n, hot=(8,) if chu_ else ())
    if k == 0:  # Quán ngủ, điện thoại khách vẫn đặt.
        tet(p)
        quan(p, 960 - 560 * A(p, .3, .3), 610, 1.1, False, False)
        n = 0 if q < 1.1 else int(10.3 * part_(q, 1.1, 1.8))
        so_dat(720, go(1150, 300, A(p, .4, .25)), n, w=400, rh=48)
        for i in range(3):
            x, y = 1440 + i * 170, 600 + (i % 2) * 110
            dien_thoai(p, x, y + 6 * math.sin(p.t * 2 + i), .62)
        f = (p.t * .75) % 1
        if q > .65:
            p.ticket(go(1400, 1080, f), go(600, 480, f) - 60 * math.sin(math.pi * f), None, .9)
    elif k == 1:
        nguoi(p, "thinh", 1330, 480, 1.35, 1, -1)
        so_dat(420, 250, 10, True)
        f = A(p, 2.3, .3)
        if f:
            p.line([(870, 250 + 14 + 54 * 7.5), (870 + 260 * f, 250 + 14 + 54 * 7.5 - 60 * f)], AMBER, 9)
    elif k == 2:  # Cơm cho cả tổ thợ.
        nguoi(p, "thinh", 420, 480, 1.3, 1, 1)
        for i in range(8):
            f = A(p, 3.15 + i * .05, .15)
            if f:
                x, y = 860 + i % 4 * 250, 400 + i // 4 * 300
                tho(p, x, y, 56)
                if q > 3.55:
                    mon(p, x, y + 150, .62, "cơm tấm")
        for i in range(5):
            mai(p, 820 + i * 220, 220 + 16 * (i % 2), 18)
    elif k == 3:
        nguoi(p, "thinh", 440, 520, 1.3, 0, 1)
        nguoi(p, "ban", 1480, 520, 1.3, 0, -1)
        for x in (600, 1320):
            p.box(x - 26, 520, 52, 108, INK, 12)
        for i in range(4):
            f = (p.t * .8 + i / 4) % 1
            p.disc(go(680, 1240, f), 580 - 50 * math.sin(math.pi * f), 11, mix(BLUE, PAPER, abs(f - .5)))
        if q > 4.6:
            chu(p, 620, 262, "vô sổ chưa con?", 60, tail=(480, 400))
    elif k == 4:
        y = 224
        mid = so_dong(p, 660, y, 620, 58, 12, 1, {}, 12, hot=(8,) if q > 5.55 else ())
        nguoi(p, "ban", 330, 470, 1.2, 0, 1)
        p.box(448, 470, 46, 100, INK, 12)
        j = interp(q, (5.1, 1), (5.55, 8))
        lens(p, 1010, mid(j), 92)
    elif k == 5:
        nguoi(p, "ban", 1430, 480, 1.3, 1, -1)
        nguoi(p, "thinh", 480, 480, 1.3, 1, 1)
        chu(p, 1330, 250, "vô rồi chú", 68, tail=(1400, 370))
        if q > 6.5:
            p.tick(960, 600, 110)
    elif k == 6:
        tet(p)
        on = q > 7.35
        nang(p, 960, 300, 60)
        quan(p, 760, 640, 1.2, on, False)
        nguoi(p, "khoa", 1330, 520, 1.2, 1, -1)
    elif k == 7:  # Khách ghé ngang, món ra vèo vèo.
        quan(p, 330, 600, 1.0, True, True)
        for i in range(5):
            x = 800 + i * 230
            dau_khach(p, x, 450 - (12 * abs(math.sin(p.t * 5 + i)) if q > 9 else 0), 64, i, 0, 1)
            f = clamp((q - 8.1 - i * .15) / .2)
            ban_nho(p, x, 640, 200, "phở" if f >= 1 else None)
            if 0 < f < 1:
                p.bowl(go(430, x, f), 610 - 170 * math.sin(math.pi * f), .6)
        if q > 9.2:
            for i in range(5):
                f = (p.t * .4 + i * .23) % 1
                mai(p, 800 + i * 230, 340 - 90 * f, 20 * (1 - .4 * f))
    elif k == 8:
        f = A(p, 10.1, .45)
        for i in range(6):
            tho(p, go(-1100, 380 + i % 3 * 170 + (i // 3) * 80, f), 500 + i // 3 * 190 + 8 * math.sin(p.t * 6 + i) * (f < 1), 58)
        nguoi(p, "thinh", go(-300, 1130, f), 470, 1.3, 1, 1)
        den_long(p, 1500, 290, 1.0)
        den_long(p, 1700, 290, 1.0)
        ban_trong(p, 1560, 700, 1.0)
    elif k == 9:  # Khoa không thấy đơn nào của chú.
        bep(p, 1330, 430, 1.25, q < 11.6, 0 if q < 12 else -1, -1)
        f = A(p, 11.1, .35)
        nguoi(p, "chi", go(-200, 560, f), 460, 1.25, 0 if q < 13 else -1, 1)
        if 11.45 < q < 12:
            noi(p, 660, 250, 210, 150, 590, 360)
            nguoi(p, "thinh", 660, 236, .42, 0, 0)
        if 12.1 < q < 13:
            chu(p, 940, 268, "chú nào chị?", 62, tail=(1220, 400))
        if q > 13:  # Những đơn cậu thấy từ sáng: toàn khách ghé ngang.
            for i in range(5):
                x, y = 800 + i % 3 * 120, 640 + i // 3 * 110
                p.ticket(x, y, None, .95)
                head(p, x, y - 8, 15, KHACH[i])
            g = 14 * math.sin(p.t * 3)
            lens(p, 920 + g * 8, 690, 90)
    elif k == 10:
        for i, x in enumerate((230, 480, 730)):
            dau_khach(p, x, 480, 66, i, 0, 1)
            ban_nho(p, x, 660, 210, "phở")
            p.steam(x, 610, p.t * .5 + i)
        if q > 15:
            p.line([(890, 240), (890, 960)], FADE, 6)
            nguoi(p, "thinh", 1130, 480, 1.15, -1, 0)
            for i in range(6):
                tho(p, 1380 + i % 3 * 160, 440 + i // 3 * 210, 52)
            ban_trong(p, 1130, 810, 1.1)
        else:
            quan(p, 1400, 580, 1.2, True, True)
    elif k == 11:  # Mười đơn nằm ngay sau lưng bếp.
        bep(p, 1330, 430, 1.3, False, 0 if q < 16.5 else -1, 1)
        for i in range(10):
            f = A(p, 16.1 + i * .03, .15)
            if f:
                x, y = 330 + i % 5 * 150, 470 + i // 5 * 160
                p.ticket(x, y + 5 * math.sin(p.t * 2 + i), None, 1.2, mix(RED, WHITE, .72), RED)
        if q > 16.55:
            p.text(630, 800, "10", 140, RED)
    else:
        nguoi(p, "ban", 330, 480, 1.2, -1, 1)
        mid = so_dong(p, 640, 224, 620, 58, 12, 1, {}, 12, hot=(8,) if q > 17.4 else ())
        if q > 17.4:
            f = A(p, 17.45, .3)
            nguoi(p, "thinh", go(2100, 1560, f), 480, 1.15, -1, -1)
            p.line([(1262, mid(8)), (1262 + 150 * f, mid(8))], AMBER, 9)


def dien_thoai(p, x, y, s=.6):
    p.box(x - 105 * s, y - 190 * s, 210 * s, 380 * s, INK, 34 * s)
    p.box(x - 90 * s, y - 160 * s, 180 * s, 316 * s, WHITE, 16 * s)
    p.bowl(x, y - 50 * s, .95 * s)
    p.box(x - 66 * s, y + 60 * s, 132 * s, 56 * s, GREEN, 26 * s)


def ngu(p, x, y, s=1.0):
    """Chữ z trôi lên: đang ngủ."""
    for i in range(3):
        f = (p.t * .35 + i / 3) % 1
        a, b, r = x + 60 * f * s + 12 * math.sin(f * 7), y - 130 * f * s, (14 + 12 * f) * s
        c = mix(NIGHT, PAPER, abs(f - .4) * 1.4 if abs(f - .4) < .7 else 1)
        p.line([(a - r, b - r), (a + r, b - r), (a - r, b + r), (a + r, b + r)], c, max(4, round(7 * s)))


def scene_missing_marker(p, v, u, L):
    q, r = p.q, L.dai["moi"]
    k = p.stage(1, 2, 5, 6, 7, 9, 11, 14, 16, 17, 18, 19)
    if k == 0:
        for i in range(2):
            lap(p, 640 + 640 * i, 560, 1.4)
            for j in range(4):
                p.line([(480 + 640 * i, 480 + j * 42), (600 + 640 * i + j * 53 % 130, 480 + j * 42)], FADE, 10)
        if q > .35:
            p.text(960, 560, "=", 150, GREEN)
    elif k == 1:
        dan(p, 620, 540, "moi", 1.5)
        cong_to(p, 1300, 540, False)
        if q > 1.35:
            for x in (850, 1550):
                p.tick(x, 350 if x < 900 else 380, 48)
    elif k == 2:  # Hai dòng INFO trong log.
        stop = q > 2.65
        a, b = q > 3.05, q > 4.05
        nguoi(p, "ban", 230, 480, 1.0, 0 if q < 3 else -1, 1)
        x, y, w, h, rh = 470, 220, 1330, 720, 62
        p.box(x + 9, y + 12, w, h, mix(PAPER, INK, .25), 20)
        p.box(x, y, w, h, DARK, 20, INK, 7)
        roll = interp(q, (2, 0), (2.65, 14))
        for i in range(11):
            cy, j = y + 50 + rh * i, i + int(roll)
            if stop and i in (4, 5, 7, 8):
                continue
            p.line([(x + 50, cy), (x + 330 + j * 137 % 700, cy)], mix(FADE, DARK, .4), 11)
        if stop:
            for i, on, words in ((4.5, a, "không tìm thấy vị trí"), (7.5, b, "đặt lại: cuối sổ")):
                cy = y + 50 + rh * i
                p.box(x + 28, cy - 54, w - 56, 108, WHITE if on else mix(AMBER, DARK, .45), 14, AMBER, 7)
                if on:
                    p.text(x + 70, cy - 3, words, 70, INK, "lm")
                else:
                    p.line([(x + 70, cy), (x + 700, cy)], DARK, 13)
    elif k == 3:  # Dải theo bếp suốt năm.
        c = (p.t * .22) % 1
        x, y, w, h = 760, 220, 420, 720
        p.box(x + 10, y + 14, w, h, mix(PAPER, INK, .25), 18)
        p.box(x, y, w, h, WHITE, 18, INK, 6)
        for i in range(13):
            cy = y + 40 + i * 53
            done = i / 12.5 < c
            p.line([(x + 60, cy), (x + 230 + i * 57 % 130, cy)], GREEN if done else FADE, 11)
        day(p, x + w, y + 14 + (h - 30) * c, 1.5)
        nguoi(p, "khoa", 420, y + 60 + (h - 300) * c, .95, 1, 1)
        nang(p, 1600, 340, 60)
        if q > 5.5:
            hoi(p, 1600, 700, 200)
    elif k == 4:
        f = A(p, 6.3, .3)
        day(p, 900, 560, 5.2)
        if f:
            y = go(300, 700, f)
            p.line([(1230, 600), (1290, y)], INK, 6)
            dong_ho(p, 1310, y + 90, 105, (p.t * .1) % 1)
    elif k == 5:  # Lịch bay; hết bảy ngày thì dải tan.
        d = min(10, 1 + int(interp(q, (7.12, 0), (7.86, 6.9), (8.1, 6.95), (8.6, 9.5))))
        fade = clamp((q - 7.1) / .75)
        frac = interp(q, (7.12, 0), (7.86, 6.9), (8.1, 6.95), (8.6, 9.5)) % 1
        lich(p, 480, 560, str(d), 1.35, hot=d > 7)
        if d < 10 and frac > .6:  # Tờ vừa xé.
            g = (frac - .6) / .4
            p.box(170 - 90 * g, 420 + 260 * g, 90, 110, mix(WHITE, PAPER, g), 10, mix(INK, PAPER, g), 5)
        quan(p, 1660, 700, .7, False, False)
        x, y = 860, 236
        so_dong(p, x, y, 400, 34, 20, 1, {n: 1 for n in range(1, 11)}, 20 if q > 8 else 10)
        cy = y + 14 + 34 * 10
        if fade < 1:
            c = mix(BEP, PAPER, fade * .85)
            day(p, x + 400, cy, 1.3, c)
        else:
            g = clamp((q - 7.85) / .3)
            if g < 1:
                for i in range(12):
                    p.disc(x + 390 + i * 9 + 40 * g * math.cos(i), cy + 40 * g * math.sin(i * 2), 9 * (1 - g), mix(BEP, PAPER, .7))
            for i in range(5):
                p.line([(x + 376 + i * 26, cy - 24), (x + 388 + i * 26, cy - 24)], RED, 5)
                p.line([(x + 376 + i * 26, cy + 24), (x + 388 + i * 26, cy + 24)], RED, 5)
        if q > 7.45 and q < 8.08:
            p.text(480, 880, "hạn 7 ngày", 64, RED)
        if q > 8.6:
            p.text(480, 880, "nghỉ 10 ngày", 64)
    elif k == 6:  # Xưng tên, mà Kafka không nhận ra.
        nguoi(p, "khoa", 560, 470, 1.3, 1 if q < 10.4 else -1, 1)
        p.box(460, 690, 200, 86, BEP, 16, INK, 5)
        p.text(560, 730, "bếp", 58, WHITE)
        may_chu(p, 1370, 560, 1.25, 0 if q < 10.3 else -1)
        if q > 10.35:
            chu(p, 1370, 250, "ai vậy?", 72, tail=(1370, 380))
    elif k == 7:  # Giờ mới giở lời dặn.
        x, y = 1080, 214
        so_dong(p, x, y, 420, 34, 20, 1, {n: 1 for n in range(1, 11)}, 20)
        nguoi(p, "khoa", 330, 430, 1.1, 0, 1)
        if q < 12.1:
            for i, yy in enumerate((y + 32, y + 370, y + 690)):
                if int(p.t * 2) % 3 == i:
                    ngon(p, x + 14, yy)
            hoi(p, 740, 520, 190)
        else:
            f = A(p, 12.15, .35)
            s = .3 + 1.0 * f
            dan(p, 740, 560, "moi", s, "đơn mới thôi" if q > 13.05 else None, size=44)
    elif k == 8:  # Bước thẳng xuống cuối sổ.
        x, y = 860, 214
        f = part_(q, 14.15, 14.5)
        so_dong(p, x, y, 460, 34, 20, 1, {n: 1 for n in range(1, 11)}, 20, (), never=range(11, 21) if q > 15.05 else (), finger=("sau", go(.2, 20, f)))
        nguoi(p, "khoa", 400, go(330, 650, f), 1.05, 1, -1 if q < 15 else 0)
        dan(p, 1640, 400, "moi", 1.0)
        if q > 15.4:
            p.text(1530, 740, "10", 150, RED)
    elif k == 9:
        nguoi(p, "khoa", 960, 570, 1.4, 1, 0)
        p.box(770, 220, 380, 124, WHITE, 40, INK, 6)
        p.text(960, 278, "từ đơn 11", 66)
        if q > 16.4:
            p.tick(1210, 282, 58)
    elif k == 10:  # Còn dải thì tờ giấy nằm yên.
        x, y = 760, 214
        c = 4 + 14 * ((p.t * .16) % 1)
        so_dong(p, x, y, 440, 34, 20, 1, {n: 1 for n in range(1, int(c) + 1)}, 20, ribbon=int(c), finger=("dong", int(c) + 1))
        nguoi(p, "khoa", 380, 460, 1.1, 1, 1)
        dan(p, 1570, 600, "moi", 1.1)
        ngu(p, 1700, 460, 1.1)
    elif k == 11:
        f = A(p, 18.4, .2)
        cong_to(p, 610, 545, False, 1.1)
        if f:
            p.tick(890, 350, round(74 * f) + 1)
        dan(p, 1350, 550, "moi", 1.4)
        if q > 18.6:
            p.line([(1130, 770), (1570, 330)], mix(RED, PAPER, .1), 16)
    else:  # Nằm im gần một năm, rồi tỉnh.
        f = part_(q, 19.05, 19.65)
        wake = q > 19.72
        for i in range(12):
            x = 260 + i * 128
            hot = i == 11 and wake
            p.box(x - 52, 300, 104, 116, RED if hot else mix(GREEN, WHITE, .5) if i < f * 11 else WHITE, 12, INK, 5)
            p.box(x - 52, 300, 104, 30, NIGHT, 12, INK, 5)
        d = 14 * math.sin(p.t * 30) if wake else 0
        dan(p, 960 + d, 690, "moi", 1.5)
        if wake:
            for i in range(10):
                a = i * math.pi / 5
                p.line([(960 + 290 * math.cos(a), 690 + 250 * math.sin(a)), (960 + 350 * math.cos(a), 690 + 300 * math.sin(a))], RED, 11)
        else:
            ngu(p, 1230, 640, 1.3)


def scene_short_or_long_break(p, v, u, L):
    that = p.q  # Vị trí thật. Câu 3 là lời mời thử, đứng lại ở hình đồng hồ; từ câu 4 trừ đi một.
    p.q = that if that < 2.98 else 2.98 if that < 3.98 else that - 1
    q, a, b = p.q, L.dai["moi"], L.dai["dau"]
    k = p.stage(1, 2, 3, 6, 7, 9, 10)
    if k == 0:
        nguoi(p, "ban", 1430, 480, 1.25, 0, -1)
        dan(p, 900, 480, "dau", 1.35)
        nguoi(p, "thinh", 400, 480, 1.25, 0, 1)
        if q > .5:
            may_nghi(p, 640, 270, 220, 150, 480, 380)
            mon(p, 640, 262, .8, "cơm tấm")
            hoi(p, 900, 790, 130)
    elif k == 1:
        p.box(560, 230, 800, 640, None, 40, FADE, 10)
        quan(p, 960, 580, 1.35, q < 1.6, False)
        f = A(p, 1.5, .25)
        if f:
            lich(p, go(2100, 960, f), 380, "nghỉ", .8, hot=True)
    elif k == 2:  # Rút hạn bảy ngày còn một phút.
        f = A(p, 2.4, .25)
        s = 1.6 * (1 - .55 * f)
        x = go(960, 480, f)
        lich(p, x, 560, "7 ngày", s)
        if f:
            if f > .75:
                p.arrow(760, 760 + 220 * f, 560)
            dong_ho(p, 1330, 520, 220 * f, clamp((that - 2.5) / 1.45))
        if q > 2.68:
            p.text(1330, 810, "1 phút", 80, BEP)
        if that > 3.15:
            p.text(960, 945, "Hướng dẫn ở phần mô tả", 70, BLUE)
    elif k == 3:  # Hai quán, hai lời dặn, cùng một kỳ nghỉ.
        for r, x, kind, s in ((a, 480, "moi", 4.1), (b, 1410, "dau", 5.05)):
            lost = ()
            if q < s:
                t = r.off + 1 if q < 3.4 else r.gone - 1
                tot = 10 if q < 3.4 else 10 + int(10.2 * part_(q, 3.45, 3.75))
                quan_doi(p, r, t, x, kind, True, None, (), n=25, y=214, rh=29, total=tot,
                         ribbon=10 if q < 3.82 else False)
                continue
            if kind == "moi":
                t = interp(q, (s + .1, r.on + 1), (s + .4, r.got + 1), (s + .5, r.at(2, 21, 0)), (s + .75, r.at(2, 25, 1)), (s + .77, r.at(2, 25, 1) + 2))
                lost = r.never if q > s + .6 else ()
                fin = ("dong", go(1, 21, part_(q, s + .15, s + .4))) if s + .1 < q else None
                big = 21 if q > s + .42 else None
            else:
                t = interp(q, (s + .1, r.on + 1), (s + .35, r.got + 1), (s + .4, r.at(2, 1, 0)), (s + .65, r.at(2, 10, 1)), (s + .9, r.at(2, 20, 1)), (s + .92, r.at(2, 20, 1) + 2))
                fin = ("dong", go(10, 1, part_(q, s + .1, s + .3))) if s + .05 < q else None
                big = 1 if q > s + .32 else None
            quan_doi(p, r, t, x, kind, False, fin, (), lost, n=25, y=214, rh=29, total=max(20, r.total(t)), big=big)
    elif k == 4:
        nguoi(p, "thinh", 560, 440, 1.3, 1, 0)
        ban_nho(p, 560, 750, 320, "cơm tấm")
        p.steam(560, 680, p.t * .5)
        mam(p, 1360, 760, 10, .95, 5)
        p.text(1360, 330, "10", 140, AMBER)
    elif k == 5:  # Dải còn, mà dòng nó chỉ tới đã bị dọn: đầu sổ giờ là đơn 21.
        r = L.don_so
        f = part_(q, 7.6, 7.95)
        jump = part_(q, 8.3, 8.6)
        t = r.on + 1 if q < 8.6 else interp(q, (8.65, r.at(2, 31, 0)), (8.95, r.at(2, 35, 1)))
        so_dong(p, 720, 206, 440, 20.5, 35, 1, r.cooked(t), max(30, r.total(t)), (), r.cooking(t) if q > 8.6 else None, range(21, 31) if q > 8.62 else (), 10,
                ("dong", go(10.5, 31, jump)) if q > 8.05 else None)
        if f:  # Hai mươi dòng đầu bị xé khỏi sổ; dải vẫn chỉ vào chỗ trống.
            xe_dau(p, 720, 206, 440, 20.5, 20, f)
            day(p, 1160, 220 + 20.5 * 10, .8)
            if 8.05 < q < 8.6 and go(10.5, 31, jump) < 21:
                ngon(p, 734, 220 + 20.5 * (go(10.5, 31, jump) - .5), 0, .62)
        p.disc(1250, 220 + 20.5 * 10, 56 + 5 * math.sin(p.t * 5), None, AMBER, 8)
        nguoi(p, "khoa", 350, 440, 1.1, 0 if q < 8.6 else -1, 1)
        if q > 7.12:
            g = A(p, 7.12, .2)
            dan(p, go(2200, 1570, g), 560, "moi", 1.2)
    elif k == 6:
        nguoi(p, "chi", 960, 460, 1.4, -1, math.sin(p.t * 1.6))
        mam(p, 370, 760, 10, .7, 5)
        for i in range(10):
            dau_khach(p, 1330 + i % 5 * 118, 520 + i // 5 * 190, 40, i, 0, -1)
        p.text(370, 400, "10", 130, AMBER)
        p.text(1566, 340, "10", 130, RED)
    else:
        rain = q < 11
        f = go(0, 1, A(p, 10.4, .3)) if rain else go(1, -1, A(p, 11.5, .25))
        if rain:
            mua(p, 90, 190, 1740, 800, 34)
        l, r_ = can(p, 960, 560, f, 1.0)
        p.bowl(l[0], l[1] - 60, 1.3)
        ban_trong(p, r_[0], r_[1] - 100, .85)
        if not rain:
            g = A(p, 11.3, .2)
            dan(p, go(2100, r_[0], g), r_[1] - 280, "moi", .62)


def scene_she_chooses(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 4, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16, 18, 20)
    if k == 0:
        nguoi(p, "thinh", 480, 460, 1.2, -1, 0)
        for i in range(6):
            tho(p, 820 + i % 3 * 210, 420 + i // 3 * 200, 60)
        p.box(300, 830, 1240, 42, WOOD, 12, INK, 6)
        for i in range(3):
            x = 620 + i * 320
            p.box(x - 80, 800, 160, 18, WHITE, 8, INK, 4)
        if q > .5:
            nguoi(p, "ban", go(2100, 1680, A(p, .5, .3)), 480, 1.1, -1, -1)
    elif k == 1:  # Mười tờ giấy, nấu tay từng tờ.
        n = 10 * part_(q, 1.08, 1.4)
        c = 10 * part_(q, 1.42, 1.98)
        bep(p, 330, 430, 1.15, q > 1.4 and c < 10, 0, 1)
        for i in range(10):
            if i > n:
                break
            x, y = 740 + i % 5 * 230, 400 + i // 5 * 320
            if i < int(c):
                mon(p, x, y, 1.0, "cơm tấm")
            else:
                p.box(x - 70, y - 90, 140, 180, WHITE, 8, BLUE if i == int(c) and q > 1.42 else INK, 8 if i == int(c) and q > 1.42 else 5)
                for j in range(4):
                    p.line([(x - 44, y - 54 + j * 34), (x + 10 + j * 37 % 34, y - 54 + j * 34)], FADE, 7)
    elif k == 2:
        f = A(p, 2.05, .4)
        nguoi(p, "thinh", 1130, 450, 1.2, -1 if q < 2.6 else 1, -1)
        for i in range(4):
            tho(p, 1400 + i % 2 * 210, 420 + i // 2 * 220, 56)
        p.box(960, 850, 860, 42, WOOD, 12, INK, 6)
        x = go(-250, 560, f)
        nguoi(p, "chi", x, 460, 1.25, -1 if q < 3 else 0, 1)
        if q < 2.55:
            p.box(x - 130, 690, 300, 26, NIGHT, 10, INK, 5)
            for i in range(3):
                mon(p, x - 70 + i * 90, 664, .55, "cơm tấm")
        else:
            for i in range(5):
                mon(p, 1040 + i * 170, 822, .72, "cơm tấm")
                if i % 2 == 0:
                    p.steam(1040 + i * 170, 790, p.t * .5 + i)
        if q > 3:  # Chú xua tay.
            w = 34 * math.sin(p.t * 8)
            pts = [(1000, 640), (930, 580), (900 + w, 470)]
            p.line(pts, INK, 50)
            p.line(pts, NGUOI["thinh"], 38)
            p.disc(*pts[-1], 30, SKIN, INK, 5)
    elif k == 3:
        nguoi(p, "thinh", 1400, 480, 1.3, 0, -1)
        nguoi(p, "ban", 480, 480, 1.3, -1 if q > 5 else 0, 1)
        if q < 5:
            chu(p, 1290, 250, "vô sổ rồi mà?", 64, tail=(1370, 370))
        else:
            so_dong(p, 800, 300, 300, 48, 11, 1, {}, 11, hot=(6,))
            p.tick(1110, 310, 50)
    elif k == 4:  # Có trong sổ khác với có người nấu.
        so_dong(p, 360, 330, 380, 56, 8, 1, {}, 8, hot=(5,))
        p.tick(750, 340, 52)
        if q > 6.3:
            p.text(960, 560, "≠", 210, RED)
        if q > 6.45:
            ghost(p, 1400, 450, 100)
            chao(p, 1380, 740, 1.8)
            p.tick(1620, 340, 52, False)
    elif k == 5:
        f = A(p, 7.08, .25)
        nguoi(p, "ban", 1400, 480, 1.3, 0, -1)
        nguoi(p, "chi", go(-200, 560, f), 480, 1.3, 0, 1)
        if q > 7.45:
            chu(p, 680, 250, "đổi lại đi em", 66, tail=(600, 370))
    elif k == 6:
        nguoi(p, "chi", 960, 470, 1.35, -1, -1 if q < 8.45 else 1)
        mam(p, 400, 760, 3, 1.1, 3)
        if q > 8.4:
            for i in range(3):
                if i == 1:
                    nguoi(p, "thinh", 1560, 470, .8, -1, 0)
                elif i == 0:
                    bac(p, 1340, 560, .7, -1, 0)
                else:
                    tho(p, 1760, 570, 58)
            p.box(1240, 780, 580, 34, WOOD, 12, INK, 5)
    elif k == 7:
        f = A(p, 9.25, .3)
        nguoi(p, "ban", 420, 470, 1.2, 1 if f == 1 else 0, 1)
        if f < 1:
            dan(p, 1100, 540 + 700 * f, "moi", 1.6)
        if f:
            dan(p, go(2200, 1100, f), 540, "dau", 1.6, "earliest" if f == 1 else None)
    elif k == 8:
        dan(p, 620, 540, "dau", 1.4)
        a = .5 + .12 * math.sin(p.t * 3)
        x, y = 1280, 640
        p.line([(x, y), (x + 260 * math.cos(a), y - 330 * math.sin(a + .4))], INK, 20)
        tx, ty = x + 260 * math.cos(a), y - 330 * math.sin(a + .4)
        for i in range(8):
            g = i * math.pi / 4 + p.t
            p.line([(tx + 34 * math.cos(g), ty + 34 * math.sin(g)), (tx + 62 * math.cos(g), ty + 62 * math.sin(g))], AMBER, 9)
        if q > 10.45:
            p.line([(1190, 760), (1640, 330)], RED, 24)
            p.line([(1190, 330), (1640, 760)], RED, 24)
    elif k == 9:  # Mất dải thì về dòng cũ nhất còn trong sổ; dòng hết hạn thì chịu.
        n = int(14.2 * part_(q, 11.38, 11.72))
        old = q > 11.75
        y = 214
        if q < 11.2:
            ribbon, fall = 14, 0
        else:
            ribbon, fall = None, part_(q, 11.1, 11.3)
        cnt = {i: 1 + (i <= n) for i in range(1, 15)}
        so_dong(p, 800, y, 480, 44, 16, 1, cnt, 14, ribbon=ribbon, finger=("dong", max(1, n)) if q > 11.3 else None)
        if old:
            xe_dau(p, 800, y, 480, 44, 4, part_(q, 11.76, 11.95))
        dan(p, 1590, 460, "dau", 1.1)
        bep(p, 370, 430, 1.1, 11.38 < q < 11.75, -1 if q > 11.3 else 0, 1)
    elif k == 10:  # Ghi ra giấy dải đang ở dòng nào.
        mid = so_dong(p, 420, 214, 400, 36, 20, 1, {n: 1 for n in range(1, 21)}, 20, (), ribbon=20)
        yy = mid(20) + 18
        to(p, 1390, 520, None, WHITE, 2.1)
        f = part_(q, 12.35, 12.6)
        day(p, 1310, 470, 1.8)
        if f == 1:
            p.text(1390, 610, "20", 130, BEP)
        x = go(1800, 1580, part_(q, 12.15, 12.35)) + 14 * math.sin(p.t * 14) * (.35 < q - 12 < .7)
        p.line([(x, 680), (x + 120, 510)], AMBER, 24)
        p.line([(x - 6, 690), (x, 680)], INK, 14)
        if q > 12.6:
            p.line([(910, yy), (1140, 610)], BEP, 7)
    elif k == 11:
        if q < 14:
            nguoi(p, "ban", 480, 480, 1.25, 0, 1)
            may_chu(p, 1410, 560, 1.25, 0)
            noi(p, 660, 260, 300, 140, 540, 390)
            day(p, 600, 256, 1.2)
            p.text(760, 256, "?", 86, RED)
        else:
            f = part_(q, 14.28, 14.58)
            mid = so_dong(p, 760, 214, 420, 31, 23, 1, {n: 1 for n in range(1, 21)}, 23)
            to(p, 1590, 400, "20", WHITE, 1.4, ink=BEP)
            out = part_(q, 14.08, 14.24)  # Dải mới hiện ra từ tờ giấy.
            x, yy = go(1450, 1180, f), go(400, mid(20) + 15.5, f)
            if out:
                day(p, x, yy, 1.1 * out)
                if q > 14.24:
                    hx = x + 110
                    p.line([(hx + 20, yy), (hx + 250, yy + 130)], INK, 50)
                    p.line([(hx + 20, yy), (hx + 250, yy + 130)], NGUOI["ban"], 38)
                    p.disc(hx, yy, 30, SKIN, INK, 5)
            if f == 1:
                p.text(680, mid(20) + 12, "20", 84, BEP)
            g = A(p, 14.7, .22)
            if g:
                nguoi(p, "khoa", go(-200, 350, g), 480, 1.15, 1, 1)
    elif k == 12:
        nguoi(p, "khoa", 460, 480, 1.25, 0, 1)
        if q < 15.55:
            hoi(p, 700, 330, 150)
        f = A(p, 15.6, .2)
        if f:
            dan(p, 1200, 540, "khong", 1.5, "none" if q > 15.8 else None, size=76)
        else:
            to(p, 1200, 540, None, WHITE, 1.5, w=300, h=270)
    elif k == 13:  # Bếp không chịu mở, báo lỗi đỏ.
        b = int(p.t * 4) % 2
        quan(p, 620, 660, 1.2, False, False)
        if q > 16.4:
            for i in range(3):
                f = (p.t * .8 + i / 3) % 1
                r0 = 90 + 110 * f
                p.d.arc([w * S for w in (620 - r0, 420 - r0, 620 + r0, 420 + r0)], 205, 335, mix(RED, PAPER, f), 12 * S)
            p.box(560, 398, 120, 70, RED if b else mix(RED, INK, .4), 30, INK, 6)
        dan(p, 1330, 480, "khong", 1.3)
        if q > 17.2:
            nguoi(p, "ban", 1640, 640, .95, 0, -1)
            hoi(p, 1330, 830, 150)
        elif q > 16.5:
            p.tick(1330, 800, 74, False)
    elif k == 14:
        d = 12 * max(0, math.sin(p.t * 6)) if q < 19 else 0
        nguoi(p, "chi", 820, 470 + d, 1.45, 1, 0 if q < 19 else 1)
        f = A(p, 19.08, .25)
        if f < 1:
            dan(p, 1430, 540 + 800 * f, "khong", 1.4)
        if f > .5:
            dan(p, 1430, 540, "dau", 1.4 * (2 * f - 1) + .02)
        if q < 19:
            chu(p, 500, 280, "thà nó la lên", 60, tail=(690, 400))
        elif q > 19.6:
            p.tick(1430, 830, 60)
    else:  # Chớp một cái: tắt rồi sáng lại liền.
        off = 20.56 < q < 20.69
        if off:  # Tối hẳn chừng nửa giây, chỉ còn thấy hai con mắt.
            p.d.rectangle([w * S for w in (0, 176, 1920, 1080)], TOI)
            for x in (716, 804):
                p.disc(x, 486, 20, WHITE)
                p.disc(x, 486, 9, INK)
        else:
            nguoi(p, "chi", 760, 480, 1.3, 1 if q < 20.5 else 0, 0)
            quan(p, 1370, 600, 1.15, True, q < 20.5)


def scene_forty_four_seconds(p, v, u, L):
    q = p.q
    k = p.stage(1, 5, 6, 8, 13, 14, 15, 16, 17)

    def cho(giay, arms, heads=0.0, give=0.0, size=130, limit=None, name=None):
        """Kafka cầm sổ, Khoa đứng đợi; đồng hồ một vòng là 60 giây."""
        khoa_dung(p, 310, 440, 1.2, arms, -1 if giay > 25 else 0, 1)
        may_chu(p, 1530, 500, .95, 0)
        x, y = go(1530, 690, give), 825 + 50 * math.sin(math.pi * give)  # Đi vòng dưới con số.
        p.box(x - 80, y, 160, 180, WHITE, 12, INK, 6)
        p.box(x - 80, y, 160, 36, BLUE, 12, INK, 6)
        day(p, x + 80, y + 100, .9)
        dong_ho(p, 960, 450, 190, giay / 60, RED if give == 0 else mix(RED, WHITE, .4))
        if limit:  # Vạch chờ: bao lâu nữa Kafka mới chịu giao sổ.
            p.d.arc([w * S for w in (960 - 232, 450 - 232, 960 + 232, 450 + 232)], -90, -90 + 6 * limit, AMBER, 20 * S)
            a = math.radians(6 * limit)
            p.line([(960 + d * math.sin(a), 450 - d * math.cos(a)) for d in (196, 258)], INK, 14)
            if name:  # Nhãn đứng cạnh đầu vạch, xa con số.
                p.text(*((1118, 212) if limit < 15 else (738, 366)), name, 62, mix(AMBER, INK, .25), "lm" if limit < 15 else "rm")
        p.text(960, 755, int(giay), size, RED)
        if heads:
            for i in range(3):
                dau_khach(p, 180 + i * 150, 866 + 240 * (1 - heads), 46, i, 1, -1)
    if k == 0:  # Đèn chớp một cái rồi sáng ngay; chỉ cái bếp là tắt ngang.
        dark = .14 < q < .26
        if dark:
            toi(p)
        den_tran(p, not dark)
        lit = q < .5
        nguoi(p, "khoa", 620, 450, 1.3, 0 if lit else -1, 1)
        bep_gas(p, 1240, 640, lit and not dark, 1.5)
        if lit and not dark:
            p.steam(1240, 590, p.t * .8)
        elif not dark:
            f = clamp((q - .5) / .35)
            for i in range(3):
                p.disc(1190 + i * 50, 560 - 130 * f - 14 * i, 26 * (1 - f), FADE)
    elif k == 1:  # Đèn sáng, bếp nguội, không ai cuống.
        den_tran(p)
        laugh = 12 * abs(math.sin(p.t * 9)) if q > 4.1 else 0
        nguoi(p, "khoa", 700, 440, 1.2, 1 if q > 3 else 0, 1 if q > 1.5 else 0)
        nguoi(p, "chi", 1230, 440 - laugh, 1.2, 1 if q > 4 else 0, -1 if q > 1.5 else 0)
        if 2.1 < q < 3:  # Đang dở mẻ, chưa báo, nên từ đầu mẻ.
            for i in range(10):
                x = 960 + (i - 4.5) * 104
                p.ticket(x, 890, None, .8, GREEN if i < 5 else AMBER if i == 5 else WHITE)
            if q > 2.4:
                chuong(p, 1600, 880, .9, True)
            f = part_(q, 2.65, 2.88)
            x = 960 + (go(5, 0, f) - 4.5) * 104
            p.poly([(x, 836), (x - 26, 790), (x + 26, 790)], RED)
        elif 3.1 < q < 4:
            for i in range(3):
                p.bowl(860 + i * 110, 860, .8)
                p.steam(860 + i * 110, 830, p.t * .5 + i)
    elif k == 2:
        on = q > 5.42
        den_tran(p)
        nguoi(p, "khoa", 520, 460, 1.3, 1, 1)
        bep_gas(p, 1040, 650, on, 1.4)
        p.box(1470, 440, 180, 260, WHITE, 24, INK, 7)
        y = go(590, 480, A(p, 5.35, .1))
        p.box(1505, 470, 110, 200, mix(FADE, WHITE, .4), 14, INK, 4)
        p.box(1512, y, 96, 72, GREEN if on else NIGHT, 12, INK, 5)
    elif k == 3:
        if q < 7:
            nguoi(p, "khoa", 420, 460, 1.2, 1, 1)
            r = L.cho
            so_dong(p, 800, 214, 480, 48, 15, 11, {}, r.total(r.on), (11, 20, 25), ribbon=10)
            may_chu(p, 1610, 640, .85, 0)
        else:
            # Ba chỗ đứng bếp, chỉ một chỗ có người.
            nguoi(p, "khoa", go(420, 960, part_(q, 7, 7.25)), 460, 1.3, 1, math.sin(p.t * 1.6))
            p.box(260, 790, 1400, 44, WOOD, 14, INK, 6)
            for x in (460, 960, 1460):
                p.box(x - 85, 700, 170, 90, INK, 20)
                p.box(x - 110, 690, 220, 20, INK, 10)
    elif k == 4:
        s = interp(q, (8.3, 0), (8.62, 10), (8.92, 20), (9.95, 29), (10.95, 35), (12.2, 35), (12.82, 44.4))
        f = A(p, 12.05, .3)
        arms = part_(q, 10.15, 10.7) if q < 12.5 else 1 - A(p, 12.87, .1)
        cho(s, arms, A(p, 9.1, .3) if q > 9 else 0, A(p, 12.85, .12), limit=go(L.trial, L.wait, f) if q > 11.2 else None,
            name="lúc thử" if f == 0 else "mặc định" if f == 1 else None)
    elif k == 5:  # Tắt đàng hoàng thì chừng một giây.
        for i, (x, s, name, a) in enumerate(((560, L.wait, "44", 13), (1360, L.quick, "1", 13.35))):
            if q > a:
                f = 1 if i == 0 else clamp((q - a) / .1)
                dong_ho(p, x, 500, 210, s * f / 60, RED if i == 0 else GREEN)
                if i == 0:
                    set_(p, x - 330, 500, .8)
                else:
                    p.box(x + 270, 400, 110, 190, WHITE, 18, INK, 6)
                    p.box(x + 285, 510, 80, 62, GREEN, 10, INK, 4)
                if i == 0 or q > 13.5:
                    p.text(x, 850, name + " giây", 100, RED if i == 0 else GREEN)
    elif k == 6:
        f = part_(q, 14.05, 14.85)
        p.disc(960, 600, 372, None, FADE, 14)
        p.d.arc([w * S for w in (960 - 372, 600 - 372, 960 + 372, 600 + 372)], -90, -90 + 6 * L.wait * f, RED, 34 * S)
        p.text(960, 588, "44", 330, RED)
    elif k == 7:
        khoa_dung(p, 620, 460, 1.35, 1, 0, 1 if math.sin(p.t * 2.2) > 0 else -1)
        may_chu(p, 1430, 600, 1.05, 0)
        chu(p, 1040, 262, "đợi ai vậy anh?", 64, tail=(760, 420))
        for i in range(3):
            p.disc(1380 + i * 50, 380 + 8 * math.sin(p.t * 5 - i), 13, FADE)
    elif k == 8:  # Một mình cậu, và một chỗ đứng trống.
        khoa_dung(p, 640, 460, 1.35, 0, 0, 1)
        c = mix(FADE, PAPER, .35 + .3 * math.sin(p.t * 2))
        x, y = 1270, 460
        p.disc(x, y, 110, None, c, 9)
        p.box(x - 100, y - 172, 200, 112, PAPER, 40, c, 9)
        p.box(x - 155, y + 122, 310, 256, None, 80, c, 9)
        if q > 16.5:
            hoi(p, x, y + 10, 120)
    else:  # Nấu một món quá lâu: Kafka bắt đầu nghi.
        s = (q - 17) / .95
        gone = part_(q, 17.6, 17.95)
        bep(p, 520, 420, 1.3, True, 0, 0)
        dong_ho(p, 1000, 380, 130, clamp(s) * .96)
        may_chu(p, 1530, 660, 1.0, -1 if gone > .3 else 0)
        if q > 17.45:
            may_nghi(p, 1530, 330, 300, 230, 1530, 480)
            c = mix(NGUOI["khoa"], WHITE, gone)
            e = mix(INK, FADE, gone)
            p.box(1530 - 58, 352, 116, 72, c, 26, e, 4)
            p.disc(1530, 318, 40, mix(SKIN, WHITE, gone), e, 4)
            p.box(1530 - 36, 252, 72, 40, WHITE, 14, e, 4)
            if gone == 1:
                p.text(1530, 338, "?", 110, RED)


def khoa_dung(p, x, y, s, f, mood=0, look=0):
    nguoi(p, "khoa", x, y, s, mood, look)
    tay(p, "khoa", x, y, s, f)


NEW = {name[6:]: scene for name, scene in list(globals().items()) if name.startswith("scene_")}
if clash := {n for n in NEW if diner.SCENES.get(n, NEW[n]) is not NEW[n]}:
    raise ValueError(f"Trùng tên cảnh: {clash}")
diner.SCENES.update(NEW)
