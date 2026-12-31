"""Hình bài 09: Kafka đã nhận đơn chưa. Dùng bộ nét của diner.py, same_name.py, where_to_resume.py, who_holds_the_book.py, lost_or_twice.py.

Người đưa thư (thư viện Kafka trong ứng dụng) là người duy nhất có chân, áo vàng, mũ lưỡi trai, túi da; luôn đứng ở đầu ứng dụng.
Đường tới Kafka có hai làn: làn xanh dương chở thẻ đơn đi, làn xanh lá chở lời đáp về; chỗ đứt là khe hở viền đỏ.
Con số trong vòng tròn trên thẻ là số người đưa thư đóng (lần bấm thứ mấy); chữ T-1, T-2 là mã đơn do ứng dụng đặt.
Số dòng, số lần tới, mốc giây của các buổi thí nghiệm đọc từ evidence.json; cảnh kể chuyện thì không gắn số đo.
"""
import math

from PIL import Image

import diner
import lost_or_twice as cu
from diner import AMBER, BLUE, FADE, GREEN, INK, NIGHT, PAPER, RED, WHITE, WOOD, clamp, interp, mix
from lost_or_twice import (GO, MUC, ban_tay, chi_tay, cho_trong, bong_do, but, ham_xe, ke, keu, may_ban, mo_hoi, ngon_tay, nha, quang, song,
                           to_, xoay)
from party import comma
from same_name import A, SKIN, ban_an, go, hoi, lap, may_chu, trang, xu
from where_to_resume import TOI, chu, den_tran, dong_ho, mua, reng, set_
from which_key import lens, man
from which_setting import APP, HANH, coc
from who_holds_the_book import MAU, TIM, XAM, so_, tuong

S = diner.S
VANG, DA = "#F2B632", "#8A5A34"  # Áo và túi của người đưa thư.
DI, VE = mix(BLUE, WHITE, .5), mix(GREEN, WHITE, .5)  # Làn chở đơn đi, làn chở lời đáp về.
HEN = "#D9EDE4"  # Tờ giấy hẹn.
CAFE = "#5A3A26"
MOI = ("chưa chắc", "đã nhận,", "cứ bấm lại")  # Câu mới trên điện thoại.
GHI = "#46525F"  # Áo gi-lê của người phục vụ.


# ---- Dữ liệu ----------------------------------------------------------------

class Buoi:
    """Một buổi thật, tính bằng giây từ sự kiện đầu của buổi."""

    def __init__(self, events):
        ev = sorted(events, key=lambda e: e["ms"])
        z = ev[0]["ms"]
        self.ev = [((e["ms"] - z) / 1000, e) for e in ev]
        self.rows = [e for _, e in sorted(((e["offset"], e) for e in ev if e["event"] == "BOOK"), key=lambda x: x[0])]
        self.written = [(e["written_at"] - z) / 1000 for e in self.rows]
        self.told = [(t, e) for t, e in self.of("TOLD")]
        self.press = [t for t, _ in self.of("PRESSED")]
        self.net = {e["state"]: t for t, e in self.of("NET")}
        self.served = len(self.of("SERVED"))

    def of(self, name):
        return [(t, e) for t, e in self.ev if e["event"] == name]

    def lines(self, t=1e9):
        return sum(w <= t for w in self.written)


class Arrive:
    def __init__(self, events):
        rounds = {}
        for e in events:
            rounds.setdefault(e["round"], []).append(e)
        self.r = r = {k: Buoi(v) for k, v in rounds.items()}
        num = lambda s: int(s.split("-")[-1])
        self.ba, self.nam = r["chua-toi"], r["toi-roi-mat-dap"]  # Dựng lại tối thứ Ba, tối thứ Năm.
        first = self.nam.told[0][0]
        self.toi = [t for t, _ in self.nam.of("REQUEST_PASSED") if t < first]  # Các lần tới Kafka của lần bấm đầu.
        self.han = round(first)  # Hạn sáu giây.
        self.thu = r["mat-mai-acks-1"]
        self.tam = [num(e["code"]) for e in r["mot-lan-acks-1"].rows]
        self.mat = num(r["mot-lan-acks-1"].of("REPLY_CUT")[0][1]["codes"][0])  # Khách bị mất lời đáp.
        self.xanh = [num(e["code"]) for e in r["im-acks-0"].rows]
        self.xanh_ok = sum(e["accepted"] for _, e in r["im-acks-0"].told)
        self.xanh_all = [num(e["code"]) for e in r["im-acks-all"].rows]
        self.xanh_doi = max(e["waited_ms"] for _, e in r["im-acks-all"].told) / 1000
        self.ngan = r["rot-ngan"]
        self.khach = {num(e["code"]): (t, next(a for a, x in self.ngan.told if x["code"] == e["code"])) for t, e in self.ngan.of("PRESSED")}
        self.xui = max(self.khach, key=lambda n: self.khach[n][1] - self.khach[n][0])
        self.xui_doi = self.khach[self.xui][1] - self.khach[self.xui][0]
        self.dut = self.ngan.net["thong"] - self.ngan.net["dut"]
        self.chuyen = [num(c) for c in max((e["codes"] for _, e in self.ngan.of("REQUEST_PASSED")), key=len)]
        self.lau = r["rot-hai-phut"].told[0][1]["waited_ms"] / 60000
        self.moi, self.cung, self.lai = r["sot-ruot-ma-moi"], r["sot-ruot-cung-ma"], r["toi-roi-cung-ma"]
        self.web, self.mot = r["web-dang-chay"], r["web-dung-mot-giay"]
        menu = lambda b: next(e["waited_ms"] for _, e in b.of("MENU_GOT") if e["who"] == "khach-xem") / 1000
        self.menu, self.menu1 = menu(self.web), menu(self.mot)
        self.giu = [e["held_ms"] / 1000 for _, e in self.web.of("SEND_RETURNED")]
        assert (len(self.ba.rows), len(self.nam.rows), len(self.thu.rows), len(self.toi), self.han) == (1, 2, 9, 9, 6)
        assert self.tam.count(self.mat) == 2 and len(self.tam) == 9 and (self.xanh_ok, len(self.xanh), len(self.xanh_all)) == (12, 6, 12)
        assert (self.ba.served, self.nam.served, self.moi.served, self.cung.served, self.lai.served) == (1, 2, 3, 1, 1)
        assert len(self.khach) == 16 and len(self.ngan.rows) == 16 and len(self.chuyen) == 12 and self.giu[0] < .1 and min(self.giu[1:]) > 13
        assert sum(not e["accepted"] for _, e in self.mot.told) == 4 and all(e["accepted"] for _, e in self.web.told)


def load(events):
    return Arrive(events)


# ---- Người ------------------------------------------------------------------

def ai(p, ten, x, y, s=1.0, mood=0, look=0):
    """Người đứng thở nhẹ để khung không chết cứng."""
    y += 3 * math.sin(p.t * 2.2 + x * .01)
    if ten == "hanh":
        man(p, x, y, HANH, s, True, mood, look)
    elif ten == "pv":  # Người phục vụ: gi-lê sẫm, cổ trắng, nơ đỏ.
        man(p, x, y, GHI, s, False, mood, look)
        p.poly([(x - 44 * s, y + 93 * s), (x + 44 * s, y + 93 * s), (x, y + 172 * s)], WHITE)
        for i in (-1, 1):
            p.poly([(x, y + 106 * s), (x + i * 34 * s, y + 90 * s), (x + i * 34 * s, y + 122 * s)], RED)
        p.disc(x, y + 106 * s, 8 * s, RED)
    else:
        cu.ai(p, ten, x, y, s, mood, look)


def tay_toi(p, ten, x, y, tx, ty, s=1.0, side=1):
    """Cánh tay của bất kỳ ai đưa tới (tx, ty)."""
    if ten in ("hanh", "pv"):
        a = (x + side * 96 * s, y + 136 * s)
        p.line([a, (tx, ty)], INK, round(44 * s))
        p.line([a, (tx, ty)], HANH if ten == "hanh" else GHI, round(32 * s))
        ban_tay(p, tx, ty, s)
    else:
        chi_tay(p, ten, x, y, tx, ty, s, side)


def thu(p, x, y, s=1.0, d=1, mood=0, run=False, tays=None, sit=False, back=False, full=0, look=None, stop=False):
    """Người đưa thư; (x, y) là tâm đầu, bàn chân ở y + 338s. d là hướng nhìn, tays là hai chỗ đặt bàn tay (tuyệt đối)."""
    w = max(3, round(5 * s))
    look = d if look is None else look
    if run:
        y -= 10 * s * abs(math.sin(p.t * 9))
    else:
        y += 3 * math.sin(p.t * 2.4 + x)
    hip = y + 212 * s
    for i in (-1, 1):  # Hai chân.
        hx = x + i * 26 * s
        if sit:
            pts = [(hx, hip), (hx + d * 92 * s, hip + 6 * s), (hx + d * 96 * s, hip + 82 * s)]
        elif run:
            a = .75 * math.sin(p.t * 9 + (0 if i > 0 else math.pi))
            pts = [(hx, hip), (hx + 62 * s * math.sin(a) + d * 14 * s, hip + 58 * s), (hx + 112 * s * math.sin(a), hip + (112 - 22 * max(0, -a * d)) * s)]
        else:
            pts = [(hx, hip), (hx + i * 3 * s, hip + 60 * s), (hx + i * 5 * s, hip + 112 * s)]
        p.line(pts, INK, round(42 * s))
        p.line(pts, NIGHT, round(31 * s))
        fx, fy = pts[-1]
        p.box(fx - (22 if d > 0 else 44) * s, fy - 4 * s, 66 * s, 28 * s, INK, 13 * s)
    if not back:
        tui(p, x - d * 84 * s, y + 188 * s, s, full)
    p.box(x - 76 * s, y + 70 * s, 152 * s, 156 * s, VANG, 44 * s, INK, w)
    p.line([(x + d * 46 * s, y + 84 * s), (x - d * 70 * s, y + 172 * s)], DA, round(15 * s))
    if back:
        tui(p, x + 40 * s, y + 178 * s, s * .95, full)
    p.disc(x, y, 68 * s, SKIN, INK, w)
    p.d.pieslice([v * S for v in (x - 72 * s, y - 80 * s, x + 72 * s, y + 52 * s)], 180, 360, VANG, INK, w * S)
    if back:
        p.box(x - 66 * s, y - 14 * s, 132 * s, 46 * s, INK, 18 * s)
        p.box(x - 72 * s, y - 28 * s, 144 * s, 18 * s, NIGHT, 6 * s)
    else:
        p.box(x - 72 * s, y - 28 * s, 144 * s, 18 * s, NIGHT, 6 * s)
        p.box(min(x + d * 30 * s, x + d * 118 * s), y - 26 * s, 88 * s, 19 * s, NIGHT, 9 * s, INK, max(2, round(3 * s)))  # Lưỡi trai.
        p.box(x + d * 8 * s - 20 * s, y - 64 * s, 40 * s, 27 * s, WHITE, 4 * s, INK, max(2, round(3 * s)))  # Phù hiệu phong thư.
        p.line([(x + d * 8 * s - 17 * s, y - 61 * s), (x + d * 8 * s, y - 49 * s), (x + d * 8 * s + 17 * s, y - 61 * s)], INK, max(2, round(3 * s)))
        for i in (-1, 1):
            p.disc(x + i * 24 * s + look * 13 * s, y + 10 * s, 7 * s, INK)
        c = x + look * 8 * s
        p.line([(c - 19 * s, y + (38 - 5 * mood) * s), (c, y + (38 + 5 * mood) * s), (c + 19 * s, y + (38 - 5 * mood) * s)], INK, w)
    if tays is None:
        k = 26 * math.sin(p.t * 9) if run else 0
        tays = ((x - 86 * s + k * s, y + 200 * s), (x + 86 * s - k * s, y + 200 * s)) if not stop else ((x - 84 * s, y + 178 * s), (x + 84 * s, y + 178 * s))
    for i, h in zip((-1, 1), tays):
        if h is None:
            continue
        a = (x + i * 62 * s, y + 104 * s)
        pts = [a, h] if not stop else [a, (x + i * 122 * s, y + 140 * s), h]
        p.line(pts, INK, round(38 * s))
        p.line(pts, VANG, round(27 * s))
        ban_tay(p, *h, .85 * s)


def tui(p, x, y, s=1.0, full=0):
    """Túi da, full là số thẻ ló ra."""
    for i in range(full):
        p.box(x - 44 * s + i * 14 * s, y - (74 - 8 * (i % 3)) * s, 56 * s, 60 * s, WHITE, 5 * s, INK, max(2, round(3 * s)))
    p.box(x - 58 * s, y - 42 * s, 116 * s, 92 * s, DA, 14 * s, INK, max(3, round(5 * s)))
    p.box(x - 58 * s, y - 42 * s, 116 * s, 46 * s, mix(DA, WHITE, .2), 14 * s, INK, max(3, round(5 * s)))
    p.disc(x, y + 6 * s, 9 * s, AMBER, INK, 2)


# ---- Đồ vật -----------------------------------------------------------------

def the(p, x, y, s=1.0, so=None, ma=None, color=WHITE, icon=True):
    """Thẻ đơn: ma là mã đơn, so là con số người đưa thư đóng (vòng tròn xanh góc trên)."""
    w, h, e = 150 * s, 104 * s, max(3, round(5 * s))
    p.box(x - w / 2 + 6 * s, y - h / 2 + 8 * s, w, h, bong_do(p), 12 * s)
    p.box(x - w / 2, y - h / 2, w, h, color, 12 * s, INK, e)
    if ma:
        p.text(x, y + 2 * s, ma, round(54 * s), INK, count=False)
    elif icon:
        p.bowl(x, y - 4 * s, .58 * s)
    if so is not None:
        p.disc(x + w / 2 - 8 * s, y - h / 2 + 8 * s, 35 * s, BLUE, WHITE, max(3, round(5 * s)))
        p.text(x + w / 2 - 8 * s, y - h / 2 + 6 * s, so, round(46 * s), WHITE, count=False)


def kinh(p, x, y, r=80):
    """Kính lúp vành vàng, thấy được trên nền tối."""
    p.line([(x + r * .7, y + r * .7), (x + r * 1.7, y + r * 1.7)], WOOD, 26)
    p.disc(x, y, r, None, AMBER, 14)


def dap(p, x, y, s=1.0):
    """Câu trả lời của Kafka: bong bóng có dấu xanh."""
    p.poly([(x + 16 * s, y + 34 * s), (x + 52 * s, y + 34 * s), (x + 58 * s, y + 66 * s)], WHITE)
    p.line([(x + 16 * s, y + 38 * s), (x + 58 * s, y + 66 * s), (x + 50 * s, y + 34 * s)], INK, max(3, round(5 * s)))
    p.box(x - 70 * s, y - 42 * s, 140 * s, 84 * s, WHITE, 32 * s, INK, max(3, round(5 * s)))
    p.tick(x, y, round(27 * s))


def hen(p, x, y, s=1.0, state=None, word=True):
    """Tờ giấy hẹn: chỗ trống nét đứt, về sau mới có kết quả."""
    w, h, e = 210 * s, 260 * s, max(3, round(5 * s))
    a, b = x - w / 2, y - h / 2
    p.box(a + 8 * s, b + 10 * s, w, h, bong_do(p), 10 * s)
    p.box(a, b, w, h, HEN, 10 * s, INK, e)
    for i in (-1, 1):  # Hai nấc bấm của tờ phiếu.
        p.disc(x + i * w / 2, b + 74 * s, 14 * s, PAPER, INK, e)
    if word:
        p.text(x, b + 40 * s, "giấy hẹn", round(42 * s))
    c = y + 42 * s
    if state is None:
        for i in range(12):
            t = i * math.pi / 6
            p.line([(x + 56 * s * math.cos(t + d), c + 56 * s * math.sin(t + d)) for d in (0, .13, .26)], mix(FADE, INK, .3), e)
    elif state == "?":
        p.text(x, c, "?", round(130 * s), RED, count=False)
    else:
        p.tick(x, c, round(58 * s), state == "ok")


def loi_do(p, x, y, w, h, size=0, color=RED, words=("lỗi rồi,", "mời đặt lại"), ink=WHITE):
    """Khung thông báo trên màn hình; size = 0 thì chỉ vẽ nét chữ."""
    p.box(x - w / 2, y - h / 2, w, h, color, min(22, h * .2), INK, 4)
    n = len(words)
    for i, line in enumerate(words):
        cy = y + (i - (n - 1) / 2) * h * (.42 if n == 2 else .29)
        if size:
            p.text(x, cy - 2, line, size, ink)
        else:
            L = w * (.3 if i % 2 == 0 else .38)
            p.line([(x - L, cy), (x + L * .55, cy)], ink, max(5, round(h * .09)))
            p.line([(x + L * .72, cy), (x + L, cy)], ink, max(5, round(h * .09)))


def dt(p, x, y, s=1.0, state="xoay", size=0, press=0.0, words=None, frame=False, btn=True):
    """Điện thoại của khách. state: xoay, do, xanh, vang (câu mới), tai (thực đơn chưa về), menu, gio."""
    if frame:  # Tấm ảnh chụp màn hình: viền giấy ảnh.
        p.box(x - 156 * s + 9, y - 256 * s + 12, 312 * s, 512 * s, bong_do(p), 14)
        p.box(x - 156 * s, y - 256 * s, 312 * s, 512 * s, WHITE, 14, INK, 5)
    p.box(x - 130 * s, y - 230 * s, 260 * s, 460 * s, INK, 40 * s)
    p.box(x - 114 * s, y - 200 * s, 228 * s, 400 * s, WHITE, 18 * s)
    if state in ("menu", "tai"):
        for i in range(3):
            cy = y + (-134 + i * 124) * s
            p.box(x - 98 * s, cy - 48 * s, 196 * s, 104 * s, mix(PAPER, WHITE, .4) if state == "menu" else XAM, 14 * s)
            if state == "menu":
                if i == 1:
                    coc(p, x - 54 * s, cy + 8 * s, .62 * s, .9, CAFE)
                else:
                    p.bowl(x - 54 * s, cy - 4 * s, .6 * s, (RED, 0, "#4F7F5A")[i])
                p.line([(x + 4 * s, cy - 14 * s), (x + 82 * s, cy - 14 * s)], INK, max(3, round(10 * s)))
                p.line([(x + 4 * s, cy + 18 * s), (x + 54 * s, cy + 18 * s)], FADE, max(3, round(9 * s)))
        if state == "tai":
            p.disc(x, y - 6 * s, 74 * s, WHITE)
            xoay(p, x, y - 6 * s, 52 * s, max(4, round(15 * s)))
        return
    p.bowl(x, y - 138 * s, .72 * s)
    if state == "xoay":
        xoay(p, x, y + 2 * s, 50 * s, max(4, round(15 * s)))
    elif state == "gio":
        p.line([(x - 60 * s, y - 40 * s), (x - 36 * s, y - 40 * s), (x - 18 * s, y + 26 * s), (x + 48 * s, y + 26 * s), (x + 62 * s, y - 22 * s), (x - 30 * s, y - 22 * s)], INK, max(3, round(9 * s)))
        for i in (-8, 38):
            p.disc(x + i * s, y + 46 * s, 10 * s, INK)
    else:
        color = {"do": RED, "xanh": GREEN, "vang": AMBER}[state]
        if state == "xanh" and not words:
            p.box(x - 98 * s, y - 62 * s, 196 * s, 124 * s, GREEN, 20 * s, INK, 4)
            p.tick(x, y, round(42 * s))
            p.disc(x, y, 43 * s, None, WHITE, max(3, round(6 * s)))
        else:
            loi_do(p, x, y, 206 * s, 128 * s, size, color, words or ("lỗi rồi,", "mời đặt lại"), INK if state == "vang" else WHITE)
    if btn:  # Nút đặt món; bấm thì lún xuống.
        c = GREEN if state != "xoay" else FADE
        p.box(x - 84 * s, y + (100 + 8 * press) * s, 168 * s, 66 * s, mix(c, INK, .25 * press), 32 * s, INK, 5)
        if state == "do" or state == "vang":
            r = 17 * s
            p.d.arc([v * S for v in (x - r, y + (133 + 8 * press) * s - r, x + r, y + (133 + 8 * press) * s + r)], 40, 330, WHITE, max(3, round(6 * s)) * S)
            p.poly([(x + 8 * s, y + (119 + 8 * press) * s), (x + 27 * s, y + (119 + 8 * press) * s), (x + 20 * s, y + (138 + 8 * press) * s)], WHITE)


def phong_to(p, x, y, f, words, color=AMBER, w=560, size=78):
    """Khung thông báo bật ra khỏi điện thoại cho dễ đọc."""
    if f <= .02:
        return
    ink = INK if color == AMBER else WHITE
    h = .56 * w
    p.box(x - w * f / 2 + 9, y - h * f / 2 + 12, w * f, h * f, bong_do(p), 22 * f)
    loi_do(p, x, y, w * f, h * f, round(size * f), color, words, ink)


def bam(p, x, y, f, s=1.0):
    """Ngón tay bấm xuống: f = 1 là chạm."""
    ngon_tay(p, x + 34 * (1 - f) * s, y + 60 * (1 - f) * s, s)
    if f > .9:
        p.disc(x, y, 46 * s, None, AMBER, max(4, round(9 * s)))


def lan(p, x0, x1, y, d=1, cut=0.0, color=DI, h=54, at=.5, gap=190, dim=False, doc=False):
    """Một làn đường, mũi tên chạy theo chiều d. cut 0..1 là khe đứt mở ra. doc = True thì vẽ dọc (x là trục)."""
    P = (lambda a, b: (b, a)) if doc else (lambda a, b: (a, b))

    def hop(a, b, fill, r=0, line=None, w=0):
        (u, v), (m, n) = P(a, y - h / 2), P(b, y + h / 2)
        p.box(u, v, m - u, n - v, fill, r, line, w)
    c = mix(color, PAPER, .55) if dim else color
    mid, g = go(x0, x1, at), gap * cut / 2
    parts = [(x0, x1)] if cut < .02 else [(x0, mid - g), (mid + g, x1)]
    for a, b in parts:
        hop(a, b, c, 0, INK, 5)
    n = max(3, int((x1 - x0) / 120))
    step = (x1 - x0) / n
    move = (p.t * 60 % step) if cut < .02 else step / 2
    for i in range(n + 1):
        a = x0 + i * step + (move if d > 0 else -move)
        if a < x0 + 26 or a > x1 - 26 or cut >= .02 and abs(a - mid) < g + 30:
            continue
        pts = [P(a - d * 9, y - 13), P(a + d * 9, y), P(a - d * 9, y + 13)]
        p.line(pts, WHITE if not dim else mix(WHITE, PAPER, .4), 7)
    if cut >= .02:
        for side in (-1, 1):  # Mép gãy răng cưa, viền đỏ.
            e = mid + side * g
            z = [P(e - side * (16 if j % 2 else 0), y - h / 2 - 8 + j * (h + 16) / 4) for j in range(5)]
            p.line(z, RED, 11)


def duong(p, x0, x1, y, di=0.0, ve=0.0, d=74, h=54, at=.5, gap=190, dim=False):
    """Đường hai chiều: làn trên chở đơn đi, làn dưới chở lời đáp về."""
    lan(p, x0, x1, y, 1, di, DI, h, at, gap, dim)
    lan(p, x0, x1, y + d, -1, ve, VE, h, at, gap, dim)


def tru(p, x0, x1, y, n=5, h=150, f=0.0):
    """Trụ cầu và mặt nước dưới đường."""
    for i in range(n):
        x = go(x0 + 40, x1 - 40, i / (n - 1))
        if f > .3 and abs(x - (x0 + x1) / 2) < 100:
            continue
        p.box(x - 16, y, 32, h, mix(FADE, INK, .15), 4, INK, 5)
    for j in range(2):
        pts = [(x0 - 10 + i * 24, y + h + 8 + j * 34 + 8 * math.sin(i * .9 + p.t * 2 + j * 2)) for i in range(int((x1 - x0 + 20) / 24) + 1)]
        p.line(pts, mix(BLUE, WHITE, .35 + .25 * j), 9)


def app(p, x, y, s=1.0, icon=True, name=True):
    """Ứng dụng đặt món của quán: hộp mui cam, thân là trang đặt món."""
    w, h = 400 * s, 330 * s
    p.box(x - w / 2 + 9, y - h / 2 + 12, w, h, bong_do(p), 26 * s)
    p.box(x - w / 2, y - h / 2, w, h, WHITE, 26 * s, INK, 6)
    p.box(x - w / 2, y - h / 2, w, 80 * s, APP, 26 * s, INK, 6)
    if name:
        p.text(x, y - h / 2 + 38 * s, "ứng dụng", round(54 * s), INK)
    if icon:
        p.bowl(x, y + 14 * s, .95 * s)
        p.box(x - 70 * s, y + 92 * s, 140 * s, 44 * s, GREEN, 22 * s, INK, 4)


def so9(p, x, y, w, rows, rh=92, k=TIM, shown=None, hot=(), icon="to", tick=None, size=None):
    """Trang quyển của Kafka. rows là nhãn từng dòng (None là dòng trống kẻ sẵn); shown là số dòng đã ghi."""
    h = rh * len(rows) + 40
    p.box(x + 9, y + 12, w, h, bong_do(p), 14)
    p.box(x, y, w, h, WHITE, 14, INK, 6)
    p.box(x, y, 30, h, MAU[k], 14, INK, 5)
    mid = lambda i: y + 20 + rh * (i + .5)
    shown = len(rows) if shown is None else shown
    z = rh / 92
    for i, n in enumerate(rows):
        cy = mid(i)
        f = clamp(shown - i)
        if (i in hot) and f and n is not None:
            p.box(x + 38, cy - rh / 2 + 5, w - 48, rh - 10, mix(AMBER, WHITE, .5), 10)
        if i:
            p.line([(x + 42, cy - rh / 2), (x + w - 12, cy - rh / 2)], mix(BLUE, WHITE, .7), 3)
        if n is None or not f:
            continue
        a = x + 52
        if n != "":
            t = size or round(rh * .58)
            tw = diner.font(t).getlength(str(n)) / S
            p.text(a + tw / 2, cy - 2, n, t, INK, count=False)
            a += tw + 18 * z
        if icon == "to":
            p.bowl(a + 32 * z, cy - 7 * z, .5 * z)
        elif icon == "ly":
            coc(p, a + 28 * z, cy + 5 * z, .62 * z, .9, CAFE)
        if x + w - 34 > a + 90 * z:
            p.line([(a + 84 * z, cy), (go(a + 84 * z, x + w - 34, f), cy)], mix(INK, WHITE, .5), max(5, round(9 * z)))
    return mid


def num(p, x, y, r, f, dim=False):
    """Núm acks ba nấc: f = 2 là all, 1 là số một, 0 là số không."""
    p.disc(x + 8, y + 11, r, bong_do(p))
    p.disc(x, y, r, WHITE, INK, 7)
    p.disc(x, y, r * .74, NIGHT, INK, 5)
    ang = lambda v: math.radians(-150 + 60 * v)
    for v, word in enumerate(("0", "1", "all")):
        a = ang(v)
        on = abs(f - v) < .3
        p.line([(x + r * 1.05 * math.cos(a), y + r * 1.05 * math.sin(a)), (x + r * 1.17 * math.cos(a), y + r * 1.17 * math.sin(a))], INK, 9)
        p.text(x + r * 1.48 * math.cos(a), y + r * 1.42 * math.sin(a), word, round(r * (.5 if on else .38)), RED if on and v < 2 else GREEN if on else mix(FADE, INK, .35))
    a = ang(f)
    p.line([(x, y), (x + r * .6 * math.cos(a), y + r * .6 * math.sin(a))], WHITE, round(r * .14))
    p.text(x, y + r * 1.36, "acks", round(r * .5))


def den(p, x, y, on, s=1.0, word=True):
    """Đèn chống trùng: on 0..1."""
    if on > .05:
        p.disc(x, y, (112 + 6 * math.sin(p.t * 3)) * s, mix(TOI if getattr(p, "toi", False) else PAPER, AMBER, .42 * on))
    p.box(x - 30 * s, y + 52 * s, 60 * s, 44 * s, NIGHT, 8 * s, INK, 5)
    p.disc(x, y, 66 * s, mix(mix(FADE, WHITE, .35), mix(AMBER, WHITE, .15), on), INK, max(4, round(6 * s)))
    p.line([(x - 22 * s, y + 46 * s), (x - 12 * s, y + 2 * s), (x, y + 22 * s), (x + 12 * s, y + 2 * s), (x + 22 * s, y + 46 * s)], INK if on > .5 else mix(FADE, INK, .4), max(3, round(5 * s)))
    if word:
        p.text(x, y + 138 * s, "chống trùng", round(52 * s), INK if on > .5 else mix(FADE, INK, .5))


def giay_dan(p, x, y, s=1.0, f=1.0, lift=0.0):
    """Tờ giấy Khoa dán: mạng rớt, xong. f là đã viết bao nhiêu, lift là góc giấy bong."""
    w, h = 420 * s, 250 * s
    a, b = x - w / 2, y - h / 2
    p.poly([(a + 9, b + 12), (a + w + 9, b + 12), (a + w + 9, b + h + 12), (a + 9, b + h + 12)], bong_do(p))
    c = 90 * s * lift
    p.poly([(a, b), (a + w, b), (a + w, b + h - c), (a + w - c, b + h), (a, b + h)], cu.GIAY)
    p.line([(a, b), (a + w, b), (a + w, b + h - c), (a + w - c, b + h), (a, b + h), (a, b)], INK, 5)
    if lift:
        p.poly([(a + w, b + h - c), (a + w - c, b + h), (a + w - c, b + h - c)], mix(cu.GIAY, INK, .22))
    if f > 0:
        p.text(x, y - 48 * s, "mạng rớt", round(76 * s), MUC)
    if f > .6:
        p.text(x, y + 48 * s, "xong", round(94 * s), GREEN)


def lich(p, x, y, name, s=1.0, f=0.0):
    """Tờ lịch xé."""
    p.box(x - 120 * s + 8, y - 110 * s + 10, 240 * s, 220 * s, bong_do(p), 14)
    p.box(x - 120 * s, y - 110 * s, 240 * s, 220 * s, WHITE, 14, INK, 6)
    p.box(x - 120 * s, y - 110 * s, 240 * s, 62 * s, RED, 14, INK, 6)
    a, b = name.split(" ", 1)
    p.text(x, y - 4 * s, a, round(48 * s))
    p.text(x, y + 58 * s, b, round(70 * s))


def giay_so(p, x, y, r, f, value, word="giây", color=INK, size=None):
    """Đồng hồ kèm số giây; f là phần vòng."""
    dong_ho(p, x, y, r, f)
    size = size or round(r * .82)
    p.text(x, y + r + size * .72, f"{value} {word}", size, color)


def banh_xe(p, x, y, s=1.0):
    for i in (-1, 1):
        p.disc(x + i * 62 * s, y, 20 * s, INK)
        p.disc(x + i * 62 * s, y, 7 * s, WHITE)


def mat_khach(p, n, x, y, r, mood=0, look=0):
    cu.mat(p, n % 6, x, y, r, mood, look)


def mat_do(p, x, y, r, state, w=9):
    """Dấu trạng thái nhỏ: xoay, ok, loi."""
    if state == "xoay":
        xoay(p, x, y, r, w)
    elif state:
        p.tick(x, y, round(r * 1.15), state == "ok")


def phim(p, x, y, s=1.0):
    """Tấm phim chụp trên hộp đèn."""
    p.box(x - 150 * s, y - 190 * s, 300 * s, 380 * s, mix(BLUE, WHITE, .82), 14, INK, 6)
    p.box(x - 128 * s, y - 168 * s, 256 * s, 336 * s, "#24323F", 8)
    c = "#B9CBD8"
    p.line([(x, y - 140 * s), (x, y + 130 * s)], c, round(18 * s))
    for i in range(5):
        for d in (-1, 1):
            r = (92 - abs(i - 2) * 8) * s
            cy = y + (-104 + i * 46) * s
            p.line([(x + d * 8 * s, cy), (x + d * r * .7, cy + 4 * s), (x + d * r, cy + 34 * s)], c, round(11 * s))


# ---- Từng cảnh ----------------------------------------------------------------

def scene_two_screenshots(p, v, u, L):
    q = p.q
    k = p.stage(1, 5, 6, 7, 9, 11, 12)
    XA, XB = 610, 1310
    if k == 0:
        ai(p, "me", 430, 440, 1.25, -1, 1)
        ai(p, "ban", 1490, 440, 1.25, 0, -1)
        p.box(120, 800, 1680, 60, WOOD, 14, INK, 6)
        f, g = A(p, .1, .25), A(p, .5, .25)
        x = go(560, 960, f)
        p.box(x - 210, 770, 420, 34, INK, 16)
        for i in (-1, 1):  # Hai tấm ảnh bật lên từ điện thoại.
            if g:
                dt(p, 960 + i * 130 * g, 780 - 260 * g, .92 * max(.1, g), "do", frame=True)
        if g < .4:
            tay_toi(p, "me", 430, 440, x - 190, 770, 1.25)
    elif k == 1:
        for i, x in enumerate((XA, XB)):
            f = A(p, 1.08 + i, .3) if i or q < 2 else 1
            if not f:
                continue
            dt(p, x, 590 + 500 * (1 - f), 1.42, "do", 47 if q > 3.1 else 0, frame=True)
            p.text(x + (-1 if i == 0 else 1) * 390, 560 + 500 * (1 - f), "thứ Ba" if i == 0 else "thứ Năm", 74, BLUE)
        if 3.1 < q < 4:
            for x in (XA, XB):
                p.box(x - 164, 480, 328, 220, None, 30, AMBER, 10 + round(3 * math.sin(p.t * 6)))
        if q >= 4:
            f = clamp((q - 4.1) / .75)
            for x in (XA, XB):
                lens(p, x - 110 + 220 * (f * 2 % 1 if f < 1 else 1), 566 + (54 if f > .5 else 0), 78)
            if f > .9:
                p.line([(925, 570), (995, 570)], GREEN, 20)
                p.line([(925, 612), (995, 612)], GREEN, 20)
    elif k == 2:
        for i, x in enumerate((300, 1620)):
            dt(p, x, 560, 1.05, "do", frame=True)
        nha(p, 960, 720, 2.15)
        ai(p, "be", 960, 680, .8, 1, 0)
        for i, x in enumerate((520, 1400)):
            g = clamp((q - 5.2 - .28 * i) / .3)
            if 0 < g:
                to_(p, go(x, 960 + (-1 if i == 0 else 1) * 380, g), 850, 1.0)
    elif k == 3:
        for i, x in enumerate((XA, XB)):
            f = A(p, 6.3 + i * .22, .14)
            dt(p, x, 590, 1.42, "do", 0, f, frame=True)
            bam(p, x + 10, 780, f, 1.2)
            p.text(x + (-1 if i == 0 else 1) * 390, 560, "thứ Ba" if i == 0 else "thứ Năm", 74, BLUE)
    elif k == 4:
        for i, x in enumerate((XA - 60, XB + 60)):
            if i and q < 8.05:
                continue
            f = A(p, 7.1 + i, .25)
            ai(p, "be", x, 420, 1.25, 1 if i == 0 else -1, 0)
            ban_an(p, x, 790, 640)
            for j in range(i + 1):
                g = A(p, 7.15 + i + j * .22, .25)
                if g:
                    to_(p, x + (j - i / 2) * 230, 712 - 200 * (1 - g), 1.3)
            p.text(x, 960, "thứ Ba" if i == 0 else "thứ Năm", 74, BLUE)
        if q > 8.5:
            hoi(p, 1700, 330, 170)
    elif k == 5:
        ai(p, "me", 370, 450, 1.3, -1 if q > 10 else 0, 1 if math.sin(p.t * 1.4) > 0 else .4)
        for i, x in enumerate((930, 1430)):
            phim(p, x, 520, 1.25)
            f = A(p, 10.3 + i * .25, .2)
            for j in range(i + 1 if f else 0):
                to_(p, x + (j - i / 2) * 180, 880, 1.15 * f, False)
        if 9.2 < q < 10:
            kinh(p, 930 + 500 * (.5 - .5 * math.cos((q - 9.2) * 5)), 480, 80)
    elif k == 6:
        ai(p, "me", 330, 460, 1.2, -1, 1)
        for i, x in enumerate((850, 1400)):
            dt(p, x, 590, 1.3, "do", 0, 0, frame=True)
            on = int(p.t * .9) % 2 == i
            bam(p, x + 20, 772 + (0 if on else 36), 0, 1.15)
            hoi(p, x + 260, 420, 170)
    else:
        ai(p, "ban", 960, 430, 1.3, -1 if q > 14 else 0, -1 if q > 14 else 0)
        f = A(p, 13.1, .35)
        if q < 14:
            p.box(500, 800, 920, 48, WOOD, 12, INK, 6)
            lap(p, 960, 700, 1.15)
            for i in (-1, 1):
                ban_tay(p, 960 + i * 120, 790 + 10 * math.sin(p.t * 13 + i), 1.2)
            if f:
                loi_do(p, go(960, 1480, f), go(690, 430, f), 420 * f + 60, 190 * f + 30, round(58 * f) if f > .9 else 0)
                if f > .9:
                    p.line([(1130, 640), (1290, 540)], RED, 9)
        else:
            ban_tay(p, 1070, 372, 1.5)
            ai(p, "me", 330, 520, 1.1, 0, 1)
            loi_do(p, 1530, 470, 480, 220, 58)
            hoi(p, 1180, 290, 170)


def scene_two_legs(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 5, 6, 7, 9)
    if k == 0:
        ai(p, "ban", 420, 460, 1.15, 0, 1)
        ai(p, "me", 960, 460, 1.15, 0, 1)
        ai(p, "khoa", 1500, 460, 1.25, -1, -1 if q < .45 else 1)
        mo_hoi(p, 1500, 460, 1.25)
    elif k == 1:
        p.box(60, 190, 1800, 810, mix(NIGHT, WHITE, .1), 30)
        p.disc(330, 330, 70, mix(AMBER, WHITE, .5), INK, 5)
        p.text(330, 480, "thứ Ba", 70, WHITE)
        ai(p, "khoa", 1130, 430, 1.35, 0, -1)
        p.box(560, 830, 1100, 50, WOOD, 12, INK, 6)
        ring = q < 1.45
        may_ban(p, 780, 740, 1.05, ring)
        if not ring:
            p.line([(1040, 560), (1010, 450)], INK, 46)
            p.line([(1040, 560), (1010, 450)], RED, 32)
    elif k == 2:  # Hai đầu dây: hầm xe bên trái, Khoa bên phải.
        ham_xe(p, 60, 190, 1180, 810)
        red = q > 3.35
        ai(p, "me", 390, 460, 1.1, -1, 1)
        f = A(p, 4.55, .15)
        dt(p, 850, 610, 1.35, "do" if red else "xoay", 38 if 3.35 < q < 4 else 0, f)
        if q > 2.5:
            bam(p, 880, 800 + 14 * math.sin(p.t * 3) * (1 - f), f, 1.15)
        m = 1 if q >= 4 else -1
        ai(p, "khoa", 1560, 540, 1.15, m, -1)
        p.line([(1460, 710), (1440, 570)], INK, 40)
        p.line([(1460, 710), (1440, 570)], RED, 28)
        if q < 3:
            hoi(p, 1740, 420, 150)
        elif q < 4:
            cu_cham(p, 1560, 270)
        else:
            chu(p, 1530, 270, "bấm lại đi chị", 58, tail=(1560, 385))
    elif k == 3:
        p.box(60, 190, 1800, 810, mix(NIGHT, WHITE, .1), 30)
        nha(p, 960, 690, 2.4)
        ai(p, "be", 960, 640, .9, 1, 0)
        f = A(p, 5.15, .35)
        to_(p, go(1500, 960, f), 836, 1.0)
        p.tick(1420, 420, 60)
    elif k == 4:
        ham_xe(p, 60, 190, 1180, 810)
        p.text(620, 260, "thứ Năm", 70, WHITE)
        ai(p, "me", 390, 460, 1.1, 0, 1)
        f = A(p, 6.45, .15)
        dt(p, 850, 610, 1.35, "do", 0, f)
        bam(p, 880, 800, f, 1.15)
        may_ban(p, 1560, 690, 1.15, False)  # Lần này điện thoại quán nằm im.
        p.box(1300, 790, 520, 44, WOOD, 12, INK, 6)
        for i in range(3):
            p.text(1640 + i * 50, 540 - i * 46, "z", 50 + 12 * i, FADE, count=False)
    elif k == 5:
        ai(p, "khoa", 330, 460, 1.2, 0, 1)
        ham_xe(p, 660, 220, 1060, 720)
        song(p, 1040, 640, 2.4, (1 if math.sin(p.t * 5) > 0 else 0) if q < 8 else 4)
        if q < 8:
            f = A(p, 7.2, .3)
            tay_toi(p, "khoa", 330, 460, go(420, 640, f), go(760, 560, f), 1.2)
            hoi(p, 890, 420, 190, WHITE)
        else:
            f = A(p, 8.1, .3)
            tay_toi(p, "khoa", 330, 460, 470, 700, 1.2)
            hoi(p, 890, 420, 190, mix(WHITE, NIGHT, .3 * f))
            p.line([(790, 520), (790 + 200 * f, 520 - 200 * f)], RED, 26) if f else None
    else:
        y = 560
        X1, X2, X3 = 230, 860, 1660
        f1, f2 = A(p, 9.15, .3), A(p, 9.5, .35)
        far = q >= 10
        dim = q >= 11
        # Khúc trước: điện thoại tới ứng dụng, đã thông.
        c = mix(GREEN, PAPER, .55 if dim else 0)
        p.box(376, y - 24, 278, 48, XAM, 24, INK, 5)
        if f1:
            p.box(376, y - 24, 278 * f1, 48, c, 24, INK, 5)
        dt(p, X1, y, 1.05, "do" if f2 > .95 else "xoay")
        app(p, X2, y, 1.0)
        if 0 < f1 < 1:
            the(p, go(390, 640, f1), y, .8)
        if 0 < f2 < 1:
            loi_do(p, go(640, 390, f2), y - 90, 170, 90)
        # Khúc sau: ứng dụng tới Kafka.
        may_chu(p, X3, y - 30, .85, 0 if far else 0)
        for i in range(3):
            so_(p, X3 + (i - 1) * 118, y + 230, i, .62)
        p.box(1066, y - 24, 410, 48, XAM, 24, INK, 5)
        if far:
            g = min(clamp((q - 10.15) / .4), .55)
            the(p, go(1080, 1460, g) + (6 * math.sin(p.t * 20) if g >= .55 else 0), y, .9)
            if q > 10.6:
                hoi(p, 1290, 420, 150)
        if dim:
            f = A(p, 11.1, .3)
            p.box(1080, 310, 384, 380, None, 40, RED, max(2, round(10 * f)))
            ai(p, "ban", 1272, 800, .7, 1, 0)


def ha(p, x, y, s, f=1.0):
    """Há miệng, che nét miệng cũ."""
    p.box(x - 32 * s, y + 36 * s, 64 * s, 26 * s, SKIN, 10 * s)
    p.d.ellipse([v * S for v in (x - 15 * s, y + (50 - 17 * f) * s, x + 15 * s, y + (50 + 17 * f) * s)], INK)


def cu_cham(p, x, y):
    """Ba chấm: đang ú ớ."""
    p.box(x - 130, y - 62, 260, 124, WHITE, 50, INK, 6)
    for i in range(3):
        p.disc(x - 56 + i * 56, y + 9 * math.sin(p.t * 7 - i), 14, FADE)


def hang_khach(p, L, t, y=880, x0=95, dx=115, r=36):
    """Mười sáu khách của buổi đứt tám giây, theo giờ thật."""
    for n in range(1, 17):
        a, b = L.khach[n]
        x = x0 + (n - 1) * dx
        on = t >= a
        if on:
            mat_khach(p, n, x, y, r, 1 if t >= b else 0)
        else:
            p.disc(x, y, r, XAM)
        if on:
            mat_do(p, x, y - 78, 24, "ok" if t >= b else "xoay", 8)


def scene_the_courier(p, v, u, L):
    q = p.q
    k = p.stage(2, 4, 5, 6, 7, 9, 10, 11, 13, 14, 15, 16)
    if k == 0:
        app(p, 560, 560, 1.75)
        f = A(p, 1.05, .4)
        x = go(900, 1370, f)
        if q < 1.05:  # Mới chỉ ló đầu ra khỏi hông ứng dụng.
            g = A(p, .45, .3)
            if g:
                thu(p, go(760, 1010, g), 470, 1.15, 1, 1, run=g not in (0, 1))
            app(p, 560, 560, 1.75)
        else:
            thu(p, go(1010, 1370, f), go(470, 400, f), go(1.15, 1.6, f), 1, 1, run=f < 1, full=2)
    elif k == 1:
        app(p, 380, 560, 1.35)
        f, g = A(p, 2.2, .45), A(p, 3.15, .4)
        hand = (go(700, 1090, f), 640)
        back = q >= 3
        thu(p, 1330, 410, 1.5, -1, 1, tays=((go(1120, 960, g), 640) if back else (1150, 660), (1480, 700)), full=1 if back else 0)
        if not back:
            the(p, hand[0], hand[1] - 20, 1.5)
        else:
            hen(p, go(1090, 780, g), 610, 1.25)
        if q < 3 and f < .3:
            p.text(960, 330, "send", 110, BLUE)
    elif k == 2:
        hen(p, 330, 480, 1.35)
        duong(p, 640, 1420, 700)
        thu(p, 740, 418, .75, 1, 0, full=1)
        may_chu(p, 1640, 700, .8)
        f = A(p, 4.4, .3)
        if f:
            p.text(1030, 440, "≠", round(150 * f) or 1, RED, count=False)
            so9(p, 1520, 230, 260, (None, None, None), 78)
    elif k == 3:
        app(p, 960, 590, 1.25)
        ok, okk = q > 5.5, q > 5.75
        hen(p, 1530, 560, 1.4, "ok" if ok else None)
        dt(p, 330, 570, 1.4, "xanh" if okk else "xoay")
        f = clamp((q - 5.55) / .2)
        if 0 < f < 1:
            p.disc(go(1380, 500, f), 560, 30, GREEN, INK, 5)
    elif k == 4:
        thu(p, 960, 420, 1.75, 1, -1, stop=True, full=2)
        for i in (-1, 1):
            for j in range(3):
                x = 960 + i * (330 + j * 60 + 12 * math.sin(p.t * 2 + j))
                p.line([(x, 520 + j * 30), (x + i * 70, 520 + j * 30)], FADE, 10)
    elif k == 5:  # Phát lại buổi đứt tám giây.
        a, b = L.ngan.net["dut"], L.ngan.net["thong"]
        t = interp(q, (7.1, 0), (7.35, a), (8.55, b), (8.8, L.khach[L.xui][1]), (8.95, 13))
        broken = a <= t < b
        c = A(p, 7.35, .08) * (1 - A(p, 8.5, .08))
        app(p, 200, 430, .72)
        may_chu(p, 1720, 430, .72)
        duong(p, 360, 1560, 430, c, c, gap=300)
        tru(p, 360, 1560, 534, 6, 90, c)
        g = clamp((q - 8.58) / .3)
        thu(p, go(500, 720, g), 204, .6, 1, 0, run=0 < g < 1, full=min(5, sum(x[0] <= t < x[1] for x in L.khach.values())), stop=broken)
        for n in (1, 2, 3, 4):  # Bốn đơn đầu đi lọt.
            h = (t - L.khach[n][0]) / .7
            if 0 < h < 1:
                the(p, go(480, 1540, h), 428, .55)
        if g:
            the(p, go(640, 1560, g), 428, .7)
        if q > 7.4:
            sec = clamp(t - a, 0, L.dut)
            p.text(1080, 270, f"{sec:.0f} giây", 84, RED if broken else GREEN)
        hang_khach(p, L, t)
    elif k == 6:
        n = 16 * clamp((q - 9.1) / .6)
        for i in range(2):
            so9(p, 230 + i * 360, 200, 320, tuple(range(1 + i * 8, 9 + i * 8)), 95, shown=clamp(n - i * 8, 0, 8))
        for i in range(16):
            x, y = 1070 + i % 4 * 210, 290 + i // 4 * 200
            mat_khach(p, i + 1, x, y, 44, 1 if n > i else 0)
            if n > i:
                p.tick(x + 62, y - 30, 30)
    elif k == 7:
        d = L.xui_doi * clamp((q - 10.1) / .7)
        mat_khach(p, L.xui, 480, 440, 105, -1 if d < L.xui_doi else 1)
        dt(p, 1010, 590, 1.5, "xoay" if d < L.xui_doi else "xanh")
        giay_so(p, 1530, 500, 190, d / 12, f"{d:.0f}", size=130)
    elif k == 8:
        if q < 12.1:
            ai(p, "khoa", 330, 460, 1.2, 0, 1)
        duong(p, 700, 1720, 700, 1, 1, gap=330)
        tru(p, 700, 1720, 806, 5, 110, 1)
        f = A(p, 12.15, .3)
        thu(p, 860, 418 + 60 * f, .75, 1, -1 if f else 0, sit=f > .5, stop=f <= .5)
        if q < 12.1:
            hoi(p, 1210, 420, 190)
        else:
            ai(p, "khoa", 330, 460, 1.2, -1, 1)
            for i in range(3):
                g = (p.t * .4 + i / 3) % 1
                p.text(960 + 60 * g + i * 30, 420 - 130 * g, "z", 40 + round(30 * g), FADE, count=False)
    elif k == 9:
        f = clamp((q - 13.35) / .55)
        dong_ho(p, 960, 540, 250, 2 * f - (1 if f > .5 else 0) if f < 1 else 1, mix(RED, WHITE, .45) if f > .5 else mix(AMBER, WHITE, .3))
        p.text(960, 900, "delivery timeout", 88)
        thu(p, 330, 520, 1.05, 1, -1, sit=True)
        p.text(1560, 520, f"{max(1, math.ceil(2 * f))} phút", 150, RED if f == 1 else INK)
    elif k == 10:
        f, g = A(p, 14.2, .15), A(p, 14.55, .15)
        thu(p, 1640, 440, 1.2, -1, -1)
        hen(p, 1240, 560, 1.5, "loi" if f > .5 else None)
        app(p, 780, 580, 1.0)
        h = clamp((q - 14.4) / .18)
        if 0 < h < 1:
            loi_do(p, go(1060, 470, h), 580, 180, 90)
        dt(p, 300, 580, 1.4, "do" if g > .5 else "xoay", 38 if g > .5 else 0)
    elif k == 11:
        ham_xe(p)
        ai(p, "me", 900, 440, 1.5, -1, 1)
        for i in (-1, 1):  # Chân tê: mấy tia nhói.
            for j in range(3):
                a = 700 + i * 0 + j * 80
                p.line([(900 + i * 215, a), (900 + i * (250 + 12 * math.sin(p.t * 12 + j)), a - 18), (900 + i * 285, a + 6)], AMBER, 11)
        dt(p, 1400, 580, 1.25, "do")
    else:
        for i, x in enumerate((480, 1440)):
            dt(p, x + (-1 if i == 0 else 1) * 180, 520, 1.12, "do", frame=True)
            if q < 17:
                thu(p, x + (150 if i == 0 else -150), 510, 1.05, 1 if i == 0 else -1, -1, sit=True)
            p.text(x + (-1 if i == 0 else 1) * 180, 900, "thứ Ba" if i == 0 else "thứ Năm", 74, BLUE)
        if q >= 17:
            for y in (480, 560):
                p.line([(870, y), (1050, y)], INK, 34)
            hoi(p, 960, 330, 150)
            lens(p, 960 - 660 * math.cos(p.t * .9), 520 + 60 * math.sin(p.t * 1.8), 95)  # Soi qua soi lại hai tấm.


ANH = ("has not been sent", "or", "no response")
VIET = ("chưa gửi", "hoặc", "chưa nghe trả lời")


def bang_log(p, x, y, w, h, parts=None, n=5, lit=(), size=84, tint=0):
    """Tờ log dài. parts: ba mảnh câu, mảnh nào None thì chỉ là vạch chữ."""
    p.box(x - w / 2 + 9, y - h / 2 + 12, w, h, bong_do(p), 16)
    p.box(x - w / 2, y - h / 2, w, h, "#2B3743" if not tint else tint, 16, INK, 6)
    if parts is None:
        for i in range(n):
            cy = y - h / 2 + h * (i + 1) / (n + 1)
            a = x - w / 2 + 46
            for j, L in enumerate((.26, .08, .34, .17)):
                L *= 1 + .2 * math.sin(i * 2.3 + j)
                if a + w * L * .8 > x + w / 2 - 24:
                    break
                p.line([(a, cy), (a + w * L * .8, cy)], RED if i == n // 2 else mix(FADE, NIGHT, .3), round(h / n * .2))
                a += w * L * .8 + 34


def cau_loi(p, y, show, lit=None, size=86, viet=0.0, cover=False):
    """Câu lỗi thật, ba mảnh; show là các mảnh hiện chữ."""
    ws = [diner.font(size if i != 1 or lit != 1 else round(size * 1.25)).getlength(w) / S for i, w in enumerate(ANH)]
    gap = 74
    x = 960 - (sum(ws) + 2 * gap) / 2
    p.box(x - 60 + 9, y - 108 + 12, sum(ws) + 2 * gap + 120, 216, bong_do(p), 16)
    p.box(x - 60, y - 108, sum(ws) + 2 * gap + 120, 216, "#2B3743", 16, INK, 6)
    out = []
    for i, (w, word) in enumerate(zip(ws, ANH)):
        c = x + w / 2
        out.append(c)
        if i in show:
            if lit == i:
                p.box(x - 22, y - 78, w + 44, 156, AMBER, 18)
            p.text(c, y - 4, word, size if i != 1 or lit != 1 else round(size * 1.25), INK if lit == i else WHITE)
        else:
            p.line([(x + 8, y), (x + w - 8, y)], mix(FADE, NIGHT, .35), 22)
        if viet > i:
            p.text(c, y + 190, VIET[i], 68, RED if i == 1 else INK)
        x += w + gap
    return out


def scene_the_word_or(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 5, 10, 12, 13, 14)
    if k == 0:
        ai(p, "ban", 380, 450, 1.25, 0, 1)
        for i, x in enumerate((960, 1480)):
            f = A(p, .1 + .25 * i, .3)
            dt(p, x, 580 + 60 * (1 - f), 1.35 * (.6 + .4 * f), "do", 38 if i == 0 or q > .4 else 0)
    elif k == 1:
        f = A(p, 1.15, .5)
        thu(p, 560, 400, 1.55, 1, 0, tays=((420, 700), (760, 560)))
        w = go(120, 900, f)
        bang_log(p, 800 + w / 2, 560, w, 420) if f > .15 else None
        if f == 1:
            p.text(1250, 870, "log", 84)
    elif k == 2:  # Hai tờ log trượt chồng khít lên nhau.
        f = A(p, 4.15, .5)
        for i in range(2):
            if i and q < 3.02:
                continue
            g = 1 if i == 0 else A(p, 3.05, .3)
            y = go((400, 800)[i], 600, f)
            bang_log(p, 1080 + 1500 * (1 - g), y, 1300, 300, n=4)
            if f < .5:
                p.text(240, y, "thứ Ba" if i == 0 else "thứ Năm", 74, BLUE)
        if f == 1:
            p.box(430, 450, 1300, 300, None, 16, GREEN, 12)
            p.tick(240, 600, 78)
    elif k == 3:
        if q < 7:  # Khoa đọc nửa câu.
            cs = cau_loi(p, 380, (0,), 0 if q < 7 else None)
            f = A(p, 5.1, .35)
            ai(p, "khoa", go(200, 560, f), 690, 1.1, 0 if q < 6 else 1, 0)
            chu(p, 1090, 730, "chưa gửi đi", 72, tail=(720, 720)) if q > 5.5 else None
            if q >= 6:
                tay_toi(p, "khoa", 560, 690, 415, 530 - 10 * abs(math.sin(p.t * 5)), 1.1, -1)
        elif q < 8.02:
            f = A(p, 7.5, .3)
            cs = cau_loi(p, 380, (0,) if f < 1 else (0, 1), 1 if f == 1 else None)
            ai(p, "khoa", 400, 720, 1.0, 0 if f < 1 else -1, 1)
            ai(p, "me", 1420, 690, 1.15, 0, -1)
            tay_toi(p, "me", 1420, 690, go(1240, cs[1] + 40, f), go(820, 520, f), 1.15, -1)
        else:
            n = 3 if q < 9 else 0
            cau_loi(p, 430, (0, 1, 2), 1, viet=0 if q < 9 else 3 * clamp((q - 9.05) / .6))
            for i, ten in enumerate(("khoa", "ban", "me")):
                cu.mat(p, ten, 560 + i * 400, 850, 66, 0, 0)
    elif k == 4:
        ai(p, "ban", 330, 460, 1.2, 0 if q < 11 else -1, 1)
        if q < 11:
            n = 1 + int(8 * clamp((q - 10.1) / .7))
            for i in range(n):
                bang_log(p, 1150 + (i % 3 - 1) * 44, 330 + i * 62, 1100, 230, n=3)
        else:
            p.box(610 + 9, 400 + 12, 1200, 260, bong_do(p), 16)
            p.box(610, 400, 1200, 260, "#2B3743", 16, INK, 6)
            p.text(1035, 526, ANH[0], 90, WHITE)
            f = A(p, 11.2, .4)  # Nửa sau bị gập lại.
            x = go(1810, 1650, f)
            p.poly([(x, 392), (1830, 392), (1830, 684), (x, 684)], PAPER)
            p.poly([(x, 400), (x, 660), (x - 150 * f, 640), (x - 150 * f, 420)], mix("#2B3743", WHITE, .35)) if f > .1 else None
            p.line([(x, 400), (x, 660)], INK, 7)
    elif k == 5:
        ai(p, "khoa", 960, 450, 1.35, 0, 1 if math.sin(p.t * 2.2) > 0 else -1)
        tui(p, 360, 580, 2.3, 2)
        so9(p, 1420, 400, 330, ("", None, None), 110)
        hoi(p, 360, 330, 150)
        hoi(p, 1590, 330, 150)
    elif k == 6:  # Đứng ở đầu đường, sương che nửa sau.
        duong(p, 420, 1500, 720)
        for i in range(9):  # Sương.
            a = p.t * .5 + i * 1.3
            p.disc(1090 + i * 76 + 16 * math.sin(a), 640 + (i % 3 - 1) * 110 + 12 * math.cos(a), 140, mix(PAPER, FADE, .3 + .04 * (i % 3)))
        p.poly([(500, 470), (1010, 560), (1010, 830), (500, 480)], mix(AMBER, WHITE, .55))
        duong(p, 420, 960, 720)
        thu(p, 430, 385, .92, 1, 0, look=1)
        hoi(p, 1400, 640, 220)
    else:
        f = A(p, 15.2, .4)
        quang(p, 1120, 580, 330, mix(AMBER, PAPER, .55))
        x = go(1120, 900, f)
        so_(p, x, 580, TIM, 2.3)
        ai(p, "ban", 380, 450, 1.3, 0, 1)
        if q >= 15:
            tay_toi(p, "ban", 380, 450, go(560, x - 172, f), go(760, 620, f), 1.3)
        else:
            for i in (-1, 1):  # Quyển đơn làm nhân chứng: có mắt.
                p.disc(1120 + 12 + i * 44, 540, 13, INK)


def ray(p, x0, x1, y, press, red, dots, word=None):
    """Đường thời gian một tối: lúc bấm, lúc chữ đỏ, các dòng trong quyển (chỗ 0..1, tiến độ hiện)."""
    p.line([(x0, y), (x1, y)], INK, 9)
    at = lambda f: go(x0, x1, f)
    p.line([(at(press), y - 34), (at(press), y + 34)], INK, 9)
    ban_tay(p, at(press), y + 66, 1.3)
    if red:
        loi_do(p, at(red), y - 96, 180, 96)
        p.line([(at(red), y - 46), (at(red), y + 30)], RED, 10)
    for f, g in dots:
        if g:
            the(p, at(f), y - 88 - 60 * (1 - g), .95)
            p.disc(at(f), y, 17, AMBER, INK, 5)
    if word:
        p.text(x0 - 160, y, word, 72, BLUE)


def san(p, L, q, di, ve, rows, state, t=None, bowls=0, sent=None, back=None, drop=None, hot=(), count=None):
    """Sân dựng lại: ứng dụng bên trái, đường hai chiều to ở giữa, Kafka và quyển bên phải."""
    app(p, 300, 470, 1.15, icon=False)
    if state == "xoay":
        xoay(p, 300, 500, 60, 18)
    elif state == "do":
        loi_do(p, 300, 490, 340, 130, 54)
        p.box(220, 580, 160, 48, GREEN, 24, INK, 4)
    else:
        p.tick(300, 500, 70)
    duong(p, 540, 1350, 420, di, ve, d=112, h=88, gap=300)
    may_chu(p, 1580, 470, 1.05, 1 if rows and count else 0)
    so9(p, 1090, 740, 720, ("",) * 2, 128, shown=rows, hot=hot)
    thu(p, 620, 206, .5, 1, -1 if di else 0)
    if t is not None:
        dong_ho(p, 250, 850, 110, t / 12)
        p.text(570, 850, f"{t:.0f} giây", 110, RED if t >= L.han else INK)
    if sent is not None and 0 < sent < 1:
        the(p, go(610, 1330, sent), 416, 1.2)
    if back is not None and 0 < back < 1:
        dap(p, go(1300, 610, back), 532, 1.2)
    if drop is not None and drop > 0:  # Lời đáp rớt xuống khe.
        dap(p, 955, go(532, 950, drop), 1.2)
    for i in range(bowls):
        to_(p, 200 + i * 230, 850, 1.5)


def scene_two_directions(p, v, u, L):
    q = p.q
    k = p.stage(3, 9, 10, 12, 15, 20)
    if k == 0:
        may_chu(p, 430, 480, 1.35, 1 if q < 2 else 0)
        n = 4 * clamp((q - .15) / .7)
        x, y, w = 960, 260, 720
        mid = so9(p, x, y, w, ("",) * 4, 150)
        for i in range(4):
            f = clamp(n - i)
            if f:
                cy = mid(i)
                dong_ho(p, x + w - 90, cy, 54 * f, .12 + .07 * i, mix(BLUE, WHITE, .6))
        if q < 2 and 0 < n < 4:
            i = int(n)
            tx, ty = x + w - 90, mid(i) - 30 * abs(math.cos((n - i) * math.pi))
            p.box(tx - 24, ty - 150, 48, 84, WOOD, 16, INK, 5)
            p.box(tx - 60, ty - 74, 120, 36, BLUE, 8, INK, 5)
        if 1 <= q < 2:  # May mà có dặn: rà từng dấu giờ.
            i = min(3, int((q - 1.05) / .2))
            quang_vien(p, x + w - 90, mid(max(0, i)), 72)
        if q >= 2:  # Giờ mặc định là của bên gửi: dấu lạc đường.
            f = A(p, 2.15, .3)
            app(p, 430, 890, .68)
            for i in range(int(8 * f)):
                a = i / 8
                p.line([(620 + a * 260, 850 - a * 200), (636 + a * 260, 838 - a * 200)], RED, 10)
            dong_ho(p, 680, 890, 62, .6, mix(RED, WHITE, .5))
            p.tick(850, 640, 46, False) if q > 2.5 else None
    elif k == 1:
        ray(p, 420, 1780, 420, .04, .62, [(.84, A(p, 3.45, .25))], "thứ Ba")
        if 4 <= q < 5:
            quang_vien(p, 420 + 1360 * .84, 332)
            bam(p, 420 + 1360 * .84 + 6, 480, 1, 1.0)
        if q >= 5:
            ray(p, 420, 1780, 820, .04, .62, [(.84, A(p, 5.3, .2)), (.075, A(p, 5.55, .2))], "thứ Năm")
        if 6 <= q < 7:
            quang_vien(p, 420 + 1360 * .84, 732)
            bam(p, 420 + 1360 * .84 + 6, 880, 1, 1.0)
        if q >= 7:
            quang_vien(p, 420 + 1360 * .075, 732)
            f = A(p, 7.35, .4)
            a, b = 420 + 1360 * .075 + 26, 420 + 1360 * .62 - 14
            p.line([(a, 868), (go(a, b, f), 868)], RED, 13)
            if f == 1:
                p.text((a + b) / 2, 936, "gần 2 phút", 76, RED)
        if q >= 8:
            cu.mat(p, "khoa", 850, 590, 66, 0, -1)
            ha(p, 850, 590, 66 / 82)
    elif k == 2:
        f = A(p, 9.3, .45)
        r = go(230, 150, f)
        dong_ho(p, 960, 520, r + 40, 1 - .9 * f)
        p.text(960, 880, "2 phút" if f < .5 else f"{L.han} giây", 150, INK if f < .5 else BLUE)
        ai(p, "ban", 330, 460, 1.15, 0, 1)
        ai(p, "khoa", 1590, 460, 1.15, 0, -1)
    elif k == 3:
        app(p, 250, 540, 1.0)
        may_chu(p, 1660, 540, 1.0, 1)
        f = A(p, 10.05, .4)
        lan(p, 470, go(480, 1430, f), 490, 1, 0, DI, 92)
        if f > .3:
            lan(p, go(1420, 470, A(p, 10.3, .35)), 1430, 630, -1, 0, VE, 92)
        if q >= 11:
            g, h = clamp((q - 11.12) / .36), clamp((q - 11.55) / .36)
            if g < 1:
                the(p, go(500, 1400, g), 486, 1.25)
            if 0 < h:
                dap(p, go(1390, 520, h), 626, 1.2)
    elif k == 4:
        c = A(p, 12.1, .15) * (1 - A(p, 14.02, .1))
        t = L.han * clamp((q - 13.02) / .45) if q >= 13 else 0
        red = q >= 13.5 and q < 14.3
        b = clamp((q - 14.35) / .25)
        r = clamp((q - 14.6) / .1)
        stuck = min(.15, clamp((q - 12.35) / .5) * .15) if q < 14 else None
        san(p, L, q, c, c, r * len(L.ba.rows), "do" if red else "xanh" if q > 14.8 else "xoay", t if q < 14.35 else None, L.ba.served if q > 14.8 else 0,
            sent=stuck if stuck is not None else (b if b < 1 else None), back=clamp((q - 14.62) / .16), hot=(0,) if r else (), count=r)
        if 14.12 < q < 14.35:
            bam(p, 310, 640, 1, 1.1)
        if q > 13.55 and q < 14:
            p.box(1074, 724, 752, 328, None, 22, RED, 11)
    elif k == 5:
        cut = A(p, 15.3, .15) * (1 - A(p, 19.02, .08))
        a = clamp((q - 16.05) / .28)
        n1 = clamp((q - 16.34) / .1)
        bk = clamp((q - 16.6) / .3) * .5
        dr = clamp((q - 17.05) / .5)
        t = L.han * clamp((q - 18.02) / .45) if q >= 18 else 0
        b = clamp((q - 19.3) / .22)
        n2 = clamp((q - 19.52) / .1)
        san(p, L, q, 0, cut, n1 + n2, "do" if 18.5 <= q < 19.25 else "xanh" if q > 19.72 else "xoay", t if 18 <= q < 19.3 else None, L.nam.served if q > 19.75 else 0,
            sent=a if q < 17 else b, back=bk if 16.6 < q < 17.05 else clamp((q - 19.56) / .16), drop=dr if q >= 17.05 and q < 19 else None,
            hot=(1,) if n2 else (0,) if n1 and q < 18 else (), count=n1)
        if 16.4 < q < 17:
            chu(p, 1640, 222, "ghi rồi", 60, tail=(1590, 300))
        if 19.12 < q < 19.3:
            bam(p, 310, 640, 1, 1.1)
    else:  # Ứng dụng ngồi đợi, Kafka xong từ lâu.
        app(p, 380, 540, 1.3)
        xoay(p, 380, 875, 74, 22)
        may_chu(p, 1560, 480, 1.05, 1)
        so9(p, 1330, 720, 460, ("",), 150, hot=(0,))
        lan(p, 660, 1310, 470, 1, 0, DI, 60)
        lan(p, 660, 1310, 560, -1, 1, VE, 60)
        dap(p, 985, 860 + 6 * math.sin(p.t * 3), 1.15)
        hoi(p, 560, 875, 130)


def mo_vung(p, y0, y1, k):
    """Làm mờ một dải ngang đã vẽ, để mắt nhìn phần còn lại."""
    z = (0, y0 * S, 1920 * S, y1 * S)
    old = p.im.crop(z)
    p.im.paste(Image.blend(old, Image.new("RGB", old.size, PAPER), k), z[:2])


def quang_vien(p, x, y, r=100):
    p.disc(x, y, r + 5 * math.sin(p.t * 6), None, RED, 11)


def nua(p, y, f, book):
    """Một tối nhìn từ hai phía của vách: trái là phía ứng dụng, phải là phía Kafka."""
    thu(p, 270, y - 90, .62, 1, -1)
    hen(p, 520, y + 6, .92, None if f < .5 else "loi", word=False)
    for i in range(3):
        a = 700 + i * 88
        p.disc(a, y, 15 + 4 * math.sin(p.t * 4 - i), FADE)


def scene_honest_answer(p, v, u, L):
    q = p.q
    k = p.stage(2, 4, 5, 6, 7, 8, 10, 12, 14)
    if k == 0:
        ai(p, "me", 330, 450, 1.2, 0, 1)
        app(p, 850, 580, 1.15)
        tuong(p, 1250, 200, 800, 110)
        f = 0 if q < 1 else A(p, 1.1, .3)
        hoi(p, 1560, 560, 330, mix(FADE, INK, .2))
        if f:
            loi_do(p, 850, 330 - 20 * f, 330, 120)
            p.tick(850, 880, 60, False)
    elif k == 1:  # Gọi điện dặn, vừa dặn xong thì mất tiếng.
        ai(p, "ban", 430, 460, 1.3, 0 if q < 3 else -1, 1)
        p.line([(330, 660), (330, 500)], INK, 44)
        p.line([(330, 660), (330, 500)], RED, 31)
        cut = A(p, 2.65, .1)
        lan_day(p, 640, 1290, 560, cut)
        g = clamp((q - 2.15) / .45)
        if 0 < g < 1:
            chu_bong(p, go(660, 1260, g), 470)
        if q < 3:
            ai(p, "son", 1500, 460, 1.3, 0, -1)
        else:  # Nghe kịp hay chưa: hai khả năng thay nhau sau màn sương.
            p.box(1300, 210, 420, 780, mix(NIGHT, WHITE, .12), 30, INK, 6)
            hoi(p, 1510, 590, 320, WHITE)
    elif k == 2:  # Vách ngăn: trái giống hệt nhau, phải khác nhau.
        for i, y in enumerate((390, 800)):
            nua(p, y, 0, i)
        p.box(90, 200, 840, 390, None, 30, FADE, 6)
        p.box(90, 610, 840, 390, None, 30, FADE, 6)
        tuong(p, 1010, 190, 820, 90)
        f = [A(p, 4.25, .25), A(p, 4.45, .25)]
        for i, y in enumerate((390, 800)):
            if f[i]:
                so9(p, 1330, y - 145, 420, ("" if i else None, None), 125, hot=(0,), shown=2)
            if i and f[1] == 1:
                dap(p, 1190, y + 20, .9)
                p.line([(1130, y + 80), (1250, y - 40)], RED, 14)
        if q > 4.75:
            for y in (590, 622):
                p.line([(470, y), (550, y)], GREEN, 17)
    elif k == 3:
        ai(p, "khoa", 440, 450, 1.35, 1, 1)
        so9(p, 960, 260, 640, ("", "", None, None), 150)
        lens(p, 1240 + 120 * math.sin(p.t * 1.5), interp(q, (5.2, 340), (5.9, 800)), 90)
    elif k == 4:
        so9(p, 1130, 320, 560, ("", "", None), 150)
        n = int(A(p, 6.3, .15))  # Tờ lịch lật ngược về tối có hai dòng.
        dong_ho(p, 880, 800, 110, 1 - p.t * .16 % 1)
        for i, d in enumerate(("thứ Sáu", "thứ Năm")):
            if i <= n and n - i < 3:
                lich(p, 480 - (n - i) * 26, 580 - (n - i) * 34, d, 1.55) if i == n else p.box(480 - (n - i) * 26 - 186, 580 - (n - i) * 34 - 170, 372, 341, WHITE, 14, INK, 5)
    elif k == 5:
        app(p, 270, 470, .95)
        duong(p, 480, 1310, 460)
        so9(p, 1370, 330, 420, (None, None, None), 130)
        lens(p, 1590, 520 + 60 * math.sin(p.t * 2), 84)
        the(p, 560 + 620 * (p.t * .16 % 1), 456, 1.05)
        ai(p, "khoa", 960, 760, .85, -1, 1)
    elif k == 6:
        f = A(p, 8.3, .25)
        hen(p, 860, 570, 2.9, "?" if f > .5 else "loi", word=False)
        if q < 9:
            thu(p, 300, 440, 1.25, 1, -1)
            p.text(860, 310, "tôi không biết", 72) if f > .5 else p.text(860, 310, "hết giờ", 84)
        else:
            g = A(p, 9.2, .3)
            ai(p, "ban", 300, 450, 1.25, 0, 1)
            chu(p, 1520, 400, "đơn chưa vào", 68, tail=(1210, 520))
            if q > 9.55:
                p.line([(1310, 406), (1310 + 420 * A(p, 9.55, .25), 394)], RED, 16)
            p.text(860, 310, "tôi không biết", 72)
    elif k == 7:
        f = A(p, 10.3, .3)
        ai(p, "ban", 330, 460, 1.2, -1 if q >= 11 else 0, 1)
        loi_do(p, 960, 480, 620, 300, 92 if f > .5 else 0)
        if q < 11:
            but(p, 700 + 700 * clamp((q - 10.05) / .7), 610, 1.3, -.7)
        else:
            ai(p, "be", 1610, 560, 1.0, -1, -1)
            for j in range(2):
                g = A(p, 11.05 + .25 * j, .3) if j else 1
                if g:
                    to_(p, go(960, 1500 + j * 220, g), go(600, 850, g), 1.15)
            p.line([(1120, 700), (1360, 820)], RED, 12)
            p.poly([(1400, 838), (1350, 850), (1372, 800)], RED)
    elif k == 8:
        nod = 14 * abs(math.sin(p.t * 3.2)) if q > 13.1 else 0
        ai(p, "ban", 560, 500, 1.4, 0, 1)
        ai(p, "me", 1360, 500 + nod, 1.4, 0 if q < 13 else 1, -1)
        if q > 12.5:
            chu(p, 640, 268, "em chưa biết", 78, tail=(600, 380))
        if q >= 13:
            p.tick(1590, 330, 54)
    else:  # Bao hồ sơ bệnh viện: chưa có kết quả thì để trống.
        ai(p, "me", 380, 450, 1.3, 0, 1)
        p.box(790, 260, 900, 620, WHITE, 18, INK, 7)
        p.box(1160, 300, 150, 44, RED, 6)
        p.box(1213, 247 + 0, 44, 150, RED, 6)
        p.text(1240, 520, "chưa có kết quả", 92)
        f = A(p, 14.5, .2)
        if f:
            p.text(1240, 730, "khỏe rồi", 84, FADE)
            p.line([(1060, 736), (1060 + 360 * f, 722)], RED, 16)


def chu_bong(p, x, y, s=1.0):
    """Câu nói bay trên dây: bong bóng có tô."""
    p.box(x - 90 * s, y - 62 * s, 180 * s, 116 * s, WHITE, 40 * s, INK, 6)
    p.bowl(x, y - 14 * s, .66 * s)


def lan_day(p, x0, x1, y, cut):
    """Dây điện thoại, đứt ở giữa."""
    m = (x0 + x1) / 2
    wav = lambda a, b: [(x, y + 12 * math.sin((x - x0) / 34)) for x in range(int(a), int(b), 12)]
    if cut < .05:
        p.line(wav(x0, x1), INK, 13)
    else:
        p.line(wav(x0, m - 70 * cut), INK, 13)
        p.line(wav(m + 70 * cut, x1), INK, 13)
        set_(p, m, y - 6, .75 * cut)


def scene_nine_trips(p, v, u, L):
    q = p.q
    k = p.stage(2, 4, 5, 9, 10, 12, 13, 14)
    n9 = len(L.toi)
    if k == 0:
        up = q > 1.12
        ai(p, "khoa", 560, 440 if up else 490, 1.35, 0, 1 if up else 0)
        p.box(160, 850, 1000, 50, WOOD, 12, INK, 6)
        so9(p, 700, 640, 420, ("", None), 96)
        n = n9 * clamp((q - 1.35) / .5) if up else 0
        for i in range(n9):
            x, y = 1290 + i % 3 * 200, 330 + i // 3 * 160
            if n > i:
                the(p, x, y, 1.05, L.nam.rows[0]["press"])
        if n >= n9:
            p.text(1490, 830, f"{n9} lần", 110, RED)
    elif k == 1:  # Chạy đúng chín chuyến theo giờ thật.
        t = L.han * clamp((q - 2.15) / 1.6)
        app(p, 220, 520, .85)
        duong(p, 410, 1420, 560, 0, 1, gap=170)
        may_chu(p, 1640, 530, .95, 0)
        n = sum(a <= t for a in L.toi)
        since = min((t - a for a in L.toi if a <= t), default=9)
        nxt = next((a for a in L.toi if a > t), None)
        g = clamp(1 - (nxt - t) / .3) if nxt is not None else 0
        thu(p, 520 + 60 * abs(math.sin(p.t * 3)), 298, .65, 1, 0, run=t < L.han)
        if 0 < g < 1:
            the(p, go(620, 1400, g), 556, .95, 1)
        if since < .22:
            dap(p, go(1390, 960, since / .22), 634, .85)
        p.text(1640, 290, n, 170, RED)
        for i, a in enumerate(L.toi):  # Vạch từng lần tới trên trục sáu giây.
            x = 300 + 1200 * a / L.han
            if a <= t:
                p.line([(x, 822), (x, 902)], RED, 13)
        p.line([(300, 862), (1500, 862)], INK, 8)
        p.disc(300 + 1200 * t / L.han, 862, 20, AMBER, INK, 5)
        p.text(1690, 862, f"{L.han} giây", 80)
    elif k == 2:
        ai(p, "me", 700, 450, 1.45, 0, 1)
        ban_dem(p, 1290, 560, 1 + int(clamp((q - 4.1) / .7) * 4), 1.5)
    elif k == 3:
        # Trái: chín thẻ ra một dòng. Phải: hai cú bấm ra hai dòng.
        big = A(p, 8.05, .35)
        xL = go(480, 700, big)
        for i in range(n9):
            f = clamp((q - 5.1) / .7 * n9 - i) if q < 6 else 1
            if f:
                the(p, xL - 290 + i % 5 * 145 + (i // 5) * 72, 330 + i // 5 * 140, .76, 1)
        p.line([(xL, 560), (xL, 640)], INK, 13)
        p.poly([(xL - 32, 632), (xL + 32, 632), (xL, 676)], INK)
        so9(p, xL - 220, 710, 440, ("",), 130, shown=clamp((q - 5.2) / .1) if q < 6 else 1, hot=(0,) if q >= 8 else ())
        if q >= 6 and q < 8.4:
            cover = A(p, 7.2, .35)
            xR = 1440 + 700 * big
            for i in range(2):
                f = A(p, 6.1 + .2 * i, .15) if q < 7 else 1
                if f:
                    ngon_tay(p, xR - 160 + i * 230, 350 + 40 * (1 - f), 1.35)
                    p.disc(xR - 160 + i * 230, 350, 56, None, AMBER, 10)
            p.line([(xR, 560), (xR, 640)], INK, 13)
            p.poly([(xR - 32, 632), (xR + 32, 632), (xR, 676)], INK)
            so9(p, xR - 220, 710, 440, ("", ""), 110, shown=2 * clamp((q - 6.5) / .2) if q < 7 else 2)
            if q >= 7:
                p.box(xR - 330, 1010 - 820 * cover, 640, 820 * cover, mix(PAPER, FADE, .55), 24, FADE, 6)
                if cover == 1 and not big:
                    hoi(p, xR - 10, 600, 220, WHITE)
        elif q < 6:
            ai(p, "me", 1440, 480, 1.1, 0, -1)
        if q >= 8.4:
            hoi(p, 1330, 560, 330)
    elif k == 4:  # Đóng số trước khi mang đi.
        f = A(p, 9.12, .12)
        down = 1 - abs(2 * clamp((q - 9.12) / .24) - 1)
        stamped = q > 9.24
        fan = clamp((q - 9.5) / .38)
        X = 640
        thu(p, 330, 420, 1.4, 1, 0, tays=((230, 690), (X + 150, go(400, 600, down) - 115)) if fan < .2 else None, full=0)
        if fan:
            for i in range(n9 - 1, -1, -1):
                g = clamp(fan * n9 - i)
                if g:
                    the(p, go(X, 860 + i % 3 * 330, g), go(700, 340 + i // 3 * 230, g), go(2.0, 1.5, g), 1)
        else:
            the(p, X + 90, 700, 2.2, 1 if stamped else None)
            y = go(400, 600, down)
            p.box(X + 120, y - 120, 70, 90, WOOD, 20, INK, 5)
            p.box(X + 90, y - 34, 130, 40, BLUE, 8, INK, 5)
    elif k == 5:
        g = (p.t * .42) % 1
        may_chu(p, 960 + (22 * math.sin(p.t * 9) if g > .45 else 0), 440, 1.35, 0 if g > .45 else 1)
        so9(p, 1330, 330, 450, (1, None), 160, hot=(0,), icon="to")
        x = go(150, 620, g / .45) if g < .45 else go(620, 150, (g - .45) / .55)
        if q < 11:
            if g < .45:
                the(p, x, 480, 1.4, 1)
            else:
                dap(p, x, 640, 1.2)
                chu(p, 960, 800, "có rồi", 76, tail=(960, 670))
        else:
            for i in range(n9):  # Bao nhiêu mũi tên cũng về một dòng.
                y = 250 + i * 90
                the(p, 180, y, .8, 1)
                p.line([(262, y), (660, 480)], mix(BLUE, WHITE, .35), 6)
    elif k == 6:
        ke(p, 330, 400, 1.35, ("T-1",), (1,), (1,))
        ai(p, "khoa", 760, 450, .95, 1, -1)
        thu(p, 1390, 380, 1.25, 1, 1, full=1, tays=((1290, 640), (1570, 560)))
        the(p, 1600, 510, 1.25, 1)
        p.text(1010, 965, "idempotent", 110, GREEN)
    elif k == 7:
        den(p, 960, 500, 1, 1.7)
        thu(p, 380, 440, 1.1, 1, 1)
        ai(p, "ban", 1540, 460, 1.15, 1, -1)
    else:
        f = A(p, 14.05, .3)
        p.box(140, 220, 560, 780, mix(WOOD, INK, .5), 10, INK, 7)
        p.box(170, 250, 500, 750, TOI, 6)
        ai(p, "son", go(260, 440, f), 500, 1.3, -1, 1)
        chu(p, 1290, 330, "cả đống dòng", 78, tail=(620, 480)) if q > 14.3 else None
        so9(p, 1000, 500, 600, ("",) * 5, 100, 2, shown=5 * clamp((q - 14.5) / .35), icon="ly") if q > 14.4 else None


def ban_dem(p, x, y, n, s=1.0):
    """Bàn tay xòe đếm: n ngón giơ lên."""
    for i in range(4):
        up = i < n
        a = x + (-84 + i * 56) * s
        top = y - (190 - abs(i - 1.4) * 22) * s if up else y - 40 * s
        p.line([(a, y), (a, top)], INK, round(56 * s))
        p.line([(a, y), (a, top)], SKIN, round(44 * s))
    t = (x + 176 * s, y - 40 * s) if n > 4 else (x + 60 * s, y + 60 * s)
    p.line([(x + 80 * s, y + 90 * s), t], INK, round(56 * s))
    p.line([(x + 80 * s, y + 90 * s), t], SKIN, round(44 * s))
    p.box(x - 114 * s, y - 40 * s, 226 * s, 210 * s, SKIN, 60 * s, INK, round(6 * s))
    p.box(x - 74 * s, y + 160 * s, 148 * s, 110 * s, "#DDEBEE", 10, INK, round(6 * s))


def may_thu(p, x, y, s=1.0, state=None, tag=True):
    """Máy thử của quán: máy tính cũ trên bàn riêng, có bảng tên."""
    p.box(x - 190 * s + 8, y - 170 * s + 10, 380 * s, 270 * s, bong_do(p), 20)
    p.box(x - 190 * s, y - 170 * s, 380 * s, 270 * s, "#B8A6C9", 20, INK, 6)
    p.box(x - 162 * s, y - 144 * s, 324 * s, 208 * s, WHITE, 10, INK, 4)
    p.box(x - 60 * s, y + 98 * s, 120 * s, 34 * s, "#B8A6C9", 4, INK, 5)
    p.box(x - 150 * s, y + 130 * s, 300 * s, 26 * s, "#B8A6C9", 10, INK, 5)
    if state == "ly":
        coc(p, x, y - 26 * s, 1.25 * s, .9, CAFE)
    elif state == "xoay":
        xoay(p, x, y - 40 * s, 56 * s, round(16 * s))
    elif state == "do":
        loi_do(p, x, y - 40 * s, 270 * s, 140 * s)
    if tag:
        p.text(x, y + 216 * s, "máy thử", round(64 * s), mix("#B8A6C9", INK, .6))


def scene_nine_rows(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 3, 5, 6, 8, 9, 11, 13, 14)
    n9 = len(L.thu.rows)
    if k == 0:
        f = A(p, .3, .35)
        p.kitchen(480, 560, True, p.t * .5, 1.3)
        for i in range(9):
            p.line([(960, 230 + i * 86), (960, 262 + i * 86)], FADE, 9)
        may_thu(p, 1440, 560 + 40 * (1 - f), 1.35, "ly" if q > .6 else None)
    elif k == 1:
        ai(p, "son", 460, 440, 1.3, 0 if q < 1.7 else -1, 1)
        st = "ly" if q < 1.3 else "xoay" if q < 1.7 else "do"
        may_thu(p, 1280, 540, 1.55, st, False)
        tay_toi(p, "son", 460, 440, 930, 640, 1.3)
        if q > 1.35:
            set_(p, 1690, 360, 1.0 + .05 * math.sin(p.t * 15))
    elif k == 2:
        f = clamp((q - 2.15) / .75)
        ai(p, "son", 420, 440, 1.3, -1, 1)
        x, w = 900, 760  # Trang dài kéo ra khỏi khung, không đếm số.
        p.box(x + 9, 200, w, 830, bong_do(p), 0)
        p.box(x, 190, w, 840, WHITE, 0, INK, 6)
        p.box(x, 190, 30, 840, MAU[2], 0, INK, 5)
        off = f * 260 % 100
        for i in range(-1, 9):
            cy = 250 + i * 100 - off + 50
            if 215 < cy < 1000 and i < 1 + 12 * f:
                p.text(x + 130, cy, L.thu.rows[0]["code"], 56, INK, count=False)
                coc(p, x + 260, cy + 4, .6, .9, CAFE)
                p.line([(x + 340, cy), (x + 690, cy)], mix(INK, WHITE, .5), 10)
            if 200 < cy + 50 < 1020:
                p.line([(x + 42, cy + 50), (x + w - 14, cy + 50)], mix(BLUE, WHITE, .7), 3)
    elif k == 3:
        ai(p, "khoa", 470, 460, 1.3, 0, 1)
        ai(p, "son", 1420, 460, 1.3, 0 if q < 4 else 1, -1)
        if q < 4:  # Bấm lố tay: ngón tay gõ liên hồi.
            f = abs(math.sin(p.t * 9))
            ngon_tay(p, 900, 520 + 50 * f, 1.5)
            for i in range(3):
                p.disc(900, 600, 60 + i * 34, None, mix(AMBER, PAPER, i * .3), 8)
            hoi(p, 720, 330, 150)
        else:
            f = A(p, 4.1, .25)
            x, y = 1130, go(800, 560, f)
            p.line([(1300, 700), (x + 20, y + 90)], INK, 58)
            p.line([(1300, 700), (x + 20, y + 90)], WHITE, 44)
            p.line([(x, y + 60), (x, y - 130)], INK, 58)
            p.line([(x, y + 60), (x, y - 130)], SKIN, 46)
            p.box(x - 56, y + 10, 118, 110, SKIN, 40, INK, 6)
            p.text(880, 520, "1", 260, GREEN) if f == 1 else None
    elif k == 4:
        may_thu(p, 640, 520, 1.6, "xoay", True)
        f = clamp((q - 5.2) / .6)
        giay_so(p, 1360, 480, 200, .5 * f, f"{L.han * f:.0f}", size=130)
    elif k == 5:  # Đường dọc: máy thử ở trên, Kafka ở dưới, quyển bên phải dài ra theo giờ thật.
        t = L.han * clamp((q - 6.25) / 1.1)
        n = L.thu.lines(t)
        red = t >= L.han
        may_thu(p, 330, 340, .78, "do" if red else "xoay", False)
        lan(p, 470, 830, 300, 1, 0, DI, 62, doc=True)
        lan(p, 470, 830, 390, -1, 1, VE, 62, doc=True, gap=130)
        may_chu(p, 345, 915, .55)
        if q < 6.4:
            bam(p, 430, 400, A(p, 6.08, .12), 1.0)
        times = [a for a, _ in L.thu.of("REQUEST_PASSED")]
        nxt = next((a for a in times if a > t), None)
        g = clamp(1 - (nxt - t) / .25) if nxt is not None else 0
        if 0 < g < 1:
            the(p, 300, go(490, 810, g), .75, ma=L.thu.rows[0]["code"])
        thu(p, 690, 560, .8, -1, 0, run=not red)
        so9(p, 880, 200, 520, [e["code"] for e in L.thu.rows], 88, 2, n, hot=(n - 1,) if not red else (), icon="ly")
        p.text(1620, 480, n, 300, RED)
        p.text(1620, 690, "dòng", 90)
    elif k == 6:
        so9(p, 330, 200, 520, [e["code"] for e in L.thu.rows], 88, 2, icon="ly")
        so9(p, 1090, 200, 520, [L.nam.rows[0]["code"]] + [None] * 8, 88, TIM, shown=A(p, 8.35, .2), icon="ly")
        p.text(960 - 740, 560, n9, 190, RED)
        p.text(1750, 560, 1, 190, GREEN) if q > 8.5 else None
    elif k == 7:  # Ba nghi can đứng hàng ngang.
        for i in range(5):
            p.line([(120, 330 + i * 130), (1800, 330 + i * 130)], mix(PAPER, FADE, .5), 5)
        dim = q >= 10
        x1, x2, x3 = 380, 960, 1540
        if dim:
            p.poly([(x3 - 60, 190), (x3 + 60, 190), (x3 + 270, 960), (x3 - 270, 960)], mix(AMBER, WHITE, .5))
        lan(p, x1 - 200, x1 + 200, 540, 1, 1, mix(DI, PAPER, .5 if dim else 0), 80, gap=120)
        lan(p, x1 - 200, x1 + 200, 640, -1, 1, mix(VE, PAPER, .5 if dim else 0), 80, gap=120)
        may_chu(p, x2, 590, 1.0)
        thu(p, x3, 390, 1.3, -1, -1 if dim else 0, look=0)
        for i, x in enumerate((x1, x2)):
            f = A(p, 9.25 + i * .3, .2)
            if f:
                p.line([(x - 190, 400), (x - 190 + 380 * f, 400 + 380 * f)], RED, 24)
        for i, (x, w) in enumerate(((x1, "mạng"), (x2, "Kafka"), (x3, "người đưa thư"))):
            if i != 1:
                p.text(x, 930, w, 72)
    elif k == 8:
        ai(p, "ban", 330, 450, 1.2, 0, 1)
        may_thu(p, 1170, 560, 2.0, None, False)
        for i in range(4):
            cy = 300 + i * 92
            if i == 2 and q >= 12:
                continue
            p.line([(900, cy), (1090 + i * 37 % 90, cy)], mix(FADE, INK, .1), 15)
            p.line([(1270, cy), (1400 - i * 23 % 60, cy)], BLUE, 15)
        if q >= 12:
            f = A(p, 12.05, .2)
            p.box(830, 420, 690, 130, WHITE, 18, RED, 9)
            p.text(1050, 484, "chống trùng", 66)
            p.box(1290, 446, 200, 78, FADE, 39, INK, 6)
            p.disc(1331, 485, 32, WHITE, INK, 5)
            p.text(1424, 483, "tắt", 54, RED)
        else:
            lens(p, 1150 + 170 * math.sin(p.t * 1.7), 330 + 200 * clamp((q - 11.2) / .7), 92)
    elif k == 9:
        ai(p, "khoa", 560, 480, 1.5, -1, 1)
        ai(p, "son", 1360, 480, 1.5, -1, -1)
        den(p, 960, 760, 0, 1.0)
        hoi(p, 960, 420, 230)
    else:  # Lịch sử sửa đổi: một chuỗi chấm, cạnh mỗi chấm là người sửa.
        X, n = 480, 6
        roll = clamp((q - 14.1) / .8)
        p.line([(X, 230), (X, 990)], FADE, 13)
        hot = 3
        for i in range(n):
            cy = 270 + i * 135
            lit = i == hot and q >= 15
            p.disc(X, cy, 25, RED if lit else WHITE, INK, 6)
            if lit:
                e = 7 * math.sin(p.t * 4)
                p.box(560 - e, cy - 56 - e, 300 + 2 * e, 112 + 2 * e, mix(AMBER, WHITE, .4), 16, RED, 9)
                p.line([(596, cy), (820, cy)], INK, 17)
            else:
                c = mix(FADE, PAPER, .35) if q >= 15 else mix(FADE, INK, .15)
                p.line([(570, cy), (980 + i * 73 % 260, cy)], c, 17)
                if q >= 15.15 + .11 * i and q < 16:  # So từng chỗ: giống quán.
                    p.tick(1400, cy, 34)
        cy = 270 + hot * 135
        if q < 15:
            lens(p, 800 + 80 * math.sin(p.t * 3), 270 + 135 * 4.4 * roll, 86)
        if q >= 16:
            f = A(p, 16.1, .15)
            p.line([(880, cy), (1090, cy)], RED, 11)
            ai(p, "ban", 1330, 560, 1.5, -1, 0)
            ha(p, 1330, 560, 1.5, f)
            g = A(p, 16.4, .2)  # Nhận ra mình: ôm trán.
            if g:
                tay_toi(p, "ban", 1330, 560, go(1560, 1440, g), go(860, 500 + 8 * math.sin(p.t * 5), g), 1.5)
                mo_hoi(p, 1330, 560, 1.5)
            for i in range(5):
                a = math.radians(-150 + i * 30)
                p.line([(1330 + 175 * math.cos(a), 560 + 175 * math.sin(a)), (1330 + 225 * math.cos(a), 560 + 225 * math.sin(a))], AMBER, 12)


def scene_quiet_switch(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 4, 7, 8, 10, 11, 12, 13, 14, 18)
    n9 = len(L.thu.rows)
    if k == 0:
        may_thu(p, 1180, 520, 1.5, None, True)
        ai(p, "ban", 480, 450, 1.3, 1, 1)
        f = clamp((q - .55) / .35)
        for i in range(3):
            p.line([(1000, 350 + i * 62), (1240 + i * 40, 350 + i * 62)], FADE, 14)
        p.line([(1000, 536), (1000 + 220 * f, 536)], RED, 18)
        tay_toi(p, "ban", 480, 450, 960 + 220 * f, 600, 1.3)
    elif k == 1:  # Lời dặn: ghi tới mức nào thì trả lời.
        thu(p, 330, 420, 1.2, 1, 0, tays=((230, 650), (520, 560)))
        f = A(p, 1.15, .35)
        x = go(560, 1010, f)
        p.box(x - 130, 440, 260, 170, HEN, 14, INK, 6)
        p.text(x, 522, "acks", 80)
        may_chu(p, 1500, 440, 1.2, 0)
        g = clamp((q - 1.55) / .4)
        for i in range(3):  # Ba mức ghi.
            h = 60 + i * 50
            p.box(1360 + i * 110, 960 - h, 86, h, mix(BLUE, WHITE, .1) if g * 3 > i else XAM, 8, INK, 5)
    elif k == 2:
        f = 2 - A(p, 3.2, .3)
        num(p, 960, 620, 230, f)
        if q >= 3:
            a = math.radians(-150 + 60 * f)
            ban_tay(p, 960 + 175 * math.cos(a), 620 + 175 * math.sin(a), 2.0)
            ai(p, "ban", 1580, 480, 1.15, 1, -1)
        else:
            may_chu(p, 340, 560, .9, 1)
    elif k == 3:  # Núm nối dây với đèn sau lưng bạn.
        turned = q >= 6
        f = 1 if q < 5 else 2 if q < 6 else 2 - A(p, 6.1, .2)
        off = q >= 6.35
        if q < 5:
            f = 1
        X, Y = 520, 620
        num(p, X, Y, 175, f)
        den(p, 1500, 470, 0 if off or q < 5 else 1, 1.35) if q >= 4.98 else None
        if q >= 5:
            c = GREEN if not off else FADE
            if off:
                p.line([(716, 620), (880, 650), (950, 800)], c, 13)
                p.line([(1395, 470), (1250, 520), (1190, 650)], c, 13)
            else:
                p.line([(716, 620), (980, 620), (1200, 470), (1395, 470)], c, 13)
                a = 716 + 679 * (p.t * .5 % 1)
                p.disc(a, interp(a, (980, 620), (1200, 470)), 17, AMBER, INK, 3)
        if q < 5:
            ai(p, "ban", go(1080, 1500, A(p, 4.3, .5)), 450, 1.3, 1, 1)
    elif k == 4:
        n = n9 * clamp((q - 7.2) / .65)
        thu(p, 230, 400, 1.0, 1, 0, full=2, run=True)
        for i in range(n9):
            if n > i - .6:
                x = go(380, 1000, clamp((n - i + .6) / 1.6))
                if x < 990:
                    y = 560 + 40 * math.sin(i * 2)
                    the(p, x, y, 1.0, icon=False)
                    coc(p, x, y + 4, .62, .9, CAFE)
        may_chu(p, 1090, 500, .82, 0)
        so9(p, 1370, 200, 420, ("",) * n9, 88, 2, shown=int(n), icon="ly")
    elif k == 5:
        f = clamp((q - 8.2) / 1.0)
        x, y = 560 + 230 * f + 30 * math.sin(f * 14), go(520, 830, clamp(f * 1.3))
        may_thu(p, 420, 440, 1.2, None, False)
        for i in range(16):  # Đống giấy log.
            a, b = 640 + i * 53 % 520, 830 + (i * 37 % 5) * 30
            p.box(a, b, 200, 38, mix(WHITE, FADE, .1 * (i % 4)), 4, FADE, 4)
        p.box(x, y, 200, 62, WHITE, 6, RED if q < 9 else INK, 6)
        p.line([(x + 28, y + 31), (x + 170, y + 31)], INK, 9)
        ai(p, "ban", interp(q, (9.0, 1500), (9.3, 1500), (9.95, 1720)) if q >= 9 else 1500, 440, 1.2, 1, 1 if q >= 9 else 0)
        for i in range(3 if q >= 9.3 else 0):
            p.line([(1260 + i * 14, 520 + i * 60), (1330 + i * 14, 520 + i * 60)], FADE, 10)
    elif k == 6:
        ai(p, "khoa", 330, 460, 1.2, 1, 1)
        ke(p, 860, 440, 1.7, ("T-1",), (1,), (1,))
        g = (p.t * .7) % 1
        b = go(210, 330, g * 2) if g < .5 else go(330, 230, g * 2 - 1)
        for i in range(3):
            the(p, 1420 + i * 130, 480 + i * 40, 1.0, ma="T-1")
        to_(p, 1055 + (0 if g < .5 else 160 * (g - .5)), b, 1.1, False)
    elif k == 7:
        coc(p, 380, 600, 2.4, .9, CAFE)
        p.text(380, 850, "1 ly", 90)
        n = int(n9 * clamp((q - 11.35) / .45))
        for i in range(n):
            xu(p, 900 + i % 3 * 230, 330 + i // 3 * 190, 78)
        if n:
            p.text(1130, 920, f"{n} lần điểm", 96, RED)
        p.line([(560, 560), (700, 560)], INK, 14)
        p.poly([(750, 560), (690, 524), (690, 596)], INK)
    elif k == 8:
        ai(p, "son", 640, 450, 1.45, 1, 1)
        may_thu(p, 1330, 540, 1.35, "do", False)
    elif k == 9:
        num(p, 960, 620, 210, 1)
        thu(p, 360, 430, 1.1, 1, 0)
        may_chu(p, 1560, 560, .9)
    elif k == 10:  # Tám khách, mất đúng một lời đáp.
        lost = L.mat
        order = [int(e["code"][2:]) for _, e in L.r["mot-lan-acks-1"].told]
        after = order.index(lost)  # Khách sau chỉ bấm khi khách bị mất lời đáp đã xong.
        press = {n: 14.12 + i * .1 if i <= after else 15.42 + (i - after) * .13 for i, n in enumerate(order)}
        got = {n: press[n] + .08 if n != lost else 15.45 for n in order}
        for n in range(1, 9):
            x = 140 + (n - 1) * 140
            ok = q > got[n]
            mat_khach(p, n, x, 460, 50, 1 if ok else 0)
            p.disc(x, 584, 34, WHITE, INK, 4)
            p.text(x, 584, n, 50, INK, count=False)
            mat_do(p, x, 330, 34, "ok" if ok else "xoay" if q > press[n] else None, 11)
        if q < 16:
            duong(p, 140, 1080, 800, 0, A(p, 14.66, .08) * (1 - A(p, 15.02, .06)), gap=150)
            if 14.53 < q < 14.7:
                the(p, go(180, 1060, (q - 14.53) / .17), 796, .85, ma=str(lost))
            if 14.7 < q < 15:
                dap(p, go(1040, 640, clamp((q - 14.7) / .12)), 874 + 90 * clamp((q - 14.82) / .12), .8)
            if 15.1 < q < 15.28:
                the(p, go(180, 1060, (q - 15.1) / .18), 796, .85, ma=str(lost))
            if 15.28 < q < 15.45:
                dap(p, go(1040, 180, (q - 15.28) / .17), 874, .8)
        else:
            f = A(p, 16.08, .25)
            p.box(620 - 500 * f, 840 - 95 * f, 1000 * f, 190 * f, GREEN, 40, INK, 6) if f else None
            if f > .8:
                p.text(620, 836, "quán đã nhận", 104, WHITE)
        if q >= 17:
            hot = [i for i, n in enumerate(L.tam) if n == lost]
            so9(p, 1330, 200, 470, L.tam, 88, 2, shown=len(L.tam) * clamp((q - 17.05) / .4), hot=hot if q > 17.55 else ())
        else:
            may_chu(p, 1540, 560, 1.05, 1)
    else:
        if q < 19:
            for i in range(8):
                x, y = 330 + i % 4 * 420, 390 + i // 4 * 340
                dt(p, x, y, .7, "xanh", btn=False)
        else:
            hot = [i for i, n in enumerate(L.tam) if n == L.mat]
            f = clamp((q - 19.1) / .5)
            end = sum(hot) / 2
            mid = so9(p, 940, 200, 640, L.tam, 88, 2, hot=hot if f == 1 else ())
            ai(p, "ban", 560, 450, 1.3, 0 if f < 1 else -1, 1)
            tay_toi(p, "ban", 560, 450, 905 + (12 * math.sin(p.t * 6) if f == 1 else 0), mid(go(1, end, f)), 1.3)


def muoi_hai(p, L, t, y0=300, dx=290, x0=235, dy=330, s=.62, all_=False):
    """Mười hai điện thoại hai hàng; xanh theo giờ thật của buổi."""
    b = L.r["im-acks-0"]
    told = {int(e["code"][2:]): a for a, e in b.told}
    for n in range(1, 13):
        x, y = x0 + (n - 1) % 6 * dx, y0 + (n - 1) // 6 * dy
        dt(p, x, y, s, "xanh" if all_ or t >= told[n] else "gio", btn=False)


def scene_twelve_green(p, v, u, L):
    q = p.q
    k = p.stage(2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 14, 15, 16, 17, 18)
    b = L.r["im-acks-0"]
    if k == 0:
        ai(p, "me", 380, 450, 1.25, 0, 1)
        dt(p, 850, 590, 1.35, "do", frame=True) if q >= 1 else None
        dt(p, 1410, 590, 1.35, "xanh", frame=True)
        if q >= 1:
            p.text(1130, 560, "?", 170, RED, count=False) if q > 1.35 else None
            p.text(1710, 560, "?", 170, RED, count=False) if q > 1.65 else None
        else:
            tay_toi(p, "me", 380, 450, go(560, 1200, A(p, .1, .4)), 760, 1.25)
    elif k == 1:  # Đợi cái gì rồi mới bật xanh?
        ai(p, "ban", 330, 450, 1.2, 0, 1)
        hen(p, 860, 560, 1.7, None)
        p.line([(1080, 580), (1290, 580)], INK, 14)
        p.poly([(1340, 580), (1280, 544), (1280, 616)], INK)
        p.disc(1520, 580, 140, mix(GREEN, PAPER, .7 - .3 * math.sin(p.t * 3)), INK, 7)
        p.line([(1460, 584), (1505, 632), (1590, 530)], WHITE, 26)
    elif k == 2:
        f = 1 - A(p, 3.25, .35)
        num(p, 960, 620, 230, f)
        a = math.radians(-150 + 60 * f)
        ban_tay(p, 960 + 175 * math.cos(a), 620 + 175 * math.sin(a), 2.0)
    elif k == 3:
        may_chu(p, 960, 560, 1.7, 0)
        f = A(p, 4.3, .3)
        if f:  # Miệng kéo khóa.
            y = 560 + 92 * 1.7
            p.line([(860, y), (860 + 200 * f, y)], INK, 20)
            for i in range(int(9 * f) + 1):
                p.line([(866 + i * 23, y - 20), (866 + i * 23, y + 20)], INK, 7)
        app(p, 300, 560, .8)
    elif k == 4:
        # Bỏ thẻ vào khe rồi quay lưng, tự ghi giấy hẹn thành công.
        gone = q > 5.42
        p.box(1130, 330, 420, 560, BLUE, 30, INK, 7)
        p.text(1340, 760, "Kafka", 80, WHITE)
        p.box(1210, 450, 260, 40, INK, 16)
        f = A(p, 5.1, .25)
        if f < 1:
            the(p, go(960, 1340, f), go(560, 440, f), 1.3)
            p.box(1150, 470, 380, 130, BLUE, 0)
        thu(p, 700, 400, 1.4, -1 if gone else 1, 1, back=False, tays=((520, 620), (700, 690)) if gone else ((590, 680), (go(900, 1160, f), 590)))
        if gone:
            hen(p, 410, 600, 1.35, "ok" if q > 5.7 else None)
    elif k == 5:
        # Giữa chừng dây im: tám máy đã xanh, bốn máy còn lại xanh ở nhịp sau.
        t = interp(q, (6.1, 0), (6.45, b.net["im"]), (6.9, b.net["im"] + 1.4))
        if q < 7:
            muoi_hai(p, L, t, 340, 270, 285, 285, .53)
            on = t >= b.net["im"]
            app(p, 220, 890, .62)
            may_chu(p, 1700, 880, .66)
            duong(p, 370, 1540, 860, d=60, h=46, dim=on)
            g = (q - 6.1) * 9 % 1
            the(p, go(410, 1500 if not on else 960, g), 858, .7 * (1 if not on else max(.05, 1 - g)))
        else:  # Câm: dây còn nguyên, thẻ đi vào là tan.
            app(p, 270, 560, .95)
            may_chu(p, 1640, 560, .95)
            duong(p, 480, 1420, 530)
            g = (p.t * .35) % 1
            if g < .55:
                the(p, go(520, 960, g / .55), 526, 1.2 * (1 - .15 * g))
            else:
                h = (g - .55) / .45
                for i in range(9):
                    a = i * 2 * math.pi / 9
                    p.disc(960 + (40 + 120 * h) * math.cos(a), 526 + (40 + 120 * h) * math.sin(a), 15 * (1 - h) + 2, FADE)
            p.text(960, 850, "câm", 110, mix(NIGHT, INK, .3))
    elif k == 6:
        n = 8 + 4 * clamp((q - 8.1) / .3)
        for i in range(12):
            x, y = 235 + i % 6 * 290, 370 + i // 6 * 370
            dt(p, x, y, .72, "xanh" if n > i else "gio", btn=False)
            if n > i and q < 8.7:
                p.disc(x, y, 118, None, AMBER, 7) if n - i < 2 else None
    elif k == 7:
        for i in range(12):
            x, y = 180 + i % 3 * 190, 290 + i // 3 * 200
            p.tick(x, y, 62)
        p.text(835, 560, L.xanh_ok, 230, GREEN)
        so9(p, 1110, 230, 420, L.xanh, 118, shown=len(L.xanh) * clamp((q - 9.2) / .4))
        p.text(1700, 560, len(L.xanh), 230, RED) if q > 9.65 else None
    elif k == 8:
        miss = [n for n in range(1, 13) if n not in L.xanh]
        for i, n in enumerate(miss):
            x = 180 + i * 292
            mat_khach(p, n, x, 470, 92, 0, 0)
        p.box(60, 750, 1800, 70, WOOD, 14, INK, 6)
        for i in range(6):
            x = 180 + i * 292
            a = 14 * math.sin(p.t * 6 + i)
            for j in (0, 1):
                p.line([(x - 34 + j * 26 + a, 730), (x + 6 + j * 26 + a, 570)], mix(WOOD, INK, .35), 12)
            ban_tay(p, x - 4 + a, 660, 1.25)
            cho_trong(p, x + 96, 688, .95)
    elif k == 9:
        app(p, 780, 560, 1.7)
        cu.reng(p, 1420, 560, 2.3, False)
        for i in range(3):
            p.text(1560 + i * 60, 360 - i * 50, "z", 60 + 16 * i, FADE, count=False)
    elif k == 10:
        if q < 13:
            dt(p, 330, 580, 1.4, "xoay")
            app(p, 900, 590, 1.2)
            hen(p, 1480, 570, 1.6, None if q < 12.6 else "ok")
        else:
            app(p, 380, 590, 1.2)
            hen(p, 900, 570, 1.6, "?")
            may_chu(p, 1480, 560, 1.25, 0)
            y = 560 + 92 * 1.25
            p.line([(1400, y), (1560, y)], INK, 17)
            for i in range(8):
                p.line([(1406 + i * 21, y - 16), (1406 + i * 21, y + 16)], INK, 6)
    elif k == 11:  # Trên: đợi lời đáp rồi mới xanh. Dưới: xanh liền, đơn rơi khỏi cầu cũng không hay.
        f, h, g = A(p, 14.1, .22), A(p, 14.32, .22), A(p, 14.35, .4)
        for i, y in enumerate((370, 800)):
            app(p, 300, y, .82, icon=False)
            may_chu(p, 1600, y, .85, 1 if i == 0 and f == 1 else 0)
            if i == 0:
                duong(p, 480, 1410, y - 30)
                if f < 1:
                    the(p, go(540, 1360, f), y - 34, 1.1)
                elif h < 1:
                    dap(p, go(1350, 540, h), y + 44, 1.1)
                p.tick(300, y + 30, 72) if h == 1 else xoay(p, 300, y + 30, 56, 16)
            else:
                lan(p, 480, 1410, y - 30, 1, 1, DI, 54, gap=260)
                p.tick(300, y + 30, 72)
                the(p, go(540, 945, min(1, g * 2)), y - 34 + 190 * max(0, g * 2 - 1), 1.1)
    elif k == 12:
        p.box(520, 260, 880, 520, WHITE, 24, INK, 7)
        p.box(520, 260, 880, 66, APP, 24, INK, 7)
        for i in range(24):
            x, y = 610 + i % 8 * 100, 420 + i // 8 * 120
            if i in (5, 14, 19):
                p.disc(x, y, 30, None, FADE, 6)
            else:
                p.d.ellipse([a * S for a in (x - 36, y - 22, x + 36, y + 22)], WHITE, INK, 5 * S)
                p.disc(x, y, 12, BLUE)
        p.tick(1560, 520, 80)
    elif k == 13:
        nha(p, 960, 690, 2.5)
        ai(p, "be", 960, 640, .95, 0, 0)
        cho_trong(p, 960, 850, 1.2)
    elif k == 14:
        n = clamp((q - 17.25) / .4) * 12
        for i in range(2):
            so9(p, 210 + i * 400, 240, 350, L.xanh_all[i * 6:i * 6 + 6], 112, shown=clamp(n - 6 * i, 0, 6))
        p.text(1250, 540, len(L.xanh_all), 240, GREEN) if n >= 12 else None
        d = clamp((q - 17.68) / .25)
        if q > 17.66:
            giay_so(p, 1610, 470, 140, L.xanh_doi * d / 12, f"{L.xanh_doi * d:.0f}", size=100)
    else:
        f, g = A(p, 18.2, .5), A(p, 19.15, .25)
        may_thu(p, 620, 520, 1.65, None, False)
        for i in range(2):
            p.line([(420, 350 + i * 62), (690 + i * 40, 350 + i * 62)], FADE, 14)
        if f < 1:
            p.line([(420, 490), (420 + 260 * (1 - f), 490)], RED, 20)
            p.box(420 + 260 * (1 - f) - 10, 450, 90, 66, mix(RED, WHITE, .6), 12, INK, 5)
        den(p, 1430, 480, g, 1.6)
        if g == 1 and q < 19.8:
            keu(p, 1430, 470, 210)


def scene_three_taps(p, v, u, L):
    q = p.q
    k = p.stage(2, 3, 7, 9, 12, 14)
    b = L.moi
    if k == 0:
        ai(p, "me", 430, 450, 1.35, 0, 1)
        if q < 1:  # Nửa câu còn lại: nửa tờ giấy xé.
            tear = [(1130 + (22 if i % 2 else -10), 330 + i * 60) for i in range(9)]
            p.poly([*tear, (1560, 810), (1560, 330)], WHITE)
            p.line([*tear, (1560, 810), (1560, 330), tear[0]], INK, 7)
            hoi(p, 1350, 570, 250)
            for i in range(8):
                p.line([(760, 340 + i * 60), (760, 366 + i * 60)], FADE, 7)
        else:
            for i in range(2):
                f = A(p, 1.1 + .25 * i, .15)
                if f:
                    ngon_tay(p, 750 + i * 240, 430 + 60 * (1 - f), 1.4)
                    p.disc(750 + i * 240, 430, 60, None, AMBER, 11)
            may_chu(p, 1530, 520, 1.15, -1)
            hoi(p, 1530, 850, 170)
    elif k == 1:
        x = 700
        mat_khach(p, 3, x, 440 + 10 * abs(math.sin(p.t * 8)), 125, -1, 1)
        mo_hoi(p, x, 440, 1.5)
        dt(p, 1300, 580, 1.6, "xoay")
    elif k == 2:  # Trục thời gian thật: mạng đứt, ba cú bấm, mạng về.
        T = 9.5
        zero, up, end = b.net["dut"], b.net["thong"], b.told[0][0]
        t = interp(q, (3.1, 0), (3.85, 5.6), (4.9, up - .2), (5.1, up), (5.5, end), (5.6, T))
        X = lambda a: 420 + 1050 * a / T
        c = 1 if t < up else 0
        dt(p, 220, 480, 1.1, "xanh" if t >= end else "xoay")
        may_chu(p, 1670, 420, .85, 1 if t >= end else 0)
        duong(p, 420, 1470, 400, c, c, gap=230)
        thu(p, 500, 202, .53, 1, 0, stop=bool(c), full=sum(a <= t for a in b.press) if c else 0)
        y = 760
        if t < end:
            p.box(X(zero), y - 24, X(min(t, up)) - X(zero) + 1, 48, mix(RED, WHITE, .45), 8)
            p.line([(420, y), (1470, y)], INK, 8)
            for i, a in enumerate(b.press):
                if a <= t:
                    the(p, X(a) + 40, y - 95, .95, None, b.rows[i]["code"])
                    p.disc(X(a), y, 18, AMBER, INK, 5)
                    ban_tay(p, X(a), y + 60, 1.5)
            p.text(1650, y - 10, f"{clamp(t - zero, 0, up - zero):.0f} giây", 80, RED if c else GREEN)
            if 4 <= q < 5:
                den(p, 1650, 930, 1, .72)
        g = (q - 5.12) / .36
        for i in (2, 1, 0):  # Đi chung một chuyến, số 1 dẫn đầu.
            if 0 < g < 1:
                the(p, go(860, 1450, g) - i * 158, 390, .95, i + 1)
        if t >= end:
            n = len(b.rows)
            f = clamp((q - 5.5) / .3) * n
            so9(p, 900, 600, 520, [e["code"] for e in b.rows], 118, shown=f)
            for i in range(b.served):
                h = A(p, 6.1 + .15 * i, .15)
                if h:
                    to_(p, 300 + i * 230, 850 - 60 * (1 - h), 1.45)
    elif k == 3:
        ai(p, "khoa", 330, 460, 1.2, 0 if q < 8 else 1, 1)
        ban_tay(p, 420, 380 + 6 * math.sin(p.t * 9), 1.3) if q < 8 else None
        for i, x in enumerate((760, 1160, 1560)):
            if i == 0:
                duong(p, x - 160, x + 160, 480)
            elif i == 1:
                thu(p, x, 390, .85, 1, 1)
            else:
                may_chu(p, x, 520, .85, 1)
            f = A(p, 8.1 + i * .2, .15) if q >= 8 else 0
            if f:
                p.tick(x, 830, round(64 * f))
            elif q < 8:
                hoi(p, x, 830, 120)
    elif k == 4:  # Trên: máy gửi lại, số cũ. Dưới: người bấm lại, số mới.
        g = (p.t * .5) % 1
        thu(p, 230, 230, .72, 1, 0, run=True)
        lan(p, 420, 1330, 420, 1, 0, DI, 62)
        may_chu(p, 1600, 380, .78, 1)
        the(p, go(460, 1300, g), 330, 1.15, 1)
        if q >= 10:
            mo_vung(p, 170, 510, .55)
            y = 760
            ap = A(p, 10.05, .15)
            dt(p, 170, y + 10, .82, "xoay", press=ap)
            bam(p, 185, y + 120, ap, .9)
            app(p, 500, y, .78)
            f, h, st = A(p, 10.35, .15), A(p, 10.6, .15), q > 10.8
            thu(p, 860, y - 150, .8, -1, 0)
            if f and q < 11:
                the(p, go(620, 1080, f), y - 10, 1.25, 2 if st else None)
            if st and q < 11:
                quang_vien(p, 1080 + 86, y - 66, 62)
            if q >= 11:
                e = A(p, 11.1, .3)
                the(p, 1090, y - 20, 1.25, 2)
                so9(p, 1350, 620, 460, (1, 2), 140, shown=2 * clamp((q - 11.4) / .3))
    elif k == 5:
        for i, x in enumerate((500, 1420)):
            on = q >= 13 if i else True
            if not on:
                continue
            if i == 0:
                thu(p, x - 200, 350, 1.05, 1, 0, run=True)
                for j in range(2):
                    the(p, x + 110, 420 + j * 170, 1.2, 1)
                may_chu(p, x, 900, .72, 1)
                p.tick(x + 260, 880, 56)
            else:
                ngon_tay(p, x - 230, 430 + 40 * abs(math.sin(p.t * 4)), 1.55)
                for j in range(2):
                    the(p, x + 170, 420 + j * 170, 1.2, j + 1)
                may_chu(p, x, 900, .72, -1)
                hoi(p, x + 260, 880, 150)
        for i in range(9):
            p.line([(960, 230 + i * 88), (960, 268 + i * 88)], FADE, 8)
    else:
        ai(p, "ban", 1560, 460, 1.2, 0, -1)
        f = A(p, 14.35, .3)
        for i in (2, 1, 0):
            if i and not f:
                continue
            ai(p, "me", 330 + 330 * i * f, 460, 1.15, 0, 1)
            p.box(270 + 330 * i * f, 210, 130, 90, WHITE, 34, INK, 6)
            p.bowl(335 + 330 * i * f, 250, .5)


def scene_one_ticket(p, v, u, L):
    q = p.q
    k = p.stage(2, 5, 6, 9, 11, 12, 13, 14, 16, 17, 19)
    T1, T2 = L.moi.rows[0]["code"], L.moi.rows[1]["code"]
    if k == 0:  # Máy lấy số ở cửa bệnh viện.
        p.box(200, 300, 330, 660, WHITE, 26, INK, 7)
        p.box(330, 350, 70, 190, RED, 6)
        p.box(270, 410, 190, 70, RED, 6)
        p.box(260, 640, 210, 34, INK, 12)
        f = A(p, .35, .4)
        ai(p, "me", 1130, 450, 1.3, 0, 0)
        x, y = 365, 660
        fx, fy = go(x, 800, f), go(730, 560, f)
        p.box(fx - 85, fy - 70, 170, 140, HEN, 12, INK, 6)
        p.text(fx, fy, "27", 100, INK)
        if q >= 1:
            for i in range(3):
                g = A(p, 1.1 + i * .18, .15)
                if g:
                    chu(p, 1420 + (i % 2) * 220, 300 + i * 190, "27", 72, tail=(1290, (460, 500, 550)[i]))
    elif k == 1:
        s = 1.25
        turn = q < 3
        ai(p, "khoa", 330, 460, 1.2, 0 if turn else 1, 1 if q > 2.3 else -1)
        l2 = A(p, 3.6, .1)
        bump = q >= 4
        ke(p, 790, 430, s, (T1, None, None), (l2 if q < 4 else 1, 0, 0), (clamp((q - 3.25) / .25) if q < 4 else 1, 0, 0), hot=0 if q >= 4 else None)
        if bump:
            g = (p.t * .6) % 1
            y = go(230, 380, g / .5) if g < .5 else go(380, 240, (g - .5) / .5)
            to_(p, 790 + 115 * s + (0 if g < .5 else 200 * (g - .5)), y, 1.05, False)
            keu(p, 934, 520, 110, RED, 7) if .45 < g < .6 else None
    elif k == 2:  # Mỗi lần bấm một mã, kệ thấy hai ô.
        for i in range(2):
            f, g = A(p, 5.1 + .35 * i, .12), A(p, 5.25 + .35 * i, .25)
            y = 380 + i * 330
            if f:
                ngon_tay(p, 230, y - 20, 1.2)
                p.disc(230, y - 20, 50, None, AMBER, 9)
            if g:
                the(p, go(450, 610, g), y, 1.5, ma=(T1, T2)[i])
        ke(p, 940, 440, 1.6, (T1, T2), (A(p, 5.62, .06), A(p, 5.92, .06)), (clamp((q - 5.45) / .15), clamp((q - 5.78) / .13)))
    elif k == 3:
        if q < 7.02:
            cu.canh_cua(p, 560, 620, .95)
            ai(p, "ban", 1540, 450, 1.2, 1, -1)
            f = A(p, 6.4, .3)
            p.box(930, 420, 260, 300, WHITE, 24, INK, 7)
            p.box(970, 620, 180, 30, INK, 12)
            the(p, 1060, go(620, 760, f), 1.3, ma=T1) if f else None
            p.box(930, 420, 260, 210, WHITE, 24, INK, 7)
            p.bowl(1060, 510, 1.0)
        else:
            old = q < 8
            y = 590
            for j in range(1 if old else 2):
                X = 560 if j == 0 else 1370
                on = A(p, 7.1, .2) if j == 0 else A(p, 8.35, .2)
                n = 0
                if j == 0 and old:
                    n = max((A(p, 7.4 + .17 * i, .05) * (1 - A(p, 7.47 + .17 * i, .05)) for i in range(3)))
                dt(p, X, y, 1.45, "gio", press=n)
                if j == 0 and q > 7.38 and old:
                    bam(p, X + 10, y + 195, n, 1.15)
                if on:
                    the(p, X + 330, 400, 1.5 * max(.1, on), ma=(T1, T2)[j])
                    p.line([(X + 190, 470), (X + 235, 430)], INK, 9)
            if old:
                m = sum(q > 7.42 + .17 * i for i in range(3))
                for i in range(m):
                    the(p, 1150 + i * 240, 700, 1.35, ma=T1)
    elif k == 4:
        t = clamp((q - 9.1) / .8)
        app(p, 230, 480, .9)
        cut = 1 - A(p, 9.75, .1)
        duong(p, 430, 1120, 450, 0, cut, gap=150)
        thu(p, 520, 255, .5, 1, 0)
        may_chu(p, 1300, 450, .78, 1)
        if q < 9.7:
            g = clamp((q - 9.25) / .4)
            the(p, go(460, 1100, g), 446, .95, ma=T1) if g < 1 else None
        elif q < 10.2:
            g = clamp((q - 9.86) / .3)
            the(p, go(460, 1100, g), 446, .95, ma=T1) if 0 < g < 1 else None
        n = clamp((q - 9.65) / .06) + clamp((q - 10.18) / .06)
        so9(p, 1090, 680, 560, [e["code"] for e in L.lai.rows], 125, shown=n, hot=(0, 1) if q > 10.4 else ())
    elif k == 5:
        so9(p, 170, 360, 520, [e["code"] for e in L.lai.rows], 165, hot=(1,))
        ke(p, 1180, 400, 1.55, (T1,), (1,), (1,))
        g = clamp((q - 11.2) / .3)
        r = A(p, 11.62, .25)
        if g < 1 or r < 1:
            the(p, go(740, 1010, g), go(610, 540, g) + 260 * r, 1.4, ma=T1, color=mix(WHITE, FADE, .5 * r))
        if r:
            p.tick(960, 860, round(60 * r), False)
        ai(p, "khoa", 1700, 520, .85, 1, -1)
    elif k == 6:
        ai(p, "be", 960, 430, 1.4, 1, 0)
        ban_an(p, 960, 800, 1100)
        to_(p, 960, 716, 1.5)
    elif k == 7:
        so9(p, 200, 290, 560, [e["code"] for e in L.cung.rows], 160, shown=3 * clamp((q - 13.2) / .35))
        p.line([(860, 550), (1090, 550)], INK, 16)
        p.poly([(1150, 550), (1080, 508), (1080, 592)], INK)
        if q > 13.6:
            to_(p, 1460, 560, 2.6 * max(.2, A(p, 13.6, .2)))
    elif k == 8:
        g = q >= 15
        ai(p, "ban", 330, 460, 1.15, 1 if g else 0, 1)
        if not g:
            f = A(p, 14.3, .5)
            loi_do(p, 1160, 520, 760, 330, 100, mix(RED, FADE, .5 * f))
            p.line([(810, 540), (810 + 700 * f, 500)], INK, 20) if f else None
            but(p, 820 + 700 * f, 520, 1.4, -.8)
        else:
            f = clamp((q - 15.05) / .4)
            dt(p, 1100, 590, 1.62, "vang")
            phong_to(p, 1100, 580, f, MOI)
            if q > 15.7:
                ke(p, 1540, 470, .95, (T1,), (1,), (1,))
    elif k == 9:
        ai(p, "me", 430, 450, 1.3, 1, 1)
        for i, x in enumerate((1010, 1480)):
            y = 570 + 6 * math.sin(p.t * 1.7 + i)
            dt(p, x, y, 1.25, "do", frame=True)
            p.disc(x, y - 330 + 20, 22, RED, INK, 5)
    elif k == 10:
        if q < 18:
            ai(p, "khoa", 420, 450, 1.3, 1, 1)
            f = clamp((q - 17.35) / .5)
            giay_dan(p, 1230, 560, 2.0, f)
            if q < 17.35:  # Cây kéo cắt mép giấy.
                x = go(830, 1640, clamp((q - 17.05) / .3))
                o = 26 * abs(math.sin(p.t * 9))
                p.line([(x - 120, 830 + o), (x + 40, 810)], NIGHT, 16)
                p.line([(x - 120, 830 - o), (x + 40, 820)], NIGHT, 16)
                for i in (-1, 1):
                    p.disc(x - 145, 830 + i * (o + 14), 26, None, RED, 11)
            elif f < 1:
                but(p, 960 + 520 * (f * 2 % 1), 520 + (100 if f > .5 else 0), 1.5, -.7)
        else:
            f = A(p, 18.15, .3)
            ai(p, "khoa", 420, 420, 1.2, 1, 1)
            p.box(120, 700, 1680, 300, WOOD, 16, INK, 7)
            p.box(120, 700, 1680, 50, GO, 16, INK, 7)
            giay_dan(p, 1150, go(520, 860, f), 1.05)
            if f < 1:
                tay_toi(p, "khoa", 420, 420, 930, go(520, 850, f), 1.2)
    else:
        f = A(p, 19.35, .4)
        p.box(120, 640, 1140, 340, WOOD, 16, INK, 7)
        p.box(120, 640, 1140, 50, GO, 16, INK, 7)
        giay_dan(p, 640, 840, 1.1, 1, f)
        lich(p, 1550, 560, "thứ Sáu" if f < .5 else "thứ Bảy", 1.5)
        ai(p, "khoa", 420, 370, .95, 1, 0)


def scene_just_the_menu(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 3, 7, 8, 10, 12, 13)
    if k == 0:
        p.box(100, 200, 1720, 420, mix(BLUE, NIGHT, .45), 26, INK, 7)
        mua(p, 120, 210, 1680, 400, 60, mix(BLUE, WHITE, .55))
        for x in (530, 960, 1390):
            p.box(x - 9, 200, 18, 420, WOOD, 0, INK, 4)
        c = A(p, .45, .15)
        app(p, 270, 820, .72)
        may_chu(p, 1650, 820, .72)
        duong(p, 430, 1480, 790, c, c, gap=250)
    elif k == 1:
        ai(p, "ban", 700, 440, 1.3, 1, 0)
        p.box(120, 720, 1680, 280, WOOD, 16, INK, 7)
        p.box(120, 720, 1680, 50, GO, 16, INK, 7)
        giay_dan(p, 1200, 872, .95)
        coc(p, 980, 672, 1.0, .85, CAFE)
        p.box(1380, 220, 400, 330, mix(BLUE, NIGHT, .45), 20, INK, 6)
        mua(p, 1390, 230, 380, 315, 18, mix(BLUE, WHITE, .55))
    elif k == 2:
        duong(p, 700, 1720, 760, 1, 1, gap=300)
        thu(p, 820, 468, .78, 1, 1, stop=True, full=3)
        T1 = L.cung.rows[0]["code"]
        dt(p, 280, 580, 1.35, "vang", press=abs(math.sin(p.t * 3)))
        for i in range(3):
            f = A(p, 2.35 + .18 * i, .12)
            if f:
                the(p, 1120 + i * 220, 440, 1.3 * f, ma=T1)
    elif k == 3:  # Góc quán: chị Hạnh bên phải, Khoa bên trái.
        ai(p, "hanh", 1380, 450, 1.25, -1 if q >= 5 else 0, -1)
        p.box(1080, 800, 640, 44, WOOD, 12, INK, 6)
        kx = go(-150, 480, A(p, 4.02, .25))
        if q < 4:
            tay_toi(p, "hanh", 1380, 450, 1090, 600, 1.25, -1)
            dt(p, 1050, 470, .95, "tai")
            hoi(p, 820, 420, 170)
            cu.mat(p, "khoa", 330, 460, 98, 0, 1)
        else:
            cu.mat(p, "khoa", 330, 460, 98, 1 if q < 5 else -1 if q > 6 else 0, 1)
            dt(p, 1050, 640, .75, "tai")
            if q < 5:
                g = max(0, math.sin(p.t * 3.2))  # Nút xanh nằm ngay trong lời Khoa.
                p.box(500, 200, 480, 250, WHITE, 44, INK, 6)
                p.poly([(510, 378), (524, 430), (440, 440)], WHITE)
                p.line([(502, 378), (440, 440), (524, 432)], INK, 6)
                p.text(740, 262, "cứ bấm lại", 78)
                p.box(630, 330 + 8 * g, 220, 86, mix(GREEN, INK, .25 * g), 42, INK, 6)
            elif q < 6:
                chu(p, 930, 290, "bấm lại cái gì?", 74, tail=(1240, 420))
                ngon_tay(p, 1030 + 30 * math.sin(p.t * 2.3), 640 + 90 * math.sin(p.t * 1.7), .85)  # Dò mãi không thấy nút nào.
            else:
                f = A(p, 6.1, .3)
                d = 26 * math.sin(p.t * 2.4)  # Chị xua tay, thẻ đơn không có thật.
                the(p, 720 + d, 560, 1.7, color=mix(WHITE, FADE, .4))
                p.line([(590 + d, 640), (590 + d + 260 * f, 640 - 170 * f)], RED, 20)
                tay_toi(p, "hanh", 1380, 450, 1130 + 2 * d, 500, 1.25, -1)
    elif k == 4:
        dt(p, 1160, 600, 1.7, "tai")
        ai(p, "hanh", 480, 450, 1.3, 0, 1)
        f = (p.t * .5) % 1
        for i, a in enumerate((RED, AMBER, "#4F7F5A")):
            p.bowl(1580, 330 + i * 200, .8 + .08 * math.sin(p.t * 3 + i), mix(a, PAPER, .55))
    elif k == 5:
        big = q >= 9
        ai(p, "khoa", 330, 460, 1.2, 0, 1)
        tay_toi(p, "khoa", 330, 460, 620, 690, 1.2)
        dt(p, 800, 590, 1.62, "menu" if q > 9.1 else "tai")
        if big:
            f = A(p, 9.5, .25)
            may_chu(p, 1560, 590, .95)
            for i in range(6):
                p.line([(1060 + i * 48, 590), (1082 + i * 48, 590)], FADE, 11)
            if f:
                p.tick(1190, 590, round(66 * f), False)
    elif k == 6:  # Buổi mạng đứt mười lăm giây: năm đơn.
        web = L.web
        dut = web.net["thong"] - web.net["dut"]
        f = clamp((q - 10.2) / .65)
        done = q > 11.35
        dong_ho(p, 330, 480, 170, f * dut / 20, mix(RED, WHITE, .5))
        p.text(330, 760, f"{dut * f:.0f} giây", 120, RED if not done else GREEN)
        c = A(p, 10.08, .1) * (1 - A(p, 11.2, .1))
        duong(p, 640, 1780, 330, c, c, gap=260)
        n = len(web.rows)
        for i, at in enumerate(web.press):
            x = 720 + i * 240
            mat_khach(p, i + 1, x, 640, 74, 1 if q > 11.4 + i * .08 else 0)
            if q > 10.12 and dut * f >= at - web.net["dut"] - .02:
                mat_do(p, x, 880, 46, "ok" if q > 11.4 + i * .08 else "xoay", 14)
    elif k == 7:
        d = L.menu * clamp((q - 12.3) / .6)
        got = d >= L.menu
        ai(p, "hanh", 400, 450, 1.3, -1, 1)
        dt(p, 930, 590, 1.5, "menu" if got else "tai")
        dong_ho(p, 1500, 470, 200, d / 20)
        p.text(1500, 800, f"{comma(d)} giây", 130, RED)
    else:
        f = A(p, 14.35, .3)
        ai(p, "hanh", 760, 430, 1.4, 0 if q < 14 else 0, 0)
        ban_an(p, 860, 800, 1300)
        dt(p, 1250, 560, .95, "menu") if q < 14 else None
        if q >= 14:
            x = go(1700, 1180, f)
            coc(p, x, 690, 1.9, .85, "#C98A3C")
            for i, (a, b) in enumerate(((-24, -20), (14, 6), (-10, 40))):
                p.box(x + a * 1.9 - 18, 690 + b * 1.2 - 18, 36, 36, mix(WHITE, BLUE, .15), 8, WHITE, 3)


def quay(p, y=760, x0=100, w=1720):
    p.box(x0, y, w, 240, WOOD, 16, INK, 7)
    p.box(x0, y, w, 46, GO, 16, INK, 7)


def ban_do(p, x, y, s=1.0, f=1.0, k3=1):
    """Tấm bản đồ: f = 1 còn đường tới máy giữ quyển, f = 0 trắng trơn."""
    w, h = 440 * s, 300 * s
    a, b = x - w / 2, y - h / 2
    p.box(a + 8, b + 10, w, h, bong_do(p), 8)
    p.box(a, b, w, h, "#F4F1E4", 8, INK, 6)
    for i in (1, 2):
        p.line([(a + w * i / 3, b + 6), (a + w * i / 3, b + h - 6)], mix(FADE, WHITE, .4), 5)
    if f > .03:
        bg = "#F4F1E4"
        c = mix(bg, BLUE, f)
        pts = [(a + 50 * s, b + h - 50 * s), (a + 150 * s, b + 190 * s), (a + 220 * s, b + 210 * s), (a + 340 * s, b + 90 * s)]
        p.line(pts, c, round(15 * s))
        p.disc(*pts[0], 17 * s, mix(bg, APP, f), mix(bg, INK, f), 4)
        so_(p, pts[-1][0] + 20 * s, pts[-1][1] - 5 * s, TIM, .42 * s) if f > .9 else p.box(pts[-1][0] - 10 * s, pts[-1][1] - 40 * s, 62 * s, 80 * s, mix(bg, MAU[TIM], f), 6)


BON = (425, 675, 1245, 1495)


def giu_tay(p, L, f=1.0, mood=0, y=430):
    """Bốn người phục vụ chìa đơn, người đưa thư đứng sau quầy, tay vươn ra nắm từng người."""
    for x in BON:
        ai(p, "pv", x, y, .85, mood, 1 if x < 960 else -1)
    thu(p, 960, 390, 1.3, 1, -1, tays=(None, None) if f else ((850, 700), (1070, 700)), look=0)
    quay(p)
    for x in BON:
        d = 1 if x < 960 else -1
        hx = x + d * 96
        tay_toi(p, "pv", x, y, hx, 700, .85, d)
        the(p, hx + d * 14, 640, .8)
    for x in sorted(BON, key=lambda x: -abs(x - 960)) if f else ():
        d = 1 if x < 960 else -1
        hx, a = x + d * 96, 960 - d * 82
        far = abs(x - 960) > 400
        pts = [(a, 525), (960 - d * 105, 738), (hx, 738)] if far else [(a, 525), (960 - d * 140, 640), (hx, 712)]
        p.line(pts, INK, 40)
        p.line(pts, VANG, 28)
        ban_tay(p, hx, 722, 1.3)


def scene_held_at_the_counter(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 3, 5, 6, 8, 9, 11, 12, 13, 14, 15, 16, 17)
    if k in (0, 2):  # Một nhóm người phục vụ, rồi rút còn bốn.
        n = 18
        f = A(p, 2.35, .4) if k else 0
        for i in range(n):
            r, c = i // 6, i % 6
            x, y = 260 + c * 280, 300 + r * 200
            keep = r == 2 and 1 <= c <= 4
            if keep:
                j = c - 1
                ai(p, "pv", go(x, 330 + j * 420, f), go(y, 480, f), go(.6, 1.15, f), 0, 0)
            elif f < .6:
                ai(p, "pv", x, y - 500 * f, .6, 0, 0)
        if k == 0:
            p.box(740, 865, 440, 130, PAPER, 30)
            p.text(960, 930, "luồng", 100)
        elif f == 1:
            p.text(960, 920, "4 luồng", 110)
    elif k == 1:
        for i, x in enumerate((330, 960, 1590)):
            f = A(p, 1.05 + .2 * i, .25)
            if f:
                who = (0, 3, "hanh")[i]
                ai(p, who, x - 120, 420 + 300 * 0, .95, 0, 1)
                ai(p, "pv", x + 130 + 200 * (1 - f), 420, .95, 1, -1)
                if i < 2:
                    the(p, x, 800, 1.3)
                else:
                    dt(p, x, 840, .62, "menu")
    elif k == 3:  # Trao đơn, cầm giấy hẹn, quay ra.
        f, g, h = A(p, 3.2, .2), A(p, 3.45, .2), A(p, 3.7, .2)
        thu(p, 1500, 400, 1.25, -1, 1, tays=((1350, 640), (1600, 660)))
        turn = q > 3.75
        ai(p, "pv", 860, 450, 1.2, 1 if q >= 4 else 0, -1 if turn else 1)
        ai(p, 0, 280, 450, 1.1, 1 if q > 4.6 else 0, 1)
        if q < 3.45:
            the(p, go(1020, 1340, f), 640, 1.2)
        ok = q > 4.35
        if g:
            hen(p, go(1330, 1050, g), 680, .85, "ok" if ok else None)
        if ok:
            j = A(p, 4.5, .2)
            p.disc(go(960, 420, j), 330, 46, GREEN, INK, 5) if j < 1 else p.tick(280, 270, 56)
    elif k == 4:
        f = clamp((q - 5.15) / .3)
        quay(p, 800)
        thu(p, 1150, 390, 1.15, 1, 1, tays=((1040, 640), (1250, 650)))
        p.box(100, 800, 1720, 46, GO, 16, INK, 7)
        turn = q >= 5.72
        if turn:
            ai(p, 2, 230, 430, 1.0, 1, 1)
        ai(p, "pv", 580, 430, 1.1, 1, -1 if turn else 1)
        if f < 1:
            the(p, go(740, 1060, f), 660, 1.2)
        hen(p, go(1000, 770, A(p, 5.45, .25)), 640, .9) if q > 5.45 else None
    elif k == 5:
        f = 1 if q >= 7.15 else 0
        giu_tay(p, L, f)
        if q > 7.3:
            chu(p, 1290, 250, "khoan!", 82, tail=(1065, 370))
    elif k == 6:  # Kafka nhiều máy, quyển nằm ở một máy.
        thu(p, 300, 420, 1.15, 1, 0, tays=((210, 640), (440, 620)))
        ban_do(p, 560, 660, .95, 1)
        hot = 1
        for i in range(3):
            x, y = 1180 + (i % 2) * 330, 300 + i * 270
            may_chu(p, x, y, .6, 1 if i == hot else 0)
            if i == hot:
                so_(p, x + 200, y + 10, TIM, .75)
                quang_vien(p, x + 200, y + 10, 105)
        f = A(p, 8.5, .35)
        a, b = (800, 660), (1350, 580)
        for j in range(int(9 * f)):
            p.disc(go(a[0], b[0], j / 9), go(a[1], b[1], j / 9), 12, BLUE)
    elif k == 7:
        f = 1 - A(p, 10.15, .35) if q >= 10 else 1
        thu(p, 420, 400, 1.35, 1, 1 if q < 10 else -1, tays=((300, 660), (640, 650)))
        ban_do(p, 1150, 560, 2.3, f)
        if q < 10:
            the(p, 1770, 880, 1.0)
            p.tick(1830, 822, 34)
        elif f == 0:
            hoi(p, 1150, 560 + 14 * math.sin(p.t * 3), 300)
            if q >= 10.6:  # Ở bản thư viện này.
                quang_vien(p, 420, 400, 165)
    elif k == 8:
        thu(p, 420, 420, 1.1, 1, -1)
        duong(p, 640, 1450, 640, 1, 1, gap=280)
        may_chu(p, 1650, 660, .8)
        chu(p, 700, 310, "?", 100, 170, RED, tail=(500, 400))
        for i in range(3):
            f = (p.t * .5 + i / 3) % 1
            p.disc(600 + 320 * f, 540 - 60 * math.sin(f * 3), 12, FADE)
    elif k == 9:  # send đi rồi về liền.
        ai(p, "pv", 360, 450, 1.25, 1, 1)
        g = (p.t * .9) % 1
        x = go(560, 1360, g * 2) if g < .5 else go(1360, 560, g * 2 - 1)
        thu(p, 1540, 410, 1.2, -1, 1)
        p.d.arc([a * S for a in (620, 340, 1320, 760)], 200, 340, FADE, 12 * S)
        p.d.arc([a * S for a in (620, 440, 1320, 860)], 20, 160, FADE, 12 * S)
        (the if g < .5 else lambda P, X, Y, s: hen(P, X, Y, .6, None, False))(p, x, (550 if g < .5 else 740) + (-150 if g < .5 else 60) * math.sin(math.pi * (g * 2 % 1)), 1.0)
        p.text(960, 600, "send", 110, BLUE)
    elif k == 10:
        d = min(L.giu[1:]) * clamp((q - 13.15) / .7)
        giu_tay(p, L, 1, -1)
        p.box(730, 850, 460, 130, WHITE, 30, INK, 6)
        p.text(960, 912, f"{int(d)} giây", 100, RED)
    elif k == 11:
        for x in (210, 440, 880, 1110):
            ai(p, "pv", x, 500, .72, -1, 1 if x < 660 else -1)
        for d in (-1, 1):  # Người ngoài: tay đi thấp, sau người trong.
            p.line([(660 + d * 70, 560), (660 + d * 370, 706)], INK, 34)
            p.line([(660 + d * 70, 560), (660 + d * 370, 706)], VANG, 24)
            ban_tay(p, 660 + d * 370, 706, 1.0)
        thu(p, 660, 420, .95, 1, -1, look=0, tays=((520, 690), (800, 690)))
        f = A(p, 14.2, .25)
        ai(p, "hanh", 1590, 480, 1.15, -1, -1)
        tay_toi(p, "hanh", 1590, 480, 1410, go(700, 330 + 14 * math.sin(p.t * 6), f), 1.15, -1)
        p.box(1370, 800, 440, 44, WOOD, 12, INK, 6)
    elif k == 12:  # Quán đông hơn: từng người lần lượt cũng kẹt.
        n = 18
        stuck = n * clamp((q - 15.15) / .6)
        for i in range(n):
            x, y = 150 + i % 6 * 200, 290 + i // 6 * 250
            on = stuck > i
            ai(p, "pv", x, y, .56, -1 if on else 0, 0)
            if on:
                the(p, x, y + 128, .62)
                p.line([(x + 98, y + 160), (x + 52, y + 138)], INK, 30)
                p.line([(x + 98, y + 160), (x + 52, y + 138)], VANG, 20)
                ban_tay(p, x + 48, y + 136, .8)
        ai(p, "hanh", 1640, 430, 1.1, -1 if stuck >= n else 0, -1)
        p.box(1380, 740, 460, 44, WOOD, 12, INK, 6)
        dt(p, 1410, 600, .6, "tai" if stuck >= n else "menu")
    elif k == 13:
        ai(p, "khoa", 480, 450, 1.35, -1, 1)
        p.box(1050, 260, 730, 640, mix(PAPER, WOOD, .6), 30, FADE, 6)
        ai(p, "hanh", 1420, 440, 1.05, -1, -1)
        p.box(1130, 760, 580, 42, WOOD, 12, INK, 6)
        dt(p, 1190, 620, .58, "tai")
    else:
        f = A(p, 17.35, .4)
        quay(p, 700, 100, 1720)
        ai(p, "khoa", 640, 410, 1.2, -1, 1)
        p.box(100, 700, 1720, 50, GO, 16, INK, 7)
        y = go(860, 560, f)
        giay_dan(p, 1180, y, 1.05, 1, .5)
        if f:
            tay_toi(p, "khoa", 640, 410, 960, y + 10, 1.2)


def hai_khuc(p, y, a, b, w1=430, words=True, one="1 phút", hot=None):
    """Hai đồng hồ nối đuôi: đứng ở quầy, rồi mới tới hạn của tờ giấy hẹn."""
    x0 = 230
    xm = x0 + w1
    x1 = 1690
    p.box(x0, y - 40, w1, 80, XAM, 0, INK, 6)
    p.box(xm, y - 40, x1 - xm, 80, XAM, 0, INK, 6)
    if a:
        p.box(x0 + 5, y - 35, (w1 - 10) * a, 70, AMBER, 0)
    if b:
        p.box(xm + 5, y - 35, (x1 - xm - 10) * b, 70, mix(BLUE, WHITE, .2), 0)
    return x0, xm, x1


def scene_two_kinds_of_error(p, v, u, L):
    q = p.q
    k = p.stage(3, 4, 5, 6, 8, 10, 11, 12, 13, 14)
    if k == 0:
        f = A(p, 2.3, .4)
        w1 = go(520, 150, f) if q >= 2 else 520
        a = 0 if q < 1 else clamp((q - 1.2) / .6) if q < 2 else 1
        b = clamp((q - .35) / .6) if q < 1 else 0
        x0, xm, x1 = hai_khuc(p, 700, a, b, w1)
        ai(p, "pv", x0 + min(w1, 520) / 2 - 90, 340, .85, 0, 1)
        the(p, x0 + w1 / 2 + 60, 560, 1.0)
        hen(p, xm + 260, 480, 1.1, None)
        thu(p, xm + 560, 330, .85, 1, 0)
        if q >= 1:
            p.text(x0 + w1 / 2, 820, "1 phút" if f < .5 else "1 giây", 84, RED)
        p.text((xm + x1) / 2, 820, "2 phút", 84, BLUE)
    elif k == 1:
        f = A(p, 3.4, .25)  # Buông tay, trả thẻ, có người mang thực đơn ra.
        for i, x in enumerate((210, 480, 750, 1020)):
            free = f > .5
            ai(p, "pv", x, 420, .8, 0, 1 if free and i == 3 else 0)
            the(p, x, 690, .95)
            if not free:
                ban_tay(p, x + 60, 700, 1.4)
                p.line([(x + 60, 700), (x + 150, 760)], VANG, 26)
        p.box(80, 760, 1080, 60, WOOD, 14, INK, 6)
        ai(p, "hanh", 1630, 450, 1.15, 1 if q > 3.75 else 0, -1)
        d = L.menu1 * clamp((q - 3.45) / .25)
        dt(p, 1300, 620, .85, "menu" if q > 3.72 else "tai")
        p.text(1560, 900, f"{comma(d)} giây", 110, GREEN) if d > .05 else None
    elif k == 2:
        bad = [e for _, e in L.mot.told if not e["accepted"]]
        for i, e in enumerate(bad):
            x = 330 + i * 420
            mat_khach(p, int(e["code"][2:]), x, 400, 90, -1)
            f = A(p, 4.1 + i * .07, .1)
            p.tick(x, 640, round(70 * max(.05, f)), False)
            g = A(p, 4.55 + i * .06, .1)
            if g:  # Ráng đợi thì đã được.
                p.disc(x, 850, 66, mix(GREEN, PAPER, .7), GREEN, 7)
                p.line([(x - 28, 852), (x - 6, 878), (x + 32, 828)], GREEN, 14)
    elif k == 3:  # Cái cân: chị Hạnh một bên, bốn đơn một bên.
        a = .16 * math.sin(p.t * 1.6)
        p.line([(960, 330), (960, 900)], INK, 22)
        p.box(800, 890, 320, 50, WOOD, 12, INK, 6)
        L_, R = (960 - 520 * math.cos(a), 400 - 520 * math.sin(a)), (960 + 520 * math.cos(a), 400 + 520 * math.sin(a))
        p.line([L_, R], INK, 20)
        p.disc(960, 400, 26, AMBER, INK, 6)
        for i, (x, y) in enumerate((L_, R)):
            p.line([(x - 190, y + 330), (x, y), (x + 190, y + 330)], INK, 7)
            if i == 0:
                ai(p, "hanh", x, y + 160, .62, 0, 0)
            else:
                for j in range(4):
                    the(p, x - 66 + j % 2 * 132, y + 200 + j // 2 * 88, .8)
            p.box(x - 210, y + 326, 420, 34, mix(FADE, WHITE, .3), 16, INK, 6)
    elif k == 4:
        ai(p, "khoa", 380, 460, 1.25, 0, 1)
        for i in range(4):
            x, y = 930 + i % 2 * 330, 400 + i // 2 * 320
            the(p, x, y, 1.7)
            p.tick(x + 120, y - 70, 42, False)
        if q < 7:
            hoi(p, 1620, 560, 260)
        else:
            ai(p, "ban", 1640, 460, 1.1, 1, -1)
            i = int(p.t * 1.6) % 4  # Chỉ lần lượt từng đơn.
            quang_vien(p, 930 + i % 2 * 330, 400 + i // 2 * 320, 150)
    elif k == 5:  # Đơn còn trên tay, quyển trống.
        f = A(p, 8.15, .25)
        ai(p, "pv", 430, 430, 1.35, 0, 1)
        tay_toi(p, "pv", 430, 430, 700, 660, 1.35)
        the(p, 760, 620, 1.7)
        thu(p, 1130, 400, 1.15, -1, 0, tays=((1040, 640), (1220, 640)))
        so9(p, 1400, 330, 380, (None, None, None), 150)
        if q < 9:
            p.text(760, 400 - 20 * f, "biết", 60 + round(90 * f), GREEN)
        else:
            quang_vien(p, 760, 620, 170)
            p.tick(1595, 560, round(70 * max(.05, A(p, 9.6, .2))), False) if q > 9.6 else None
    elif k == 6:  # Ba kiểu lỗi tại quầy, quyển nào cũng không có.
        for i in range(3):
            y = 330 + i * 250
            f = A(p, 10.1 + .2 * i, .15)
            if not f:
                continue
            if i == 0:
                ban_do(p, 330, y, .62, 0)
            elif i == 1:
                tui(p, 330, y + 10, 1.35, 5)
            else:
                the(p, 330, y, 1.9)
            p.tick(560, y, 58, False)
            p.line([(660, y), (980, go(y, 580, .7))], FADE, 10)
        so9(p, 1090, 290, 560, (None,) * 4, 145)
        lens(p, 1330 + 120 * math.sin(p.t * 1.5), 520 + 150 * math.sin(p.t * 1.1), 92)
    elif k == 7:  # Đơn đã trao: khuất sau vách.
        ai(p, "pv", 330, 450, 1.2, -1, 1)
        hen(p, 700, 600, 1.45, "loi" if q > 11.5 else None)
        tuong(p, 1060, 190, 820, 100)
        for i in range(7):
            a = p.t * .5 + i * 1.1
            p.disc(1430 + 190 * math.cos(a), 600 + 170 * math.sin(a), 150, mix(PAPER, FADE, .33))
        the(p, 1430, 600, 1.7 + .05 * math.sin(p.t * 2), color=mix(WHITE, FADE, .35))
        hoi(p, 1430, 380, 200) if q > 11.6 else None
    elif k == 8:
        app(p, 960, 560, 1.5)
        for i, x in enumerate((330, 1590)):
            f = A(p, 12.15 + .3 * i, .25)
            d = 1 if i == 0 else -1
            if i == 0:
                ai(p, "pv", x, 430, 1.0, -1, 1)
                the(p, x, 760, 1.3)
            else:
                hen(p, x, 560, 1.4, "loi")
            p.line([(x + d * 170, 560), (go(x + d * 170, 960 - d * 330, f), 560)], RED, 15) if f else None
            if f == 1:
                p.tick(960 - d * 370, 560, 40, False)
    elif k == 9:
        ai(p, "khoa", 330, 460, 1.2, 0, 1)
        f = clamp((q - 13.35) / .4)
        dt(p, 870, 590, 1.55, "vang")
        dt(p, 1450, 590, 1.55, "do")
        phong_to(p, 870, 580, 1, MOI, w=530, size=74)
        phong_to(p, 1450, 580, f, ("chưa gửi được,", "bấm lại giùm"), RED, w=530, size=63)
    else:
        f = A(p, 14.35, .25)
        tuong(p, 1130, 190, 820, 90)
        for i in range(2):  # Lần trước đã khuất sau vách, lần này còn trên tay.
            y = 390 + i * 390
            the(p, 290, y, 1.4)
            p.text(620, y, ("lần trước", "lần này")[i], 72)
            if i:
                p.tick(940, y, 56, False)
            else:
                hen(p, 940, y, .95, "loi", False)
        ok = q >= 15
        if ok:
            so9(p, 1330, 330, 440, ("", None, None), 145, shown=(1 if math.sin(p.t * 2.2) > -.2 else 0), hot=(0,))
            hoi(p, 1550, 890, 170)
        else:
            hoi(p, 1500, 440, 330)


def om_the(p, x, y, n, s=1.0, cols=4):
    """Chồng thẻ ôm trên tay."""
    for i in range(n):
        the(p, x + (i % cols - (cols - 1) / 2) * 96 * s, y - (i // cols) * 74 * s, .62 * s)


def scene_one_trip(p, v, u, L):
    q = p.q
    k = p.stage(1, 5, 6, 7, 8, 9, 11, 12, 14, 16, 17, 19)
    if k == 0:
        p.box(60, 190, 1800, 810, mix(NIGHT, WHITE, .1), 30)
        p.disc(1600, 330, 66, mix(AMBER, WHITE, .5), INK, 5)
        p.box(400, 800, 1120, 56, WOOD, 12, INK, 6)
        may_ban(p, 960 + 9 * math.sin(p.t * 40), 690, 1.5, True)
    elif k == 1:
        ham_xe(p, 60, 190, 1060, 810)
        ai(p, "me", 360, 460, 1.1, 0 if q < 3 else 1, 1)
        f = A(p, 4.3, .15) if q >= 4 else 0
        dt(p, 800, 610, 1.3, "vang" if q >= 1.5 else "xoay", 0, f)
        phong_to(p, 800, 590, A(p, 3.1, .2), MOI, w=520, size=74)
        if q >= 4:
            bam(p, 820, 790, f, 1.1)
        ai(p, "khoa", 1520, 560, 1.25, 1, -1)
        p.line([(1405, 740), (1385, 600)], INK, 42)
        p.line([(1405, 740), (1385, 600)], RED, 30)
        if 2.2 < q < 3:
            chu(p, 1490, 255, "em chưa biết", 72, tail=(1510, 390))
        elif q < 2.2 and q > 1.3:
            hoi(p, 1240, 330, 150)
    elif k == 2:
        to_(p, 760, 600, 2.9)
        for i in range(3):
            x = 1380 + i * 80
            p.line([(x, 726), (x, 640)], INK, 42)
            p.line([(x, 640), (x - 30 + i * 18, 464)], INK, 40)
            p.line([(x, 720), (x - 30 + i * 18, 470)], GREEN, 26)
            p.line([(x, 720), (x, 640)], WHITE, 28)
        f = A(p, 5.5, .25)
        p.line([(1260, 760), (1260 + 420 * f, 760 - 330 * f)], RED, 26) if f else None
    elif k == 3:
        ai(p, "be", 960, 430 + 8 * abs(math.sin(p.t * 5)), 1.4, 1, 0)
        ban_an(p, 960, 800, 1100)
        to_(p, 960, 716, 1.5)
    elif k == 4:
        f = clamp((q - 7.15) / .5)
        ai(p, "me", 420, 450, 1.3, 1, 1)
        for i, x in enumerate((960, 1380)):
            g = clamp(f * 2 - i)
            if g < 1:
                dt(p, go(x, 1620, g), go(500, 800, g), go(1.0, .25, g), "do", frame=True)
        p.poly([(1500, 720), (1760, 720), (1720, 980), (1540, 980)], NIGHT)
        p.box(1480, 690, 300, 44, NIGHT, 12, INK, 6)
    elif k == 5:  # Tự tay cắt chiều về, ngồi đếm dòng.
        app(p, 240, 480, .85)
        may_chu(p, 1660, 480, .85, 1)
        f = A(p, 8.25, .2)
        duong(p, 430, 1470, 440, 0, f, gap=170)
        o = 60 * (1 - f)
        for i in (-1, 1):
            p.line([(950 + i * 10, 700), (950 + i * (12 + o), 560 - 40)], NIGHT, 20)
            p.disc(950 + i * 40, 736, 38, None, RED, 15)
        n = sum(q > 8.5 + .12 * i for i in range(2))
        so9(p, 1330, 690, 480, ("", ""), 118, shown=n)
    elif k == 6:  # Khoa coi lại đoạn cầu vừa nối.
        p.box(60, 190, 1800, 810, mix(NIGHT, WHITE, .1), 30)
        p.box(640, 280, 1000, 560, INK, 24)
        p.box(664, 304, 952, 512, WHITE, 12)
        c = 1 - A(p, 9.55, .15)
        duong(p, 700, 1580, 560, c, c, gap=190, h=46, d=64)
        thu(p, 790, 362, .52, 1, 0, full=4)
        ai(p, "khoa", 330, 500, 1.15, 0 if q < 10 else 1, 1 if q < 10 else 0)
        if q >= 10:
            tay_toi(p, "khoa", 330, 500, 540, 420 + 16 * math.sin(p.t * 6), 1.15)
    elif k == 7:  # Mười hai đơn chung một chuyến.
        g = A(p, 11.35, .5)
        n = len(L.chuyen)
        duong(p, 160, 1430, 800)
        may_chu(p, 1650, 790, .85, 1)
        x = go(300, 890, g)
        run = 0 < g < 1
        p.box(x + 120, 690, 420, 44, WOOD, 10, INK, 6)
        banh_xe(p, x + 330, 748, 1.5)
        for i in range(n):
            h = 1 if q > 11.3 else clamp((q - 11.02) / .25 * n - i)
            if h:
                the(p, x + 175 + i % 4 * 104, 645 - i // 4 * 82, .68, ma=None)
        thu(p, x, 432, .97, 1, 1, run=run, tays=((x - 60, 640), (x + 130, 660)))
        p.text(960, 270, f"{n} đơn, 1 chuyến", 100, BLUE)
    elif k == 8:  # Ngày thường: mỗi đơn một chuyến.
        for j in range(3):
            y = 340 + j * 250
            lan(p, 330, 1430, y, 1, 0, DI, 66)
            g = ((p.t * .28 + j * .33) % 1)
            the(p, go(380, 1390, g), y - 4, 1.2)
            mat_khach(p, j + 1, 190, y - 40, 54, 1 if q >= 13 else 0)
        may_chu(p, 1650, 620, .85, 1)
    elif k == 9:
        if q < 15:
            for i in range(14):
                f = A(p, 14.05 + i * .04, .1)
                if f:
                    mat_khach(p, i, 860 + i % 7 * 150, 380 + i // 7 * 290, 58, 0, -1)
            ai(p, "khoa", 380, 460, 1.25, 0, 1)
            hoi(p, 640, 330, 170)
        else:  # Người tới trước ngồi đợi người tới sau.
            thu(p, 330, 380, 1.2, 1, 0, tays=((230, 620), (440, 640)))
            p.box(560, 700, 1240, 46, WOOD, 10, INK, 6)
            banh_xe(p, 800, 768, 1.8)
            banh_xe(p, 1560, 768, 1.8)
            n = 1 + int(3 * clamp((q - 15.4) / .5))
            for i in range(4):
                x = 700 + i * 300
                if i < n:
                    mat_khach(p, i, x, 420, 74, -1 if i == 0 else 0, 1 if i == 0 else 0)
                    the(p, x, 648, 1.0)
                else:
                    p.slot(x - 75, 596, 150, 100)
            xoay(p, 700, 270, 40, 13)
    elif k == 10:
        ai(p, "khoa", 480, 460, 1.3, 0, 1)
        dong_ho(p, 1240, 560, 250, (p.t * .12) % 1)
        hoi(p, 1640, 540, 260)
    elif k == 11:
        ai(p, "khoa", 480, 470, 1.25, 0, 1)
        ai(p, "ban", 1380, 470, 1.35, 0 if q < 18 else 1, -1)
        if q < 18:
            ha(p, 1380, 470, 1.35, A(p, 17.2, .3))
            cu_cham(p, 1130, 300) if q > 17.5 else None
        elif q > 18.5:
            chu(p, 960, 290, "anh chưa biết", 80, tail=(1240, 420))
    else:
        f = A(p, 19.2, .4)
        ai(p, "khoa", 420, 440, 1.3, 1, 1)
        ai(p, "ban", 1500, 440, 1.3, 1, -1)
        p.box(120, 800, 1680, 60, WOOD, 14, INK, 6)
        x = go(1240, 800, f)
        p.box(x - 26, 800 - 330, 52, 60, NIGHT, 8, INK, 5)
        dong_ho(p, x, 660, 138, 0 if f < 1 else (p.t * .2) % 1)
        if f < 1:
            tay_toi(p, "ban", 1500, 440, x + 130, 700, 1.3, -1)


# ĐĂNG KÝ
NEW = {name[6:]: scene for name, scene in list(globals().items()) if name.startswith("scene_")}
if clash := {n for n in NEW if diner.SCENES.get(n, NEW[n]) is not NEW[n]}:
    raise ValueError(f"Trùng tên cảnh: {clash}")
diner.SCENES.update(NEW)
