"""Hình bài 10: Kafka gom đơn thì đang đợi ai. Dùng bộ nét của diner.py, same_name.py, where_to_resume.py, lost_or_twice.py, did_it_arrive.py.

Quán thật là người, bàn, cầu. Quán thu nhỏ (thí nghiệm) luôn nằm trong khay gỗ nền xanh kẻ ô: khách là con tốt gỗ, người đưa thư là con tốt
vàng đẩy xe, túi là hộp kính nhìn thấu bên trong. Số đo chỉ hiện trong khay hoặc trên giấy chép lại từ khay.
Chuyến đi, số đơn mỗi túi, thời gian đợi của từng khách đọc từ evidence.json; cảnh kể chuyện thì không gắn số đo.
"""
import math

import diner
from diner import AMBER, BLUE, FADE, GREEN, INK, NIGHT, PAPER, RED, WHITE, WOOD, clamp, interp, mix
from did_it_arrive import DA, HEN, VANG, ai, app, dt, duong, hen, tay_toi, the, thu, tru
from lost_or_twice import MUC, ban_tay, bong_do, but, keu, may_ban, mo_hoi, ngon_tay, to_, xoay
from same_name import A, NGUOI, SKIN, go, hoi, lap, may_chu
from where_to_resume import TOI, chu, dong_ho
from which_key import ghost, lens, man
from which_setting import APP
from who_holds_the_book import MAU, TIM, XAM, so_

S = diner.S
KHAY, NEN = "#A9744A", "#CFE3DF"  # Khay gỗ và nền của quán thu nhỏ.
GOT = "#D9A66B"  # Con tốt khách.
CO = ("#F7CE46", WHITE)  # Hai cô bạn: áo vàng, áo trắng.
BANG = "#2E5B4E"
MAC, TRAM, MOT, NUA = .16, .21, .55, 1.0  # Các nấc của núm: năm phần nghìn, một phần trăm, một phần mười, nửa giây.
DON = "#FBF3DF"
TIA = MAU[1]  # Màu của nén và của quyển chép đơn cũ.


# ---- Dữ liệu ----------------------------------------------------------------

class Luot:
    """Một lượt thật: chuyến nào rời quầy lúc nào, chở mấy đơn; từng khách đợi bao lâu (ms)."""

    def __init__(self, trips, end):
        self.at, self.orders, self.bytes = trips["at_ms"], trips["orders"], trips["bytes"]
        self.n, self.took, self.waits = len(self.at), end["took_ms"], end["waits_ms"]
        self.mean = sum(self.waits) / len(self.waits) if self.waits else 0
        self.byte = sum(self.bytes)
        self.cum = [0]
        for x in self.orders:
            self.cum.append(self.cum[-1] + x)

    def gone(self, t):
        """Số chuyến đã rời quầy tới mili giây t."""
        return sum(a <= t for a in self.at)

    def back(self, i, road):
        """Lúc hồi âm của chuyến i về: đi về mất road, và không trễ hơn chuyến thứ i + 5."""
        b = self.at[i] + road
        return min(b, self.at[i + 5]) if i + 5 < self.n else b

    def p99(self):
        return sorted(self.waits)[int(.99 * len(self.waits))]


class Trips:
    def __init__(self, events):
        raw = {}
        for e in events:
            raw.setdefault((e["round"], e["lap"]), {})[e["event"]] = e
        self.r = r = {k: Luot(v["TRIPS"], v["LAP_END"]) for k, v in raw.items() if "TRIPS" in v and "LAP_END" in v}
        self.cham, self.nan, self.luot = r["nhap-5", 1], r["nhap-100", 1], r["nhap-mot-luot", 1]
        self.vang, self.vang100 = r["vang-5", 3], r["vang-100", 3]
        self.dong0, self.dong5, self.dong100 = r["dong-0", 1], r["dong-5", 1], r["dong-100", 1]
        self.tam = r["dong-khong-gom", 2]
        self.ngay5, self.ngay500 = r["ngay-5", 1], r["ngay-500", 1]
        self.so, self.nen, self.tui, self.hai = (r[k, 1] for k in ("so-khong-nen", "so-zstd", "so-tui-128", "so-ca-hai"))
        self.ngan = (r["ngan-khong-nen", 1].byte, r["ngan-zstd", 1].byte)
        self.mo = {(k, i, lap): r[f"mo-cua-{k}-lan{i}", lap] for k in (0, 10) for i in (1, 2, 3) for lap in (1, 2)}
        assert (self.cham.n, self.nan.n, self.luot.n) == (200, 200, 3) and self.luot.orders == [74, 74, 52]
        assert round(self.cham.took / 1000) == 10 and round(self.nan.took / 1000) == 29 and self.luot.took < 100
        assert all(r[f"vang-{k}", i].n == 20 and set(r[f"vang-{k}", i].orders) == {1} for k in (5, 100) for i in (1, 2, 3))
        assert 2.5 < self.vang100.mean / self.vang.mean < 3
        for i in (1, 2, 3):  # Bên nào vừa mở cửa thì bên đó thua.
            assert self.mo[0, i, 1].mean > self.mo[10, i, 2].mean and self.mo[10, i, 1].mean > self.mo[0, i, 2].mean
            assert self.mo[0, i, 2].mean < self.mo[10, i, 2].mean
        assert all(117 <= r["dong-0", i].n <= 121 and 102 <= r["dong-5", i].n <= 113 and r["dong-100", i].n == 14 for i in (1, 2, 3, 4))
        assert self.dong0.orders[:5] == [1] * 5 and self.dong0.orders[5] == 39 and self.dong0.at[5] > 43
        assert self.tam.n == 1000 and round(self.tam.waits[-1] / 1000) == 8 and round(self.tam.waits[499] / 1000) == 4 and max(self.dong5.waits) < 90
        for i in (1, 2, 3):
            d = r["ngay-500", i]
            w = d.waits
            assert d.n == 24 and d.cum[13] == 957 and d.orders[13] == 43 and d.orders[14:] == [1] * 10
            assert w[956] < 60 and w[957] > 500 and all(x > 500 for x in w[957:]) and len(w) == 1010 and max(w[:957]) < 200
            assert 100 < r["ngay-5", i].n < 140 and d.mean - r["ngay-5", i].mean < 100 and d.p99() > 500 > 100 > r["ngay-5", i].p99()
        assert (self.so.n, self.tui.n, self.hai.n) == (272, 34, 35) and 270 < self.nen.n < 280
        assert 6 < self.so.took / self.hai.took < 8.5 and 5.5 < self.so.byte / self.nen.byte < 6.5 and abs(self.tui.byte / self.so.byte - 1) < .01
        assert self.ngan == (8050, 8400)


def load(events):
    return Trips(events)


# ---- Người ------------------------------------------------------------------

def hai_tay(p, ten, x, y, s, trai=None, phai=None):
    """Hai cánh tay của một người, mỗi bên đưa tới một điểm; None là buông."""
    for side, h in ((-1, trai), (1, phai)):
        if h:
            tay_toi(p, ten, x, y, *h, s, side)


def tay_mau(p, color, x, y, tx, ty, s=1.0, side=1):
    a = (x + side * 96 * s, y + 136 * s)
    p.line([a, (tx, ty)], INK, round(44 * s))
    p.line([a, (tx, ty)], color, round(32 * s))
    ban_tay(p, tx, ty, s)


def chong_cam(p, x, y, s, f=1.0):
    """Chị quản lý chống cằm: khuỷu tay trên bàn, bàn tay đỡ má. f < 1 là tay còn đang đưa lên."""
    a, b = (x + 92 * s, y + 140 * s), (x + 168 * s, y + 246 * s)
    c = (go(x + 236 * s, x + 64 * s, f), go(y + 250 * s, y + 66 * s, f))
    p.line([a, b, c], INK, round(44 * s))
    p.line([a, b, c], NGUOI["chi"], round(32 * s))
    ban_tay(p, *c, s)


def dung(p, ten, x, y, s=1.0, mood=0, look=0, mu=False, step=0.0):
    """Người đứng thấy cả chân; mu là đội mũ, đeo túi của người đưa thư. Bàn chân ở y + 400s."""
    for i in (-1, 1):
        d = 24 * s * math.sin(step * 9 + (0 if i > 0 else math.pi)) if step else 0
        pts = [(x + i * 44 * s, y + 250 * s), (x + i * 46 * s + d, y + 384 * s)]
        p.line(pts, INK, round(58 * s))
        p.line(pts, NIGHT, round(46 * s))
        p.box(pts[1][0] - 38 * s, y + 376 * s, 76 * s, 30 * s, INK, 14 * s)
    if not mu:
        ai(p, ten, x, y, s, mood, look)
        return
    w = max(3, round(5 * s))
    yy = y + 3 * math.sin(p.t * 2.2 + x * .01)
    man(p, x, yy, NGUOI[ten], s, False, mood, look)
    p.poly([(x - 62 * s, yy + 92 * s), (x + 62 * s, yy + 92 * s), (x, yy + 150 * s)], BLUE)
    p.line([(x + 62 * s, yy + 104 * s), (x - 84 * s, yy + 214 * s)], DA, round(16 * s))
    p.d.pieslice([v * S for v in (x - 88 * s, yy - 96 * s, x + 88 * s, yy + 62 * s)], 180, 360, VANG, INK, w * S)
    p.box(x - 90 * s, yy - 34 * s, 180 * s, 22 * s, NIGHT, 7 * s)
    d = -1 if look < 0 else 1
    p.box(min(x + d * 40 * s, x + d * 146 * s), yy - 32 * s, 106 * s, 23 * s, NIGHT, 11 * s, INK, w)
    p.box(x + d * 8 * s - 25 * s, yy - 79 * s, 50 * s, 34 * s, WHITE, 5 * s, INK, w)
    p.line([(x + d * 8 * s - 20 * s, yy - 74 * s), (x + d * 8 * s, yy - 60 * s), (x + d * 8 * s + 20 * s, yy - 74 * s)], INK, w)


def co(p, i, x, y, s=1.0, mood=0, look=0):
    """Hai cô bạn: 0 áo vàng tóc cột nơ, 1 áo trắng tóc xõa kẹp xanh."""
    y += 3 * math.sin(p.t * 2.2 + i * 2)
    man(p, x, y, CO[i], s, True, mood, look)
    w = max(3, round(4 * s))
    if i == 0:
        for d in (-1, 1):
            p.poly([(x + 40 * s, y - 72 * s), (x + (40 + d * 36) * s, y - 96 * s), (x + (40 + d * 36) * s, y - 50 * s)], RED)
        p.disc(x + 40 * s, y - 72 * s, 11 * s, RED, INK, w)
    else:
        p.box(x - 74 * s, y - 34 * s, 56 * s, 18 * s, BLUE, 8 * s, INK, w)


def dam(p, x0, y0, cols, rows, dx, dy, s=.5, mood=0, f=1.0, seed=0):
    """Đám khách thật, hiện dần theo f."""
    for i in range(rows * cols):
        g = clamp(f * rows * cols - i)
        if g > 0:
            ai(p, (i * 5 + seed) % 6, x0 + i % cols * dx + (i // cols % 2) * dx * .45, y0 + i // cols * dy + 60 * (1 - g), s, mood, 0)


def mieng(p, x, y, s, f):
    """Miệng đang mở ra (f = 1) rồi khép lại."""
    p.box(x - 32 * s, y + 34 * s, 64 * s, 30 * s, SKIN, 8 * s)
    h = (4 + 15 * f) * s
    p.d.ellipse([v * S for v in (x - 18 * s, y + 48 * s - h, x + 18 * s, y + 48 * s + h)], INK)


def mat_sang(p, x, y, s=1.0):
    """Mắt sáng rỡ: hai ngôi sao đè lên mắt."""
    for i in (-1, 1):
        cx, cy, r = x + i * 28 * s, y + 13 * s, (17 + 3 * math.sin(p.t * 6)) * s
        pts = [(cx + (r if j % 2 == 0 else r * .42) * math.sin(j * math.pi / 5), cy - (r if j % 2 == 0 else r * .42) * math.cos(j * math.pi / 5)) for j in range(10)]
        p.poly(pts, AMBER)
        p.line(pts + pts[:1], INK, max(2, round(3 * s)))


# ---- Đồ vật -----------------------------------------------------------------

def bam_gio(p, x, y, r, f, press=0.0, color=mix(AMBER, WHITE, .3)):
    """Đồng hồ bấm giờ: có núm bấm trên đầu, khác đồng hồ treo tường."""
    p.box(x - r * .13, y - r * 1.3 + press * r * .1, r * .26, r * .4, FADE, r * .05, INK, 5)
    p.box(x - r * .22, y - r * 1.42 + press * r * .1, r * .44, r * .18, RED, r * .08, INK, 5)
    a = -.75
    p.line([(x + r * math.cos(a), y + r * math.sin(a)), (x + r * 1.16 * math.cos(a), y + r * 1.16 * math.sin(a))], INK, max(6, round(r * .14)))
    p.disc(x, y, r * 1.06, NIGHT, INK, 4)
    dong_ho(p, x, y, r, f, color)


def num(p, x, y, r, f, value=None, word=True, dim=False, size=None):
    """Núm linger: vạch vàng càng dài thì nán càng lâu."""
    a1 = math.radians(150 + 240 * f)
    p.disc(x + 8, y + 12, r, bong_do(p))
    p.disc(x, y, r, WHITE, INK, 7)
    box = [v * S for v in (x - r * 1.24, y - r * 1.24, x + r * 1.24, y + r * 1.24)]
    p.d.arc(box, 150, 390, XAM, round(r * .16) * S)
    if f > .01:
        p.d.arc(box, 150, 150 + 240 * f, FADE if dim else AMBER, round(r * .16) * S)
    p.disc(x, y, r * .76, NIGHT, INK, 5)
    p.line([(x, y), (x + r * .6 * math.cos(a1), y + r * .6 * math.sin(a1))], WHITE, max(4, round(r * .14)))
    if word:
        p.text(x, y + r * 1.36, "linger", round(size or r * .5), WHITE if getattr(p, "toi", False) else INK)
    if value:
        p.text(x, y + r * 1.36 + (size or r * .5) * 1.25, value, round((size or r * .5) * 1.05), RED if f > MAC + .01 else BLUE)


def may(p, x, y, w, n, total=200, word=None, btn=None, cu=None, color=BLUE, so=True):
    """Màn hình nhập đơn: con số to và thanh tiến độ."""
    h = w * .62
    p.box(x - w * .1, y + h / 2, w * .2, w * .09, FADE, 4, INK, 5)
    p.box(x - w * .24, y + h / 2 + w * .075, w * .48, w * .04, FADE, 8, INK, 5)
    p.box(x - w / 2 + 9, y - h / 2 + 12, w, h, bong_do(p), 26)
    p.box(x - w / 2, y - h / 2, w, h, INK, 26)
    p.box(x - w / 2 + w * .035, y - h / 2 + w * .035, w * .93, h - w * .07, WHITE, 12)
    if so:
        p.text(x, y - h * .13, word or int(n), round(w * .24), INK)
    a, b = x - w * .4, y + h * .2
    p.box(a, b, w * .8, w * .085, XAM, w * .04, INK, 4)
    f = clamp(n / total)
    if f > 0:
        p.box(a, b, max(w * .085, w * .8 * f), w * .085, color, w * .04, INK, 4)
    if cu is not None:
        c = a + w * .8 * cu
        p.line([(c, b - w * .03), (c, b + w * .115)], RED, 8)


def giay_a(p, x, y, s=1.0, lines=4, color=WHITE, icon=False):
    """Một tờ đơn giấy."""
    w, h, e = 150 * s, 196 * s, max(3, round(5 * s))
    p.box(x - w / 2, y - h / 2, w, h, color, 5 * s, INK, e)
    if icon:
        p.bowl(x, y - 46 * s, .55 * s)
    for i in range(1 if icon else 0, lines):
        cy = y + (-64 + i * 40) * s + (22 * s if icon else 0)
        p.line([(x - 52 * s, cy), (x + (46 - 26 * (i % 2)) * s, cy)], mix(FADE, INK, .15), max(3, round(8 * s)))


def xap_giay(p, x, y, s=1.0, n=8, icon=True):
    """Xấp giấy dày."""
    for i in range(n - 1, -1, -1):
        giay_a(p, x + i * 5 * s, y + i * 6 * s, s, 4, WHITE if i % 2 == 0 else DON, icon and i == 0)


def the_nho(p, x, y, s=1.0, color=WHITE):
    p.box(x - 30 * s, y - 21 * s, 60 * s, 42 * s, color, 6 * s, INK, max(2, round(4 * s)))
    p.line([(x - 17 * s, y - 5 * s), (x + 17 * s, y - 5 * s)], RED, max(2, round(6 * s)))
    p.line([(x - 17 * s, y + 8 * s), (x + 6 * s, y + 8 * s)], FADE, max(2, round(5 * s)))


def bao(p, x, y, s=1.0, n=0, cap=12, k=None, mo=True, cols=4, so=None):
    """Túi của người đưa thư, nhìn từ trước: miệng hở thấy thẻ ló ra. (x, y) là giữa thân túi."""
    w, h, e = 260 * s, 220 * s, max(3, round(6 * s))
    p.d.arc([v * S for v in (x - 70 * s, y - 190 * s, x + 70 * s, y - 40 * s)], 180, 360, INK, round(16 * s) * S)
    for i in range(min(n, cap)):  # Thẻ ló khỏi miệng túi, hàng sau cao hơn.
        r = i // cols
        the_nho(p, x + (i % cols - (cols - 1) / 2) * 56 * s + (r % 2) * 10 * s, y - h / 2 - 8 * s - (min(n, cap) // cols - r) * 24 * s, 1.0 * s)
    p.box(x - w / 2 + 8 * s, y - h / 2 + 12 * s, w, h, bong_do(p), 34 * s)
    p.box(x - w / 2, y - h / 2, w, h, DA, 34 * s, INK, e)
    if not mo:
        p.box(x - w / 2, y - h / 2, w, h * .45, mix(DA, WHITE, .2), 30 * s, INK, e)
        p.disc(x, y - 2 * s, 15 * s, AMBER, INK, 3)
    p.line([(x - w / 2 + 22 * s, y - 66 * s), (x + w / 2 - 22 * s, y - 66 * s)], mix(DA, WHITE, .35), max(3, round(7 * s)))
    p.line([(x - w / 2 + 22 * s, y + 88 * s), (x + w / 2 - 22 * s, y + 88 * s)], mix(DA, INK, .3), max(3, round(7 * s)))
    if k is None and so is None:  # Phù hiệu phong thư, cùng dấu với cái mũ.
        p.box(x - 54 * s, y - 28 * s, 108 * s, 76 * s, VANG, 10 * s, INK, max(3, round(5 * s)))
        p.line([(x - 48 * s, y - 22 * s), (x, y + 14 * s), (x + 48 * s, y - 22 * s)], INK, max(3, round(5 * s)))
    if k is not None:
        p.box(x - 48 * s, y + 18 * s, 96 * s, 60 * s, MAU[k], 8 * s, INK, max(3, round(4 * s)))
    if so is not None:
        p.box(x - 66 * s, y + 8 * s, 132 * s, 78 * s, WHITE, 12 * s, INK, max(3, round(4 * s)))
        p.text(x, y + 44 * s, so, round(66 * s), INK)


def so_tay(p, x, y, s=1.0, f=1.0, lat=0.0, trang2=False):
    """Cuốn sổ tay gáy lò xo của Khoa. f là đã viết bao nhiêu, lat là tờ đang lật qua (0..1)."""
    w, h, e = 520 * s, 600 * s, max(3, round(6 * s))
    a, b = x - w / 2, y - h / 2
    p.box(a + 10, b + 14, w, h, bong_do(p), 18 * s)
    p.box(a - 12 * s, b - 8 * s, w + 24 * s, h + 20 * s, BLUE, 18 * s, INK, e)
    p.box(a, b, w, h, DON, 12 * s, INK, e)
    dong = ("khuya,", "nán bao lâu", "cũng vậy")
    if not trang2:
        n = f * 6
        for i, line in enumerate(dong):
            words = line.split()
            got = words[:max(0, math.ceil(n - (0, 1, 4)[i]))]
            if got:
                p.text(a + 46 * s, b + (150 + i * 130) * s, " ".join(got), round(78 * s), MUC, "lm")
    for i in range(4):
        cy = b + (204 + i * 130) * s
        if cy < b + h - 20 * s:
            p.line([(a + 40 * s, cy), (a + w - 40 * s, cy)], mix(BLUE, WHITE, .7), 3)
    if 0 < lat < 1:  # Tờ giấy lật từ dưới lên trên quanh gáy lò xo.
        c = math.cos(math.pi * lat)
        y1 = b + 34 * s + (h - 34 * s) * c
        sk = 40 * s * math.sin(math.pi * lat)
        pts = [(a, b + 34 * s), (a + w, b + 34 * s), (a + w + sk, y1), (a - sk, y1)]
        p.poly(pts, WHITE if c > 0 else DON)
        p.line(pts + pts[:1], INK, e)
    for i in range(9):
        cx = a + w * (i + .5) / 9
        p.line([(cx, b - 20 * s), (cx, b + 34 * s)], NIGHT, max(4, round(10 * s)))


def bang(p, x, y, w, h, chu_=(), f=1.0, size=100, xoa=0.0):
    """Bảng của quán: nền xanh, viền gỗ, chữ phấn."""
    p.box(x - w / 2 - 22 + 9, y - h / 2 - 22 + 12, w + 44, h + 44, bong_do(p), 14)
    p.box(x - w / 2 - 22, y - h / 2 - 22, w + 44, h + 44, KHAY, 14, INK, 6)
    p.box(x - w / 2, y - h / 2, w, h, BANG, 4, INK, 4)
    total = sum(len(c.split()) for c in chu_)
    n = 0
    for i, line in enumerate(chu_):
        words = line.split()
        got = words[:max(0, math.ceil(f * total - n))]
        n += len(words)
        if got:
            p.text(x, y + (i - (len(chu_) - 1) / 2) * size * 1.3, " ".join(got), size, WHITE)
    if xoa > 0:
        p.box(x - w / 2 + 8, y - h / 2 + 8, max(20, (w - 16) * xoa), h - 16, mix(BANG, WHITE, .08), 4)


def phieu(p, x, y, s=1.0, f=1.0, p99=None):
    """Tờ giấy đo của Khoa: bao nhiêu chuyến, trung bình đợi thêm bao nhiêu."""
    w, h, e = 480 * s, 560 * s, max(3, round(6 * s))
    a, b = x - w / 2, y - h / 2
    p.box(a + 10, b + 14, w, h, bong_do(p), 8)
    p.box(a, b, w, h, WHITE, 8, INK, e)
    bao(p, x - 130 * s, y - 116 * s, .55 * s, 3, 3, cols=3)
    if f > .25:
        p.text(x + 90 * s, y - 120 * s, "24", round(170 * s), BLUE)
    p.line([(a + 40 * s, y + 6 * s), (a + w - 40 * s, y + 6 * s)], FADE, 5)
    if f > .6:
        dong_ho(p, x - 178 * s, y + (128 if p99 is None else 90) * s, 44 * s, .1, n=0)
        p.text(x + 52 * s, y + (126 if p99 is None else 88) * s, "+0,05 giây", round(60 * s), INK)
    if p99:
        p.text(x, y + 214 * s, p99, round(76 * s), RED)


def cau(p, x0, x1, y, cut=0.0, n=5, h=130):
    """Cầu tới Kafka trong quán thật."""
    duong(p, x0, x1, y, cut, cut, gap=260)
    tru(p, x0, x1, y + 104, n, h, cut)


def ong_tho(p, x, y, s=1.0, d=1, n=1, run=False, mood=0, **k):
    """Người đưa thư ôm n thẻ trước ngực."""
    hx = x + d * 74 * s
    thu(p, x, y, s, d, mood, run, tays=((hx - 64 * s, y + 196 * s), (hx + 64 * s, y + 196 * s)) if n else None, **k)
    cols = 1 if n == 1 else 3
    for i in range(n):
        the_nho(p, hx + (i % cols - (cols - 1) / 2) * 52 * s, y + (188 - i // cols * 34) * s, (1.7 if n == 1 else 1.0) * s)
    if n:
        for i in (-1, 1):
            ban_tay(p, hx + i * (56 if n == 1 else 84) * s, y + 200 * s, .85 * s)


def dem(p, x=40, y=180, w=1840, h=860, moon=(1660, 300)):
    """Nền đêm."""
    p.toi = True
    p.box(x, y, w, h, TOI, 36)
    for i in range(16):
        a, b = x + 50 + i * 397 % (w - 100), y + 40 + i * 151 % 270
        p.disc(a, b, 3 + 2 * (.5 + .5 * math.sin(p.t * 2 + i)), mix(WHITE, TOI, .25))
    if moon:
        p.disc(*moon, 62, mix(AMBER, WHITE, .55))
        p.disc(moon[0] + 30, moon[1] - 14, 50, TOI)


def nha_ngu(p, x, y, s, zzz=True, i=0):
    """Căn nhà tắt đèn, cả nhà ngủ."""
    c = mix(NIGHT, INK, .25)
    p.poly([(x - 150 * s, y - 80 * s), (x, y - 190 * s), (x + 150 * s, y - 80 * s)], INK)
    p.box(x - 124 * s, y - 80 * s, 248 * s, 220 * s, c, 4, INK, 5)
    for j in (-1, 1):
        p.box(x + j * 60 * s - 30 * s, y - 30 * s, 60 * s, 60 * s, INK, 4)
    if zzz:
        for j in range(2):
            g = (p.t * .35 + j * .5 + i * .3) % 1
            p.text(x + 40 * s + 50 * g, y - (200 + 90 * g) * s, "z", 36 + round(26 * g), mix(WHITE, TOI, .3 + .5 * g), count=False)


def cua_quan(p, x, y, h=640, w=380):
    """Khung cửa mở nhìn ra đường; (x, y) là giữa bậc cửa."""
    c = mix(WOOD, INK, .45) if getattr(p, "toi", False) else mix(WOOD, INK, .3)
    p.box(x - w / 2 - 34, y - h - 34, w + 68, 40, c, 8, INK, 6)
    for i in (-1, 1):
        p.box(x + i * (w / 2 + 17) - 17, y - h, 34, h, c, 4, INK, 6)
    p.box(x - w / 2 - 60, y, w + 120, 30, c, 8, INK, 6)


def dong_ho_cat(p, x, y, s=1.0, f=.5):
    """Đồng hồ cát: đang đợi."""
    w = max(3, round(6 * s))
    p.poly([(x - 44 * s, y - 60 * s), (x + 44 * s, y - 60 * s), (x, y)], WHITE)
    p.poly([(x - 44 * s, y + 60 * s), (x + 44 * s, y + 60 * s), (x, y)], WHITE)
    k = 44 * s * (1 - f)
    p.poly([(x - k, y - 60 * s * (1 - f)), (x + k, y - 60 * s * (1 - f)), (x, y)], AMBER)
    p.poly([(x - 44 * s, y + 60 * s), (x + 44 * s, y + 60 * s), (x + 44 * s * (1 - .7 * f), y + (60 - 42 * f) * s), (x - 44 * s * (1 - .7 * f), y + (60 - 42 * f) * s)], AMBER)
    p.line([(x - 44 * s, y - 60 * s), (x + 44 * s, y + 60 * s)], INK, w)
    p.line([(x + 44 * s, y - 60 * s), (x - 44 * s, y + 60 * s)], INK, w)
    for i in (-1, 1):
        p.line([(x - 54 * s, y + i * 62 * s), (x + 54 * s, y + i * 62 * s)], INK, round(14 * s))


def huong(p, a, b, color=INK, w=10):
    """Mũi tên từ a tới b."""
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    c, s_ = math.cos(ang), math.sin(ang)
    h = 3.4 * w
    p.line([a, (b[0] - h * .8 * c, b[1] - h * .8 * s_)], color, w)
    p.poly([b, (b[0] - h * c + h * .6 * s_, b[1] - h * s_ - h * .6 * c), (b[0] - h * c - h * .6 * s_, b[1] - h * s_ + h * .6 * c)], color)


# ---- Quán thu nhỏ -------------------------------------------------------------

def khay(p, x=60, y=186, w=1800, h=850):
    """Khay gỗ của quán thu nhỏ: mọi phép đo diễn ra trong này."""
    p.box(x + 10, y + 14, w, h, bong_do(p), 34)
    p.box(x, y, w, h, KHAY, 34, INK, 7)
    p.box(x + 26, y + 26, w - 52, h - 52, NEN, 14, INK, 5)
    c = mix(NEN, WHITE, .5)
    for a in range(int(x) + 106, int(x + w) - 40, 80):
        p.line([(a, y + 34), (a, y + h - 34)], c, 3)
    for b in range(int(y) + 106, int(y + h) - 40, 80):
        p.line([(x + 34, b), (x + w - 34, b)], c, 3)
    for a in (x + 14, x + w - 14):
        for b in (y + 14, y + h - 14):
            p.disc(a, b, 7, AMBER, INK, 2)


def tot(p, x, y, s=1.0, color=GOT, look=None, mood=0, mu=False):
    """Con tốt gỗ; (x, y) là tâm đầu, chân ở y + 120s."""
    e = max(2, round(4 * s))
    p.d.ellipse([v * S for v in (x - 52 * s, y + 96 * s, x + 56 * s, y + 130 * s)], mix(NEN, INK, .22))
    body = [(x - 20 * s, y + 30 * s), (x + 20 * s, y + 30 * s), (x + 42 * s, y + 104 * s), (x - 42 * s, y + 104 * s)]
    p.poly(body, color)
    p.line(body + body[:1], INK, e)
    p.box(x - 50 * s, y + 98 * s, 100 * s, 24 * s, color, 11 * s, INK, e)
    p.disc(x, y, 38 * s, color, INK, e)
    if mu:
        p.box(x - 46 * s, y - 22 * s, 92 * s, 14 * s, INK, 5 * s)
        p.box(x - 30 * s, y - 52 * s, 60 * s, 34 * s, INK, 8 * s)
    if look is not None:
        for i in (-1, 1):
            p.disc(x + (i * 13 + look * 8) * s, y + 2 * s, 5 * s, INK)
        p.line([(x - 10 * s + look * 6 * s, y + (18 - 3 * mood) * s), (x + look * 6 * s, y + (18 + 3 * mood) * s), (x + 10 * s + look * 6 * s, y + (18 - 3 * mood) * s)], INK, e)


def xe(p, x, y, s=1.0, d=1, n=None, f=0.0, cap=True):
    """Người đưa thư trong khay: con tốt vàng trên xe đẩy, trước mặt là hộp kính đựng đơn. y là mặt đường."""
    e = max(2, round(4 * s))
    p.box(x - 72 * s, y - 34 * s, 144 * s, 18 * s, KHAY, 6 * s, INK, e)
    for i in (-1, 1):
        p.disc(x + i * 46 * s, y - 10 * s, 14 * s, INK)
        p.disc(x + i * 46 * s, y - 10 * s, 5 * s, WHITE)
    b = x - d * 34 * s
    body = [(b - 14 * s, y - 86 * s), (b + 14 * s, y - 86 * s), (b + 28 * s, y - 34 * s), (b - 28 * s, y - 34 * s)]
    p.poly(body, VANG)
    p.line(body + body[:1], INK, e)
    p.disc(b, y - 108 * s, 27 * s, VANG, INK, e)
    p.box(min(b - d * 24 * s, b + d * 46 * s), y - 122 * s, 70 * s, 13 * s, NIGHT, 5 * s)
    if n is not None or f:
        hop(p, x + d * 34 * s, y - 80 * s, .6 * s, f, n)


def hop(p, x, y, s=1.0, f=0.0, n=None, color=AMBER, edge=INK, lid=False):
    """Túi trong khay là hộp kính: f là đầy bao nhiêu, n là số đơn."""
    w, h, e = 130 * s, 150 * s, max(2, round(6 * s))
    p.box(x - w / 2, y - h / 2, w, h, WHITE, 14 * s, edge, e)
    if f > 0:
        g = max(12 * s, (h - 2 * e) * clamp(f))
        p.box(x - w / 2 + e, y + h / 2 - e - g, w - 2 * e, g, color, 8 * s)
    if lid:
        p.box(x - w / 2 - 8 * s, y - h / 2 - 16 * s, w + 16 * s, 26 * s, KHAY, 8 * s, INK, e)
    if n is not None:
        p.text(x, y, n, round((82 if len(str(n)) < 3 else 60) * s), INK, count=False)


def nha_go(p, x, y, s=1.0):
    """Ứng dụng trong khay: nhà gỗ mái cam."""
    e = max(3, round(5 * s))
    p.box(x - 90 * s, y - 60 * s, 180 * s, 150 * s, WHITE, 6 * s, INK, e)
    p.poly([(x - 116 * s, y - 56 * s), (x, y - 140 * s), (x + 116 * s, y - 56 * s)], APP)
    p.line([(x - 116 * s, y - 56 * s), (x, y - 140 * s), (x + 116 * s, y - 56 * s), (x - 116 * s, y - 56 * s)], INK, e)
    p.bowl(x, y + 10 * s, .8 * s)


def kafka_go(p, x, y, s=1.0):
    e = max(3, round(5 * s))
    p.box(x - 96 * s, y - 110 * s, 192 * s, 200 * s, BLUE, 12 * s, INK, e)
    p.text(x, y - 70 * s, "Kafka", round(54 * s), WHITE)
    p.box(x - 62 * s, y - 28 * s, 124 * s, 94 * s, WHITE, 6 * s, INK, e)
    for i in range(3):
        p.line([(x - 42 * s, y + (-6 + i * 26) * s), (x + 42 * s, y + (-6 + i * 26) * s)], FADE, max(3, round(7 * s)))


def ray(p, x0, x1, y, h=26):
    """Đường ray trong khay."""
    p.box(x0, y - h / 2, x1 - x0, h, mix(KHAY, WHITE, .45), h / 2, INK, 4)


def cham(p, waits, x0, x1, y0, ph, upto=1.0, r=5, top=600, color=None, y_of=None):
    """Mỗi khách một chấm, đợi lâu thì nằm cao. upto là phần đã hiện, từ trái sang."""
    n = len(waits)
    for i in range(int(n * clamp(upto))):
        x = x0 + (x1 - x0) * (i + .5) / n
        y = y0 - ph * (y_of(i) if y_of else waits[i]) / top
        p.disc(x, y, r, color(i) if color else BLUE)


# ---- Từng cảnh ----------------------------------------------------------------

def nho_lai(p, f, x=960, y=560, khe=1.0):
    """Khung ký ức bữa mạng đứt: cầu gãy, mười hai thẻ kẹt lại; f là đoạn ôm hết đi một chuyến."""
    p.box(x - 780, y - 350, 1560, 780, mix(PAPER, WHITE, .6), 90, FADE, 10)
    cau(p, x - 440, x + 420, y + 180, khe * (1 - clamp(f * 5)), 5, 80)
    may_chu(p, x + 580, y + 150, .62)
    if f <= 0:
        ong_tho(p, x - 340, y - 150, .84, 1, 0, mood=-1, stop=True)
        for i in range(12):
            the_nho(p, x - 640 + i % 3 * 80, y + 180 - i // 3 * 62, 1.25)
    else:
        g = clamp(f * 1.6 - .15)
        ong_tho(p, go(x - 340, x + 330, clamp(f * 1.35 - .35)), y - 150, .84, 1, 12 if g else 0, run=0 < clamp(f * 1.35 - .35) < 1, mood=1)
        for i in range(0 if g else 12):
            the_nho(p, x - 640 + i % 3 * 80, y + 180 - i // 3 * 62, 1.25)


def scene_crawling_bar(p, v, u, L):
    q = p.q
    k = p.stage(2, 3, 5, 6, 8, 9, 10, 11, 13)
    n = 22 + int(max(0, q - 3) * 2.5)
    if k == 0:
        f = A(p, 1.1, .25)
        may(p, 1300, 560, 940, 0 if q < 1.3 else int((q - 1.3) * 7))
        if q < 1.05:  # Xấp đơn hội chợ, trên có cờ và bóng bay.
            g = A(p, .1, .45)
            for i, c in enumerate((RED, AMBER, BLUE)):
                bx, by = go(-300, 700, g) + i * 92, 330 + 40 * (i % 2) + 8 * math.sin(p.t * 2 + i)
                p.line([(bx, by + 46), (go(-210, 790, g), 600)], INK, 4)
                p.disc(bx, by, 48, c, INK, 5)
            xap_giay(p, go(-210, 790, g), 680, 1.35, 9)
        ai(p, "chi", 400, 480, 1.45, 1 if q < 1 else 0, 1)
        p.box(60, 880, 1800, 60, WOOD, 14, INK, 6)
        if q < 1.45:
            tay_toi(p, "chi", 400, 480, go(620, 760, f), go(800, 850, f), 1.45)
        else:
            chong_cam(p, 400, 480, 1.45, A(p, 1.5, .25))
        p.box(740, 862, 150, 24, NIGHT, 10, INK, 4)
    elif k == 1:  # Con số nhích từng đơn, to hết màn hình.
        f = (q - 2.08) / .9
        c = 17 + int(clamp(f) * 5)
        may(p, 960, 580, 1300, c)
        w = (clamp(f) * 5) % 1
        if w < .4:
            p.text(1290, 400 - 40 * w, "+1", round(90 + 50 * w), RED)
    elif k == 2:
        may(p, 400, 560, 560, n)
        glow = q > 4
        g = A(p, 4.1, .3)
        if glow:
            ai(p, "khoa", go(2100, 1500, g), 430, 1.45, 1, -1)
            if g == 1:
                mat_sang(p, 1500 - 14 * 1.45, 430 + 3 * math.sin(p.t * 2.2 + 15), 1.45)
        ai(p, "chi", 1010, 520, 1.45, -1, -1)
        p.box(60, 900, 1800, 56, WOOD, 14, INK, 6)
        chong_cam(p, 1010, 520, 1.45)
        for i in range(3):  # Ngón tay gõ bàn.
            p.disc(800 + i * 34, 892 - 16 * max(0, math.sin(p.t * 9 - i)), 15, SKIN, INK, 4)
    elif k == 3:  # Cái đồng hồ bấm giờ được trao tay.
        p.toi = True
        p.box(40, 180, 1840, 860, TOI, 36)
        f = A(p, 5.12, .3)
        x = go(780, 1010, f)
        g = clamp((q - 5.5) / .45)
        tay_mau(p, NGUOI["ban"], 120, 560, x - 210, 640, 2.0)
        bam_gio(p, x, 620, 230, 0, abs(math.sin(q * 16)) * .5 if q > 5.5 else 0)
        tay_mau(p, NGUOI["khoa"], 1800, 560, x + 210, 640, 2.0, -1)
        if g:  # Ngón cái muốn bấm mà chưa có gì để bấm.
            c = (x + 20, 262 + 22 * math.sin(p.t * 5))
            p.line([(1800, 330), (1400, 250), c], INK, 88)
            p.line([(1800, 330), (1400, 250), c], NGUOI["khoa"], 64)
            ban_tay(p, *c, 2.2)
        keu(p, x, 620, 280, AMBER, 10, p.t * .2)
    elif k == 4:
        if q < 7:
            may(p, 520, 580, 800, n)
            ai(p, "khoa", 1400, 450, 1.55, 1 if q > 6.5 else 0, -1)
            f = A(p, 6.55, .2)
            if f:
                p.line([(1590, 730), (1660, 620), (1650, go(560, 330, f))], INK, 68)
                p.line([(1590, 730), (1660, 620), (1650, go(560, 330, f))], NGUOI["khoa"], 50)
                ban_tay(p, 1650, go(560, 330, f), 1.6)
                p.line([(1650, go(540, 300, f)), (1650, go(500, 240, f))], INK, 34)
                p.line([(1650, go(540, 300, f)), (1650, go(500, 240, f))], SKIN, 22)
        else:
            cau(p, 460, 1470, 660, 0, 6)
            app(p, 260, 640, .95)
            may_chu(p, 1670, 640, .82)
            r = (p.t * .42) % 1
            out = r < .5
            x = go(560, 1380, r * 2 if out else 2 - r * 2)
            ong_tho(p, x, 366, .84, 1 if out else -1, 1 if out else 0, run=True)
    elif k == 5:
        nho_lai(p, clamp((q - 8.5) / .45))
    elif k == 6:
        f, g = A(p, 9.1, .3), A(p, 9.55, .3)
        x = go(620, 1330, f)
        if f < 1:
            ong_tho(p, x, 420, 1.35, 1, 1, run=True, mood=1)
        app(p, 520, 590, 1.7)
        if f == 1:
            ong_tho(p, x, 400, 1.5, 1, 1, mood=1)
        if g:
            p.text(1360, 990, "thư viện Kafka", round(20 + 70 * g), BLUE)
    elif k == 7:
        ong_tho(p, 520, 420, 1.4, 1, 12, mood=1)
        p.text(520, 975, 12, 120, BLUE)
        f = A(p, 10.4, .2)
        p.line([(960, 300), (960, 960)], FADE, 8)
        if f:
            ong_tho(p, 1400, 420 + 60 * (1 - f), 1.4, 1, 1, mood=-1 if q > 10.7 else 0)
            p.text(1400, 965, 1, 120, RED)
    elif k == 8:
        if q < 12:  # Đi vội quá, đơn sau tới nơi thì người đã đi.
            r = clamp((q - 11.1) / .8)
            cua_quan(p, 700, 900, 640, 420)
            ong_tho(p, go(760, 1640, r), 400, 1.2, 1, 1, run=True)
            g = clamp((r - .25) / .5)
            the(p, go(-100, 690, g), 690 + 150 * max(0, g * 3 - 2), 1.4)
            for i in range(3):
                p.line([(go(760, 1640, r) - 190 - i * 30, 480 + i * 90), (go(760, 1640, r) - 310 - i * 30, 480 + i * 90)], FADE, 12)
            ai(p, "khoa", 260, 420, .9, 0, 1) if q < 11.3 else None
        else:  # Khoa tưởng tượng: nán một chút, đơn tới đủ.
            r = clamp((q - 12.15) / .7)
            ai(p, "khoa", 330, 560, 1.2, 1, 1)
            for i, (x, y, d) in enumerate(((500, 430, 16), (560, 380, 26))):
                p.disc(x, y, d, WHITE, INK, 5)
            p.box(620, 200, 1220, 800, WHITE, 120, INK, 7)
            ong_tho(p, 960, 400, 1.55, 1, 1 + int(r * 5.9), mood=1, stop=False)
            bam_gio(p, 1560, 420, 130, r * .8)
            for i in range(5):
                g = clamp(r * 5.9 - i)
                if 0 < g < 1:
                    the(p, go(1740, 1200, g), go(840, 690, g), 1.0)
    else:
        f = A(p, 13.2, .4)
        p.box(420, 230, 900, 760, NIGHT, 40, INK, 8)
        p.box(460, 270, 820, 680, WHITE, 24)
        num(p, 870, 560, 190, MAC)
        d = 480 * f  # Nắp máy mở sang phải.
        if f < 1:
            p.box(420 + d, 230, 900 - d, 760, FADE, 40, INK, 8)
        ai(p, "ban", 210, 440, 1.1, 1, 1)
        ai(p, "khoa", 1640, 440, 1.2, 1, -1)
        tay_toi(p, "khoa", 1640, 440, go(1500, 1060, A(p, 13.6, .3)), 650, 1.2, -1)


def scene_wait_a_little(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 4, 5, 6, 7, 8, 9, 11, 13, 14, 15)
    if k == 0:
        num(p, 960, 500, 250, MAC, None, True, size=130)
        f = A(p, .2, .4)
        ai(p, "khoa", 330, 440, 1.3, 1, 1)
        tay_toi(p, "khoa", 330, 440, go(560, 700, f), go(720, 560, f), 1.3)
    elif k == 1:  # Có đơn rồi thì khoan đi: vòng chờ chạy quanh, chỗ trống bên cạnh.
        r = clamp((q - 1.15) / .8)
        cua_quan(p, 560, 960, 700, 520)
        ong_tho(p, 540, 420, 1.35, 1, 1, stop=False, look=math.sin(p.t * 1.6))
        for i in range(3):
            ghost(p, 1010 + i * 200, 700, 66)
            the_nho(p, 1010 + i * 200, 700, 1.3, PAPER)
        dong_ho(p, 1210, 400, 150, r)
    elif k == 2:
        f = A(p, 3.15, .55)
        val = "0,005 giây" if q < 3.2 else "0,1 giây" if f > .95 else None
        num(p, 960, 500, 240, go(MAC, MOT, f), val if q > 2.5 else None, True, size=96)
        if q < 3:
            ai(p, "ban", 320, 470, 1.25, 0, 1)
            if q <= 2.5:
                p.slot(760, 896, 400, 110)
        else:
            ai(p, "khoa", 330, 470, 1.25, 1, 1)
            a = math.radians(150 + 240 * go(MAC, MOT, f))
            tay_toi(p, "khoa", 330, 470, 960 + 210 * math.cos(a), 500 + 210 * math.sin(a), 1.25)
            for i in range(20):  # Gấp hai mươi lần.
                on = i < 1 + 19 * f
                p.box(1420 + i % 4 * 96, 820 - i // 4 * 110, 80, 90, AMBER if on else XAM, 10, INK, 4)
    elif k == 3:
        g = A(p, 4.15, .3)
        may(p, 1180, 560, 800, 0)
        ai(p, "chi", 460, 480, 1.4, 1, 1)
        ai(p, "khoa", 1710, 420, 1.0, 1, -1)
        p.box(60, 880, 1800, 60, WOOD, 14, INK, 6)
        p.box(620, 862, 150, 24, NIGHT, 10, INK, 4)
        f = A(p, 4.62, .16)
        giay_a(p, go(-100, 330, g), 790, 1.05, 4, "#E3EEF6", True)
        tay_toi(p, "chi", 460, 480, go(650, 700, f), go(770, 850, f), 1.4)
        if f > .9:
            keu(p, 700, 852, 60, AMBER, 6)
    elif k == 4:
        may(p, 960, 580, 1300, 2 + int((q - 5.08) * 3.3))
        oc_sen(p, 500 + (q - 5) * 150, 742, 1.5)
    elif k == 5:  # Chị nhìn màn hình, rồi quay qua nhìn Khoa.
        f = A(p, 6.45, .14)
        man(p, 700, 520, NGUOI["chi"], 2.1, True, -1, go(-1.4, 1.4, f))
        g = A(p, 6.6, .2)
        ai(p, "khoa", go(1520, 1560, g), 540, 1.7, -1 if g else 1, -1)
        if g > .5:
            mo_hoi(p, 1560, 540, 1.7)
        p.box(60, 260, 130, 560, INK, 20)
        p.box(60, 280, 106, 520, mix(BLUE, WHITE, .75), 10)
    elif k == 6:
        t = (q - 7.08) / .9
        for i, (y, fr, c) in enumerate(((430, .58, FADE), (720, .2, RED))):
            p.box(330, y - 60, 1440, 120, XAM, 60, INK, 6)
            p.box(330, y - 60, max(120, 1440 * (fr + .3 * clamp(t) * (1 if i == 0 else .34))), 120, c if i else mix(BLUE, WHITE, .3), 60, INK, 6)
            num(p, 190, y, 66, MOT if i else MAC, word=False)
    elif k == 7:
        f = A(p, 8.1, .25)
        ai(p, "ban", 420, 460, 1.35, 0, 1)
        ai(p, "khoa", 1500, 460, 1.35, 0, -1)
        bam_gio(p, 960, go(1300, 600, f), 230, clamp((q - 8.4) * .6), 1 - f)
        tay_toi(p, "khoa", 1500, 460, 1200, go(900, 640, f), 1.35, -1)
        tay_toi(p, "ban", 420, 460, 720, go(900, 640, f), 1.35)
    elif k == 8:  # Quán thu nhỏ hạ xuống bàn, con đường kéo dài ra.
        g = A(p, 9.1, .22)
        dy = -900 * (1 - g)
        khay(p, 60, 186 + dy, 1800, 850)
        f = A(p, 9.45, .4)
        x1 = go(760, 1640, f)
        y = 720 + dy
        ray(p, 300, x1 - 60, y, 32)
        nha_go(p, 270, y - 100, 1.5)
        kafka_go(p, x1, y - 100, 1.45)
        if q < 10:
            if f < 1:  # Hai bàn tay kéo con đường.
                ban_tay(p, x1 + 170, y - 90, 2.4)
            xe(p, 520, y - 14, 1.5, 1, None, 0)
        else:
            t = clamp((q - 10.12) / .82)
            r = t * 20 % 1 if t < 1 else 0
            m = min(20, int(t * 20))
            x = go(520, x1 - 270, r * 2 if r < .5 else 2 - 2 * r)
            xe(p, x, y - 14, 1.5, 1 if r < .5 else -1, None, 0 if r >= .5 else (.1 if m < 10 else 1))
            bam_gio(p, 960, 390, 95, t)
            p.text(1130, 390, "1 giây", 76, INK, "lm")
            for i in range(20):
                p.disc(300 + i * 69, 910, 26, AMBER if i < m else WHITE, INK, 4)
    elif k == 9:
        khay(p)
        t1 = L.cham.took * clamp((q - 11.12) / .75)
        t2 = L.nan.took * clamp((q - 12.1) / .75)
        for i, (run, t, y, f) in enumerate(((L.cham, t1, 400, MAC), (L.nan, t2, 790, MOT))):
            if i and q < 12:
                num(p, 220, y - 10, 76, f, word=False)
                p.box(370, y - 50, 1000, 100, WHITE, 50, INK, 5)
                continue
            num(p, 220, y - 10, 76, f, word=False)
            p.box(370, y - 50, 1000, 100, WHITE, 50, INK, 5)
            g = run.gone(t) / run.n
            if g:
                p.box(370, y - 50, max(100, 1000 * g), 100, mix(BLUE, WHITE, .3) if i == 0 else RED, 50, INK, 5)
            c = 1590
            dong_ho(p, c, y - 50, 104, t / 30000)
            p.text(c, y + 104, f"{t / 1000:.0f} giây", 80, RED if i else INK)
            if 0 < t < run.took:
                m = run.gone(t)
                r = (t - run.at[m - 1]) / 50 if m else 1
                xe(p, go(430, 1290, clamp(r)), y + 160, .7, 1, None, .1)
    elif k == 10:
        khay(p)
        f = A(p, 13.05, .4), A(p, 13.5, .35)
        for i, x in enumerate((500, 1420)):
            num(p, x, 330, 66, (MAC, MOT)[i], word=False)
            for j in range(int(200 * f[i])):  # Mỗi ô một chuyến, một đơn.
                p.box(x - 330 + j % 20 * 33, 450 + j // 20 * 33, 26, 26, (BLUE, RED)[i], 5)
            if f[i] > .95:
                p.text(x, 900, "200 chuyến", 100, INK)
        if f[1] == 1:
            for d in (0, 44):
                p.line([(920, 590 + d), (1000, 590 + d)], INK, 18)
    elif k == 11:  # Nán hai trăm lần, ghế bên cạnh vẫn trống.
        khay(p)
        r = ((q - 14.08) * 3.2) % 1
        ray(p, 100, 1820, 800, 34)
        go_ = clamp((r - .62) / .38)
        x = go(620, 2100, go_ ** 2)
        s = 1.9
        if x < 1560:
            p.box(x - 260, 716, 720, 34, KHAY, 10, INK, 6)
            for i in range(5):
                p.disc(x - 210 + i * 155, 772, 28, INK)
            xe(p, x - 110, 750, s, 1, None, 0)
            hop(p, x + 40, 640, .95, .12, 1)
            for i in range(2):
                ghost(p, x + 210 + i * 150, 650, 58)
        dong_ho(p, 960, 360, 110, clamp(r / .62))
        p.text(1120, 360, f"× {min(200, 1 + int((q - 14.08) * 215))}", 110, RED, "lm")
    else:
        cua_quan(p, 1390, 960, 690, 460)
        ong_tho(p, 1390, 430, 1.25, 1, 1, look=1 if math.sin(p.t * 1.5) > 0 else -1)
        ai(p, "chi", 380, 480, 1.35, 1, 1)
        if q > 15.3:
            chu(p, 640, 290, "đợi ai vậy em?", 76, tail=(480, 420))


def oc_sen(p, x, y, s):
    """Con ốc sên bò trên thanh tiến độ; y là mặt đường."""
    d = 10 * math.sin(p.t * 4) * s
    p.box(x - 90 * s, y - 26 * s, 170 * s + d, 26 * s, SKIN, 12 * s, INK, 6)
    for i in (0, 1):
        p.line([(x + (62 + i * 20) * s + d, y - 24 * s), (x + (70 + i * 26) * s + d, y - 74 * s)], INK, 8)
        p.disc(x + (70 + i * 26) * s + d, y - 78 * s, 7 * s, INK)
    p.disc(x - 14 * s, y - 60 * s, 52 * s, AMBER, INK, 7)
    p.disc(x - 14 * s, y - 60 * s, 30 * s, None, INK, 6)
    p.disc(x - 14 * s, y - 60 * s, 9 * s, INK)


def man_keo(p, f):
    """Màn sân khấu: f = 0 khép kín, 1 mở ra hai bên."""
    c = "#A8322B"
    w = go(890, 150, f)
    for i in (-1, 1):
        x = 70 if i < 0 else 1850 - w
        p.box(x, 214, w, 780, c, 6, INK, 6)
        n = max(2, int(w / 74))
        for j in range(1, n):
            a = x + w * j / n
            p.line([(a, 224), (a + 8 * math.sin(j + p.t), 984)], mix(c, INK, .3), 6)
    for j in range(15):
        p.d.pieslice([v * S for v in (70 + j * 118.7, 130 + 40, 70 + (j + 1) * 118.7, 250 + 40)], 0, 180, mix(c, AMBER, .15), INK, 5 * S)


def san_khau(p):
    p.box(50, 180, 1820, 850, mix(NIGHT, INK, .2), 20, INK, 7)
    for x in (560, 1370):  # Hai luồng đèn.
        p.poly([(x - 60, 190), (x + 60, 190), (x + 330, 950), (x - 330, 950)], mix(NIGHT, AMBER, .16))
    p.box(50, 920, 1820, 110, mix(WOOD, INK, .22), 10, INK, 6)
    for i in range(11):
        p.line([(120 + i * 168, 926), (80 + i * 176, 1024)], mix(WOOD, INK, .4), 4)
    for x in (560, 1370):
        p.d.ellipse([v * S for v in (x - 300, 926, x + 300, 992)], mix(WOOD, WHITE, .25))


def bien_ten(p, x, y, s, icon):
    """Tấm bìa đeo trước ngực chị quản lý: màn hình nhập đơn."""
    for i in (-1, 1):
        p.line([(x + i * 70 * s, y + 92 * s), (x + i * 84 * s, y + 140 * s)], INK, 7)
    p.box(x - 100 * s, y + 134 * s, 200 * s, 124 * s, INK, 14 * s)
    p.box(x - 86 * s, y + 148 * s, 172 * s, 96 * s, WHITE, 6 * s)
    p.box(x - 66 * s, y + 204 * s, 132 * s, 20 * s, XAM, 9 * s)
    p.box(x - 66 * s, y + 204 * s, 40 * s, 20 * s, BLUE, 9 * s)
    p.bowl(x, y + 168 * s, .3 * s)


def scene_waiting_for_itself(p, v, u, L):
    q = p.q
    k = p.stage(9, 10, 12, 13, 14, 15)
    XC, XK, Y, Z = 560, 1370, 466, 1.26
    if k in (0, 6):
        last = k == 6
        san_khau(p)
        f_out = A(p, 4.12, .2)
        kx = go(1010, XK, f_out) if q >= 3 else XK - 60
        if last:
            kx = XK
        cua_quan(p, 1400, 926, 660, 430)
        # Chị quản lý, xấp giấy trước ngực hoặc giấu sau lưng.
        look = 1 if q < 8.45 else 0
        mood = -1 if 6 < q < 7 else 1 if last else 0
        an = A(p, 6.12, .22) if q >= 6 else 0
        if last:
            an = 0
        if q >= 1.1 and an > 0:  # Xấp giấy ló ra hai bên lưng, vẽ trước người.
            xap_giay(p, XC - 176, Y + 170, 1.05, 7)
        dung(p, "chi", XC, Y, Z, mood, look)
        if q > 1.3:
            bien_ten(p, XC, Y + 330 * (1 - A(p, 1.3, .2)), Z, None)
        kmood = -1 if 6.4 < q < 9 else 0
        klook = -1 if (q >= 2.9 and q < 8.45) or last else 0
        kmu = q > 2.35 or last
        if q < 3 or q >= 4.35 or last:
            dung(p, "khoa", kx, Y, Z, kmood, klook, kmu)
        else:
            dung(p, "khoa", kx, Y, Z, 0, -1 if q < 4.1 or f_out > .9 else 1, True, p.t if 0 < f_out < 1 else 0)
        if 2 <= q < 2.45:  # Cái mũ rơi xuống đầu Khoa.
            g = A(p, 2.08, .25)
            hy = go(230, Y - 40, g)
            p.d.pieslice([v * S for v in (kx - 116, hy - 86, kx + 116, hy + 122)], 180, 360, VANG, INK, 7 * S)
            p.box(kx - 118, hy + 6, 236, 28, NIGHT, 9)
        if 1.1 <= q < 6.05 or last:
            xap_giay(p, XC + 40, Y + 330, 1.0, 7)
            hai_tay(p, "chi", XC, Y, Z, (XC - 60, Y + 340), (XC + 150, Y + 340) if not 3 <= q < 3.7 else None)
        if 3 <= q < 3.7:  # Đưa tờ thứ nhất.
            g = A(p, 3.15, .35)
            tx = go(XC + 90, 830, g)
            giay_a(p, tx, Y + 270, 1.05, 4, WHITE, True)
            tay_toi(p, "chi", XC, Y, tx - 40, Y + 330, Z)
        if q >= 3.7 or last:
            hx, hy = kx - 150, Y + 270
            giay_a(p, hx, hy, 1.05, 4, WHITE, True)
            tay_toi(p, "khoa", kx, Y, hx + 60, hy + 60, Z, -1)
        if 5 <= q < 6:  # Chìa tay xin tờ thứ hai.
            g = A(p, 5.1, .2)
            chu(p, 940, 390, "tờ thứ hai?", 78, tail=(1215, 500)) if g > .6 else None
        if an > 0 and not last:  # Hai tay vòng ra sau lưng.
            for i in (-1, 1):
                a, b = (XC + i * 126, Y + 180), (XC + i * go(150, 196, an), Y + 270)
                c = (XC + i * 128, Y + 330)
                p.line([a, b, c], INK, 58)
                p.line([a, b, c], NGUOI["chi"], 42)
        if 7.05 < q < 8:  # Đi, báo, rồi mới tới tờ kế.
            g = clamp((q - 7.15) / .75)
            for j, (a, b, y0) in enumerate(((1550, 1690, 560), (1190, 740, 430), (760, 1120, 860))):
                h_ = clamp(g * 3 - j)
                if h_ > .1:
                    huong(p, (a, y0), (go(a, b, h_), y0), (AMBER, BLUE, AMBER)[j], 18)
            if g > .75:
                giay_a(p, 900, 700, 1.0, 4, WHITE, True)
        if 4.35 < q < 9 and not (7.05 < q < 8):
            dong_ho(p, 960, 620 if 5 <= q < 6 else 440, 110, clamp((q - 4.35) / 4.4))
        f = A(p, .35, .5)
        if last:
            f = 1
            if q > 15.55:
                f = 1 - A(p, 15.6, .35)
            for i in range(3):  # Tiếng cười.
                g = (p.t * .7 + i / 3) % 1
                if q < 15.6:
                    p.line([(XC - 190 - 40 * g, 330 + i * 60), (XC - 240 - 40 * g, 315 + i * 60)], AMBER, 12)
        man_keo(p, f)
        if q < .75:
            g = A(p, .1, .2)
            ai(p, "ban", 960, 520 + 700 * A(p, .5, .2), 1.4, 1, 0)
            ai(p, "khoa", 420, 620 + 700 * A(p, .5, .2), 1.1, -1, 1)
    elif k == 1:
        dem(p, moon=(1680, 290))
        ai(p, "ban", 620, 470, 1.45, -1, 1)
        p.box(120, 890, 1680, 56, WOOD, 12, INK, 6)
        f = A(p, 9.35, .3)
        lap(p, 1180, 760, 1.25)
        the(p, go(1180, 640, f), go(740, 750, f), 1.5)
        hai_tay(p, "ban", 620, 470, 1.45, (go(420, 540, f), go(840, 800, f)), (go(900, 740, f), go(840, 800, f)))
        mo_hoi(p, 620, 470, 1.45)
    elif k == 2:  # Trao một đơn, đợi giấy hẹn, rồi mới đơn kế.
        r = clamp((q - 10.1) / .85)
        c = [(420, 560), (960, 560), (1500, 560)]
        for i in range(2):
            huong(p, (c[i][0] + 170, 560), (c[i + 1][0] - 170, 560), INK if r > (i + 1) * .3 else XAM, 14)
        the(p, *c[0], 1.7)
        p.text(420, 740, "send", 88, BLUE)
        if r > .3:
            hen(p, *c[1], 1.2, "ok" if r > .62 else None)
        if r > .62:
            the(p, *c[2], 1.7, color=mix(AMBER, WHITE, .5))
        a = [(1500, 700), (1500, 900), (420, 900), (420, 800)]
        if q > 10.9:
            p.line(a[:3], INK, 14)
            huong(p, a[2], a[3], INK, 14)
        if q >= 11:  # Kiểm đi kiểm lại từng tờ.
            g = (q - 11.05) * 2 % 1
            lens(p, go(420, 1500, abs(1 - 2 * g)), 530, 110)
    elif k == 3:  # Trong tay không bao giờ quá một đơn.
        thu(p, 960, 380, 1.75, 1, -1 if q > 12.6 else 0, tays=((700, 760), (1220, 760)), look=0)
        the(p, 700, 700, 1.7)
        g = p.t % 1.6 / 1.6
        ghost(p, 1220, 690, 100)
        ban_tay(p, 1220, 772, 1.5)
        p.text(330, 640, 1, 260, BLUE)
        if q > 12.55:
            hoi(p, 1600, 600, 220)
    elif k == 4:  # Hai bên cùng đợi nhau.
        app(p, 420, 560, 1.5)
        thu(p, 1480, 380, 1.45, -1, -1, stop=True)
        f, g = A(p, 13.1, .3), A(p, 13.5, .3)
        if f:
            huong(p, (1290, 420), (go(1280, 760, f), 420), AMBER, 22)
            p.text(1020, 340, "đợi", 96, RED)
        if g:
            huong(p, (750, 740), (go(760, 1280, g), 740), AMBER, 22)
            p.text(1010, 840, "đợi", 96, RED)
        dong_ho_cat(p, 1020, 580, 1.15, (p.t * .25) % 1)
    elif k == 5:  # Thêm vào từng đơn, hai trăm lần.
        n = 200 * clamp((q - 14.1) / .75)
        for i in range(200):
            x, y = 190 + i % 20 * 81, 236 + i // 20 * 66
            on = i < n
            p.disc(x, y, 27, WHITE if on else mix(PAPER, INK, .07), INK if on else FADE, 4)
            if on:
                p.d.pieslice([v * S for v in (x - 22, y - 22, x + 22, y + 22)], -90, 150, RED)
        p.text(960, 955, f"× {int(n)}", 130, RED)


def scene_three_trips(p, v, u, L):
    q = p.q
    k = p.stage(2, 3, 4, 6, 7, 8, 9, 10, 13, 14, 16, 17)
    if k == 0:
        f = A(p, .15, .4)
        back = A(p, 1.2, .3)
        ai(p, "chi", 420, 450, 1.4, 1, 1)
        ai(p, "khoa", 1500, 450, 1.4, 0 if q < 1 else -1, -1 if q < 1.5 else 0)
        p.box(60, 900, 1800, 56, WOOD, 14, INK, 6)
        x = go(560, 940, f)
        xap_giay(p, x, 630, 1.6, 11)
        tay_toi(p, "chi", 420, 450, x - 80, 780, 1.4)
        tay_toi(p, "khoa", 1500, 450, go(1140, 1330, back), go(760, 640, back), 1.4, -1)
        if q > 1.45:
            hen(p, 1730, 760, .9, None, False)
            hoi(p, 1730, 540, 130)
    elif k == 1:  # Chỗ đợi dồn từ giữa các đơn xuống cuối.
        f = A(p, 2.3, .45)
        for i in range(5):
            a, b = 250 + i * 340, 250 + i * 190
            the(p, go(a, b, f), 440, 1.15)
            c, d = 420 + i * 340, 1450
            dong_ho_cat(p, go(c, d, f), 440, 1 + .9 * f if i == 4 else 1, (p.t * .3) % 1)
        ai(p, "ban", 960, 720, 1.0, 1, 0)
    elif k == 2:
        n = 200 * clamp((q - 3.08) / .5)
        for i in range(200):
            x, y = 150 + i % 20 * 63, 250 + i // 20 * 74
            on = i < n
            p.box(x - 23, y - 29, 46, 58, HEN if on else mix(PAPER, INK, .05), 5, INK if on else None, 3)
            if on:
                p.disc(x, y + 6, 12, None, mix(FADE, INK, .3), 3)
        g = A(p, 3.62, .2)
        ai(p, "ban", 1640, go(1250, 430, g), 1.2, 0, -1)
        if q > 3.7:
            dong_ho_cat(p, 1640, 870, 1.0, clamp((q - 3.7) * 1.6))
        else:
            p.text(1640, 520, int(n), 170, BLUE)
            p.text(1640, 660, "send", 90, BLUE)
    elif k == 3:
        khay(p)
        ms = clamp((q - 5.12) / .3)
        for i, (run, y) in enumerate(((L.cham, 420), (L.luot, 760))):
            p.box(380, y - 56, 900, 112, WHITE, 56, INK, 6)
            if i == 0:
                t = run.took * clamp((q - 5.05) / .85)
                g = run.gone(t) / 200 if q >= 5 else 0
            else:
                t = 100 * ms
                g = run.cum[run.gone(t)] / 200 if q >= 5.12 else 0
            if g:
                p.box(380, y - 56, max(112, 900 * g), 112, FADE if i == 0 else BLUE, 56, INK, 6)
            if q >= 5:
                p.text(1540, y - 4, "10 giây" if i == 0 and q > 5.9 else f"{t / 1000:.0f} giây" if i == 0 else "< 0,1 giây", 84, INK if i == 0 else BLUE)
        num(p, 235, 740 if q < 5 else 760, 72, MAC, word=q < 5, size=56)
        if q < 5:
            f = A(p, 4.2, .4)
            for i in range(9):
                x = go(1900 + i * 70, 470 + i * 90, f)
                if x < 1780:
                    the_nho(p, x, 760, 1.1)
    elif k == 4:  # Ba túi 74, 74, 52: hồi âm về tới quán thì giấy hẹn của túi đó mới đổi màu.
        khay(p)
        nha_go(p, 220, 470, 1.05)
        kafka_go(p, 1690, 470, 1.05)
        d = 0
        for i, n in enumerate(L.luot.orders):
            y = 348 + i * 122
            ray(p, 350, 1570, y + 10, 26)
            r = (q - 6.1 - i * .11) / .28
            if 0 < r <= 1:
                xe(p, go(430, 1480, r), y, .92, 1, n, n / 74)
            elif 1 < r < 2:
                xe(p, go(1480, 430, r - 1), y, .92, -1)
            elif r >= 2:
                d += n
        p.text(960, 945, "3 chuyến", 110, BLUE if d == 200 else INK)
        for i in range(200):
            x, y = 200 + i % 50 * 31, 692 + i // 50 * 46
            p.box(x - 12, y - 17, 24, 34, BLUE if i < d else HEN, 4, INK, 2)
    elif k == 5:  # Các đơn cùng một quyển vào chung một túi.
        f = clamp((q - 7.12) / .55)
        g = A(p, 7.72, .22)
        so_(p, 300, 520, TIM, 1.7)
        thu(p, 1480, 400, 1.35, -1, 1, tays=((go(1180, 1200, g), go(620, 560, g)), (1600, 660)))
        n = int(f * 9.99)
        bao(p, 1010, 730 - 60 * g, 1.5, n, 9, TIM, cols=3, mo=g < 1)
        for i in range(9):
            r = clamp(f * 9.99 - i + 1)
            if 0 < r < 1:
                the(p, go(420, 1010, r), go(520, 540, r) - 150 * math.sin(math.pi * r), .85)
    elif k == 6:  # Tới cùng lúc thì chung túi, tới lẻ thì đi lẻ.
        r = clamp((q - 8.1) / .7)
        bao(p, 560, 810, 1.35, 12 if r > .7 else 0, 12, mo=True)
        if r <= .7:
            for i in range(12):
                g = clamp(r / .7)
                the_nho(p, 380 + i % 4 * 120, go(240 + i // 4 * 80, 640, g * g), 1.5)
        c = (q - 8.1) * 3.2 % 1
        bao(p, 1380, 810, 1.35, 1 if c > .5 else 0, 1, cols=1)
        if c < .5:
            the_nho(p, 1380, go(230, 640, (c * 2) ** 2), 1.5)
        p.line([(970, 260), (970, 960)], FADE, 8)
    elif k == 7:
        nho_lai(p, clamp((q - 9.42) / .5))
    elif k == 8:
        if q < 11:
            f = A(p, 10.15, .5)
            ai(p, "ban", 400, 450, 1.35, 1, 1)
            may(p, 1230, 560, 860, 0, so=False)
            p.box(60, 900, 1800, 56, WOOD, 14, INK, 6)
            p.box(560, 880, 240, 24, NIGHT, 10, INK, 4)
            for i in (-1, 1):
                tay_toi(p, "ban", 400, 450, 660 + i * 60, 860 + 12 * math.sin(p.t * 14 + i), 1.35, i) if i > 0 else ban_tay(p, 600, 862 + 12 * math.sin(p.t * 14), 1.35)
            for i in range(5):  # Các đơn rời dồn lại thành một xấp.
                the(p, go(860 + i * 185, 1230 + i * 12, f), go(400, 400 + i * 10, f), .9)
        else:
            f = A(p, 11.42, .1)
            may(p, 1230, 560, 900, 200 * f, color=BLUE)
            ai(p, "chi", 400, 480, 1.45, 1 if q > 11.6 else 0, 1)
            p.box(60, 900, 1800, 56, WOOD, 14, INK, 6)
            if q < 11.5:
                g = A(p, 11.15, .2)
                tay_toi(p, "chi", 400, 480, 720, go(790, 860, g), 1.45)
            else:
                chong_cam(p, 400, 480, 1.45, .42 + .06 * math.sin(p.t * 3))
    elif k == 9:  # Con số vẫn nằm trong máy.
        f = A(p, 13.1, .25)
        p.box(1010, 220, 780, 760, NIGHT, 40, INK, 8)
        p.box(1050, 260, 700, 680, WHITE, 24)
        num(p, 1400, 530, 170, MOT, "0,1 giây")
        dung(p, "chi", 440, go(620, 440, f), 1.3, 0, 1)
        g = A(p, 13.5, .25)
        if g:
            tay_toi(p, "chi", 440, go(620, 440, f), go(620, 960, g), 600, 1.3)
    elif k == 10:
        g = A(p, 15.12, .3)
        num(p, 1420, 480, 170, MOT, None, q < 15)
        if q > 15:
            ai(p, "chi", 330, 520, 1.1, 0, 1)
        x = go(720, 1330, g)
        ai(p, "khoa", x, 440, 1.75, 1 if q > 15 else -1, -1 if q > 15 else 1)
        if q < 15:
            mo_hoi(p, x, 440, 1.75)
            for i in range(3):
                a = -2.3 + i * .75
                p.line([(x + 210 * math.cos(a), 440 + 210 * math.sin(a)), (x + 270 * math.cos(a), 440 + 270 * math.sin(a))], RED, 14)
        else:  # Giơ tay cản.
            tay_toi(p, "khoa", x, 440, 960, go(900, 520, g), 1.75, -1)
    elif k == 11:  # Mỗi người một cái điện thoại, ai bấm lúc nào kệ ai.
        for i in range(5):
            x = 250 + i * 355
            ai(p, (0, 1, 2, 3, 4)[i], x, 380, 1.15, 1, 0)
            on = clamp((q - 16.1 - (0, .32, .1, .5, .22)[i]) / .1)
            dt(p, x + 40, 740, .82, "xoay" if on else "gio")
            g = clamp((q - 16.1 - (0, .32, .1, .5, .22)[i]) / .3)
            if 0 < g < 1:
                the_nho(p, x + 40, go(560, 230, g), 1.4)
    else:
        f = clamp((q - 17.1) / .8)
        for i in range(4):
            ai(p, i, 1130 + i * 210, 380, .95, 0, -1)
        p.box(1010, 610, 820, 50, WOOD, 12, INK, 6)
        x = go(300, 640, f)
        dung(p, "khoa", x, 430, 1.2, 1, 1, step=p.t if f < 1 else 0)
        num(p, x + 110, 730, 110, MOT, word=False)
        hai_tay(p, "khoa", x, 430, 1.2, (x + 20, 790), (x + 200, 790))
        hoi(p, 890, 380, 190)


def scene_nobody_else_came(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 4, 5, 6, 7, 11, 13, 14, 15, 16)
    if k == 0:  # Chị Thu ra khỏi bệnh viện lúc khuya, đặt một tô cho con.
        dem(p)
        c = mix(NIGHT, WHITE, .3)
        p.box(110, 300, 640, 700, c, 8, INK, 6)
        for i in range(9):
            p.box(170 + i % 3 * 190, 470 + i // 3 * 170, 120, 100, mix(AMBER, WHITE, .3) if i in (1, 5) else NIGHT, 6, INK, 4)
        p.box(370, 326, 120, 120, WHITE, 14, INK, 5)
        p.box(415, 344, 30, 84, RED, 3)
        p.box(388, 371, 84, 30, RED, 3)
        x = go(720, 1130, A(p, .1, .4))
        ai(p, "me", x, 520, 1.45, 0, 1)
        f = A(p, .55, .2)
        if f:
            dt(p, 1440, 640 + 300 * (1 - f), 1.0, "gio" if q < .85 else "xoay")
            tay_toi(p, "me", x, 520, 1330, 720 + 300 * (1 - f), 1.45)
    elif k == 1:
        khay(p)
        n = 20 * clamp((q - 1.1) / .8)
        p.line([(150, 800), (1770, 800)], INK, 9)
        for i in range(20):
            x = 190 + i * 81
            if i < n:
                f = clamp((n - i) * 1.5)
                tot(p, x, 660 - 180 * (1 - f), 1.0, look=0)
                p.disc(x, 800, 15, AMBER, INK, 4)
        a = 1.5 * math.pi + (n % 4) * math.pi / 2
        bam_gio(p, 960, 400, 120, (n % 4) / 4)
    elif k == 2:  # Hai lượt thật: mỗi chấm một chuyến, vệt chờ dài ra mà vẫn chưa chạm chấm kế.
        khay(p)
        for i, (run, y, a, c) in enumerate(((L.vang, 420, 2.1, BLUE), (L.vang100, 790, 3.1, RED))):
            num(p, 200, y - 10, 66, (MAC, MOT)[i], word=False)
            n = run.n * clamp((q - a) / .55)
            if n <= 0:
                continue
            w = 76
            p.line([(320, y), (320 + 20 * w, y)], FADE, 6)
            for j in range(int(n)):
                x = 320 + j * w
                p.box(x, y - 34, max(14, w * run.waits[j] / 250), 68, mix(c, WHITE, .35), 8)
                p.disc(x, y, 18, c, INK, 4)
            if n >= run.n:
                p.text(960, y + 110, "20 chuyến", 88, INK)
    elif k == 3:  # Nhìn gần ba người khách liền nhau: vệt chờ dài gần gấp ba, vẫn chưa tới người kế.
        khay(p)
        f = clamp((q - 4.12) / .5)
        for run, y, c, m in ((L.vang, 500, BLUE, MAC), (L.vang100, 890, RED, MOT)):
            num(p, 200, y - 30, 76, m, word=False)
            p.line([(330, y), (1780, y)], FADE, 8)
            for j in range(3):
                x = 400 + j * 470
                w = 470 * run.waits[j + 4] / 250 * f
                if w > 20:
                    p.box(x, y - 38, w, 76, mix(c, WHITE, .35), 12, INK, 5)
                p.disc(x, y, 30, c, INK, 5)
                tot(p, x, y - 180, 1.2, look=0, mood=1 if y == 500 else -1)
    elif k in (4, 5, 6):  # Cửa quán lúc khuya.
        dem(p, moon=(1690, 290))
        if k == 4:
            p.box(620, 860, 1240, 130, mix(TOI, INK, .4), 0)
            for i in range(3):
                nha_ngu(p, 960 + i * 340, 750, .85, False)
            cua_quan(p, 470, 980, 720, 520)
            ong_tho(p, 450, 420, 1.38, 1, 1, look=1)
        elif k == 5:  # Nhìn gần: đúng một đơn hủ tiếu.
            f = A(p, 6.1, .3)
            s = 2.0 + 1.0 * f
            for i in (-1, 1):
                p.line([(960 + i * 420, 950), (960 + i * 150 * s / 1.6, 720)], INK, 150)
                p.line([(960 + i * 420, 950), (960 + i * 150 * s / 1.6, 720)], VANG, 122)
            the(p, 960, 610, s * 1.15)
            for i in (-1, 1):
                ban_tay(p, 960 + i * 82 * s * 1.05, 720, 2.6)
        else:
            t9 = A(p, 9.35, .55)
            for i in range(4):
                nha_ngu(p, 700 + i * 320, 620, .72, True, i)
            p.box(560, 720, 1300, 250, mix(TOI, INK, .4), 0)
            for i in range(5):
                p.box(620 + i * 260, 838, 130, 14, mix(AMBER, TOI, .35), 4)
            cua_quan(p, 330, 980, 700, 420)
            if q < 9.35:
                lk = 1 if q < 8.2 else (1 if math.sin(p.t * 1.7) > 0 else -1)
                ong_tho(p, 320, 440, 1.3, 1, 1, look=lk, mood=-1 if q > 8.4 else 0)
            elif t9 < 1:
                ong_tho(p, go(320, 2150, t9), 440, 1.3, 1, 1, run=True)
            if q >= 7 and q < 8:  # Cái lá khô lăn qua đường.
                x = go(1900, 700, clamp((q - 7.1) / .85))
                y = 900 - 40 * abs(math.sin(p.t * 4))
                a = p.t * 6
                p.poly([(x + 34 * math.cos(a), y + 34 * math.sin(a)), (x + 15 * math.cos(a + 1.5), y + 15 * math.sin(a + 1.5)), (x - 34 * math.cos(a), y - 34 * math.sin(a)), (x - 15 * math.cos(a + 1.5), y - 15 * math.sin(a + 1.5))], "#A66A3A")
            if 8 <= q < 9.35:
                dong_ho(p, 960, 380, 120, clamp((q - 8.1) / 1.15))
            if q > 10.1:
                ai(p, 1, go(2100, 830, A(p, 10.15, .5)), 560, 1.2, -1 if q > 10.7 else 0, -1)
    elif k == 7:  # Đơn nào cũng đi một mình.
        ai(p, "khoa", 330, 480 + (12 * math.sin(p.t * 5) if q < 11.6 else 0), 1.35, 1, 1)
        f = clamp((q - 11.1) / .8)
        if q < 12:
            for i in range(4):
                g = clamp(f * 4 - i)
                if g:
                    x = 760 + i * 300
                    bao(p, x, 660 + 200 * (1 - g), .9, 1, 1, cols=1)
        else:  # Quanh mỗi người chỉ là chỗ trống.
            ai(p, 0, 1230, 520, 1.25, 0, 0)
            for i, (a, b) in enumerate(((800, 420), (800, 800), (1660, 420), (1660, 800))):
                if q > 12.15 + i * .15:
                    ghost(p, a, b, 92)
    elif k == 8:  # Có người tới kịp thì nán mới đáng.
        r = clamp((q - 13.1) / .8)
        cua_quan(p, 520, 980, 720, 480)
        dong_ho(p, 1600, 340, 120, min(1, r * 1.25))
        n = 1 + (r > .55)
        ong_tho(p, 500, 420, 1.38, 1, n, mood=1 if n == 2 else 0)
        x = go(1950, 1010, clamp(r / .55))
        ai(p, 3, x, 520, 1.25, 1, -1)
        if r <= .55:
            the_nho(p, x - 170, 700, 2.0)
        if n == 2:
            keu(p, 640, 620, 170, AMBER, 9)
    elif k == 9:
        so_tay(p, 1130, 610, 1.22, clamp((q - 14.15) / .7))
        n = clamp((q - 14.15) / .7)
        if n < 1:
            line = 0 if n < .17 else 1 if n < .67 else 2
            but(p, go(900, 1330, (n * 3) % 1), 440 + line * 158, 1.2)
        ai(p, "khoa", 380, 480, 1.3, 0, 1)
    elif k == 10:  # Con số vẫn nằm trên máy quán.
        f = 1 + .05 * math.sin(p.t * 4)
        p.box(1080, 220, 700, 770, NIGHT, 40, INK, 8)
        p.box(1120, 260, 620, 690, WHITE, 24)
        num(p, 1430, 530, 160 * f, MOT, "0,1 giây")
        g = A(p, 15.2, .4)
        dung(p, "khoa", go(330, 720, g), 440, 1.3, 0, 1, step=p.t if 0 < g < 1 else 0)
    else:
        g = A(p, 16.25, .5)
        if q < 17:
            p.box(1380, 260, 420, 470, NIGHT, 30, INK, 7)
            p.box(1406, 286, 368, 418, WHITE, 16)
            num(p, 1590, 460, 100, MOT, word=False)
            dung(p, "khoa", go(1010, 520, g), 440, 1.3, 1, -1 if g else 0, step=p.t if 0 < g < 1 else 0)
            if g < 1:
                tay_toi(p, "khoa", go(1010, 520, g), 440, go(1010, 520, g) + 230, 400, 1.3)
            p.disc(210, go(1200, 420, min(1, g * 1.1)), 110, AMBER)  # Giờ trưa đang gọi.
            for i in range(10 if g > .9 else 0):
                a = i * math.pi / 5 + p.t * .2
                p.line([(210 + 135 * math.cos(a), 420 + 135 * math.sin(a)), (210 + 170 * math.cos(a), 420 + 170 * math.sin(a))], AMBER, 12)
        else:
            f = clamp((q - 17.15) / .6)
            so_tay(p, 960, 610, 1.25, 1, f, f > .02 and f >= .5) if f < 1 else so_tay(p, 960, 610, 1.25, 1, 0, True)
            hai_tay(p, "khoa", 330, 470, 1.25, None, (go(700, 720, f), go(880, 360, f)))
            ai(p, "khoa", 330, 470, 1.25, 1, 1)


def quay_mo(p, x, y, s, f):
    """Quầy với cửa cuốn: f = 0 đang đóng, 1 đã mở hẳn."""
    w, h = 480 * s, 480 * s
    p.box(x - w / 2 + 9, y - h / 2 + 12, w, h, bong_do(p), 14)
    p.box(x - w / 2, y - h / 2, w, h, mix(AMBER, WHITE, .55), 14, INK, 6)
    d = (h - 70 * s) * (1 - f)
    if d > 20:
        p.box(x - w / 2 + 14, y - h / 2 + 60 * s, w - 28, d, FADE, 4, INK, 5)
        for i in range(1, int(d / 44) + 1):
            if i * 44 < d - 6:
                p.line([(x - w / 2 + 22, y - h / 2 + 60 * s + i * 44), (x + w / 2 - 22, y - h / 2 + 60 * s + i * 44)], mix(FADE, INK, .3), 4)
    p.box(x - w / 2 - 14, y - h / 2 - 6, w + 28, 70 * s, APP, 10, INK, 6)


def scene_order_flips_result(p, v, u, L):
    q = p.q
    k = p.stage(1, 3, 5, 6, 8, 9, 10, 11, 12, 13)
    lam = {0: BLUE, 10: AMBER}
    ten = {0: "đi liền", 10: "nán"}
    if k == 0:
        dem(p, moon=(960, 290))
        cua_quan(p, 480, 960, 640, 440)
        cua_quan(p, 1440, 960, 640, 440)
        r = clamp((q - .45) * 2 % 1.2)
        ong_tho(p, go(480, 850, r), 440, 1.2, 1, 1, run=0 < r < 1) if r < 1 else None
        ong_tho(p, 1430, 440, 1.2, 1, 1, look=math.sin(p.t * 2))
        dong_ho(p, 1760, 620, 76, (p.t * .3) % 1)
    elif k == 1:  # Số thật của lượt: bên đi liền vừa mở ứng dụng, bên nán đã chạy quen.
        khay(p)
        for i, (m, run) in enumerate(((0, L.mo[0, 1, 1]), (10, L.mo[10, 1, 2]))):
            x = 520 + i * 880
            f = clamp((q - 1.1 - .06 * i) / .8)
            n = int(10 * f)
            for j in range(10):
                tot(p, x + (j - 4.5) * 66, 780, .72, look=0, mood=1 if j < n else 0, color=GOT if j >= n else mix(GOT, WHITE, .4))
            bam_gio(p, x, 480, 150 if q < 2 else 130, run.mean / 100 * f)
            p.text(x, 950, ten[m] if m == 0 else "nán 0,01 giây", 88, mix(lam[m], INK, .2))
            if m:
                num(p, x + 340, 480, 56, TRAM, word=False)
        if q > 2.1:
            f = A(p, 2.15, .25)
            x = 1400
            p.poly([(x + dx * 1.2, go(120, 285, f) + dy) for dx, dy in ((-90, 40), (-90, -30), (-45, 6), (0, -44), (45, 6), (90, -30), (90, 40))], AMBER) if f > .3 else None
    elif k == 2:
        f = A(p, 4.1, .3)
        ai(p, "khoa", 480, 480, 1.5, -1 if q > 4 else 0, 1)
        p.box(860, 230, 800, 730, WHITE, 8, INK, 6)
        for i, (m, run) in enumerate(((0, L.mo[0, 1, 1]), (10, L.mo[10, 1, 2]))):
            y = 430 + i * 330
            p.text(920, y, ten[m], 92, mix(lam[m], INK, .2), "lm")
            bam_gio(p, 1350, y + 10, 92, run.mean / 100 * clamp((q - 3.05) * 3))
            if m:  # Bên bị bắt nán lại đội vương miện.
                p.poly([(1035 + dx, y - 116 + dy) for dx, dy in ((-80, 36), (-80, -26), (-40, 6), (0, -40), (40, 6), (80, -26), (80, 36))], AMBER)
        if q > 3.5:
            hoi(p, 1565, 760 if q < 4 else 430, 170)
        a = -1 if math.sin(p.t * 3) > 0 else 1
        tay_toi(p, "khoa", 480, 480, 480 + 130 + 10 * a, 380, 1.5)  # Gãi đầu.
    elif k == 3:  # Một bên cửa cuốn mới kéo lên, một bên đã chạy một hồi.
        f = clamp((q - 5.25) / .5)
        quay_mo(p, 500, 600, 1.35, f)
        quay_mo(p, 1420, 600, 1.35, 1)
        if f > .5:
            thu(p, 500, 500, .95, 1, -1, look=0)
        r = p.t * .5 % 1
        thu(p, 1420 + 130 * math.sin(p.t * 1.8), 500, .95, 1 if math.cos(p.t * 1.8) > 0 else -1, 1, run=True)
        if f > .9:
            p.text(500, 985, "vừa mở", 90, RED)
    elif k == 4:  # Đổi chỗ, kết quả lật.
        khay(p)
        f = A(p, 6.2, .5)
        done = q > 7.1
        for i, (m, first, second) in enumerate(((0, L.mo[0, 1, 1], L.mo[0, 1, 2]), (10, L.mo[10, 1, 2], L.mo[10, 1, 1]))):
            x = go(520 + 880 * i, 1400 - 880 * i, f)
            y = 700 - i * 230 * math.sin(math.pi * f)
            g = A(p, 7.12, .5)
            run = second if done else first
            h = run.mean * 4.6 * (g if done else 1 - .85 * f)
            p.box(x - 130, y - h + 120, 260, max(30, h), lam[m], 14, INK, 6)
            p.text(x, y + 200, ten[m], 88, INK)
            if done and g == 1 and m == 0:
                yy = y - h + 40
                p.poly([(x + dx * 1.1, yy + dy) for dx, dy in ((-90, 40), (-90, -30), (-45, 6), (0, -44), (45, 6), (90, -30), (90, 40))], AMBER)
    elif k == 5:  # Sáu lần mở cửa thật: bên có cờ đỏ là bên vừa mở.
        khay(p)
        n = 6 * clamp((q - 8.1) / .75)
        for i in range(6):
            r, side = i % 3 + 1, i // 3
            new, old = (L.mo[0, r, 1], L.mo[10, r, 2]) if side == 0 else (L.mo[10, r, 1], L.mo[0, r, 2])
            y, x0 = 330 + (i % 3) * 240, 130 + side * 850
            if i >= n:
                continue
            f = clamp(n - i)
            for j, run in enumerate((new, old)):
                X = x0 + 90 + (180 - run.mean) * 4.7 * f
                yy = y + j * 106 - 40
                p.line([(x0, yy + 46), (x0 + 790, yy + 46)], mix(NEN, INK, .25), 5)
                xe(p, X, yy + 40, .84, 1, None, 0)
                if j == 0:  # Cờ đỏ: vừa mở cửa.
                    p.line([(X - 60, yy + 16), (X - 60, yy - 50)], INK, 6)
                    p.poly([(X - 60, yy - 50), (X - 118, yy - 34), (X - 60, yy - 16)], RED)
                    if r == 1 and f == 1:
                        p.text(X - 134, yy - 20, "vừa mở", 66, RED, "rm")
    elif k == 6:  # Mới mở cửa còn phải hỏi đường.
        f = clamp((q - 9.1) / .8)
        may_chu(p, 1560, 560, 1.05, 1 if f > .7 else 0)
        x = go(420, 1130, clamp((f - .45) / .3))
        thu(p, x, 420, 1.35, 1, 0 if f < .7 else 1, run=.45 < f < .75, look=math.sin(p.t * 3) if f < .45 else 1,
            tays=((x - 100, 690), (1330, 650)) if f > .78 else ((x - 40, 640), (x + 170, 640)) if f < .45 else None)
        if f < .45:  # Tấm bản đồ.
            p.box(x - 60, 570, 260, 180, "#E9E2B8", 6, INK, 6)
            p.line([(x - 30, 720), (x + 30, 650), (x + 90, 690), (x + 160, 600)], RED, 9)
            for i in (-1, 1):
                ban_tay(p, x + 70 + i * 130, 670, 1.2)
            hoi(p, x + 330, 380, 190)
        elif f > .78:
            p.box(1330 - 6, 626, 60, 46, SKIN, 20, INK, 5)
    elif k == 7:  # Người đầu lãnh gần hết.
        khay(p)
        w = L.mo[0, 1, 1].waits
        g = clamp((q - 10.1) / .4)
        f = A(p, 10.55, .35)
        y0, ph = 900, 3.1
        rest = sum(w[2:]) / 8
        for i, x in enumerate(w):
            a = 330 + i * 140
            h = x * ph * (1 if i else g)
            if h > 6:
                p.box(a - 42, y0 - h, 84, h, RED if i == 0 else BLUE, 10, INK, 5)
            tot(p, a, y0 - h - 118 * .62, .62, look=0, mood=-1 if i == 0 else 0, color=GOT)
        m = go(rest, sum(w) / 10, f) * ph
        p.line([(180, y0 - m), (1740, y0 - m)], INK, 12)
        huong(p, (1660, y0 - rest * ph + 20), (1660, y0 - m - 84 * f), INK, 14) if f > .3 else None
        if g > .9:
            p.text(420, 330, "chừng 0,2 giây", 90, RED, "lm")
    elif k == 8:  # Tưởng đo cái núm, hóa ra đo cái cửa.
        f = A(p, 11.35, .3)
        num(p, 1440, go(480, 330, f), go(150, 80, f), TRAM, word=False, dim=f > .5)
        quay_mo(p, go(1440, 1330, f), go(1300, 700, f), 1.25, .5 + .5 * f)
        x = go(1200, 1090, f)
        ai(p, "khoa", 380, 470, 1.5, -1, 1)
        bam_gio(p, 850, go(480, 660, f), 150, (p.t * .12) % 1)
        tay_toi(p, "khoa", 380, 470, 690, go(520, 690, f), 1.5)
    elif k == 9:  # Cả hai đã chạy quen: chênh đúng khoảng bị bắt nán.
        khay(p)
        a, b = L.mo[0, 1, 2], L.mo[10, 1, 2]
        f = clamp((q - 12.15) / .5)
        W = 21
        for i, (m, run) in enumerate(((0, a), (10, b))):
            y = 430 + i * 320
            p.text(170, y - 120, ten[m], 88, INK, "lm")
            p.box(170, y - 50, max(110, run.mean * W * f), 110, lam[m], 16, INK, 6)
            if f:
                tot(p, 170 + run.mean * W * f + 80, y - 40, .95, look=0, mood=1 if i == 0 else 0)
        if q > 12.7:
            x0, x1 = 170 + a.mean * W, 170 + b.mean * W
            for x in (x0, x1):
                p.line([(x, 510), (x, 690)], RED, 8)
            p.box(x0, 565, x1 - x0, 70, mix(RED, WHITE, .3), 6, INK, 4)
            num(p, 1600, 600, 90, TRAM, word=False)
    else:
        n = clamp((q - 13.15) / .65)
        p.box(960 - 70, 170 + 10, 140, 70, FADE, 12, INK, 6)
        p.disc(960, 625, 392, NIGHT, INK, 8)
        p.disc(960, 625, 356, mix(FADE, WHITE, .55), INK, 6)
        words = "khách đầu tiên là khách lạ".split()[:math.ceil(n * 6)]
        for i in range(3):
            line = " ".join(words[i * 2:i * 2 + 2])
            if line:
                p.text(960, 500 + i * 125, line, 104, MUC)
        if 0 < n < 1:
            but(p, 1000 + 60 * math.sin(p.t * 9), 520 + int(n * 3) * 125, 1.3)
        if q > 14:
            ai(p, "khoa", 270, 520, 1.3, 1, 1)
            x = 760 + 90 * math.sin(p.t * 5)
            tay_toi(p, "khoa", 270, 520, 640, 700 + 40 * math.sin(p.t * 5), 1.3)
            for i in range(3):
                g = (p.t * .6 + i / 3) % 1
                r = 26 * math.sin(math.pi * g)
                a, b = 1190 + i * 34, 400 + i * 80
                p.line([(a - r, b), (a + r, b)], AMBER, 10)
                p.line([(a, b - r), (a, b + r)], AMBER, 10)


def duong_nam(p, L, run, t, road, y0=372, dy=116, x0=640, x1=1500, s=.88, hot=False, day_=39):
    """Năm chỗ trên đường, phát lại đúng mốc rời quầy của từng chuyến. t là mili giây."""
    for j in range(5):
        y = y0 + j * dy
        ray(p, x0 - 60, x1 + 60, y + 8, 24)
        if hot:
            p.box(x0 - 74, y - 86, x1 - x0 + 148, 112, None, 24, AMBER, 7)
    busy = 0
    free = [-1e9] * 5
    for i in range(run.n):
        if run.at[i] > t:
            break
        b = run.back(i, road)
        j = min(range(5), key=lambda c: free[c])
        free[j] = b
        if t < b:
            busy += 1
            r = (t - run.at[i]) / max(1e-6, b - run.at[i])
            out = r < .5
            x = go(x0, x1, r * 2 if out else 2 - 2 * r)
            n = run.orders[i]
            xe(p, x, y0 + j * dy, s, 1 if out else -1, n if out else None, clamp(n / day_) if out else 0)
    return busy


def scene_five_on_the_bridge(p, v, u, L):
    q, D = p.q, L.dong0
    k = p.stage(1, 2, 4, 6, 7, 12, 14, 17, 18, 20)
    road = D.waits[0] - D.at[0]
    if k == 0:
        p.disc(960, 300, 84, AMBER, INK, 5)
        for i in range(12):
            a = i * math.pi / 6 + p.t * .3
            p.line([(960 + 104 * math.cos(a), 300 + 104 * math.sin(a)), (960 + 140 * math.cos(a), 300 + 140 * math.sin(a))], AMBER, 10)
        dam(p, 110, 510, 11, 3, 165, 175, .8, 1, clamp((q - .02) / .75), 2)
    elif k == 1:  # Một nghìn khách trong một giây, núm vặn về không.
        khay(p)
        f = clamp((q - 1.1) / .5)
        n = int(1000 * f)
        for i in range(n):
            x, y = 170 + (i * .7548776662 % 1) * 1180, 290 + (i * .5698402910 % 1) * 660
            p.disc(x, y, 11, (GOT, "#C98F5A", "#E6C08F")[i % 3], INK, 2)
        bam_gio(p, 1600, 390, 120, f)
        g = A(p, 1.62, .25)
        num(p, 1600, 730, 116, MAC * (1 - g), size=74)
    elif k == 2:
        khay(p)
        if q < 3:
            ai(p, "khoa", 420, 530, 1.4, 1, 1)
            f = clamp((q - 2.1) / .6)
            for i in range(int(1000 * f)):
                p.box(800 + i % 40 * 24, 300 + i // 40 * 17, 18, 12, BLUE, 3)
            p.text(1280, 880, "1000 chuyến?", 110, INK)
        else:  # Các đơn tự dồn lại thành từng cụm, mỗi cụm một chuyến thật.
            f = A(p, 3.12, .45)
            cols = 22
            for t in range(D.n):
                n = D.orders[t]
                cx, cy = 200 + t % cols * 74, 330 + t // cols * 88
                r = 7 + 4.2 * math.sqrt(n)
                p.disc(cx, cy, max(2, r * f), BLUE, INK, 3)
            if f < 1:
                for i in range(0, 1000):
                    p.box(go(800 + i % 40 * 24, 200 + i * 31 % cols * 74, f), go(300 + i // 40 * 17, 330 + i % 6 * 88, f), 18, 12, mix(BLUE, NEN, f), 3)
            else:
                p.text(960, 925, "≈ 120 chuyến", 120, INK)
    elif k == 3:  # Chị ghé vô: mỗi chuyến tới tám đơn.
        f = A(p, 4.08, .3)
        cua_quan(p, 330, 1000, 730, 420)
        ai(p, "chi", go(-160, 330, f), 470, 1.35, 0, 1)
        bao(p, 1140, 760, 1.9, 8, 8, cols=4)
        if q < 5:
            if q > 4.5:
                p.text(1600, 700, 8, 330, BLUE)
        else:
            g = clamp((q - 5.05) * 1.5)
            hoi(p, 1600, 480, 260)
            dong_ho_cat(p, 1600, 780, 1.6, (p.t * .3) % 1)
    elif k == 4:  # Ba cái đầu chụm trên khay.
        f = A(p, 6.1, .35)
        ai(p, "chi", go(300, 640, f), 400, 1.35, 0, .4)
        ai(p, "khoa", go(1620, 1270, f), 400, 1.35, 0, -.4)
        khay(p, 260, 560, 1400, 470)
        ray(p, 560, 1380, 840, 26)
        nha_go(p, 440, 780, 1.05)
        kafka_go(p, 1500, 780, 1.05)
        kinh_x = 960 + 240 * math.sin(p.t * 1.2)
        lens(p, kinh_x, 800, 92)
    elif k in (5, 6, 7):
        khay(p)
        t = interp(q, (7.1, 0), (7.95, 0), (8.1, 0), (8.95, 5), (9.1, 5), (9.95, 14), (10.95, 16), (11.95, 26), (12.95, 34), (13.95, D.at[5] - .4), (14.15, D.at[5] - .2), (14.9, D.at[5] + 14),
                   (15.95, 104), (16.95, 235))
        arrived = min(1000, int(t) + 1) if q > 7.9 else 0
        gone = D.cum[D.gone(t)] if q > 7.9 else 0
        left = max(0, arrived - gone)
        if k == 6:  # Cận cái túi nằm lại ở quầy, rồi mấy người khách bước vào thêm.
            p.box(90, 890, 1740, 44, WOOD, 8, INK, 5)
            if q < 13.08:
                hop(p, 640, 672, 2.8, left / 45, left, edge=RED)
                xe(p, 1330, 888, 3.0, 1)
                for i in range(3):
                    r = (p.t * .7 + i / 3) % 1
                    the_nho(p, 640 + (i - 1) * 90, go(275, 430, r), 2.0)
            else:
                hop(p, 1480, 672, 2.8, left / 45, left, edge=RED)
                for i in range(5):
                    r = (p.t * .22 + i / 5) % 1
                    x = go(200, 1330, r)
                    tot(p, x, 690 - 26 * abs(math.sin(r * 22)), 1.65, look=1, mood=1, color=(GOT, "#C98F5A", "#E6C08F")[i % 3])
                    the_nho(p, x + 74, 770, 1.5)
            return
        kafka_go(p, 1690, 560, 1.15)
        busy = duong_nam(p, L, D, t if q > 7.9 else -1, road, hot=10.05 < q < 11 or 15.05 < q < 16 and int(p.t * 2) % 2 == 0)
        # Túi đang mở ở quầy, đầy dần lên.
        p.box(110, 840, 400, 40, WOOD, 8, INK, 5)
        hop(p, 310, 712, 1.7, left / 45, left if left else None, edge=RED if 11 < q < 14.1 else INK)
        # Người đưa thư đứng ở quầy: còn chỗ trên đường thì đi.
        if busy >= 5 or q < 8.05:
            xe(p, 520 if q > 8.05 else 560, 990, 1.0, 1, None, 0)
        # Khách bước vào liên tục.
        for i in range(6):
            if q > 7.9 or i < 3:
                r = (p.t * 1.1 + i / 6) % 1 if q > 8 else 0
                fx = go(130, 520, (i + r) / 6)
                tot(p, fx, 330 - 20 * math.sin(math.pi * r), .86, look=1, color=(GOT, "#C98F5A", "#E6C08F")[i % 3])
        for i in range(2):
            r = (p.t * 1.3 + i / 2) % 1
            if q > 8:
                the_nho(p, 310, go(470, 575, r), 1.3)
        if 9 < q < 17:
            for j in range(5):
                p.disc(850 + j * 110, 950, 36, AMBER if j < busy else WHITE, INK, 5)
    elif k == 8:  # Hai lượt đặt cạnh nhau: không nán và mặc định.
        khay(p)
        f = clamp((q - 17.1) / .6)
        for i, run in enumerate((L.dong0, L.dong5)):
            y = 440 + i * 330
            num(p, 220, y - 20, 84, 0 if i == 0 else MAC, word=False)
            for j in range(run.gone(1040 * (1 if i == 0 else f))):
                n = run.orders[j]
                x = 380 + run.at[j] / 1040 * 1370
                h = 22 + 3.2 * n
                p.box(x - 5, y + 60 - h, 10, h, (BLUE, AMBER)[i], 4)
            p.line([(370, y + 66), (1770, y + 66)], INK, 7)
        if f == 1:
            p.text(1060, 950, "hơn 100 chuyến", 92, INK)
    elif k == 9:  # Cầm con số đi khắp nơi mà chỗ nào cũng xong rồi.
        f = clamp((q - 18.6) / 1.2)
        for i in range(3):
            x = 760 + i * 400
            p.box(x - 170, 640, 340, 40, WOOD, 10, INK, 5)
            for j in (-1, 1):
                p.box(x + j * 130 - 12, 680, 24, 200, mix(WOOD, INK, .35), 4, INK, 4)
            bao(p, x, 540, .82, 8, 8, cols=4, mo=True)
        x = go(300, 1370, f)
        dung(p, "khoa", x, 470, 1.15, -1, 1, step=p.t if 0 < f < 1 else 0)
        num(p, x + 80, 760, 84, MOT, word=False)
        hai_tay(p, "khoa", x, 470, 1.15, (x + 6, 800), (x + 158, 800))
    else:
        f = A(p, 20.3, .4)
        ai(p, "khoa", 380, 490, 1.45, 0, 1)
        bao(p, 1150, 720, 1.9, 8, 8, cols=4)
        if f:
            p.line([(870, 400), (go(870, 1430, f), go(400, 960, f))], RED, 34)
        if f > .6:
            hoi(p, 1660, 560, 260)


def xep_hang(i, n=1000, cols=50, x0=370, y0=320, dx=28, dy=31):
    """Chỗ đứng thứ i trong hàng rồng rắn."""
    r = i // cols
    c = i % cols
    return x0 + (c if r % 2 == 0 else cols - 1 - c) * dx, y0 + r * dy


def scene_eight_seconds(p, v, u, L):
    q, T, D = p.q, L.tam, L.dong5
    k = p.stage(3, 7, 8, 10, 12, 13, 15, 16)
    if k == 0:
        f = A(p, 2.1, .6)
        s = go(2.5, 1.45, f)
        n = 12 if f < .2 else 8 if f < .5 else 4 if f < .85 else 1
        bao(p, 960, go(720, 640, f), s, n, n, cols=4 if n > 1 else 1, mo=True)
        if q < 1:
            g = A(p, .2, .4)
            for i in (-1, 1):
                c = 960 + i * go(760, 372, g)
                p.line([(960 + i * 850, 900), (c, 740)], INK, 92)
                p.line([(960 + i * 850, 900), (c, 740)], NGUOI["ban"], 68)
                ban_tay(p, c, 740, 2.4)
        if q > 1.15:
            if f < .1 or f > .9:
                p.text(1600 if f < .5 else 960, 560 if f < .5 else 940, "batch size", 100, BLUE)
        if f == 1:
            for i in range(4):
                a = 330 if i % 2 == 0 else 1590
                the(p, a, 460 + i // 2 * 260, 1.3)
    elif k == 1:  # Phát lại tám giây thật: chấm mờ đi là khách đã có trả lời.
        khay(p)
        t = interp(q, (3.1, 0), (3.95, 1000), (4.1, 1000), (4.95, 1600), (5.1, 1600), (5.9, 499 + T.waits[499] + 8), (6.1, 499 + T.waits[499] + 8), (6.85, 999 + T.waits[-1] + 5))
        for i in range(min(1000, int(t) + (1 if q > 3.1 else 0))):
            x, y = xep_hang(i)
            done = i + T.waits[i] <= t
            if not done:
                p.disc(x, y, 11, GOT, INK, 2)
            else:
                p.disc(x, y, 5, mix(NEN, INK, .2))
        for i in (0, 499, 999):
            if i == 0 and not 4.05 < q < 5:
                continue
            x, y = xep_hang(i)
            if i and q < (5.05 if i == 499 else 6.05):
                continue
            w = clamp((t - i) / T.waits[i]) * T.waits[i] / 1000
            col = RED if i else BLUE
            xx, yy = 205, {0: 330, 499: 390, 999: 730}[i]
            p.line([(x, y), (xx + 52, yy)], INK, 6)
            p.disc(x, y, 17, col, INK, 4)
            tot(p, xx, yy, 1.35, GOT, 0, 1 if i == 0 else -1, i == 999)
            if i:
                p.text(xx + 4, yy + 212, f"{w:.0f} giây", 74, RED)
    elif k == 2:  # Nghi máy nghẹt.
        app(p, 1250, 580, 1.75)
        ai(p, "khoa", 420, 470, 1.4, -1, 1)
        x = 1190 + 170 * math.sin(p.t * 1.5)
        lens(p, x, 560, 130)
        tay_toi(p, "khoa", 420, 470, x - 130, 590, 1.4)
        hoi(p, 1740, 420, 200)
    elif k == 3:  # Năm chuyến đi, im; năm chuyến về, năm chuyến khác đi. Đúng mốc thật.
        khay(p)
        t = interp(q, (8.08, 0), (8.3, 8), (8.85, 34), (9.05, 40), (9.4, 60), (9.95, 82))
        kafka_go(p, 1690, 560, 1.15)
        nha_go(p, 260, 590, 1.35)
        duong_nam(p, L, T, t, T.waits[0] - T.at[0], day_=1)
        im = 8.45 < q < 8.98 or 9.55 < q
        if im:
            for i in range(3):
                p.disc(1000 + i * 70, 960, 15 + 5 * math.sin(p.t * 5 - i), FADE, INK, 4)
    elif k == 4:  # Hai trăm lượt, mỗi lượt năm đơn.
        khay(p)
        n = 200 * clamp((q - 10.1) / 1.75)
        for i in range(200):
            x, y = 180 + i % 25 * 47, 300 + i // 25 * 74
            for j in range(5):
                p.box(x, y + j * 11, 36, 8, BLUE if i < n else mix(NEN, INK, .18), 3)
        p.text(760, 930, f"{int(n)} lượt", 100, INK)
        tot(p, 1570, 500, 2.4, GOT, -1, -1, True)
        p.box(1410, 800, 320, 44, WOOD, 10, INK, 5)
        if q > 11:
            dong_ho(p, 1735, 330, 78, n / 200)
    elif k == 5:  # Mặc định: người xui nhất cũng chưa kịp ngó lên.
        khay(p)
        t = clamp((q - 12.1) / .6) * 1090
        for i in range(min(1000, int(t) + 1)):
            x, y = xep_hang(i)
            if i + D.waits[i] <= t:
                p.disc(x, y, 5, mix(NEN, INK, .2))
            else:
                p.disc(x, y, 11, GOT, INK, 2)
        num(p, 215, 340, 66, MAC, word=False)
        dong_ho(p, 215, 550, 66, max(D.waits) / 12000)
        tot(p, 215, 760, 1.35, GOT, 0, 1, True)
    elif k == 6:  # Thôi gom thì hàng dài ra tới ngoài đường.
        f = clamp((q - 13.1) / .8)
        g = clamp((q - 14.1) / .7)
        cua_quan(p, 330, 960, 700, 420)
        if q < 14:
            for i in range(3):
                bao(p, 760 + i * 380, go(400, 730, clamp(f * 2 - i * .3)), 1.15, 8, 8, cols=4)
            thu(p, 330, 440, 1.2, 1, 1)
        else:
            thu(p, 330, 440, 1.2, 1, -1, look=1)
            for i in range(11):
                h = clamp(g * 13 - i)
                if h > 0:
                    x = 600 + i * 114
                    ai(p, i % 6, go(2050, x, h), 640, .82, -1, -1)
            p.line([(540, 960), (1860, 960)], INK, 8)
    elif k == 7:  # Mặc định đã gom sẵn.
        f = A(p, 15.1, .35)
        num(p, 380, 540, 170, MAC)
        thu(p, 1450, 420, 1.35, -1, 1, tays=((1200, 640), (1600, 640)))
        bao(p, 1080, 740, 1.6 * max(.2, f), int(1 + 7 * f), 8, cols=4)
    else:
        f = A(p, 16.4, .2)
        if q < 17:
            khay(p, 1240, 330, 580, 560)
            tot(p, 1530, 500, 2.2, GOT, -1, -1, True)
            num(p, 330, 600, 170, MOT)
            ai(p, "khoa", 830, 480, 1.5, 0, go(1, -1, f))
        else:
            g = A(p, 17.15, .6)
            ai(p, "khoa", 380, 500, 1.45, 1, 1)
            mat_sang(p, 380 + 14 * 1.45, 500 + 3 * math.sin(p.t * 2.2 + 3.8), 1.45)
            bao(p, 1220, 740, go(.9, 2.0, g), int(4 + 14 * g), 18, cols=4 if g < .4 else 6)


def scene_half_a_second(p, v, u, L):
    q, D = p.q, L.dong100
    k = p.stage(1, 2, 4, 6, 8, 10, 11, 12, 13, 14, 17)
    if k == 0:
        f = A(p, .15, .4)
        p.box(1080, 220, 700, 770, NIGHT, 40, INK, 8)
        p.box(1120, 260, 620, 690, WHITE, 24)
        num(p, 1430, 530, 165, MOT, "0,1 giây")
        ai(p, "khoa", 480, 470, 1.5, 1, 1)
        tay_toi(p, "khoa", 480, 470, go(760, 1250, f), go(760, 600, f), 1.5)
    elif k == 1:  # Hai lượt trưa thật: mặc định và một phần mười giây.
        khay(p)
        for i, (run, y) in enumerate(((L.dong5, 440), (D, 780))):
            t = 1100 * clamp((q - 1.1 - .1 * i) / .55)
            num(p, 220, y - 20, 84, (MAC, MOT)[i], word=False)
            p.line([(370, y + 76), (1770, y + 76)], INK, 7)
            for j in range(run.gone(t)):
                n = run.orders[j]
                x = 390 + run.at[j] / 1100 * 1360
                if i == 0:
                    h = 26 + 3 * n
                    p.box(x - 5, y + 70 - h, 10, h, BLUE, 4)
                else:
                    hop(p, x, y + 18, .7, n / 74, n)
        if q > 1.75:
            p.text(1070, 930, "14 chuyến", 96, BLUE)
    elif k == 2:  # Túi đầy trước khi hết giờ nán: kim đứng lại trước vạch đỏ, túi đi, túi mới đếm lại từ đầu.
        khay(p)
        ray(p, 100, 1820, 900, 34)
        full = D.at[0]
        t = interp(q, (2.1, 0), (2.92, 42), (3.08, 45), (3.42, full))
        moi = q > 3.84
        n = D.orders[0] if q > 3.42 else min(D.orders[0], int(t) + 1)
        xe(p, go(860, 1570, clamp((q - 3.56) / .26) ** 1.4), 884, 2.9, 1, n, n / D.orders[0])
        if moi:
            m = 1 + int(clamp((q - 3.84) / .16) * 6)
            xe(p, 860, 884, 2.9, 1, m, m / 74)
        dong_ho(p, 330, 430, 170, (.03 if moi else t / 100) * .84)
        a = 2 * math.pi * .84  # Vạch đỏ là lúc hết giờ nán.
        p.line([(330 + 120 * math.sin(a), 430 - 120 * math.cos(a)), (330 + 212 * math.sin(a), 430 - 212 * math.cos(a))], RED, 22)
        if q < 3.42 or moi:
            for i in range(5):
                g = (p.t * 1.5 + i / 5) % 1
                p.disc(go(1780, 930, g), go(280, 560, g ** 3), 24, (GOT, "#C98F5A", "#E6C08F")[i % 3], INK, 4)
        if 3.42 < q < 3.84:
            p.text(1250, 350, "đầy là đi", 130, BLUE)
    elif k == 3:
        f = A(p, 5.12, .45)
        val = "0,5 giây" if f > .95 else "0,1 giây" if q < 5.12 else None
        num(p, 1060, 500, 240, go(MOT, NUA, f), val, size=96)
        a = math.radians(150 + 240 * go(MOT, NUA, f))
        ai(p, "khoa", 360, 470, 1.45, 1, 1)
        if q < 5:  # Hứng chí đưa ngón tay lên.
            mat_sang(p, 360 + 14 * 1.45, 470 + 3 * math.sin(p.t * 2.2 + 3.6), 1.45)
            tay_toi(p, "khoa", 360, 470, 700, 560 + 20 * math.sin(p.t * 7), 1.45)
        else:
            tay_toi(p, "khoa", 360, 470, 1060 + 215 * math.cos(a), 500 + 215 * math.sin(a), 1.45)
    elif k == 4:  # Trọn một ngày trong khay: trưa và khuya.
        khay(p)
        p.box(1240, 212, 594, 798, TOI, 10)
        f = clamp((q - 6.1) / .45)
        p.disc(230, 330, 62, AMBER, INK, 5)
        p.disc(1720, 320, 58, mix(AMBER, WHITE, .55))
        p.disc(1748, 306, 48, TOI)
        for i in range(int(1000 * f)):
            x, y = 330 + (i * .7548776662 % 1) * 850, 290 + (i * .5698402910 % 1) * 640
            p.disc(x, y, 10, (GOT, "#C98F5A", "#E6C08F")[i % 3], INK, 2)
        g = clamp((q - 6.5) / .35)
        for i in range(10):
            if i < 10 * g:
                tot(p, 1310 + i % 5 * 112, 520 + i // 5 * 230, .95, look=0)
        if q > 7:  # Bỏ người khách đầu tiên ra ngoài.
            h = A(p, 7.2, .4)
            x, y = go(330, 170, h), go(480, 760, h)
            tot(p, x, y, 1.5, WHITE, 0, -1 if h > .5 else 0)
            if h < 1:
                ban_tay(p, x + 74, y + 20, 2.0)
    elif k == 5:  # Chuyến của cả ngày, đúng giờ rời quầy.
        khay(p)
        T0 = 7800
        for i, (run, y) in enumerate(((L.ngay5, 420), (L.ngay500, 790))):
            t = T0 * clamp((q - 8.1 - i) / .6)
            if i and q < 9:
                continue
            num(p, 200, y - 10, 78, (MAC, NUA)[i], word=False)
            p.line([(330, y + 66), (1420, y + 66)], INK, 7)
            for j in range(run.gone(t)):  # Buổi trưa được nới rộng cho dễ thấy.
                a = run.at[j]
                x = 345 + (a / 1500 * 560 if a < 1500 else 560 + (a - 1500) / 6300 * 500)
                n = run.orders[j]
                h = 40 + 1.4 * n
                p.box(x - (4 if i == 0 else 9), y + 60 - h, 8 if i == 0 else 18, h, (BLUE, AMBER)[i], 4)
            if t >= T0 - 1:
                p.text(1625, y, "hơn 100" if i == 0 else "24", 84 if i == 0 else 190, INK if i == 0 else BLUE)
    elif k == 6:
        khay(p)
        f = clamp((q - 10.15) / .5)
        for i, run in enumerate((L.ngay5, L.ngay500)):
            y = 440 + i * 320
            num(p, 220, y, 84, (MAC, NUA)[i], word=False)
            w = run.mean * 7.6 * f
            p.box(360, y - 60, max(120, w), 120, (BLUE, AMBER)[i], 18, INK, 6)
            tot(p, 360 + max(120, w) + 86, y - 40, 1.15, look=0, mood=0)
        if f == 1:
            p.text(1500, 480, "< 0,1 giây", 92, INK)
    elif k == 7:
        phieu(p, 1240, 600, 1.35, .3 + clamp((q - 11.1) / .4))
        ai(p, "sep", 420, 470, 1.55, 1 if q > 11.6 else 0, 1)
        tay_toi(p, "sep", 420, 470, 920, 760, 1.55)
    elif k == 8:  # Ghi vô máy quán.
        f = A(p, 12.15, .45)
        p.box(1060, 210, 740, 790, NIGHT, 40, INK, 8)
        p.box(1100, 250, 660, 710, WHITE, 24)
        num(p, 1430, 530, 175, go(MOT, NUA, f), "0,5 giây" if f > .95 else None)
        ai(p, "sep", 330, 440, 1.15, 1, 1)
        ai(p, "khoa", 760, 480, 1.3, 1, 1)
        a = math.radians(150 + 240 * go(MOT, NUA, f))
        tay_toi(p, "khoa", 760, 480, 1430 + 150 * math.cos(a), 530 + 150 * math.sin(a), 1.3)
    elif k == 9:
        phieu(p, 720, 610, 1.2, 1)
        y = 460 + 34 * max(0, math.sin((q - 13.4) * 14)) * (q > 13.4)
        ai(p, "ban", 1400, y, 1.6, 1, -1)
        tay_toi(p, "ban", 1400, y, 1010, 760, 1.6, -1)
    elif k == 10:  # Hai cô bạn: đếm tới ba rồi cùng bấm.
        hai_co(p, q, 14)
    else:
        ai(p, "khoa", 1420, 460, 1.5, 1 if q > 18 else 0, -1)
        co(p, 1, 480, 470, 1.5, -1, 1)
        dt(p, 830, 800, .72, "xanh")
        tay_mau(p, WHITE, 480, 470, 745, 830, 1.5)
        if q < 18:
            chu(p, 900, 300, "ghét em hả?", 80, tail=(640, 440))
        else:  # Đổ cho mạng, tay gãi đầu.
            tay_toi(p, "khoa", 1420, 460, 1590, 350 + 14 * math.sin(p.t * 9), 1.5)
            f = A(p, 18.1, .25)
            c = 990
            for a, b, r in ((-90, 20, 60), (0, -20, 84), (90, 16, 64)):
                p.disc(c + a * f, 330 + b * f, max(1, r * f), WHITE, INK, 6)
            p.box(c - 110 * f, 330, 220 * f + 1, 74 * f + 1, WHITE, 30)
            if f == 1:
                for i in range(3):
                    r = 26 + i * 26
                    p.d.arc([v_ * S for v_ in (c - r, 385 - r, c + r, 385 + r)], 225, 315, INK if i < int(p.t * 2) % 4 else FADE, 11 * S)


def hai_co(p, q, a, s=1.42):
    """Hai cô bạn trong hàng cùng bấm; máy cô áo vàng xanh trước, máy cô áo trắng khựng một nhịp."""
    XA, XB = 420, 1500
    cham_ = a + .82
    da = q > cham_
    won, late = q > a + 1.1, q > a + 2.72
    co(p, 0, XA, 430, s, 1 if won else 0, 1)
    co(p, 1, XB, 430, s, -1 if won else 0, -1)
    p.box(60, 960, 1800, 46, WOOD, 12, INK, 6)
    press = clamp(1 - abs(q - cham_) / .08)
    dt(p, 790, 660, 1.2, "xanh" if won else "xoay" if da else "gio", press=press)
    dt(p, 1130, 660, 1.2, "xanh" if late else "xoay" if da else "gio", press=press)
    tay_mau(p, CO[0], XA, 430, 640, 800, s, 1)
    tay_mau(p, CO[1], XB, 430, 1280, 800, s, -1)
    if a + .42 < q < cham_:
        n = min(3, 1 + int((q - a - .42) / .133))
        p.text(960, 300, n, 210, RED, count=False)
    elif won and not late:
        if q < a + 2:
            for i in range(3):  # Nét mừng phía trên máy vừa xanh.
                x = 790 + (i - 1) * 70
                p.line([(x, 350 - 12 * math.sin(p.t * 7 + i)), (x + (i - 1) * 22, 290 - 12 * math.sin(p.t * 7 + i))], GREEN, 12)
        else:
            dong_ho(p, 1130, 300, 74, clamp((q - a - 2) / .72) * .5)


def phong_truc(p, x=960, w=900):
    """Phòng trực của chị Thu ban đêm."""
    p.box(x, 180, w, 860, mix(NIGHT, BLUE, .28), 30)
    p.box(x + 70, 240, 230, 210, TOI, 8, INK, 6)
    p.disc(x + 210, 320, 40, mix(AMBER, WHITE, .5))
    p.disc(x + 230, 310, 32, TOI)
    p.box(x + w - 170, 250, 100, 100, WHITE, 12, INK, 5)
    p.box(x + w - 133, 264, 26, 72, RED, 3)
    p.box(x + w - 156, 287, 72, 26, RED, 3)


def nghe(p, ten, x, y, s, side=1):
    """Đang áp ống nghe vào tai."""
    a = x + side * 88 * s
    pts = [(a, y - 34 * s), (a + side * 14 * s, y + 10 * s), (a, y + 56 * s)]
    p.line(pts, INK, round(38 * s))
    p.line(pts, RED, round(26 * s))
    arm = [(x + side * 96 * s, y + 140 * s), (x + side * 186 * s, y + 190 * s), (x + side * 106 * s, y + 24 * s)]
    p.line(arm, INK, round(44 * s))
    p.line(arm, NGUOI.get(ten, "#DDEBEE"), round(32 * s))
    ban_tay(p, *arm[2], s)


def scene_every_single_night(p, v, u, L):
    q, D = p.q, L.ngay500
    k = p.stage(1, 4, 5, 6, 7, 9, 12, 13, 16, 17, 18)
    dem10 = D.waits[1000:]
    if k == 0:
        dem(p)
        p.box(120, 860, 1680, 60, mix(WOOD, INK, .3), 12, INK, 6)
        may_ban(p, 960, 740, 1.7, True)
        ai(p, "khoa", go(-200, 360, A(p, .45, .35)), 460, 1.35, 0, 1)
        dong_ho(p, 1560, 460, 120, 11.8 / 12)
    elif k == 1:
        p.toi = True
        p.box(40, 180, 900, 860, TOI, 30)
        phong_truc(p, 980)
        x, y = 1430, 540
        ai(p, "me", x, y, 1.45, 1 if 2 <= q < 3 else 0, -1)
        nghe(p, "me", x, y, 1.45, 1)
        ai(p, "khoa", 470, 540, 1.45, 1 if q < 3 else 0, 1)
        nghe(p, "khoa", 470, 540, 1.45, -1)
        if q > 3.1:
            chu(p, 1330, 275, "máy mệt hả em?", 76, tail=(1400, 410))
        elif q > 2:
            for i in range(3):
                g = (p.t * .6 + i / 3) % 1
                p.disc(go(1180, 740, g), 470 - 60 * math.sin(math.pi * g), 13, AMBER)
    elif k == 2:  # Bấm, khựng, rồi mới xanh.
        p.toi = True
        phong_truc(p, 60, 1800)
        xanh = q > 4.7
        ai(p, "me", 560, 480, 1.5, 1 if xanh else -1, 1)
        dt(p, 1230, 610, 1.55, "xanh" if xanh else "xoay" if q > 4.2 else "gio", press=clamp(1 - abs(q - 4.2) / .1))
        if q > 4.2:
            dong_ho(p, 1650, 620, 110, .5 * clamp((q - 4.2) / .5))
        else:
            ngon_tay(p, 1250, 800, 1.5)
        tay_toi(p, "me", 560, 480, 1020, 760, 1.5)
    elif k == 3:  # Đêm nào cũng vậy.
        dem(p, moon=None)
        f = (q - 5.08) / .85 * 5
        for i in range(5):
            if i > f:
                continue
            x = 250 + i * 355
            p.disc(x, 320, 50, mix(AMBER, WHITE, .55))
            p.disc(x + 24, 308, 41, TOI)
            g = clamp((f - i) * 1.3)
            dt(p, x, 690, 1.05, "xanh" if g == 1 else "xoay")
            dong_ho(p, x + 96, 455, 50, .5 * g)
    elif k == 4:
        f = A(p, 6.1, .3)
        phieu(p, go(2300, 1300, f), 610, 1.35, 1)
        ai(p, "khoa", 480, 490, 1.5, 1, 1)
        nghe(p, "khoa", 480, 490, 1.5, -1)
        tay_toi(p, "khoa", 480, 490, go(700, 985, f), 760, 1.5)
        if q > 6.6:
            p.box(1000, 690, 606, 180, None, 20, AMBER, 12)
    elif k == 5:
        p.toi = q < 8
        if q < 8:
            phong_truc(p, 60, 1800)
            ai(p, "me", 560, 520, 1.6, 0, 1)
            nghe(p, "me", 560, 520, 1.6, -1)
            chu(p, 1150, 400, "gồm những ai?", 104, tail=(760, 560))
            for i in range(4):
                g = A(p, 7.35 + i * .12, .15)
                if g:
                    ghost(p, 970 + i * 190, 780, 80 * g)
        else:
            ai(p, "khoa", 960, 480, 2.0, 0, 0)
            nghe(p, "khoa", 960, 480, 2.0, -1)
            o = math.sin(math.pi * clamp((q - 8.15) / .55))
            if o > .02:
                mieng(p, 960, 480 + 3 * math.sin(p.t * 2.2 + 9.6), 2.0, o)
    elif k == 6:  # Một nghìn khách trưa lấn hết, mười khách khuya tách ra.
        khay(p)
        f = clamp((q - 9.1) / .6)
        g = A(p, 10.12, .5)
        if q < 11:
            for i in range(int(1000 * f)):
                x, y = 170 + (i * .7548776662 % 1) * go(1580, 700, g), 300 + (i * .5698402910 % 1) * 640
                p.disc(x, y, 10, mix(GOT, NEN, .55 * g), INK if g < .5 else None, 2)
            for i in range(10):
                if f > .95:
                    a, b = 300 + i * 397 % 1400, 330 + i * 251 % 560
                    c, d = 1080 + i % 5 * 150, 430 + i // 5 * 280
                    tot(p, go(a, c, g), go(b, d, g), go(.55, 1.15, g), BLUE, 0)
        else:
            h = clamp((q - 11.1) / .45)
            y0, ph = 930, .98
            for i, (w5, w) in enumerate(zip(L.ngay5.waits[1000:], dem10)):
                x = 250 + i * 158
                p.box(x - 50, y0 - max(8, w * ph * h), 60, max(8, w * ph * h), RED, 8, INK, 5)
                p.box(x + 16, y0 - max(8, w5 * ph), 36, max(8, w5 * ph), BLUE, 6, INK, 4)
                tot(p, x - 20, y0 - w * ph * h - 74, .55, look=0, mood=-1)
            m = D.mean * ph
            p.line([(130, y0 - m), (1790, y0 - m)], INK, 10)
    elif k == 7:  # Mười chuyến, mỗi chuyến một đơn.
        khay(p)
        f = clamp((q - 12.1) / .75) * 10
        for i, n in enumerate(D.orders[14:]):
            r = clamp(f - i)
            if r > 0:
                x, y = 270 + i % 5 * 345, 520 + i // 5 * 330
                ray(p, x - 130, x + 150, y + 12, 22)
                xe(p, go(x - 160, x, r), y, 1.9, 1, n, .06)
    elif k == 8:  # Lật ngược về trang cũ.
        f = clamp((q - 13.15) / .5)
        g = clamp((q - 15.35) / .4)
        if q < 15.3:
            so_tay(p, 1130, 680, 1.05, 1, 1 - f, f < .5)
        else:
            so_tay(p, 1130, 680, 1.05, 1, g, g >= .5)
        ai(p, "khoa", 380, 490, 1.4, -1, 1)
        hy = go(360, 880, f) if q < 15.3 else go(880, 360, g)
        tay_toi(p, "khoa", 380, 490, 800, hy, 1.4)
        if 14.1 < q < 15:
            i = min(2, int((q - 14.1) * 3.4))
            p.line([(905, 576 + i * 136.5), (1355, 576 + i * 136.5)], RED, 10)
    elif k == 9:
        dem(p)
        ai(p, "khoa", 760, 500, 1.7, -1, 0)
        nghe(p, "khoa", 760, 500, 1.7, 1)
        p.box(1130, 850, 540, 44, mix(WOOD, INK, .3), 12, INK, 6)
        # Máy bàn đang nhấc ống: chỉ còn thân máy và hai càng trống.
        p.poly([(1295, 850), (1505, 850), (1470, 730), (1330, 730)], NIGHT)
        p.line([(1295, 850), (1330, 730), (1470, 730), (1505, 850), (1295, 850)], INK, 7)
        for i in (-1, 1):
            p.box(1400 + i * 52 - 11, 704, 22, 30, NIGHT, 5, INK, 5)
        p.disc(1400, 790, 30, WHITE, INK, 5)
        p.line([(1300, 836), (1200, 838), (1120, 760), (990, 640), (940, 560)], RED, 9)
        for i in range(3):
            g = (p.t * .55 + i / 3) % 1
            r = 60 + 110 * g
            p.d.arc([v_ * S for v_ in (1010 - r, 540 - r, 1010 + r, 540 + r)], -40, 40, mix(AMBER, TOI, g), 9 * S)
    elif k == 10:  # Đợi người ta, mà người ta ngủ hết rồi.
        dem(p)
        for i in range(5):
            nha_ngu(p, 700 + i * 260, 600, .82, True, i)
        p.box(80, 740, 1780, 240, mix(TOI, INK, .4), 0)
        ai(p, "me", 330, 560, 1.3, 0, math.sin(p.t * 1.3))
        for i in range(4):
            p.box(620 + i * 300, 852, 150, 14, mix(AMBER, TOI, .35), 4)
        dong_ho(p, 330, 290, 74, clamp((q - 17.1) / .8) * .5)
    else:
        dem(p, moon=None)
        n = 1 + 6 * clamp((q - 18.2) / 1.0)
        for i in range(7):  # Mỗi đêm một miếng thời gian, đổi về cái túi trống không.
            x = 250 + i * 235
            if i < n:
                p.disc(x, 310, 40, mix(AMBER, WHITE, .55))
                p.disc(x + 19, 300, 33, TOI)
                dong_ho(p, x, 450, 64, .5)
        ai(p, "me", 480, 710, 1.05, 0, 1)
        if q > 19.1:
            bao(p, 1240, 830, 1.15, 0, 1)
            for i in range(3):
                g = (p.t * .4 + i / 3) % 1
                p.line([(1130 + i * 110, 650 - 60 * g), (1150 + i * 110, 620 - 60 * g)], mix(FADE, TOI, g), 8)


def tuong_cham(p, L, x0, x1, y0, ph, upto=1.0, a=0, b=1000, r=6, run=None):
    """Đoạn khách a..b của buổi trưa, nán nửa giây."""
    cham(p, (run or L.ngay500).waits[a:b], x0, x1, y0, ph, upto, r, 600, lambda i: RED if i + a >= 957 else BLUE)


def scene_the_unlucky_one(p, v, u, L):
    q, D = p.q, L.ngay500
    k = p.stage(1, 2, 3, 5, 8, 9, 14, 15, 16)
    if k == 0:
        dem(p)
        ai(p, "khoa", 620, 480, 1.5, 1, 1)
        f = A(p, .15, .25)
        p.box(1000, 846, 580, 46, mix(WOOD, INK, .3), 12, INK, 6)
        may_ban(p, 1280, 742, 1.3, f < 1)
        tay_toi(p, "khoa", 620, 480, 1110, go(560, 640, f), 1.5)
    elif k == 1:
        ai(p, "khoa", 380, 560, 1.35, -1, 1)
        for x, y, d in ((600, 440, 18), (670, 390, 28)):
            p.disc(x, y, d, WHITE, INK, 6)
        p.box(740, 210, 1080, 790, WHITE, 130, INK, 7)
        co(p, 1, 1100, 480, 1.35, -1, 1)
        for i in range(3):  # Tiền bay khỏi tay cô thua.
            g = (p.t * .4 + i / 3) % 1
            x, y = go(1330, 1700, g), 740 - 120 * math.sin(math.pi * g)
            p.box(x - 60, y - 32, 120, 64, mix(GREEN, WHITE, .5), 8, INK, 5)
            p.disc(x, y, 17, WHITE, INK, 4)
        tay_mau(p, WHITE, 1100, 480, 1310, 760, 1.35)
    elif k == 2:  # Gạt tờ giấy trung bình qua một bên.
        f = A(p, 2.2, .5)
        phieu(p, go(1200, 2300, f), 600, 1.3, 1)
        ai(p, "khoa", 480, 480, 1.5, 0, 1)
        tay_toi(p, "khoa", 480, 480, go(870, 1300, f) if q < 2.75 else go(1300, 760, A(p, 2.75, .2)), 660, 1.5)
    elif k == 3:  # Mỗi khách trưa thật một chấm có cuống. Khung nhìn chạy dọc cả hàng rồi dừng ở khúc cuối giờ trưa.
        khay(p)
        W, x0, x1, y0, ph = 60, 122, 1798, 950, 700
        a = (1000 - W) * A(p, 4.08, .45)
        dx = (x1 - x0) / W
        hien = W * clamp((q - 3.15) / .7) if q < 4 else 1000
        vot = clamp((q - 4.52) / .3) * 1.5
        for i in range(max(0, int(a)), min(1000, int(a) + W + 1)):
            x = x0 + (i - a + .5) * dx
            if i >= hien or not x0 < x < x1:
                continue
            hot = i >= 957
            h = D.waits[i] / 600 * ph
            if hot:  # Từng chấm vọt lên nối nhau, từ trái qua phải.
                h = go(48 / 600 * ph, h, 1 - (1 - clamp(vot - (i - 957) / 86)) ** 3)
            c = RED if hot else BLUE
            p.box(x - 4, y0 - h, 8, h, mix(c, NEN, .62), 0)
            p.disc(x, y0 - h, 12.5, c, INK, 3)
        p.line([(110, y0), (1810, y0)], INK, 8)
    elif k == 4:  # Phóng to quanh bức tường.
        khay(p)
        a, b = 938, 978
        x0, x1, y0, ph = 130, 1790, 900, 560
        dx = (x1 - x0) / (b - a)
        p.line([(110, y0 + 26), (1810, y0 + 26)], INK, 8)
        for i in range(a, b if q > 6.1 else 957):
            f = clamp((q - 6.1) / .5) if i >= 957 else 1
            hot = i in (956, 957)
            p.disc(x0 + (i - a + .5) * dx, y0 - D.waits[i] / 600 * ph * f, 22 if hot else 13, RED if i >= 957 else BLUE, INK, 5 if hot else 2)
        xa, xb = x0 + (956 - a + .5) * dx, x0 + (957 - a + .5) * dx
        ya, yb = y0 - D.waits[956] / 600 * ph, y0 - D.waits[957] / 600 * ph
        nhay = 34 * abs(math.sin(p.t * 5)) if 5.4 < q < 6 else 0  # 957 vừa có trả lời, nhảy cẫng.
        tot(p, xa - 90, ya - 190 - nhay, 1.25, GOT, 1, 1)
        p.text(xa - 90, ya - 330, "957", 100, BLUE)
        if q > 6.6:
            tot(p, xb + 150, yb + 90, 1.25, GOT, -1, -1)
            p.text(xb + 340, yb + 120, "958", 100, RED)
        if q > 7.1:  # Chồng thời gian của 957 lên nhau mười một lần mới bằng.
            n = int(D.waits[957] / D.waits[956])
            h = D.waits[956] / 600 * ph
            for i in range(int(n * clamp((q - 7.1) / .6))):
                p.box(xb + 34, y0 - (i + 1) * h, 46, h - 5, AMBER, 6, INK, 4)
    elif k == 5:
        khay(p)
        p.poly([(860, 220), (1060, 220), (1300, 950), (620, 950)], mix(NEN, AMBER, .4))
        tot(p, 960, 480, 3.0, GOT, 0, -1)
        p.text(960, 930, "958", 100, RED)
        hoi(p, 1500, 480, 260)
        lens(p, 400 + 50 * math.sin(p.t * 1.4), 520, 130)
    elif k == 6:  # Hai cái túi: túi vừa đầy và túi mới mở.
        khay(p)
        n1 = D.orders[12]
        leave = clamp((q - 10.62) / .3)
        inn = clamp((q - 10.12) / .4)
        n = n1 if inn == 1 else n1 - 1
        if leave < 1:  # Túi cũ đầy thì lên đường liền.
            hop(p, go(480, 1640, leave), go(600, 330, leave), go(2.6, .7, leave), n / n1, n, edge=AMBER if inn == 1 else INK)
        if inn < 1:
            tot(p, go(800, 480, inn), go(560, 470, inn) - 200 * math.sin(math.pi * inn), 1.4 * (1 - .5 * inn), GOT, -1, 1)
        if q < 11.1:
            tot(p, 1040, 560, 1.4, GOT, -1, -1 if q > 10.6 else 0)
            if q < 10:
                p.text(1040, 850, "958", 96, RED)
                p.text(800, 850, "957", 96, BLUE)
        if q >= 11:
            f = A(p, 11.1, .3)
            m = 1 if q < 12.1 else 1 + int(42 * clamp((q - 12.25) / .6))
            hop(p, 620, 620 + 700 * (1 - f), 3.0, m / 74 if f == 1 else 0, m if f == 1 else None, edge=RED) if f > .45 else None
            if 11.1 <= q < 11.5:
                g = clamp((q - 11.3) / .2)
                tot(p, go(1040, 620, g), go(560, 520, g), go(1.4, .6, g), GOT, -1, -1)
            for i in range(42):
                if q > 12 and i < 43 - m:
                    tot(p, 1010 + i % 11 * 74, 330 + i // 11 * 150, .62, look=-1)
            if q >= 13:
                dong_ho(p, 1330, 560, 210, .5 * clamp((q - 13.1) / .7))
                p.text(1330, 900, "43 người", 110, RED)
    elif k == 7:  # Ba lượt đo, ba bức tường y nhau.
        khay(p)
        for i in range(3):
            if q < 14.1 + i * .25:
                continue
            x = 110 + i * 575
            p.box(x, 270, 545, 560, mix(NEN, WHITE, .5), 14, INK, 5)
            tuong_cham(p, L, x + 20, x + 525, 800, 480, 1, 860, 1000, 7, L.r["ngay-500", i + 1])
            p.text(x + 272, 920, "43", 130, RED, count=False)
    elif k == 8:  # Hai cô bạn hai bên bức tường, không ai biết chắc.
        f = A(p, 15.15, .4)
        for i in range(16):
            if i < 16 * f:
                p.disc(960 + (8 if i % 2 else -8), 930 - i * 46, 26, RED, INK, 4)
        co(p, 0, 400, 500, 1.5, 0, 1)
        co(p, 1, 1520, 500, 1.5, 0, -1)
        if q > 15.5:
            hoi(p, 720, 400, 200)
            hoi(p, 1200, 400, 200)
    else:
        f = A(p, 16.15, .3)
        co(p, 1, 1450, 480, 1.45, 1 if q > 16.7 else 0, -1)
        x, y = go(300, 560, f), 480 + 40 * f
        ai(p, "khoa", x, y, 1.45, -1, 1)
        to_(p, x, 850, 1.9)
        hai_tay(p, "khoa", x, y, 1.45, (x - 112, 880), (x + 112, 880))
        if f > .9:
            chu(p, 940, 330, "xin lỗi", 100, tail=(700, 470))


def scene_look_at_the_slowest(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 3, 5, 7, 8, 9, 11, 12, 13, 14, 15, 16, 18)
    w500 = L.ngay500.waits
    s5, s500 = sorted(L.ngay5.waits), sorted(w500)
    if k == 0:
        ai(p, "sep", 480, 480, 1.5, -1 if q > .5 else 0, 1)
        ai(p, "khoa", 1440, 480, 1.5, -1, -1)
        p.box(60, 905, 1800, 50, WOOD, 12, INK, 6)
        for i in range(3):
            g = (p.t * .5 + i / 3) % 1
            p.disc(go(1240, 700, g), 480 - 50 * math.sin(math.pi * g), 18, RED)
    elif k == 1:
        khay(p, 640, 200, 1200, 820)
        for i in range(0, 1000, 2):
            p.disc(700 + (i * .7548776662 % 1) * 1080, 270 + (i * .5698402910 % 1) * 690, 10, BLUE if i < 957 else RED)
        lens(p, 1100 + 260 * math.sin(p.t * 1.1), 560 + 120 * math.sin(p.t * 1.7), 110)
        ai(p, "sep", 330, 480, 1.4, -1, 1)
    elif k in (2, 3):  # Khách đứng xếp hàng thật: ai đợi ít đứng trước, rồi đi dọc cái hàng đó.
        doi = (.03, .05, .07, .09, .12, .16, .52, .56)  # Minh họa thứ tự, không phải số đo.
        lon = (5, 2, 7, 0, 4, 6, 1, 3)
        f = A(p, 2.25, .55)
        g = clamp((q - 3.15) / .7)
        for r in range(8):
            x = go(190 + lon[r] * 220, 190 + r * 220, f)
            y = 520 - 70 * math.sin(math.pi * f) * (1 if r % 2 else -1)
            nhan = r == 6 and g == 1
            ai(p, r % 6, x, y, .95, (1 if r < 6 else -1) if f == 1 else 0, 0)
            dong_ho(p, x, y - 200, 78 if nhan else 62, doi[r])
        if q > 3:  # Vạch đi dọc hàng, dừng ở chỗ còn chừa lại đúng khúc đuôi.
            xm = go(80, 1510, g)
            p.box(80, 880, 1760, 40, XAM, 20, INK, 5)
            p.box(80, 880, max(40, xm - 80), 40, AMBER, 20, INK, 5)
            p.poly([(xm, 868), (xm - 44, 806), (xm + 44, 806)], RED)
            if q > 4.1:
                p.text(xm, 990, "p99", 130, RED)
            elif g == 1:
                p.text(xm, 985, "99%", 96, INK)
    elif k == 4:  # Hai lượt đo thật, cùng những chỗ đứng đó trong hàng.
        khay(p)
        f = A(p, 6.12, .5)
        p.line([(110, 955), (1810, 955)], INK, 8)
        for r, cho in enumerate((.1, .25, .4, .55, .7, .85, .99, 1)):
            i = min(1009, int(cho * 1010))
            w = go(s5[i], s500[i], f)
            x, h = 210 + r * 214, max(20, w / 600 * 480)
            p.box(x - 56, 955 - h, 112, h, RED if w > 300 else BLUE, 10, INK, 5)
            tot(p, x, 955 - h - 118, .95, AMBER if r == 6 else GOT, 0, -1 if w > 300 else 1)
            if r == 6:
                p.text(x, 955 - h - 218, "p99", 108, RED if w > 300 else BLUE)
        num(p, 330, 420, 110, go(MAC, NUA, f), word=False)
    elif k == 5:
        f = A(p, 7.15, .3)
        phieu(p, 1250, 610, 1.32, 1, "p99 > 0,5" if f > .5 else None)
        x = 440 + (16 * math.sin(p.t * 7) if q > 7.5 else 0)  # Sếp lắc đầu.
        ai(p, "sep", x, 480, 1.55, -1 if f > .5 else 0, 1)
    elif k == 6:
        f = clamp((q - 8.1) / .35)
        bang(p, 1200, 540, 960, 560, ("p99",), 1 if f > .6 else 0, 260)
        ai(p, "khoa", 380, 480, 1.45, 0 if q < 8.55 else -1, 1)
        h = (go(900, 1390, f), 772 - 10 * math.sin(f * 20)) if q < 8.55 else (700, 560)
        tay_toi(p, "khoa", 380, 480, *h, 1.45)
        if q > 8.6:
            hoi(p, 1590, 420, 170)
    elif k == 7:  # Chừa lại một phần trăm cuối hàng: mười người.
        khay(p)
        f = clamp((q - 9.1) / .5)
        for i in range(int(1000 * f)):
            p.disc(150 + i % 50 * 22, 290 + i // 50 * 32, 8, mix(GOT, INK, .1))
        g, h = A(p, 9.62, .25), A(p, 10.12, .4)
        if h:
            p.box(1310, go(1000, 240, h), 510, max(1, 760 * h), TOI, 20)
            if h > .9:
                p.disc(1730, 830, 40, mix(AMBER, WHITE, .55))
                p.disc(1750, 820, 33, TOI)
        if g:
            p.line([(1275, 250), (1275, go(250, 950, g))], RED, 14)
            for i in range(10):
                tot(p, 1370 + i % 4 * 122, 330 + i // 4 * 200, max(.1, g), mix(GOT, BLUE, h), 0, 0)
    elif k == 8:  # Giả sử buổi trưa êm: mốc vẫn đẹp, mười người khuya nằm phía sau mốc.
        khay(p)
        f = clamp((q - 11.1) / .35)
        p.line([(110, 955), (1330, 955)], INK, 8)
        a0, a1 = 130, 1220
        for i in range(int(1010 * f)):
            hot = i >= 1000
            p.disc(a0 + (a1 - a0) * i / 1000 + (60 if hot else 0), 915 - i / 1000 * 40 if not hot else 900 - (i - 1000) * 52, 20 if hot else 9, RED if hot else BLUE)
        if q > 11.4:
            p.disc(a1, 875, 28, AMBER, INK, 6)
            p.text(a1 - 170, 740, "p99", 130, BLUE)
        p.box(1360, 212, 474, 798, TOI, 10)
        ai(p, "me", 1597, 480, 1.15, -1, 0)
        xoay(p, 1597, 890, 62, 18)
    elif k == 9:  # Khuya phải xếp hàng riêng.
        f = A(p, 12.15, .45)
        for i in range(7):
            ai(p, i % 6, 230 + i * 170, 340, .8, 0, 1)
        p.text(1590, 420, "trưa", 160, INK)
        if f > .15:
            dem(p, 60, go(1100, 640, f), 1800, 390, None)
        if f == 1:
            ai(p, "me", 420, 770, .85, 0, 1)
            ai(p, 0, 640, 770, .85, 0, 1)
            p.text(1590, 830, "khuya", 160, WHITE)
        p.toi = False
    elif k == 10:
        f = A(p, 13.2, .5)
        num(p, 1060, 500, 235, go(NUA, MAC, f), "0,005 giây" if f > .95 else "0,5 giây" if f < .05 else None, size=96)
        a = math.radians(150 + 240 * go(NUA, MAC, f))
        ai(p, "khoa", 360, 470, 1.45, 1 if f > .9 else 0, 1)
        tay_toi(p, "khoa", 360, 470, 1060 + 215 * math.cos(a), 500 + 215 * math.sin(a), 1.45)
    elif k == 11:
        dem(p, 980, 190, 880, 840, (1720, 300))
        p.toi = False
        p.disc(170, 290, 58, AMBER, INK, 5)
        n = int(8 * clamp((q - 14.1) / .35))
        for i in range(4):
            ai(p, i, 200 + i * 190, 480, .82, 1, 0)
        bao(p, 480, 860, 1.1, n, 8, cols=4)
        p.toi = True
        ok = q > 14.62
        ai(p, "me", 1240, 510, 1.3, 1 if ok else 0, 1)
        dt(p, 1620, 690, 1.12, "xanh" if ok else "xoay" if q > 14.55 else "gio")
        p.toi = False
    elif k == 12:
        ai(p, "sep", 960, 440, 1.6, -1, 0)
        for i in range(24):  # Hai mươi bốn chuyến ôm khư khư.
            a, b = 640 + i % 12 * 58, 800 + i // 12 * 92
            p.box(a - 24, b - 38, 48, 76, DA, 9, INK, 4)
            p.box(a - 13, b - 8, 26, 22, VANG, 4, INK, 2)
        hai_tay(p, "sep", 960, 440, 1.6, (590, 850), (1330, 850))
        p.text(1600, 640, 24, 230, BLUE)
    elif k == 13:
        f = A(p, 16.1, .3)
        g = clamp((q - 16.5) / .16)
        x = go(-300, 500, f)
        y = go(610, 700, g * g)
        ai(p, "chi", x, 440, 1.45, 1, 1)
        p.box(60, 900, 1800, 60, WOOD, 14, INK, 6)
        bx = x + 510
        thung(p, bx, y, 1.5)
        if g < 1:
            tay_toi(p, "chi", x, 440, bx - 250, y + 60, 1.45)
        elif q < 17:
            for i in (-1, 1):
                for j in range(3):
                    p.line([(1010 + i * (380 + j * 16), 880 - j * 50), (1010 + i * (450 + j * 30), 860 - j * 74)], FADE, 14)
        if q >= 17:
            h = A(p, 17.15, .3)
            so_(p, 1620, go(1300, 700, h), 1, 1.75)
            for i in range(4):
                r = (p.t * .5 + i / 4) % 1
                if h == 1:
                    the_nho(p, go(1080, 1610, r), 520 - 170 * math.sin(math.pi * r), 1.5)
    else:
        thung(p, 960, 650, 1.65, int(24 * clamp((q - 18.1) / .6)))
        p.text(960, 970, "20.000 đơn", 120, INK)


def thung(p, x, y, s=1.0, n=10):
    """Thùng giấy đựng đơn cũ, giấy ngả màu ló lên; (x, y) là giữa thùng."""
    e = max(4, round(6 * s))
    for i in range(n):
        a = x + (-130 + i % 8 * 37) * s
        b = y - (150 + 26 * (2 - i // 8) + 12 * (i % 3)) * s
        p.box(a - 26 * s, b, 58 * s, 130 * s, ("#EADFBF", "#E2D3AC", DON)[i % 3], 4, INK, max(2, round(3 * s)))
        p.line([(a - 14 * s, b + 18 * s), (a + 18 * s, b + 18 * s)], FADE, max(2, round(5 * s)))
    p.box(x - 180 * s, y - 100 * s, 360 * s, 232 * s, "#C99A63", 8, INK, e)
    for i in (-1, 1):
        pts = [(x + i * 180 * s, y - 100 * s), (x + i * 236 * s, y - 40 * s), (x + i * 180 * s, y - 30 * s)]
        p.poly(pts, "#B58753")
        p.line(pts, INK, e)
    p.box(x - 70 * s, y - 10 * s, 140 * s, 60 * s, WHITE, 6, INK, max(3, round(4 * s)))
    p.bowl(x, y + 14 * s, .32 * s)


def to_lap(p, x, y, w=420, f=0.0, rows=5, hot=-1):
    """Xấp đơn na ná nhau nhìn gần. f là đã nén: chỗ lặp của các dòng sau rút thành dấu chấm, tờ giấy ngắn lại."""
    h = go(rows * 112, 150 + (rows - 1) * 46, f)
    p.box(x - w / 2 + 9, y - h / 2 + 12, w, h, bong_do(p), 12)
    p.box(x - w / 2, y - h / 2, w, h, WHITE, 12, INK, 6)
    for i in range(rows):
        cy = y - h / 2 + (go(56 + i * 112, 60, f) if i == 0 else go(56 + i * 112, 90 + i * 46, f))
        k = 0 if i == 0 else f
        g = 26 if i == 0 else go(26, 12, f)
        for a, c in ((.08, RED), (.44, BLUE)):
            wide = w * go(.3, .05, k)
            if hot >= i and i >= 0 and k < .3:
                p.box(x - w / 2 + a * w - 9, cy - g - 7, wide + 18, 2 * g + 14, mix(AMBER, WHITE, .45), 10)
            p.box(x - w / 2 + a * w, cy - g, wide, 2 * g, mix(c, WHITE, .25), 7)
        p.disc(x + w * .39, cy, g * .8, (GOT, BLUE, TIA, AMBER, VANG)[i % 5])  # Chỗ duy nhất mỗi đơn một khác.


def can_gat(p, x, y, name, f, s=1.0):
    """Cần gạt: f = 1 là đã bật."""
    p.box(x - 52 * s, y - 130 * s, 104 * s, 260 * s, WHITE, 30 * s, INK, 6)
    p.box(x - 12 * s, y - 96 * s, 24 * s, 192 * s, XAM, 12 * s)
    hy = go(y + 78 * s, y - 78 * s, f)
    p.box(x - 74 * s, hy - 30 * s, 148 * s, 60 * s, AMBER if f > .5 else FADE, 20 * s, INK, 6)
    p.text(x, y + 184 * s, name, round(84 * s), INK)


def kim(p, x, y, r, f, name, color=BLUE):
    """Đồng hồ kim nửa vòng, f từ 0 tới 1."""
    p.d.pieslice([v * S for v in (x - r, y - r, x + r, y + r)], 180, 360, WHITE, INK, 7 * S)
    b = r * .8
    p.d.arc([v * S for v in (x - b, y - b, x + b, y + b)], 182, 358, XAM, round(r * .17) * S)
    p.d.arc([v * S for v in (x - b, y - b, x + b, y + b)], 182, 182 + 176 * max(.02, clamp(f)), color, round(r * .17) * S)
    a = math.pi * (1 - clamp(f))
    p.line([(x, y - 6), (x + r * .72 * math.cos(a), y - 6 - r * .72 * math.sin(a))], INK, 13)
    p.disc(x, y - 6, r * .1, INK)
    p.text(x, y + 56, name, 78, INK)


def bang_do(p, L, tui, nen, chuyen, byte, ms):
    """Bàn đo trong khay: hai cần gạt, ba đồng hồ. Kim chạy theo số đo thật."""
    khay(p)
    can_gat(p, 230, 560, "túi", tui, 1.15)
    can_gat(p, 450, 560, "nén", nen, 1.15)
    p.line([(610, 250), (610, 970)], mix(NEN, INK, .3), 6)
    kim(p, 870, 500, 200, chuyen / 300, "chuyến", BLUE)
    kim(p, 870, 850, 200, byte / 5e6, "byte", TIA)
    bam_gio(p, 1440, 500, 192, ms / 3000)


def to_can(p, x, y, s, color):
    """Tô đã ăn sạch, còn vệt nước dưới đáy."""
    p.bowl(x, y, s, color)
    p.d.ellipse([v * S for v in (x - 54 * s, y - 7 * s, x + 54 * s, y + 15 * s)], mix(color, INK, .25))
    p.d.ellipse([v * S for v in (x - 20 * s, y + 4 * s, x + 24 * s, y + 13 * s)], mix(AMBER, INK, .1))


def scene_old_orders(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 17)
    if k == 0:
        thung(p, 1350, 780, 1.35)
        ai(p, "khoa", 420, 480, 1.45, 0, 1)
        f = A(p, .1, .3)
        bam_gio(p, 760, go(900, 620, f), 105, .04)
        tay_toi(p, "khoa", 420, 480, 650, go(860, 640, f), 1.45)
        for i in range(3):
            g = A(p, .45 + i * .13, .15)
            if g:
                ghost(p, 1010 + i * 340, 290, 74 * g)
        if q > .85:
            hoi(p, 1350, 292, 110)
    elif k == 1:  # Tô sạch bong, mạng nhện giăng.
        ai(p, "chi", 430, 460, 1.5, 1, 1)
        p.box(740, 800, 1060, 44, WOOD, 10, INK, 6)
        n = 1 + int(3 * clamp((q - 1.1) / .4))
        for i in range(min(3, n)):
            to_can(p, 930 + i * 340, 690, 2.0, (RED, BLUE, TIA)[i])
        f = A(p, 1.5, .4)
        for i in range(3):
            if f:
                p.line([(1050, 690), (go(1050, 1150, f), go(690, 690, f) + 20 + i * 22)], FADE, 4)
                p.line([(1390, 690), (go(1390, 1490, f), 710 + i * 22)], FADE, 4)
        for i in range(4):  # Tờ lịch bay đi: chuyện năm ngoái.
            g = (p.t * .22 + i / 4) % 1
            x, y = go(1700, 860, g), 330 + 60 * math.sin(6 * g + i)
            p.box(x - 48, y - 54, 96, 108, WHITE, 8, INK, 5)
            p.box(x - 48, y - 54, 96, 32, RED, 6, INK, 4)
    elif k == 2:
        ai(p, "khoa", 420, 480, 1.45, 1, 1)
        hai_tay(p, "khoa", 420, 480, 1.45, (170, 500), (690, 500))
        f = clamp((q - 2.15) / .7)
        thung(p, 960, 760, .95, 24 - int(16 * f))
        bao(p, 1500, 740, go(1.1, 1.75, f), int(18 * f), 18, cols=6)
        for i in range(5):
            g = (p.t * 1.1 + i / 5) % 1
            the_nho(p, go(980, 1490, g), 560 - 220 * math.sin(math.pi * g), 1.3)
    elif k == 3:  # Đơn có sẵn cả đống: túi nào cũng đầy ngay.
        thung(p, 330, 720, 1.25)
        f = clamp((q - 3.1) / .75) * 4
        for i in range(4):
            g = clamp((f - i) * 1.4)
            if f > i or i == 0:
                bao(p, 800 + i * 295, 740, .98, round(12 * g), 12)
        if f < 4:
            i = min(3, int(f))
            for j in range(4):
                g = clamp((f - i) * 2 - j * .25)
                if 0 < g < 1:
                    the_nho(p, go(360, 800 + i * 295, g), 540 - 240 * math.sin(math.pi * g), 1.4)
    elif k == 4:
        f = A(p, 4.15, .5)
        bao(p, 330, 800, .72, 4, 4)
        bao(p, 1080, 760, go(.72, 2.05, f), int(4 + 14 * f), 18, cols=6 if f > .5 else 4)
        ai(p, "ban", 1660, 500, 1.2, 1, -1)
        if f > .9:
            p.text(620, 760, "× 8", 170, BLUE)
    elif k == 5:
        ai(p, "khoa", 440, 480, 1.5, 1, 1)
        f = A(p, 5.12, .4)
        to_lap(p, go(2300, 1230, f), 540, 470, 0, 4)
        tay_toi(p, "khoa", 440, 480, go(700, 990, f), 720, 1.5)
        if q > 5.5:
            p.text(1230, 930, "nén", 170, TIA)
    elif k == 6:  # Đơn nào cũng na ná nhau: dòng nào cũng sáng cùng một chỗ.
        to_lap(p, 960, 620, 900, 0, 6, int(6 * clamp((q - 6.1) / .7)) - 1)
    elif k == 7:  # Viết gọn chỗ lặp, mở ra vẫn y nguyên.
        f = A(p, 7.12, .35) if q < 7.6 else 1 - A(p, 7.62, .25)
        to_lap(p, 960, 620, 900, f, 6)
        for i in (-1, 1) if q < 7.6 else ():
            hx, y = 960 + i * 520, 620
            huong(p, (hx, y - go(330, 190, f)), (hx, y - go(330, 190, f) + 90), TIA, 14)
            huong(p, (hx, y + go(330, 190, f)), (hx, y + go(330, 190, f) - 90), TIA, 14)
    elif k == 8:  # Người đưa thư ép từng túi trước khi đi.
        for i in range(3):
            f = clamp((q - 8.1 - i * .25) / .2)
            bao(p, 540 + i * 510, 800, go(1.2, .74, f), 8, 8)
        i = min(2, int((q - 8.1) / .25)) if q > 8.1 else 0
        f = clamp((q - 8.1 - i * .25) / .2)
        s = go(1.2, .74, f)
        x = 540 + i * 510
        thu(p, x - 265, 470, 1.25, 1, 0, False, tays=((x - 90 * s, 800 - 105 * s), (x + 40 * s, 800 - 105 * s)))
    elif k == 9:
        f, g = A(p, 9.15, .3), A(p, 9.4, .3)
        can_gat(p, 800, 600, "túi", f, 1.7)
        can_gat(p, 1120, 600, "nén", g, 1.7)
        ai(p, "ban", 330, 480, 1.4, 1, 1)
        ai(p, "khoa", 1590, 480, 1.4, 1, -1)
        tay_toi(p, "ban", 330, 480, 680, 600 + go(132, -132, f), 1.4)
        tay_toi(p, "khoa", 1590, 480, 1240, 600 + go(132, -132, g), 1.4, -1)
    elif k == 10:  # Hai lượt thật trên cùng một thước giờ.
        khay(p)
        X = lambda ms: 420 + ms / 2700 * 1330
        for i, (run, y) in enumerate(((L.so, 450), (L.hai, 800))):
            t = 2700 * clamp((q - 10.1 - i) / .7)
            p.line([(400, y + 90), (1770, y + 90)], INK, 7)
            if i and q < 11:
                continue
            n = run.gone(t)
            thung(p, 235, y + 20, .55, round(12 * (1 - run.cum[n] / 20000)))
            for j in range(n):
                h = 60 if i == 0 else 150
                w = 3 if i == 0 else 7
                p.box(X(run.at[j]) - w / 2, y + 86 - h, w, h, BLUE if i == 0 else AMBER, 1)
            if t >= run.took:
                x = X(run.took)
                p.line([(x, y - 110), (x, y + 110)], RED, 8)
                if i == 0:
                    p.text(x - 235, y - 70, "2,5 giây", 100, INK)
                else:
                    p.text(x + 400, y + 10, "nhanh ≈ 7 lần", 110, RED)
    elif k == 11:
        g = clamp((q - 12.2) / .12)
        hit = q > 12.32
        dy = 16 * math.exp(-(q - 12.32) * 9) * math.sin(p.t * 30) if hit else 0
        ai(p, "khoa", 720, 420, 1.7, 1, 1)
        p.box(140, 850 + dy, 1640, 60, WOOD, 14, INK, 6)
        tay_toi(p, "khoa", 720, 420, 1010, go(520, 838, g) + dy, 1.7)
        if hit:
            for i in range(5):
                a = math.pi * (.15 + .175 * i)
                p.line([(1010 + 90 * math.cos(a), 800 - 90 * math.sin(a)), (1010 + 150 * math.cos(a), 800 - 150 * math.sin(a))], AMBER, 12)
            chu(p, 1370, 380, "nén hay quá!", 110, tail=(960, 470))
    elif k == 12:  # Túi nhẹ thì chạy nhanh, cậu nghĩ vậy.
        duong(p, 60, 1860, 930, 0, 0, gap=260)
        f = clamp((q - 13.05) / .9)
        x = go(-150, 1480, f)
        thu(p, x, 420, 1.45, 1, 1, True, tays=((x + 190, 640), (x + 280, 640)))
        bao(p, x + 240, 690, .62, 3, 3, cols=3)
        for i in range(3):
            p.line([(x - 260 - i * 40, 520 + i * 110), (x - 420 - i * 70, 520 + i * 110)], FADE, 12)
    elif k == 13:
        f = clamp((q - 14.12) / .6)
        bang(p, 1200, 560, 1060, 600, ("muốn nhanh", "thì nén"), f, 160)
        ai(p, "khoa", 330, 480, 1.4, 1, 1)
        if f < 1:
            tay_toi(p, "khoa", 330, 480, go(860, 1420, f * 2 % 1), 560 if f < .5 else 770, 1.4)
    elif k == 14:
        f = A(p, 16.12, .25)
        bang(p, 560, 500, 700, 420, ("muốn nhanh", "thì nén"), 1, 104)
        ai(p, "chi", go(2100, 1330, A(p, 15.1, .4)), 480, 1.6, 0, -1 if q < 16 else 0)
        if q > 16.05:
            x, y = 1330 + 96 * 1.6 + 90, go(900, 500, f)
            for d in (-1, 1):
                p.line([(x, y - 20), (x + d * 26, y - 108)], INK, 44)
                p.line([(x, y - 20), (x + d * 26, y - 108)], SKIN, 32)
            tay_toi(p, "chi", 1330, 480, x, y, 1.6)
    else:
        ai(p, "khoa", 460, 480, 1.55, 0, 1)
        can_gat(p, 1060, 600, "túi", 1, 1.6)
        can_gat(p, 1480, 600, "nén", 1, 1.6)
        n = int(2 * clamp((q - 17.1) / .5) + .5)
        for i in range(min(2, n)):
            p.disc(1060 + i * 420, 300, 62, RED)
            p.text(1060 + i * 420, 298, i + 1, 90, WHITE)


def huy_chuong(p, x, y, s=1.0):
    for d in (-1, 1):
        p.poly([(x + d * 8 * s, y), (x + d * 58 * s, y + 104 * s), (x + d * 30 * s, y + 92 * s), (x + d * 10 * s, y + 112 * s)], RED)
    p.disc(x, y, 58 * s, AMBER, INK, max(3, round(6 * s)))
    p.disc(x, y, 38 * s, mix(AMBER, WHITE, .4), INK, 3)


def scene_one_lever_at_a_time(p, v, u, L):
    q = p.q
    k = p.stage(1, 4, 5, 8, 9, 10, 12, 13, 15, 16, 17)
    so, nen, tui = L.so, L.nen, L.tui
    if k == 0:
        f, g = 1 - A(p, .2, .25), 1 - A(p, .5, .25)
        can_gat(p, 900, 600, "túi", f, 1.8)
        can_gat(p, 1400, 600, "nén", g, 1.8)
        ai(p, "khoa", 330, 480, 1.4, 0, 1)
        if q < .47:
            tay_toi(p, "khoa", 330, 480, 770, 600 + go(140, -140, f), 1.4)
        else:
            tay_toi(p, "khoa", 330, 480, 1270, 600 + go(140, -140, g), 1.4)
    elif k == 1:  # Chỉ nén: kim byte tụt, kim chuyến và đồng hồ đứng y.
        f, g = A(p, 1.3, .3), A(p, 2.15, .5)
        ms = so.took if q < 3 else nen.took * clamp((q - 3.1) / .55)
        bang_do(p, L, 0, f, so.n, go(so.byte, nen.byte, g), ms)
        if q > 3.65:
            p.text(1440, 860, "2,5 giây", 130, RED)
    elif k == 2:
        d = 44 * math.sin(p.t * 16) * (q > 4.2)
        ai(p, "khoa", 620, 480, 1.6, -1, 1)
        bam_gio(p, 1200 + d, 470 - abs(d) * .4, 170, nen.took / 3000)
        tay_toi(p, "khoa", 620, 480, 1040 + d, 560 - abs(d) * .4, 1.6)
        if q > 4.2:
            for i in (-1, 1):
                for j in range(2):
                    r = 260 + j * 50
                    p.d.arc([w * S for w in (1200 - r, 470 - r, 1200 + r, 470 + r)], -25 if i > 0 else 155, 25 if i > 0 else 205, FADE, 11 * S)
    elif k == 3:  # Chỉ túi to: byte đứng y, đồng hồ và kim chuyến tụt.
        f, g = A(p, 5.15, .3), A(p, 7.15, .4)
        ms = nen.took if q < 6 else tui.took * clamp((q - 6.1) / .25)
        bang_do(p, L, f, 0, go(so.n, tui.n, g), so.byte, ms)
        if 5.55 < q < 6:
            p.d.arc([w * S for w in (630, 610, 1110, 1090)], 180, 360, AMBER, 12 * S)
        if q > 7.1:
            p.text(1440, 805, 272 if g < .5 else 34, 200, BLUE)
            p.text(1440, 945, "chuyến", 96, BLUE)
    elif k == 4:  # Huy chương gắn nhầm chỗ.
        f = A(p, 8.35, .45)
        bang(p, 560, 560, 780, 520, ("muốn nhanh", "thì nén"), 1, 116)
        bao(p, 1430, 690, 1.7, 12, 12)
        huy_chuong(p, go(790, 1430, f), go(660, 660, f) - 300 * math.sin(math.pi * f), 1.25)
    elif k == 5:  # Mỗi thứ bớt một thứ.
        khay(p)
        p.line([(960, 230), (960, 1000)], mix(NEN, INK, .3), 6)
        f, g = clamp((q - 9.12) / .35), clamp((q - 9.52) / .35)
        hop(p, 330, 480, 1.0 + 1.0 * f, 1, None)
        n = round(go(10, 2, f))
        for i in range(n):
            xe(p, 580 + i % 3 * 138, 400 + i // 3 * 140, .84, 1, None, 1)
        p.text(480, 900, "túi: chuyến", 96, BLUE)
        huong(p, (830, 850), (830, 950), BLUE, 18)
        to_lap(p, 1400, 520, 520, g, 5)
        p.text(1370, 900, "nén: byte", 96, TIA)
        huong(p, (1660, 850), (1660, 950), TIA, 18)
    elif k == 6:  # Đường dài mà rộng; đường hẹp thì chưa đo.
        khay(p)
        if q < 11:
            nha_go(p, 200, 640, .85)
            kafka_go(p, 1720, 640, .85)
            f = clamp((q - 10.15) / .75)
            for i, y in enumerate((330, 530, 730, 930)):
                ray(p, 330, 1590, y, 34)
                if i in (1, 2):
                    xe(p, go(430, 1480, f), y - 16, 1.35, 1, None, 1 if i == 1 else .17)
        else:
            for y in (520, 720):
                p.box(100, y - 22, 1720, 44, mix(KHAY, INK, .2), 8, INK, 5)
            ray(p, 100, 1820, 660, 30)
            f = clamp((q - 11.1) / .4)
            xe(p, go(300, 720, f), 646, .95, 1, None, 1)
            hoi(p, 1240, 365, 240)
    elif k == 7:
        f = clamp((q - 12.1) / .5)
        bang(p, 1200, 560, 1000, 560, ("muốn nhanh", "thì nén"), 1, 150, f)
        ai(p, "khoa", 380, 480, 1.4, 0 if q < 12.6 else -1, 1)
        hx = go(760, 1640, f) if q < 12.62 else 760
        if f < 1:
            p.box(hx - 60, 520, 120, 80, AMBER, 12, INK, 6)
        tay_toi(p, "khoa", 380, 480, hx if f < 1 else 640, 600 if f < 1 else 780, 1.4)
        if q > 12.65:  # Vẫn thương cái nén: ôm tờ giấy đã gọn.
            to_lap(p, 660, 830, 210, 1, 3)
    elif k == 8:  # Cân: một lời nhắn, trước và sau khi nén.
        f = A(p, 14.12, .4)
        t = .16 * f
        x0, y0, r = 960, 420, 470
        p.box(x0 - 20, y0, 40, 500, NIGHT, 8, INK, 5)
        p.box(x0 - 190, 910, 380, 46, NIGHT, 16, INK, 5)
        a, b = (x0 - r * math.cos(t), y0 - r * math.sin(t)), (x0 + r * math.cos(t), y0 + r * math.sin(t))
        p.line([a, b], INK, 34)
        p.line([a, b], AMBER, 20)
        p.disc(x0, y0, 30, AMBER, INK, 6)
        for c in (a, b):
            p.line([(c[0] - 150, c[1] + 270), c, (c[0] + 150, c[1] + 270)], INK, 7)
            p.box(c[0] - 180, c[1] + 266, 360, 34, WOOD, 16, INK, 6)
        the_nho(p, a[0], a[1] + 216, 2.3)
        g = A(p, 13.35, .4)
        x, y = b[0], b[1]
        the_nho(p, x, y + 206, go(2.3, 1.7, g))
        if g > .1:  # Vỏ bọc dày bên ngoài.
            p.box(x - 96, y + 140, 192, 126, None, 18, TIA, round(4 + 18 * g))
        if f == 1:
            p.text(x, 960, "nặng hơn", 110, RED)
    elif k == 9:  # Giống nhau thì mới rút gọn được: các chỗ lặp dồn hết về dòng đầu.
        to_lap(p, 960, 620, 1240, A(p, 15.45, .35), 6, int(6 * clamp((q - 15.05) / .3)) - 1)
    elif k == 10:
        f = A(p, 16.45, .35)
        for i in (-1, 1):
            ghost(p, 960 + i * 610, 610, 190)
        the_nho(p, 960, 610, 6.2)
        if f:
            p.box(690, 400, 540, 420, None, 44, TIA, max(2, round(62 * f)))
    else:
        ai(p, "khoa", 520, 480, 1.55, 1, 1)
        f = clamp((q - 17.15) / .6)
        for i in range(4):
            g = clamp(f * 4 - i)
            if g > 0:
                x, y = ((1010, 440), (1560, 440), (1010, 800), (1560, 800))[i]
                the_nho(p, go(2100 if x > 1300 else 1285, x, g), go(1200 if y > 600 else 200, y, g), 2.5)
        the_nho(p, 1285, 620, 3.1)


def scene_who_is_waiting(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15)
    if k == 0:
        dem(p)
        ai(p, "khoa", 560, 500, 1.4, 0, 1)
        ai(p, "sep", go(2100, 1360, A(p, .1, .35)), 500, 1.4, 0, -1)
        p.box(160, 860, 1600, 56, mix(WOOD, INK, .2), 14, INK, 6)
        bam_gio(p, 960, 740, 95, .5 + .5 * math.sin(p.t * .5) ** 2)
        if q > .6:
            hoi(p, 960, 400, 260)
    elif k == 1:  # Con số cậu từng đọc liền, giờ tan mất.
        ai(p, "khoa", 560, 520, 1.5, 0, 1)
        f = A(p, 1.55, .35)
        c = mix(WHITE, PAPER, f)
        e = mix(INK, PAPER, f * .8)
        p.poly([(910, 600), (1050, 640), (800, 730)], c)
        p.line([(910, 600), (800, 730), (1050, 640)], e, 7)
        p.box(860, 260, 860, 400, c, 90, e, 7)
        p.poly([(918, 596), (1036, 634), (838, 700)], c)
        p.text(1290, 456, "0,1 giây", 180, mix(RED, PAPER, f * .85))
    elif k == 2:
        ai(p, "khoa", 560, 520, 1.5, 0, 1)
        ai(p, "sep", 1500, 520, 1.4, 0, -1)
        f = A(p, 2.1, .2)
        chu(p, 1010, 350, "cho ai?", round(60 + 70 * f), tail=(720, 510))
    elif k == 3:
        thung(p, 480, 700, 1.4)
        f = A(p, 3.35, .45)
        for i in range(3):
            ghost(p, 260 + i * 220, 270, 60)
        bao(p, go(1100, 1330, f), 760, go(.8, 1.8, f), int(4 + 14 * f), 18, cols=6)
        for i in range(4):
            g = (p.t * .9 + i / 4) % 1
            the_nho(p, go(700, 1300, g), 520 - 130 * math.sin(math.pi * g), 1.4)
    elif k == 4:
        p.disc(960, 290, 74, AMBER, INK, 5)
        for i in range(8):
            ai(p, i % 6, 170 + i * 98 + (700 if i > 3 else 0), 470 + (i % 2) * 60, .95, 1, 0)
        f = clamp((q - 4.1) / .6)
        bao(p, 960, 800, 1.35, int(12 * f), 12)
        for i in range(6):
            g = clamp(f * 6 - i)
            if 0 < g < 1:
                the_nho(p, go(400 if i % 2 else 1520, 960, g), go(760, 640, g) - 60 * math.sin(math.pi * g), 1.4)
    elif k == 5:
        dem(p)
        p.box(80, 760, 1760, 250, mix(TOI, INK, .4), 0)
        for i in range(5):
            p.box(480 + i * 270, 880, 150, 14, mix(AMBER, TOI, .35), 4)
        for i in range(3):
            nha_ngu(p, 960 + i * 310, 640, .9, True, i)
        ai(p, "me", 360, 520, 1.4, 0, 1)
        f = clamp((q - 5.2) / .7)
        dong_ho_cat(p, 660, 860, 1.3, f)
    elif k == 6:  # Hai việc, hai cách.
        f, g = A(p, 6.1, .3), A(p, 6.5, .35)
        p.line([(960, 210), (960, 1010)], FADE, 7)
        num(p, 480, 460, 170, go(NUA, MAC, f), word=False)
        for i in range(3):
            ai(p, i, 290 + i * 190, 790, .72, 1, 0)
        if q > 6.45:
            bao(p, 1220, 700, go(.6, 1.45, g), int(4 + 8 * g), 12)
            thung(p, 1610, 760, .85)
    elif k == 7:  # Con số ở quán này vẫn để nguyên; bàn tay chép nó sang quán khác thì bị chặn.
        p.box(70, 330, 520, 420, NIGHT, 30, INK, 8)
        p.box(100, 360, 460, 360, WHITE, 16)
        p.text(330, 540, "0,005", 150, BLUE)
        quay_mo(p, 1600, 560, 1.0, 1)
        ai(p, 3, 1600, 500, .85, 0, -1)
        f = clamp((q - 7.12) / .4)
        x = go(770, 1060, f) - (90 * clamp((q - 7.56) / .1) if q > 7.56 else 0)
        p.line([(x + 40, 1060), (x + 20, 760)], INK, 96)
        p.line([(x + 40, 1060), (x + 20, 760)], NGUOI["ban"], 72)
        p.box(x - 150, 520, 300, 210, DON, 10, INK, 6)
        p.text(x, 622, "0,005", 92, mix(BLUE, DON, .35))
        ban_tay(p, x + 14, 742, 2.2)
        if q > 7.5:  # Dấu cấm chắn giữa đường chép.
            r = 118 * A(p, 7.5, .12)
            if r > 10:
                p.disc(1260, 620, r, WHITE, RED, 30)
                p.line([(1260 - r * .62, 620 - r * .62), (1260 + r * .62, 620 + r * .62)], RED, 30)
    elif k == 8:  # Chép câu hỏi thì được.
        p.box(500, 240, 920, 660, DON, 16, INK, 7)
        f = clamp((q - 8.1) / .5)
        p.text(960, 520, "đợi ai?" if f > .5 else "đợi" if f > .05 else "", 220, MUC)
        g = A(p, 8.6, .25)
        if g:
            p.line([(620, 710), (go(620, 1300, g), 710)], AMBER, 24)
        if f < 1:
            but(p, go(640, 1330, f), 600, 1.6)
    elif k == 9:  # Tự tay vặn, tự tìm người khách xui.
        lap(p, 960, 560, 3.2)
        a, b, w, h = 545, 298, 830, 490
        p.box(a, b, w, h, NEN, 20)
        f = A(p, 9.1, .25)
        num(p, 700, 540, 92, go(MAC, NUA, f), word=False)
        for i in range(12):
            tot(p, 890 + i % 4 * 124, 380 + i // 4 * 145, .72, RED if i == 6 and q > 9.45 else GOT, 0, -1 if i == 6 else 0)
        g = A(p, 9.35, .25)
        lens(p, go(900, 1138, g), go(700, 536, g), 78)
        if q > 9.65:
            y = 990 + 8 * math.sin(p.t * 5)
            huong(p, (1700, 800), (1700, y), RED, 22)
    elif k == 10:  # Khuya, có đơn mới.
        dem(p)
        f = A(p, 10.15, .45)
        p.box(120, 850, 1680, 60, mix(WOOD, INK, .3), 12, INK, 6)
        the_nho(p, go(-200, 960, f), 735 - 200 * math.sin(math.pi * f), 5.4)
    elif k == 11:  # Một tô hủ tiếu, không hành.
        dem(p, moon=None)
        p.box(120, 890, 1680, 60, mix(WOOD, INK, .3), 12, INK, 6)
        p.bowl(740, 640, 3.7)
        for i in range(5):  # Sợi hủ tiếu, không cọng xanh nào.
            x = 610 + i * 56
            p.d.arc([w * S for w in (x - 44, 628, x + 60, 676)], 180, 360, mix(WHITE, AMBER, .25), 11 * S)
        p.steam(740, 580, p.t * .6, mix(FADE, WHITE, .3))
        if q > 11.45:
            f = A(p, 11.62, .2)
            for i in (-1, 0, 1):
                p.line([(1400, 700), (1400 + i * 70, 410)], "#7FA85B", 26)
            p.line([(1400, 700), (1400, 760)], WHITE, 34)
            if f:
                p.line([(1260, 740), (go(1260, 1540, f), go(740, 400, f))], RED, 28)
    elif k == 12:
        dem(p)
        f = A(p, 12.12, .2)
        g = A(p, 12.4, .25)
        ai(p, "khoa", 620, 480, 1.6, 0, 1)
        p.box(860, 870, 880, 56, mix(WOOD, INK, .3), 12, INK, 6)
        x, y = go(1300, 1130, g), go(730, 520, g)
        bam_gio(p, x, y, 125, 0)
        tay_toi(p, "khoa", 620, 480, go(840, x - 118, f), go(780, y + 30, f), 1.6)
    elif k == 13:  # Ngó ra đường một cái rồi đi, đưa xong thì quay về với tờ biên nhận.
        dem(p)
        p.box(560, 760, 1280, 250, mix(TOI, INK, .4), 0)
        for i in range(3):
            nha_ngu(p, 760 + i * 270, 640, .72, True, i)
        for i in range(4):
            p.box(640 + i * 300, 890, 150, 14, mix(AMBER, TOI, .35), 4)
        kafka_go(p, 1690, 700, 1.1)
        cua_quan(p, 330, 960, 660)
        di, ve = clamp((q - 13.36) / .26), clamp((q - 13.68) / .26)
        if ve == 0:
            ong_tho(p, go(330, 1420, di), 500, 1.25, 1 if q < 13.12 or q > 13.26 else -1, 1, 0 < di < 1, 0)
        else:
            x = go(1420, 330, ve)
            ong_tho(p, x, 500, 1.25, -1, 0, ve < 1, 1)
            the_nho(p, x - 130, 640, 1.9, mix(BLUE, WHITE, .3))
    elif k == 14:
        phong_truc(p, 60, 1800)
        p.toi = True
        ok = q > 14.2
        ai(p, "me", 600, 500, 1.6, 1, 1)
        dt(p, 1320, 610, 1.6, "xanh" if ok else "xoay")
        tay_toi(p, "me", 600, 500, 1110, 760, 1.6)
    else:
        dem(p)
        f = A(p, 15.15, .4)
        ai(p, "khoa", 560, 480, 1.6, 1, 1)
        bao(p, 1290, 700, 1.7, 1, 1, cols=1)
        if f > .9:
            for i in range(5):
                a = math.pi * (.14 + .18 * i)
                p.line([(1290 + 130 * math.cos(a), 440 - 90 * math.sin(a)), (1290 + 200 * math.cos(a), 440 - 160 * math.sin(a))], AMBER, 11)
        bam_gio(p, 860, go(560, 850, f), 88, .01)
        tay_toi(p, "khoa", 560, 480, 780, go(580, 850, f), 1.6)


def quyen_nam(p, x, y, w=420, h=74, color=BLUE):
    """Quyển sổ nằm ngang trong chồng; (x, y) là giữa."""
    p.box(x - w / 2, y - h / 2, w, h, color, 12, INK, 6)
    p.box(x - w / 2 + 34, y - h / 2 + 13, w - 28, h - 26, DON, 4, INK, 4)
    for i in range(3):
        c = y - h / 2 + 13 + (h - 26) * (i + 1) / 4
        p.line([(x - w / 2 + 44, c), (x + w / 2 - 4, c)], mix(FADE, DON, .4), 3)


def chong(p, x, y0, n, w=420, h=74):
    """Chồng n quyển, đáy ở y0."""
    for i in range(int(n)):
        quyen_nam(p, x + 16 * math.sin(i * 2.3), y0 - h / 2 - i * h, w, h, (BLUE, mix(BLUE, WHITE, .25))[i % 2])


def trang_don(p, x, y, w, h, mo=0.0, muc=None):
    """Một trang giữa quyển: dòng nào cũng kín, chạy tới sát mép trên vì phía trước còn trang khác."""
    p.box(x - w / 2, y - h / 2, w, h, DON, 6, INK, 6)
    n = int(h // 74)
    for i in range(n):
        cy = y - h / 2 + 37 + i * 74
        p.box(x - w / 2 + 34, cy - 15, 58, 30, mix(RED, DON, .2 + .5 * mo), 6)
        p.line([(x - w / 2 + 116, cy), (x + w / 2 - 40 - 46 * (i * 7 % 3), cy)], mix(muc or INK, DON, .35 + .4 * mo), 11)


def choi(p, x, y, s=1.0, d=0.0):
    """Cây chổi, đầu chổi ở (x, y), cán chếch lên phải."""
    c, z = math.cos(d), math.sin(d)
    P = lambda a, b: (x + (a * c - b * z) * s, y + (a * z + b * c) * s)
    p.line([P(0, -60), P(0, -470)], INK, round(30 * s))
    p.line([P(0, -60), P(0, -466)], WOOD, round(18 * s))
    pts = [P(-44, -96), P(44, -96), P(92, 30), P(-92, 30)]
    p.poly(pts, AMBER)
    p.line(pts + pts[:1], INK, round(7 * s))
    for i in (-1, 0, 1):
        p.line([P(i * 24, -80), P(i * 50, 24)], mix(AMBER, INK, .4), round(6 * s))
    p.line([P(-50, -92), P(50, -92)], RED, round(20 * s))


def scene_the_growing_pile(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11)
    if k == 0:
        f = clamp((q - .15) / .65)
        thung(p, 420, 740, 1.15, round(16 * (1 - f)))
        so_(p, 1010, 640, 1, 2.0)
        ai(p, "khoa", 1560, 480, 1.35, 1 if f == 1 else 0, -1)
        for i in range(4):
            g = (p.t * .8 + i / 4) % 1
            if f < 1:
                the_nho(p, go(440, 990, g), 500 - 180 * math.sin(math.pi * g), 1.5)
        p.text(1010, 940, f"{round(20000 * f):,}".replace(",", "."), 130, TIA)
    elif k == 1:  # Lật ngược hoài lên trên, trang nào cũng kín.
        p.box(330, 236, 1260, 750, BLUE, 26, INK, 7)
        for i in range(5):  # Phần phía trước vẫn còn dày.
            p.box(376 + i * 7, 254 + i * 5, 1168 - i * 14, 700, DON, 6, mix(INK, DON, .4), 3)
        trang_don(p, 960, 626, 1080, 666)
        g = (q - 1.12) / .8 * 5 % 1 if q > 1.12 else 0
        c = math.cos(math.pi * g)  # Tờ giấy lật từ trên xuống: đang đi ngược về trước.
        y1 = 300 + 650 * (1 - c) / 2
        if .04 < g < .96:
            k_ = 46 * math.sin(math.pi * g)
            pts = [(420, 296), (1500, 296), (1500 + k_, y1), (420 - k_, y1)]
            p.poly(pts, WHITE)
            p.line(pts + pts[:1], INK, 6)
        ban_tay(p, 1540, clamp((y1 - 300) / 650) * 600 + 320, 2.2)
    elif k == 2:
        p.box(330, 236, 1260, 750, BLUE, 26, INK, 7)
        trang_don(p, 960, 626, 1140, 666)
        f = A(p, 2.12, .3)
        p.box(405, 625 - 37, 1110, 74, None, 14, AMBER, 14)
        if f > .9:
            p.box(520, 690, 880, 190, WHITE, 40, INK, 7)
            p.text(960, 782, "10 ngày trước", 120, RED)
    elif k == 3:  # Nấu, ăn, trả tiền; tờ đơn vẫn nguyên.
        n = clamp((q - 3.08) / .5) * 3
        for i in range(3):
            x, g = 330 + i * 300, clamp(n - i)
            if g <= 0:
                continue
            if i == 0:
                p.box(x - 110, 590, 220, 150, "#8E9AA3", 18, INK, 7)
                p.line([(x - 150, 635), (x + 150, 635)], INK, 18)
                p.steam(x, 560, p.t * .6, FADE)
            elif i == 1:
                to_can(p, x, 640, 2.0, RED)
            else:
                p.box(x - 110, 610, 220, 124, mix(GREEN, WHITE, .5), 10, INK, 6)
                p.disc(x, 672, 38, WHITE, INK, 5)
        trang_don(p, 1450, 610, 560, 740)
        if q > 3.6:
            r = 12 * math.sin(p.t * 5)
            ban_tay(p, 1130, 780 + r, 2.4)
            ban_tay(p, 1770, 780 - r, 2.4)
    elif k == 4:
        ai(p, "khoa", 520, 480, 1.55, 1 if q < 4.6 else 0, 1)
        so_(p, 1220, 620, 0, 2.1)
        tay_toi(p, "khoa", 520, 480, 1010, 720, 1.55)
    elif k == 5:  # Hóa ra sau lưng cậu là cả một chồng.
        f = clamp((q - 5.1) / .7)
        chong(p, 1330, 990, 1 + 9 * f, 520, 78)
        ai(p, "khoa", 560, 520, 1.5, -1 if f > .5 else 0, go(1, .7, f))
    elif k == 6:  # Mỗi ngày mỗi dày.
        f = clamp((q - 6.08) / .85)
        n = 3 + int(7 * f)
        chong(p, 1250, 990, n, 560, 74)
        g = 7 * f % 1
        if f < 1:
            quyen_nam(p, 1250, go(180, 990 - 37 - n * 74, g) if n < 10 else 300, 560, 74, BLUE)
        a = math.pi * (1 - g)
        x, y = 480 + 300 * math.cos(a), 640 - 300 * math.sin(a)
        p.line([(130, 660), (830, 660)], INK, 8)
        p.disc(x, y, 84, AMBER, INK, 6)
    elif k == 7:
        chong(p, 420, 990, 9, 480, 78)
        x = 1500
        p.box(x - 190, 640, 380, 350, WOOD, 12, INK, 7)
        for i in range(2):
            p.box(x - 160, 670 + i * 160, 320, 135, mix(WOOD, WHITE, .3), 8, INK, 5)
            p.disc(x, 737 + i * 160, 13, INK)
        ai(p, "sep", 960, 480, 1.4, -1, math.sin((q - 7) * 6.3))
        if q > 7.5:
            hoi(p, x, 430, 260)
    elif k == 8:  # Tay ngay công tắc thì khựng lại.
        ai(p, "chi", 560, 480, 1.5, 0, -1 if q < 8.45 else 1)
        p.box(120, 480, 130, 190, WHITE, 16, INK, 7)
        p.box(160, 530, 50, 90, AMBER, 10, INK, 5)
        tay_toi(p, "chi", 560, 480, 252, 590, 1.5, -1)
        if q > 8.45:
            f = A(p, 8.45, .25)
            for x, y, d in ((800, 420, 18), (880, 380, 28)):
                p.disc(x, y, d, WHITE, INK, 6)
            p.box(1360 - 420 * max(.1, f), 560 - 330 * max(.1, f), 840 * max(.1, f), 660 * max(.1, f), WHITE, 90, INK, 7)
            if f == 1:
                may_chu_choi(p, 1330, 560, 1.0)
    elif k == 9:
        ai(p, "khoa", 420, 500, 1.5, 1, 1)
        may_chu_choi(p, 1080, 560, 1.25)
        chong(p, 1650, 990, max(3, 8 - int(5 * clamp((q - 9.2) / .6))), 330, 74)
    elif k == 10:
        dem(p, moon=None)
        p.disc(1480, 260, 40, mix(AMBER, WHITE, .3), INK, 5)
        p.poly([(1440, 270), (1520, 270), (1800, 1030), (1160, 1030)], mix(TOI, AMBER, .22))
        ai(p, "chi", 560, 500, 1.6, 0, 1)
        chong(p, 1480, 1000, 5, 400, 74)
        choi(p, 1480, 560 + 10 * math.sin(p.t * 1.5), .62, .35)
    else:  # Cây chổi lơ lửng trên tờ đơn.
        dem(p, moon=None)
        p.poly([(760, 180), (1160, 180), (1500, 1040), (420, 1040)], mix(TOI, AMBER, .22))
        trang_don(p, 960, 850, 800, 300)
        f = A(p, 11.1, .4)
        choi(p, 960 + 60 * math.sin(p.t * 1.1), go(520, 640, f), .95, .3 + .08 * math.sin(p.t * 1.1))
        if q > 11.45:
            hoi(p, 1560, 470, 320, AMBER)


def may_chu_choi(p, x, y, s=1.0):
    """Kafka cầm chổi, trong tưởng tượng của chị quản lý."""
    w = 340 * s
    p.box(x - w / 2, y - 190 * s, w, 330 * s, WHITE, 18 * s, INK, 7)
    p.box(x - w / 2, y - 190 * s, w, 76 * s, BLUE, 18 * s, INK, 7)
    p.text(x, y - 152 * s, "Kafka", round(52 * s), WHITE)
    for i in (-1, 1):
        p.disc(x + i * 54 * s, y - 20 * s, 12 * s, INK)
    p.d.arc([v * S for v in (x - 40 * s, y + 6 * s, x + 40 * s, y + 62 * s)], 20, 160, INK, round(8 * s) * S)
    d = .28 * math.sin(p.t * 4)
    choi(p, x + 250 * s + 30 * math.sin(p.t * 4), y + 200 * s, .8 * s, -.1 + d * .4)
    ban_tay(p, x + 236 * s, y + 20 * s, 1.5 * s)


# ĐĂNG KÝ
NEW = {name[6:]: scene for name, scene in list(globals().items()) if name.startswith("scene_")}
if clash := {n for n in NEW if diner.SCENES.get(n, NEW[n]) is not NEW[n]}:
    raise ValueError(f"Trùng tên cảnh: {clash}")
diner.SCENES.update(NEW)
