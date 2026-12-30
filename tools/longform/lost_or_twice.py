"""Hình bài 08: Kafka giao lại đơn thì ai lo. Dùng bộ nét của diner.py, same_name.py, which_setting.py, where_to_resume.py, who_holds_the_book.py.

Hai thứ ghi chép phải nhìn khác hẳn nhau: quyển của Kafka là trang trắng kẻ dòng, gáy màu, có dải xanh;
tờ giấy của Khoa là giấy vàng xé tay, dán băng dính, số viết bằng mực xanh.
Khúc nguy hiểm luôn là dải đỏ nằm giữa hai việc. Quyển của Khoa màu tím, của anh Sơn màu xanh, quyển thứ ba màu lục.
Đường lag, đống thẻ, đồng hồ của các buổi thí nghiệm phát lại đúng mốc giây trong evidence.json; cảnh kể chuyện thì không gắn số đo.
"""
import math

import diner
from diner import AMBER, BLUE, FADE, GREEN, INK, NIGHT, PAPER, RED, WHITE, WOOD, clamp, interp, mix, part
from party import comma
from same_name import A, GREY, NGUOI, SKIN, ban_an, go, hoi, lap, may_chu, nguoi, trang
from where_to_resume import TOI, chu, day, den_long, den_tran, dong_ho, mua, reng, set_, toi
from which_key import ghost, lens, man
from which_setting import coc, tay
from who_holds_the_book import MAU, TIM, XAM, XANH, chao_, lua, noi_kho, so_, tuong

S = diner.S
LUC = 2
GIAY, MUC = "#F7DE93", "#2A4FA0"  # Tờ giấy của Khoa và mực bút bi.
GO = mix(WOOD, INK, .16)
BA, TU = "#E4B9A6", "#C9E2CF"  # Người thứ ba, người thứ tư.
HOP = "#C98F5A"  # Vỏ bánh mì.
SAU = (11, 12, 13, 14, 15, 16)
AO6 = ("#C9A84C", "#7F8FA3", "#9BAF6B", "#B98BC9", "#5E8C8A", "#D9825B")  # Sáu khách bàn 11 tới 16.
DO = mix(RED, WHITE, .1)


# ---- Dữ liệu ----------------------------------------------------------------

class Vong:
    """Một buổi thật, tính bằng giây từ mốc của buổi: lag theo quyển và lúc từng món ra."""

    def __init__(self, events, zero):
        z = next(e["ms"] for e in events if e["event"] == "MARK" and e["what"] == zero)
        ev = sorted(events, key=lambda e: e["ms"])
        self.mark = {e["what"]: (e["ms"] - z) / 1000 for e in reversed(ev) if e["event"] == "MARK"}
        self.lag = [((e["ms"] - z) / 1000, e["books"], e["total"]) for e in ev if e["event"] == "LAG"]
        self.out = [((e["ms"] - z) / 1000, e["who"], e["book"]) for e in ev if e["event"] == "SERVED"]
        self.end = self.out[-1][0]

    def left(self, t, sent):
        """Số thẻ còn lại trong từng quyển ở giây t, khi mọi đơn tới cùng lúc."""
        out = list(sent)
        for at, _, b in self.out:
            if at <= t:
                out[b] -= 1
        return out

    def books(self, t):
        return [b for at, b, _ in self.lag if at <= t][-1:] or [self.lag[0][1]]

    def total(self, t):
        return next((n for at, _, n in reversed(self.lag) if at <= t), 0)

    def cook(self, t, who=None):
        """Quyển đang được làm ở giây t: quyển của món kế tiếp."""
        return next((b for at, w, b in self.out if at > t and who in (None, w)), None)


class Crash:
    # Người khách đầu tiên tới sau khi bếp cầm lại quyển (đơn 214 của buổi tat-roi-mo trong crash.json): lúc vào, lúc có món.
    VAO, AN = 45.302, 75.778
    # Khách cuối của hai quyển đợi bao lâu (rounds.tram-voi-ba.longest_wait_ms) và một đơn làm bao lâu khi chung lò (one_order_ms).
    DOI = (9.678, 20.705)
    MOT_DON = (.203, .590)

    def __init__(self, events):
        rounds = {}
        for e in events:
            rounds.setdefault(e["round"], []).append(e)
        zero = {"tat-roi-mo": "cup-dien", "khach-don-hon-tay": "mo-cua"}
        self.r = {k: Vong(v, zero.get(k, "don-toi")) for k, v in rounds.items()
                  if k in zero or k.startswith(("don-deu", "mot-khach", "chung-lo", "tram-voi-ba"))}
        table = lambda k: [next(e for e in rounds[k] if e["event"] == "TABLE")["received"].count(o) for o in SAU]
        self.ban = {k: table(k) for k in ("so-khong", "so-co", "so-bung-truoc", "so-ghi-truoc", "ke-truoc-khi-dat", "ke-dat-roi")}
        assert list(self.ban.values()) == [[2] * 6, [1] * 6, [1] * 5 + [2], [1] * 5 + [0], [1] * 6, [1] * 6]
        cup = self.r["tat-roi-mo"]
        self.co_so = cup.mark["co-so-lai"]
        assert cup.total(self.co_so) == 181


def load(events):
    return Crash(events)


# ---- Người ------------------------------------------------------------------

def ai(p, ten, x, y, s=1.0, mood=0, look=0):
    """Mọi người trong bài, gọi theo tên."""
    w = max(3, round(5 * s))
    if isinstance(ten, int):  # Khách vô danh bàn 11 tới 16.
        man(p, x, y, AO6[ten % 6], s, ten % 6 in (1, 3), mood, look)
        if ten == 2:  # Cậu sinh viên đeo kính.
            for i in (-1, 1):
                p.disc(x + (i * 28 + look * 14) * s, y + 14 * s, 21 * s, None, INK, w)
    elif ten == "chi16":
        man(p, x, y, AO6[5], s, True, mood, look)
        p.line([(x - 70 * s, y + 96 * s), (x + 62 * s, y + 250 * s)], mix(WOOD, INK, .45), round(13 * s))
    elif ten == "be":  # Cô bé đeo cặp: hai bím tóc, quai cặp đỏ.
        for i in (-1, 1):
            p.disc(x + i * 92 * s, y - 10 * s, 34 * s, INK)
            p.disc(x + i * 78 * s, y - 34 * s, 12 * s, RED)
        p.box(x - 146 * s, y + 66 * s, 292 * s, 200 * s, RED, 46 * s, INK, w)
        man(p, x, y, "#F6D7DE", s, False, mood, look)
        for i in (-1, 1):
            p.line([(x + i * 62 * s, y + 98 * s), (x + i * 80 * s, y + 200 * s)], RED, round(18 * s))
    elif ten == "me":  # Mẹ cô bé: áo bệnh viện.
        man(p, x, y, "#DDEBEE", s, True, mood, look)
        p.box(x + 34 * s, y + 156 * s, 46 * s, 14 * s, RED, 2)
        p.box(x + 50 * s, y + 140 * s, 14 * s, 46 * s, RED, 2)
    elif ten == "ong":  # Ông khách: tóc bạc hai bên, mũ nồi.
        man(p, x, y, "#8C7A5B", s, False, mood, look)
        p.d.pieslice([v * S for v in (x - 82 * s, y - 84 * s, x + 82 * s, y + 70 * s)], 180, 360, GREY)
        p.box(x - 92 * s, y - 92 * s, 184 * s, 62 * s, "#5B5146", 30 * s, INK, w)
        p.box(x - 104 * s, y - 42 * s, 150 * s, 18 * s, "#5B5146", 9 * s, INK, w)
    elif ten in ("ba", "tu"):
        man(p, x, y, BA if ten == "ba" else TU, s, False, mood, look, True)
        if ten == "ba":
            p.poly([(x - 62 * s, y + 92 * s), (x + 62 * s, y + 92 * s), (x, y + 150 * s)], AMBER)
        else:  # Tạp dề mới.
            p.box(x - 62 * s, y + 120 * s, 124 * s, 154 * s, WHITE, 16 * s, INK, w)
            p.line([(x - 50 * s, y + 124 * s), (x - 38 * s, y + 94 * s)], INK, w)
            p.line([(x + 50 * s, y + 124 * s), (x + 38 * s, y + 94 * s)], INK, w)
    else:
        nguoi(p, ten, x, y, s, mood, look)


def mat(p, ten, x, y, r, mood=0, look=0):
    ai(p, ten, x, y, r / 82, mood, look)


def ban_tay(p, x, y, s=1.0):
    p.disc(x, y, 23 * s, SKIN, INK, max(3, round(4 * s)))


def cam(p, ten, x, y, s=1.0, mood=0, look=0, dx=0.0, dy=0.0, food=True, hot=True):
    """Hai tay bưng tô trước ngực."""
    ai(p, ten, x, y, s, mood, look)
    bx, by = x + dx, y + 176 * s + dy
    if food:
        to_(p, bx, by, 1.05 * s, hot)
    for i in (-1, 1):
        ban_tay(p, bx + i * 66 * s, by + 14 * s, s)


def chi_tay(p, ten, x, y, tx, ty, s=1.0, side=1):
    """Một cánh tay đưa tới (tx, ty)."""
    c = {"ba": BA, "tu": TU, "ong": "#8C7A5B", "me": "#DDEBEE", "be": "#F6D7DE"}.get(ten) or NGUOI[ten]
    a = (x + side * 96 * s, y + 136 * s)
    p.line([a, (tx, ty)], INK, round(44 * s))
    p.line([a, (tx, ty)], c, round(32 * s))
    ban_tay(p, tx, ty, s)


def mo_hoi(p, x, y, s=1.0):
    for i in range(3):
        g = (p.t * .8 + i * .34) % 1
        p.disc(x + (-1 if i % 2 else 1) * (96 + 26 * g) * s, y + (-40 + 130 * g * g) * s, (12 - 4 * g) * s, BLUE)


def bep(p, ten, x, y, s=1.0, busy=True, mood=0, look=0, on=True):
    """Đứng bếp: người và nồi nước lèo (hoặc chảo)."""
    ai(p, ten, x, y + (4 * math.sin(p.t * 7 + x) if busy else 0), s, mood, look)
    py = y + 262 * s
    if busy:
        a = p.t * 4 + x
        hx = x + (52 + 26 * math.cos(a)) * s
        p.line([(hx, py - 96 * s), (x + 24 * math.cos(a) * s, py - 30 * s)], mix(WOOD, INK, .5), round(13 * s))
        ban_tay(p, hx, py - 100 * s, .9 * s)
    noi_(p, x, py, s, busy)
    lua(p, x, py + 20 * s, 230 * s, on and busy, s)


def noi_(p, x, y, s=1.0, hot=True, n=None):
    """Nồi nước lèo bằng nhôm; (x, y) là giữa thân nồi."""
    c, w = "#AEB9C1", max(3, round(5 * s))
    for i in (-1, 1):
        p.box(x + (i * 94 - 18) * s, y - 26 * s, 36 * s, 24 * s, c, 10 * s, INK, w)
    p.box(x - 84 * s, y - 44 * s, 168 * s, 106 * s, c, 14 * s, INK, w)
    p.d.ellipse([v * S for v in (x - 86 * s, y - 62 * s, x + 86 * s, y - 18 * s)], mix(AMBER, WHITE, .4), INK, w * S)
    if hot:
        p.steam(x, y - 72 * s, p.t * .6 + x, mix(FADE, INK, .15))


# ---- Đồ vật -----------------------------------------------------------------

def to_(p, x, y, s=1.0, hot=True, color=RED):
    p.bowl(x, y, s, color)
    if hot:
        p.steam(x, y - 26 * s, p.t * .6 + x, mix(FADE, INK, .12))


def cho_trong(p, x, y, s=1.0, color=RED):
    """Chỗ đáng lẽ có tô: hình tô nét đứt trên nền giấy để không lẫn vào áo."""
    p.d.pieslice([v * S for v in (x - 72 * s, y - 68 * s, x + 72 * s, y + 74 * s)], 0, 180, TOI if getattr(p, "toi", False) else PAPER)
    for i in range(0, 12, 2):
        a = [(x + 62 * s * math.cos(i * math.pi / 12 + d), y + 4 * s + 58 * s * math.sin(i * math.pi / 12 + d)) for d in (0, .14, .27)]
        p.line(a, color, max(4, round(7 * s)))
    for i in range(3):
        p.line([(x + (-52 + i * 42) * s, y + 2 * s), (x + (-32 + i * 42) * s, y + 2 * s)], color, max(4, round(7 * s)))


def but(p, x, y, s=1.0, a=-1.0):
    """Bút bi; (x, y) là đầu ngòi, a là góc thân bút."""
    c, n = math.cos(a), math.sin(a)
    at = lambda d: (x + c * d * s, y + n * d * s)
    p.line([at(14), at(170)], INK, round(30 * s))
    p.line([at(30), at(166)], BLUE, round(20 * s))
    p.line([at(0), at(24)], INK, round(9 * s))
    p.line([at(150), at(168)], WHITE, round(20 * s))


def giay(p, x, y, s=1.0, marks=(), title=0.0, hot=None, strike=0.0, second=0.0, ids=SAU, fresh=1.0, tape=True, dark=False, ep=False):
    """Tờ giấy của Khoa: giấy vàng xé tay. marks là các mã đã ghi; title là số chữ đã viết của ba chữ hết bưng dư."""
    w, h = 380 * s, 470 * s
    bg = mix(GIAY, TOI, .45) if dark else GIAY
    a, b = x - w / 2, y - h / 2
    tear = [(a + w * i / 10, b + h + (9 if i % 2 else -5) * s) for i in range(10, -1, -1)]
    p.poly([(q[0] + 8 * s, q[1] + 12 * s) for q in [(a, b), (a + w, b + 6 * s), *tear]], bong_do(p))
    p.poly([(a, b), (a + w, b + 6 * s), *tear], bg)
    p.line([(a, b), (a + w, b + 6 * s), *tear, (a, b)], INK, max(3, round(5 * s)))
    if tape:
        p.poly([(x - 62 * s, b - 24 * s), (x + 58 * s, b - 30 * s), (x + 62 * s, b + 20 * s), (x - 58 * s, b + 26 * s)], mix(BLUE, WHITE, .72))
    top = b + 74 * s
    if title:
        words = ("hết", "bưng", "dư")[:math.ceil(title)]
        p.text(x, top, " ".join(words), round(55 * s), MUC)
        if strike:
            p.line([(a + 40 * s, top + 4 * s), (a + 40 * s + (w - 80 * s) * strike, top - 4 * s)], RED, round(11 * s))
        elif title >= 3:
            p.line([(a + 60 * s, top + 44 * s), (a + w - 60 * s, top + 40 * s)], MUC, max(3, round(5 * s)))
    if second:
        p.text(x, b + 356 * s, " ".join("nhớ nhìn".split()[:math.ceil(second * 4)]), round(62 * s), MUC)
        if second > .5:
            p.text(x, b + 424 * s, " ".join("ra bàn".split()[:math.ceil(second * 4) - 2]), round(62 * s), MUC)
    y0 = b + (190 if title else 116) * s
    dy = (98 if title else 124) * s
    if ep:  # Sáu số cũ dồn lên, chừa chỗ viết thêm bên dưới.
        y0, dy = b + 156 * s, 64 * s
    for i, n in enumerate(ids):
        cx, cy = x + (-88 if i % 2 == 0 else 88) * s, y0 + (i // 2) * dy
        if n in marks:
            if hot == n:
                p.d.ellipse([v * S for v in (cx - 76 * s, cy - 50 * s, cx + 76 * s, cy + 52 * s)], mix(AMBER, WHITE, .35), RED, round(9 * s) * S)
            p.text(cx, cy, n, round((58 if ep else 78) * s), mix(MUC, TOI, .4) if dark else MUC, count=False)


def cay_lau(p, x, y0, y1):
    """Cây lau nhà: cán gỗ, đầu vải ướt xòe trên sàn."""
    p.line([(x, y0), (x, y1)], mix(WOOD, INK, .35), 18)
    p.box(x - 74, y1 - 18, 148, 34, BLUE, 10, INK, 5)
    for i in range(-3, 4):
        a = x + i * 22
        w = 7 * math.sin(p.t * 5 + i)
        p.line([(a, y1 + 18), (a + i * 6 + w, y1 + 82)], INK, 30)
    for i in range(-3, 4):
        a = x + i * 22
        w = 7 * math.sin(p.t * 5 + i)
        p.line([(a, y1 + 16), (a + i * 6 + w, y1 + 80)], mix(FADE, WHITE, .72 if i % 2 else .5), 22)


def canh_cua(p, x, y, s=1.0):
    """Cánh cửa bếp; (x, y) là giữa cánh."""
    w, h = 560 * s, 800 * s
    p.box(x - w / 2 - 26 * s, y - h / 2 - 24 * s, w + 52 * s, h + 24 * s, mix(WOOD, INK, .42), 10, INK, 6)
    p.box(x - w / 2, y - h / 2, w, h, mix(WOOD, "#B98350", .45), 6, INK, 5)
    p.disc(x + w / 2 - 44 * s, y + 90 * s, 20 * s, AMBER, INK, 5)


def so_mo(p, x, y, w, ids, ribbon=None, rh=92, hot=(), k=TIM, faded=0, blur=(), shown=None):
    """Trang quyển của Kafka: giấy trắng kẻ dòng, số in, gáy màu; ribbon là số dòng đã báo xong."""
    h = rh * len(ids) + 40
    p.box(x + 9, y + 12, w, h, bong_do(p), 14)
    p.box(x, y, w, h, WHITE, 14, INK, 6)
    p.box(x, y, 34, h, MAU[k], 14, INK, 5)
    mid = lambda i: y + 20 + rh * (i + .5)
    for i, n in enumerate(ids):
        cy = mid(i)
        if n in hot:
            p.box(x + 44, cy - rh / 2 + 5, w - 56, rh - 10, mix(AMBER, WHITE, .55), 10)
        if i:
            p.line([(x + 48, cy - rh / 2), (x + w - 14, cy - rh / 2)], mix(BLUE, WHITE, .7), 3)
        if shown is not None and i >= shown:
            continue
        c = FADE if i < faded else INK
        z = max(1, rh / 100)
        p.text(x + 50 + 54 * z, cy, n, round(rh * .56), c, count=False)
        p.bowl(x + 50 + 154 * z, cy - 6 * z, rh / 200, FADE if i < faded else RED)
        if n in blur:
            for j in range(3):
                p.disc(x + 270 + j * 44, cy, 15 - 2 * j, mix(FADE, WHITE, .2 + .2 * j))
        elif w > 330:
            p.line([(x + 50 + 212 * z, cy), (x + w - 60, cy)], mix(c, WHITE, .5), 9)
    if ribbon is not None:
        day(p, x + w, y + 20 + rh * ribbon, 1.15)
    return mid


def the6(p, x, y, dx, dy=0, s=1.0, ids=SAU, f=1.0, seen=0, hot=None):
    """Sáu thẻ Kafka chìa ra lần lượt."""
    for i, n in enumerate(ids):
        g = clamp(f * len(ids) - i)
        if g > 0:
            cx, cy = x + dx * i, y + dy * i
            p.ticket(cx, cy + 50 * (1 - g), n, s, mix(AMBER, WHITE, .35) if hot == n else WHITE)
            if i < seen:
                p.tick(cx + 54 * s, cy - 40 * s, round(22 * s))


def ban_dai(p, cnt, y=690, x0=70, w=1780, s=.92, who=(0, 1, 2, 3, 4, "chi16"), mood=0, look=0, nums=None, hot=None, folk=True, empty=True, light=True):
    """Dãy bàn ô 11 tới 16; cnt là số tô trước từng khách (số lẻ là tô đang đáp xuống). nums là số ô đã đếm ra chữ số."""
    col = w / 6
    for i in range(6):
        cx = x0 + col * (i + .5)
        if hot == i:
            p.box(cx - col / 2 + 8, y - 330 * s, col - 16, 330 * s + 96, mix(AMBER, WHITE, .5), 20)
        if folk:
            m = mood[i] if isinstance(mood, (tuple, list)) else mood
            k = s * (.86 if who[i] == "be" else 1)
            ai(p, who[i], cx, y - 214 * s + (22 if who[i] == "be" else 0), k, m, look)
    p.box(x0, y, w, 88, WOOD, 14, INK, 6)
    for i, n in enumerate(SAU):
        cx = x0 + col * (i + .5)
        if i:
            p.line([(x0 + col * i, y + 6), (x0 + col * i, y + 82)], GO, 5)
        p.text(cx, y + 42, n, 58, INK, count=False)
        c, r = cnt[i], .82 * s
        whole, f = int(c + 1e-6), c - int(c + 1e-6)
        for j in range(whole + (f > 0)):
            off = 0 if c <= 1 else (j - .5) * 128 * r * (f if j == 0 and whole == 1 and f else 1)
            to_(p, cx + off, y - 62 * r - (190 * (1 - f) if j == whole else 0), r, light and j == whole - 1 and not f)
        if c == 0 and empty:
            cho_trong(p, cx, y - 58 * r, r)
        if nums is not None and i < nums:
            p.text(cx, y + 178, whole, 128, GREEN if whole == 1 else RED)


def bieu(p, kind, x, y, s=1.0, n=16):
    """Hình của từng việc: cầm, nấu, bưng, ghi, báo."""
    if kind == "cam":
        p.ticket(x, y, n, 1.0 * s)
        ban_tay(p, x - 56 * s, y + 34 * s, s)
    elif kind == "nau":
        noi_(p, x, y, .74 * s)
    elif kind == "bung":
        to_(p, x, y - 14 * s, .92 * s, False)
        p.box(x - 78 * s, y + 46 * s, 156 * s, 18 * s, WOOD, 6 * s, INK, 4)
    elif kind == "ghi":
        p.box(x - 52 * s, y - 56 * s, 104 * s, 118 * s, GIAY, 4, INK, 5)
        for i in range(2):
            p.line([(x - 32 * s, y - 14 * s + i * 34 * s), (x + (24 - 22 * i) * s, y - 16 * s + i * 34 * s)], MUC, round(8 * s))
        but(p, x + 4 * s, y + 18 * s, .56 * s)
    elif kind == "bao":
        reng(p, x, y, .92 * s, False)


def duong(p, x0, x1, y, marks, reds=(), h=54, s=1.0):
    """Đường đi của một đơn; marks: (chỗ, hình, chữ, dời hình); reds: (từ, tới, màu)."""
    p.box(x0, y - h / 2, x1 - x0, h, XAM, h / 2, INK, 5)
    for a, b, c in reds:
        if b - a > 2:
            p.d.rectangle([v * S for v in (a, y - h / 2 + 4, b, y + h / 2 - 4)], c)
            for v in (a, b):
                p.line([(v, y - h / 2 - 16), (v, y + h / 2 + 16)], RED, 7)
    for x, kind, word, dx in marks:
        p.line([(x, y - h / 2 - 8), (x + dx, y - h / 2 - 34)], INK, 5)
        bieu(p, kind, x + dx, y - h / 2 - 34 - 70 * s, s)
        if word:
            p.text(x + dx, y + h / 2 + 10 + 30 * s, word, round(50 * s))


def set_xuong(p, x, y, f, s=.55):
    """Tia sét đánh vào điểm (x, y), không chạm nhãn cảnh."""
    if f > 0:
        set_(p, x + 20 * s, max(y - 150 * s - 200 * (1 - f), 175 + 120 * s), s)


def quang(p, x, y, r, color=None):
    p.disc(x, y, r, color or mix(AMBER, WHITE, .45))


def the_chu(p, x, y, kind, word=None, s=1.0, edge=INK):
    p.box(x - 150 * s + 8, y - 150 * s + 11, 300 * s, 300 * s, mix(PAPER, INK, .22), 26)
    p.box(x - 150 * s, y - 150 * s, 300 * s, 300 * s, WHITE, 26, edge, 7)
    bieu(p, kind, x, y - (32 * s if word else 0), 1.3 * s)
    if word:
        p.text(x, y + 98 * s, word, round(70 * s))


def ke(p, x, y, s=1.0, ids=SAU, latch=(1,) * 6, bowls=(0,) * 6, hot=None, back="#B98350"):
    """Kệ gỗ mỗi đơn một ô; latch 1 là chốt đã sập ngang miệng ô, 0 là chốt còn dựng. (x, y) là góc trên trái."""
    n, w, h = len(ids), 230 * s, 250 * s
    p.box(x - 20 * s + 9, y - 22 * s + 12, n * w + 40 * s, h + 128 * s, bong_do(p), 14)
    p.box(x - 20 * s, y - 22 * s, n * w + 40 * s, h + 128 * s, back, 14, INK, 6)
    for i, num in enumerate(ids):
        a, cx = x + i * w, x + (i + .5) * w
        p.box(a + 9 * s, y, w - 18 * s, h, mix(AMBER, WHITE, .55) if hot == i else mix(back, INK, .5), 8, INK, 5)
        if num is not None:
            p.box(cx - 52 * s, y + h + 14 * s, 104 * s, 74 * s, WHITE, 8, INK, 4)
            p.text(cx, y + h + 49 * s, num, round(58 * s), INK, count=False)
        b = bowls[i]
        if b:
            to_(p, cx, y + h - 68 * s - 330 * s * (1 - b), 1.02 * s, b == 1)
        f = latch[i]
        px, py = a + 26 * s, y + 92 * s
        ang = -math.pi / 2 * (1 - f)
        L = go(76, 178, f) * s
        p.line([(px, py), (px + L * math.cos(ang), py + L * math.sin(ang))], INK, round(36 * s))
        p.line([(px, py), (px + L * math.cos(ang), py + L * math.sin(ang))], GREEN if f == 1 else mix(FADE, WHITE, .3), round(24 * s))
        p.disc(px, py, 14 * s, INK)


def dien(p, on, x=60, y=180, w=1800, h=850):
    """Tắt đèn thì phủ mảng tối phía sau."""
    p.toi = not on
    if not on:
        toi(p, x, y, w, h)


def bong_do(p):
    """Màu bóng đổ, theo nền sáng hay nền tối."""
    return mix(TOI, INK, .6) if getattr(p, "toi", False) else mix(PAPER, INK, .27)


def keu(p, x, y, r=150, color=AMBER, n=8, t0=0.0):
    """Nét tỏa ra quanh một thứ vừa được nhấn."""
    for i in range(n):
        a = i * 2 * math.pi / n + t0
        k = 1 + .08 * math.sin(p.t * 8)
        if not 180 < y + r * 1.25 * math.sin(a) < 1030:  # Không chạm nhãn cảnh, không ra mép dưới.
            continue
        p.line([(x + r * k * math.cos(a), y + r * k * math.sin(a)), (x + r * 1.25 * k * math.cos(a), y + r * 1.25 * k * math.sin(a))], color, 10)


def khay(p, x, y, s=1.0, color=BLUE, hot=False):
    """Khay bánh mì ba ổ; viền theo màu của người bưng."""
    for i in (-1, 0, 1):
        p.d.ellipse([v * S for v in (x + (i * 74 - 42) * s, y - 40 * s, x + (i * 74 + 42) * s, y + 24 * s)], HOP if not hot else mix(HOP, AMBER, .5), INK, max(3, round(4 * s)) * S)
        for j in (-1, 1):
            p.line([(x + (i * 74 + j * 14 - 6) * s, y - 20 * s), (x + (i * 74 + j * 14 + 6) * s, y - 4 * s)], mix(HOP, WHITE, .5), max(3, round(5 * s)))
    p.box(x - 130 * s, y + 12 * s, 260 * s, 26 * s, color, 8 * s, INK, max(3, round(5 * s)))


def lo(p, x, y, s=1.0, on=True, tray=None):
    """Lò nướng, chỉ một ngăn vừa một khay."""
    p.box(x - 200 * s + 9, y - 170 * s + 12, 400 * s, 340 * s, mix(PAPER, INK, .25), 20)
    p.box(x - 200 * s, y - 170 * s, 400 * s, 340 * s, NIGHT, 20, INK, 7)
    for i in range(3):
        p.disc(x + (-120 + i * 56) * s, y - 132 * s, 14 * s, AMBER if on else FADE, INK, 3)
    p.box(x - 170 * s, y - 96 * s, 340 * s, 220 * s, mix(AMBER, RED, .25 + .1 * math.sin(p.t * 5)) if on else mix(NIGHT, INK, .5), 12, INK, 6)
    if on:
        for i in range(5):
            h = (34 + 10 * math.sin(p.t * 10 + i * 2)) * s
            a = x + (-120 + i * 60) * s
            p.poly([(a - 18 * s, y + 120 * s), (a, y + 120 * s - h), (a + 18 * s, y + 120 * s)], AMBER)
    if tray:
        khay(p, x, y + 26 * s, s, tray, True)


# ---- Từng cảnh ----------------------------------------------------------------

def scene_bowl_touches_table(p, v, u, L):
    q = p.q
    k = p.stage(5, 7, 9, 11, 13, 14)
    if k == 0:
        dark = q > .62
        dien(p, not dark)
        if not dark:
            den_tran(p, True)
        else:
            set_(p, 960, 330, .8 if q < 1 else .5)
        f, g = A(p, .1, .3), A(p, .42, .15)
        ai(p, "chi16", 1320, 420, 1.3, 0, -1 if q < 2 else 0)
        # Khoa: đặt tô xuống, rồi buông tay.
        back = q > 3.05
        nguoi(p, "khoa", 640, 420, 1.3, -1 if q > 4 else 0, -1 if back and q < 4 else 1)
        ban_an(p, 1150, 780, 1240)
        bx, by = go(880, 1160, f), go(600, 712, f)
        if 1 <= q < 2:
            quang(p, bx, by, 120 + 14 * math.sin(p.t * 6), mix(TOI, AMBER, .55))
        to_(p, bx, by, 1.15)
        if q < 3.05:
            ex, ey = go(bx - 88, 850, g), go(by + 4, 610, g)
            chi_tay(p, "khoa", 640, 420, ex, ey, 1.3)
        if q >= 2:
            p.ticket(1430, 742, 16, 1.05)
            d = 44 * A(p, 2.45, .3)  # Tách sẵn đôi đũa.
            for i in (-1, 1):
                p.line([(1610 + i * (8 + d), 760), (1625 + i * (8 + d * 1.5), 560)], mix(WOOD, INK, .3), 13)
            ban_tay(p, 1610 - 8 - d, 700, 1.1)
            ban_tay(p, 1622 + 8 + d, 700, 1.1)
        if back:  # Chỉ còn quay vào báo.
            so_mo(p, 90, 300, 250, (16,), None, 150)
            w = A(p, 3.2, .4)
            reng(p, 215, 620, 1.25, False)
            if q < 4:
                p.line([(510, 640), (go(510, 330, w), 640)], AMBER, 12)
                if w > .9:
                    p.poly([(300, 640), (340, 615), (340, 665)], AMBER)
            else:
                p.line([(510, 640), (450, 640)], AMBER, 12)
                p.tick(410, 640, 46, False)
    elif k == 1:
        if q < 6:  # Nhớ lại lời hỏi bên nồi bò kho.
            p.box(230, 200, 1460, 790, WHITE, 120, FADE, 8)
            nguoi(p, "khoa", 520, 440, 1.2, 0, 1)
            nguoi(p, "ban", 1400, 440, 1.2, 0, -1)
            noi_kho(p, 960, 800, 1.35)
            f = A(p, 5.35, .15)
            if f:
                to_(p, 745, 400, .9 * f, False)
            if q > 5.6:
                reng(p, 1065, 395, .9, False)
            if q > 5.75:
                set_(p, 905, 400, .7)
            if q > 5.88:
                hoi(p, 1205, 390, 120)
        else:
            dien(p, False)
            set_(p, 960, 330, .9 + .1 * math.sin(p.t * 20))
            nguoi(p, "khoa", 620, 450, 1.35, -1, 1)
            ban_an(p, 1240, 780, 900)
            quang(p, 1240, 700, 150 * A(p, 6.1, .3), mix(TOI, AMBER, .5))
            to_(p, 1240, 700, 1.35)
    elif k == 2:
        if q < 8:
            den_tran(p, True)
            f = A(p, 7.1, .5)
            on = q > 7.68
            bep_x = 1130
            nguoi(p, "son", go(420, 900, f), 430, 1.3, 0, 1)
            noi_(p, bep_x + 130, 700, 1.5, on)
            lua(p, bep_x + 130, 740, 340, on, 1.4)
            if f > .95:
                chi_tay(p, "son", 900, 430, 1100, 800, 1.3)
            if q > 7.68:
                keu(p, bep_x + 130, 690, 230)
        else:
            nguoi(p, "son", 420, 430, 1.25, 0, 1)
            so_mo(p, 700, 250, 520, (14, 15, 16, 17), None, 160, (16,) if q > 8.3 else ())
            if q > 8.3:
                r = 46 + 5 * math.sin(p.t * 6)
                p.box(1130, 250 + 20 + 160 * 2.5 - 28, 56, 56, WHITE, 8, FADE, 5)
                p.disc(1158, 250 + 20 + 400, r, None, RED, 9)
            if q > 8.62:
                noi_(p, 1540, 640, 1.35)
                lua(p, 1540, 676, 310, True, 1.3)
    elif k == 3:
        f = A(p, 9.05, .5)
        ai(p, "chi16", 960, 410, 1.4, 1 if q > 10 else 0, 0 if q > 10 else go(1, 0, f))
        ban_an(p, 960, 780, 1300)
        to_(p, go(960, 830, f), 706, 1.2)
        to_(p, go(1900, 1090, f), go(560, 706, f), 1.2)
        if q < 9.75:
            x = go(1960, 1600, A(p, 9.02, .3))
            nguoi(p, "son", x, 430, 1.15, 1, -1)
        if q > 10:
            chu(p, 1420, 290, "khuyến mãi hả em?", 64, tail=(1080, 420))
            nguoi(p, "khoa", 330, 440, 1.2, -1, 1)
    elif k == 4:
        if q < 12:
            f = A(p, 11.1, .3)
            nguoi(p, "khoa", 960, 440 - 14 * abs(math.sin(p.t * 5)) * f, 1.5, 0, 0)
            for i in (-1, 1):  # Xắn tay áo.
                ban_tay(p, 960 + i * 190, go(850, 620, f), 1.6)
                if f == 1:
                    keu(p, 960 + i * 190, 620, 52, AMBER, 8)
        else:
            nod = lambda i: 16 * abs(math.sin(p.t * 4 + i * .7)) if q > 12.5 else 0
            for i, ten in enumerate(("son", "chi", "sep", "ban")):
                nguoi(p, ten, 260 + i * 270 + (440 if i > 1 else 0), 560 + nod(i), 1.0, 1, 1 if i < 2 else -1)
            nguoi(p, "khoa", 960, 460, 1.2, 1, 0)
            f = A(p, 12.05, .3)
            p.disc(960, 250 - 10 * f, 44 * f, AMBER, INK, 5)
            if q > 12.55:
                for i in range(4):
                    p.tick(260 + i * 270 + (440 if i > 1 else 0), 380, 38)
    elif k == 5:
        ai(p, 4, 960, 440, 1.3, -1, math.sin(p.t * 1.6))
        ban_an(p, 960, 780, 1100)
        cho_trong(p, 960, 700, 1.3)
        if q > 13.45:
            hoi(p, 1300, 420, 210)
    else:
        f = A(p, 14.1, .3)
        for i, x in enumerate((520, 1400)):
            p.box(x - 370 + 9, 262, 740, 700, mix(PAPER, INK, .22), 26)
            p.box(x - 370, 250, 740, 700, WHITE if i == 0 or q > 15 else mix(PAPER, INK, .1), 26, INK if i == 0 or q > 15 else FADE, 7)
        ai(p, "chi16", 520, 420, 1.0, 0, 0)
        p.box(230, 720, 580, 40, WOOD, 12, INK, 5)
        to_(p, 420, 656, 1.0)
        to_(p, 620, 656, 1.0 * max(.01, f))
        p.disc(620, 660, 92, None, RED, 9)
        if q < 15:
            hoi(p, 1400, 600, 260)
        else:
            canh_cua(p, 1225, 620, .6)
            n = 1 + int(5 * A(p, 15.1, .7))
            for i in range(n):
                ai(p, i, 1462 + (i % 3) * 110, 470 + (i // 3) * 250, .48, -1, -1)


# Đường đi của đơn: chỗ đặt mốc trên trục ngang.
CAM, NAU, BUNG, BAO = 420, 960, 1500, 1566


def hang_tren(p, y, red=1.0, icons=4, s=1.0):
    marks = [(CAM, "cam", "cầm", 0), (NAU, "nau", "nấu", 0), (BUNG, "bung", "bưng", -86 * s), (BAO, "bao", "báo", 92 * s)][:icons]
    duong(p, 330, 1760, y, marks, [(BUNG, BUNG + (BAO - BUNG) * red, DO)] if red else (), s=s)


def ket(p, x, y, n, ok, s=.62):
    """Khách nhận được mấy tô."""
    if n == 0:
        cho_trong(p, x, y, s)
    for i in range(n):
        p.bowl(x + (i - (n - 1) / 2) * 118 * s, y, s)
    p.tick(x + (54 + 59 * max(n, 1)) * s, y - 40 * s, 24, ok)


def scene_narrow_gap(p, v, u, L):
    q = p.q
    k = p.stage(2, 6, 11, 12, 13)
    if k == 0:
        f = A(p, .1, .55)
        trang(p, 1720, 260, 54)
        nguoi(p, "ban", 1240, 440, 1.25, 0, -1)
        nguoi(p, "khoa", go(200, 640, f), 440, 1.25, 0 if q < 1 else -1, 1)
        p.box(980, 780, 520, 44, WOOD, 12, INK, 6)
        lap(p, 1240, 690, .9)
        if q > 1.1:
            p.box(760, 200, 400, 180, WHITE, 60, INK, 6)
            set_(p, 860, 290, .55)
            if q > 1.45:
                for i in range(2):
                    g = A(p, 1.45 + .15 * i, .12)
                    if g:
                        p.bowl(970 + i * 110, 280, .8 * g)
    elif k == 1:
        y = 540
        n = 4 if q > 2.7 else 1 + int((q - 2.1) / .17) if q > 2.1 else 1
        hang_tren(p, y, 1 if q > 5.45 else 0, clamp(n, 1, 4), 1.35)
        f = A(p, 2.7, .28)  # Thẻ 16 đi hết đường.
        if q < 3 and f:
            p.disc(go(CAM, BAO, f), y, 26, AMBER, INK, 5)
        for a, x, res, ok in ((3, CAM + 170, 1, True), (4, NAU, 1, True), (5, (BUNG + BAO) / 2, 2, False)):
            if q < a:
                continue
            g = A(p, a + .08, .2)
            now = q < a + 1
            p.disc(x, y, 30, AMBER if ok else RED, INK, 5)
            if now or a == 5:
                set_xuong(p, x, y, g, .62 if ok else .5)
            if a == 4 and now and q > 4.35:  # Nồi đổ, nấu lại nồi khác.
                h = A(p, 4.35, .2)
                p.d.ellipse([w * S for w in (NAU + 130, 460, NAU + 130 + 200 * h, 500)], mix(AMBER, WHITE, .3), INK, 4 * S)
            if g == 1 and q > a + (.5 if a < 5 else .3):
                ket(p, x, 760, res, ok, 1.1)
        if q > 5.45:
            p.disc((BUNG + BAO) / 2, y, 70 + 8 * math.sin(p.t * 6), None, RED, 10)
        if q > 5.6:
            nguoi(p, "khoa", 1230, 760, .7, -1, 1)
    elif k == 2:
        y1, y2 = 400, 820
        hang_tren(p, y1)
        f = A(p, 6.2, .5)
        r = A(p, 7.08, .3)
        som = 680  # Cầm đơn, báo luôn, rồi mới nấu và bưng.
        marks = [(CAM, "cam", "cầm", 0), (som, "bao", "báo", 0), (1060, "nau", "nấu", 0), (BUNG, "bung", "bưng", 0)]
        if q < 7:
            nguoi(p, "son", go(-200, 200, A(p, 6.02, .3)), 700, .85, 0, 1)
        n = 4 if q > 6.75 else int(4 * clamp((q - 6.3) / .45))
        if n:
            duong(p, 330, 1760, y2, marks[:n], [(som, som + (BUNG - som) * r, DO)] if r else ())
        if 7.35 < q < 8:
            for i, x in enumerate((810, 925, 1205, 1360)):
                g = A(p, 7.35 + i * .1, .1)
                set_xuong(p, x, y2, g, .42)
            if q > 7.75:
                cho_trong(p, 1660, 700, .95)
        if 8 <= q < 9:
            a = A(p, 8.1, .3)
            p.box(BUNG - 26, y1 - 52, BAO - BUNG + 52, 104, None, 20, AMBER, round(12 * a) or 1)
            for i in range(3):  # Mấy bước chân.
                if q > 8.4 + i * .15:
                    p.d.ellipse([w * S for w in (1480 + i * 44, y1 + 74 + (i % 2) * 26, 1512 + i * 44, y1 + 92 + (i % 2) * 26)], INK)
        if 9 <= q < 10:
            a = A(p, 9.1, .5)
            p.box(som - 26, y2 - 52, (BUNG - som + 52) * a, 104, None, 20, AMBER, 12)
        if q >= 10:  # Cú tắt do mình đặt tay vào; ngoài đời thì không biết bao lâu mới trúng.
            for i, (x, y) in enumerate(((CAM + 170, y1), (NAU, y1), (1533, y1), (850, y2), (1280, y2))):
                g = A(p, 10.05 + i * .06, .15)
                if g:
                    set_xuong(p, x, y, g, .42)
                    if q < 10.65:
                        ban_tay(p, x + 6, y - 150 - 80 * (1 - g), 1.3)
            if q > 10.65:
                hoi(p, 1700, 620, 170)
    elif k == 3:
        nguoi(p, "khoa", 480, 440, 1.35, 1, 1)
        a = A(p, 11.1, .25)
        p.box(860, 540, 860, 70, XAM, 35, INK, 6)
        p.box(1420, 540, 62, 70, DO, 0)
        for x in (1420, 1482):
            p.line([(x, 515), (x, 635)], RED, 9)
        for i in range(3):  # Tia sét rơi trật hết.
            g = (p.t * .45 + i / 3) % 1
            set_(p, (940, 1130, 1640)[i], go(240, 440, g), .5)
        if a:
            for i in range(2):
                p.disc(640 + 60 * i + 30 * a, 560 - 22 * i, 14 + 10 * i, mix(FADE, WHITE, .4))
    elif k == 4:
        nguoi(p, "ban", 420, 440, 1.3, 0, 1)
        for i in range(4):
            f = A(p, 12.05 + i * .17, .14)
            if f:
                x = 790 + i * 280
                p.ticket(x, 460, 13 + i, 1.7 * max(.05, f))
                if f == 1:
                    reng(p, x, 700, .95, q < 12.2 + i * .17)
    else:
        nguoi(p, "ban", 340, 440, 1.2, -1, 1)
        for i in range(10):
            f = A(p, 13.03 + i * .045, .1)
            if f:
                p.ticket(660 + i % 5 * 195, 420 + i // 5 * 200, 11 + i, 1.45 * max(.05, f))
        p.box(545, 330, 1010, 390, None, 26, INK, 7)
        if q > 13.6:
            reng(p, 1710, 540, 1.25)


def me_muoi(p, y, upto, red=None, bolt=0.0, ribbon=False, dark=False, x0=240, dx=146, bell=False, look=None):
    """Mẻ mười đơn 11 tới 20 theo thời gian, chuông ở cuối mẻ."""
    p.box(x0 - 150, y - 27, 1710, 54, XAM, 27, INK, 5)
    ink = WHITE if getattr(p, "toi", False) else INK
    if red:
        a, b = x0, go(x0, x0 + 10 * dx + 20, red)
        p.d.rectangle([v * S for v in (a, y - 23, b, y + 23)], DO)
        p.line([(a, y - 46), (a, y + 46)], RED, 8)
        if red == 1:
            p.line([(b, y - 46), (b, y + 46)], RED, 8)
    for i in range(10):
        x, g = x0 + i * dx, clamp(upto - i)
        p.text(x, y + 80, 11 + i, 62, ink if g else FADE, count=False)
        if g:
            to_(p, x, y - 108 - 60 * (1 - g), .88, i == int(upto) - 1)
            p.line([(x, y - 48), (x, y - 27)], ink, 5)
        elif upto and dark:
            cho_trong(p, x, y - 108, .7, FADE)
    x = x0 + 10 * dx + 20
    reng(p, x, y - 110, .95, bell)
    if ribbon:
        a = x0 - 95
        p.poly([(a - 22, y - 190), (a + 22, y - 190), (a + 22, y + 58), (a, y + 34), (a - 22, y + 58)], GREEN)
        p.text(a, y + 100, 10, 62, WHITE if getattr(p, "toi", False) else GREEN, count=False)
    if look is not None:  # Khoa đi theo tô đang bưng.
        mat(p, "khoa", x0 + dx * clamp(upto - 1, 0, 9), y - 335, 54, look, 1)
    if bolt:
        set_xuong(p, x0 + 5.5 * dx, y, bolt, .8)


def scene_six_doubles(p, v, u, L):
    q = p.q
    k = p.stage(3, 6, 7, 9, 10, 11, 13, 15, 16)
    if k == 0:
        if q < 1:
            me_muoi(p, 720, 10 * clamp((q - .08) / .7), None, bell=q > .82, look=1 if q > .82 else 0)
        elif q < 2:
            r = clamp((q - 1.12) / .75)
            me_muoi(p, 720, 10 if r == 1 else 10 * r + 1, r, bell=r == 1, look=0)
        else:
            dark = q > 2.55
            dien(p, not dark)
            me_muoi(p, 720, 6, .555, A(p, 2.5, .15), True, True, look=-1 if dark else 0)
            g = A(p, 2.12, .2)
            if g and not dark:
                keu(p, 145, 640, 120 * g, AMBER, 10)
    elif k == 1:
        if q < 4:
            cnt = [1 + clamp((q - 3.25 - i * .09) / .12) for i in range(6)]
            ban_dai(p, cnt, 760, s=1.0, mood=0)
        elif q < 5:
            for i, m in ((1, 0), (3, 0)):
                ai(p, i, 420 if i == 1 else 1500, 480, .95, 0, 1 if i == 1 else -1)
            ai(p, 2, 960, 430, 1.35, 0, 0)
            ban_an(p, 960, 780, 1500)
            for x in (420, 960, 1500):
                for i in (-1, 1):
                    to_(p, x + i * 82, 712, 1.05)
            chu(p, 1430, 270, "tính tiền không anh?", 62, tail=(1070, 420))
        else:
            ban_dai(p, [2] * 6, 640, s=.92, nums=int(6 * clamp((q - 5.1) / .6) + 1e-6))
    elif k == 2:  # Khoa bực, Kafka cứ chìa thẻ.
        nguoi(p, "khoa", 380, 440, 1.3, -1, 1)
        may_chu(p, 1500, 420, 1.15, 0)
        for i in (0, 1):  # Khói bốc trên đầu.
            g = (p.t * .9 + i * .5) % 1
            p.disc(300 + i * 160, 250 - 40 * g, 20 + 14 * g, mix(FADE, PAPER, g))
        f = clamp((q - 6.1) / .5)
        the6(p, 690, 800, 190, 0, 1.45, f=f)
        if q > 6.75:
            hoi(p, 960, 430, 190)
    elif k == 3:  # Đứng sau vách, cùng phía với Kafka.
        a = A(p, 7.05, .4)
        wx = go(960, 1240, a)
        p.box(wx + 60, 200, 1860 - wx - 60, 810, mix(PAPER, NIGHT, .3) if q < 8 else mix(PAPER, NIGHT, .1), 20)
        if 7.5 < q < 8:
            hoi(p, 1570, 580, 260, WHITE)
        tuong(p, wx, 190, 830)
        may_chu(p, go(300, 330, a), 430, 1.0, 0)
        mid = so_mo(p, 620, 240, 460, SAU, 0, 116)
        if q >= 8:
            for i in range(6):
                if q > 8.12 + i * .1:
                    p.text(1030, mid(i), "?", 84, RED, count=False)
            f = A(p, 8.1, .2)  # Bên kia vách: người no, người chưa có gì.
            ai(p, 1, 1560, 330, .9, 1, 0)
            p.box(1380, 545, 360, 34, WOOD, 10, INK, 5)
            to_(p, 1560, 490, .85)
            if q > 8.4:
                ai(p, 4, 1560, 740, .9, -1, 0)
                p.box(1380, 955, 360, 34, WOOD, 10, INK, 5)
                cho_trong(p, 1560, 900, .85)
    elif k == 4:
        tuong(p, 760, 190, 830)
        may_chu(p, 380, 500, 1.2, 0)
        for i, n in enumerate(SAU):
            f = A(p, 9.05 + i * .11, .25)
            if f:
                p.ticket(go(620, 1040 + i % 3 * 280, f), go(520, 420 + i // 3 * 260, f), n, 1.9)
    elif k == 5:
        ai(p, 4, 1240, 430, 1.35, -1, -1)
        ban_an(p, 1240, 780, 900)
        cho_trong(p, 1240, 700, 1.25)
        f = A(p, 10.3, .4)
        may_chu(p, 340, 480, .95, 0)
        p.ticket(go(620, 860, f), 660, 15, 1.7)
    elif k == 6:
        may_chu(p, 470, 480, 1.15, 1 if q > 11.4 else 0)
        p.ticket(470, 830, 16, 1.9)
        if q > 11.45:
            p.tick(640, 760, 46)
        nguoi(p, "khoa", 1380, 430 + 14 * abs(math.sin(p.t * 4)) * (11.5 < q < 12), 1.3, 1 if 11.5 < q < 12 else 0, -1 if q < 12 else 0)
        if q > 12.1:
            f = A(p, 12.1, .25)
            to_(p, 1380, go(880, 760, f), 1.4)
            for i in (-1, 1):
                ban_tay(p, 1380 + i * 118, go(890, 770, f), 1.5)
            if q > 12.45:
                p.line([(1230, 880), (1230 + 300 * A(p, 12.45, .2), 700)], RED, 20)
    elif k == 7:
        lap(p, 520, 640, 1.9)
        for i in (-1, 1):  # Phần mềm của bạn có mắt nhìn ra bàn.
            p.disc(520 + i * 80 + 18, 590, 20, INK)
        p.line([(470, 690), (520, 704), (570, 690)], INK, 9)
        p.box(1130, 760, 560, 44, WOOD, 12, INK, 6)
        f = A(p, 13.1, .25)
        to_(p, 1410, go(420, 680, f), 1.35)
        if q < 14:
            for i in range(int(8 * clamp((q - 13.4) / .3))):
                p.line([(840 + i * 56, 610 + i * 8), (868 + i * 56, 614 + i * 8)], GREEN, 10)
            if q > 13.75:
                p.tick(1600, 640, 46)
        else:
            g = A(p, 14.1, .35)
            p.box(520 - 200 * g, 330 - 90 * g, 400 * g, 180 * g, WHITE, 60, INK, 6)
            if g > .9:
                p.text(520, 326, 16, 110, MUC, count=False)
                p.disc(520, 446, 13, WHITE, INK, 5)
    elif k == 8:
        dark = q > 15.28
        p.box(110, 230, 860, 740, TOI if dark else mix(WOOD, WHITE, .5), 30, INK, 7)
        g = 1 - A(p, 15.3, .15)
        lap(p, 540, 740, 1.4, not dark)
        if not dark:
            p.box(360, 330, 360, 170, WHITE, 60, INK, 6)
            p.text(540, 412, 16, 110, MUC, count=False)
        else:
            set_(p, 540, 430, .8)
            for i in range(9):  # Chữ trong đầu tan thành bụi.
                h = clamp((q - 15.3) / .4)
                p.disc(540 + (i - 4) * 50, 420 - 90 * h * (1 + i % 3), 12 * (1 - h), FADE)
        if q > 15.6:
            f = A(p, 15.6, .2)
            giay(p, go(2100, 1410, f), 600, 1.35, (16,))
            keu(p, 1410, 600, 390, AMBER, 12) if f == 1 else None
    else:
        canh_cua(p, 1180, 620, .98)
        f = A(p, 16.3, .35)
        x = go(700, 1000, f)
        nguoi(p, "khoa", go(560, 720, f), 440, 1.25, 1 if f == 1 else 0, 1)
        giay(p, go(840, 1230, f), go(760, 520, f), .92, (), tape=f == 1)
        chi_tay(p, "khoa", go(560, 720, f), 440, go(720, 1030, f), go(800, 660, f), 1.25)


def scene_paper_on_the_door(p, v, u, L):
    q = p.q
    k = p.stage(2, 4, 7, 8, 10, 11, 12, 13, 14, 15)
    if k == 0:
        giay(p, 1340, 590, 1.45, (11,) if q > .72 else (), hot=11 if q > 1.45 else None)
        if q < 1:
            p.box(200, 770, 720, 46, WOOD, 12, INK, 6)
            f = A(p, .1, .3)
            to_(p, 560, go(480, 690, f), 1.35)
            g = A(p, .42, .3)
            if g:
                but(p, go(900, 1290, g) + (12 * math.sin(p.t * 25) if .6 < q < .75 else 0), go(560, 470, g), 1.5)
        else:
            nguoi(p, "khoa", 330, 420, 1.15, 0, 1)
            f, g = A(p, 1.05, .25), A(p, 1.7, .25)
            p.ticket(go(500, 820, f), go(740, 480, f) + 460 * g, 11, 2.0)
            if 1.3 < q < 1.75:
                lens(p, 1215 + 10 * math.sin(p.t * 4), 475, 110)
            if q > 1.5:
                p.tick(960, 400 + 460 * g, 44)
    elif k == 1:
        dark = q > 3.55
        dien(p, not dark)
        n = 5 * clamp((q - 2.12) / .75) if q < 3 else 5
        b16, w16 = A(p, 3.08, .15), q > 3.35
        cnt = [clamp(n * 1.25 - i) if q < 3 else 1 for i in range(5)] + [b16]
        ban_dai(p, cnt, 890, s=.84, folk=False, empty=False, light=not dark)
        giay(p, 960, 465, 1.02, [11 + i for i in range(5) if n > i + .5 or q > 2.9] + [16] * w16, dark=dark)
        nguoi(p, "khoa", 430, 350, 1.0, -1 if dark else 0, 1)
        if 3.2 < q < 3.5:
            but(p, 1050, 640, 1.2)
        x = 1500
        reng(p, x, 440, 1.5, False)
        if q > 3.6:
            p.tick(x + 90, 530, 50, False)
            set_(p, 1240, 330, .6)
    elif k == 2:
        may_chu(p, 1600, 400, .95, 0)
        giay(p, 960, 450, 1.0, SAU, hot=(11 if 5.25 <= q < 5.6 else 12 if 5.6 <= q < 6 else None))
        if q < 5:
            the6(p, 250, 830, 285, 0, 1.6, f=clamp((q - 4.2) / .6))
            nguoi(p, "son", 330, 400, 1.05, 0, 1)
        elif q < 6:
            nguoi(p, "son", 330, 400, 1.05, 0, 1)
            for i, n in enumerate(SAU):
                done = q > (5.4, 5.75, 9, 9, 9, 9)[i]
                p.ticket(250 + i * 285, 830, n, 1.6, mix(GREEN, WHITE, .75) if done else WHITE)
                if done:
                    p.tick(250 + i * 285 + 80, 770, 32)
        else:
            nguoi(p, "son", 330, 400, 1.05, 1, 1)
            for i, n in enumerate(SAU):
                f = A(p, 6.05 + i * .06, .12)
                p.ticket(250 + i * 285, 830, n, 1.6, mix(GREEN, WHITE, .75) if f == 1 or i < 2 else WHITE)
                if f == 1 or i < 2:
                    p.tick(250 + i * 285 + 80, 770, 32)
            if q > 6.5:  # Chảo nằm nguội.
                chao_(p, 640, 610, .8, False)
                p.box(540, 664, 200, 24, NIGHT, 8, INK, 4)
    elif k == 3:
        ban_dai(p, L.ban["so-co"], 640, s=.92, mood=1, nums=int(6 * clamp((q - 7.1) / .5) + 1e-6))
    elif k == 4:
        if q < 9:
            nguoi(p, "khoa", 430, 440, 1.25, -1 if q < 8.7 else 1, 1)
            shake = 14 * math.sin(p.t * 9) if q > 8.75 else 0
            may_chu(p, 1440 + shake, 480, 1.35, 1 if q > 8.75 else 0)
            if q > 8.3:
                hoi(p, 800, 330, 170) if q < 8.75 else p.tick(860, 450, 70)
        else:
            f, g = A(p, 9.1, .2), A(p, 9.5, .35)
            x = go(960, 640, g)
            if g:
                so_(p, go(2100, 1400, g), 540, TIM, 2.2)
                day(p, go(2100, 1400, g) + 160, 640, 1.6)
            p.ticket(x, 520, 16, 3.4 - .6 * g, mix(GREEN, WHITE, .75) if f > .5 else WHITE)
            if f:
                p.tick(x + 200 - 34 * g, 390 + 20 * g, max(1, round(80 * f)))
            if g > .9:
                p.arrow(860, 1190, 540)
    elif k == 5:
        r = interp(q, (10.45, 0), (10.6, 6), (10.75, 6), (10.92, 10))
        mid = so_mo(p, 900, 215, 460, range(11, 21), r, 72, faded=round(r))
        nguoi(p, "khoa", 380, 430, 1.2, 1, 1)
        reng(p, 660, 620, 1.2, .15 < q - 10 < .8)
        may_chu(p, 1650, 520, .8, 1)
    elif k == 6:
        nguoi(p, "khoa", 520, 440, 1.25, 1, 1)
        nguoi(p, "ban", 1400, 440, 1.25, 1, -1)
        noi_kho(p, 960, 800, 1.35)
        f = A(p, 11.45, .25)
        if f < .5:
            hoi(p, 960, 400, 200)
        else:
            p.tick(960, 420, round(100 * f))
    elif k == 7:
        for i in range(2):
            f = A(p, 12.05 + i * .2, .2)
            if f:
                p.ticket(go(200, 560, f), 400 + i * 300, 16, 2.3)
        if q > 12.5:
            p.arrow(760, 1060, 550)
            ai(p, "chi16", 1400, 410, 1.25, 1, 0)
            ban_an(p, 1400, 760, 720)
            to_(p, 1400, 690, 1.25)
            if q > 12.75:
                p.tick(1580, 640, 44)
    elif k == 8:
        f = A(p, 13.4, .3)
        may_chu(p, 960 - 500 * f, 480 + 60 * f, 1.3 - .4 * f, 0)
        if q > 13.45:
            giay(p, go(2200, 1240, f), 590, 1.45, SAU)
            but(p, go(2500, 1600, f), 800, 1.9)
    elif k == 9:
        hit = max(0, math.sin((q - 14.1) * 14)) if q > 14.1 else 0
        nguoi(p, "khoa", 1100 + 16 * hit, 470 + 34 * hit, 1.35, 0 if hit < .3 else -1, -1)
        nguoi(p, "son", 660, 420, 1.35, 1, 1)
        chi_tay(p, "son", 660, 420, 960 + 16 * hit, 600 + 34 * hit - 90 * (1 - hit), 1.35)
        if hit > .4:
            keu(p, 960, 590, 90, RED, 8)
    else:
        if q < 16:
            nguoi(p, "khoa", 420, 440, 1.3, 0, 1)
            a, b = A(p, 15.35, .2), A(p, 15.6, .2)
            if not a:
                but(p, 1200, 720, 2.6, -1.0 + .12 * math.sin(p.t * 3))
            if a:
                the_chu(p, 980, 560, "bung", "bưng", 1.05 * a)
            if b:
                p.arrow(1155, 1265, 560)
                the_chu(p, 1450, 560, "ghi", "ghi", 1.05 * b)
        else:
            f = A(p, 16.08, .25)
            the_chu(p, 560 - 60 * f, 600, "bung", "bưng", 1.2)
            the_chu(p, 1360 + 60 * f, 600, "ghi", "ghi", 1.2)
            p.box(700, 575, 520, 50, DO, 0)
            for x in (700, 1220):
                p.line([(x, 545), (x, 655)], RED, 9)
            set_xuong(p, 960, 580, A(p, 16.25, .25), 1.15)
            if q > 16.6:
                hoi(p, 960, 800, 180)


def scene_write_first(p, v, u, L):
    q = p.q
    k = p.stage(1, 3, 4, 6, 8, 9, 10, 11)
    if k == 0:
        nguoi(p, "khoa", 560, 440, 1.4, -1, 1)
        nguoi(p, "ban", 1400, 440, 1.25, 0, -1)
        f = A(p, .15, .3)
        p.disc(760, 300, 70 * f, AMBER, INK, 6)
        if f == 1:
            p.text(760, 296, "!", 96, INK)
        if q > .5:  # Bạn vừa mở miệng, giơ tay lên thì đã muộn.
            ban_tay(p, 1230, 700, 1.7)
            p.disc(1400, 502, 16, INK)
    elif k == 1:
        dark = q > 1.55
        dien(p, not dark)
        if dark:
            set_(p, 960, 330, .8)
        f = A(p, 1.1, .3)
        ban_an(p, 560, 800, 760)
        to_(p, 560, go(480, 722, f), 1.5)
        p.ticket(800, 760, 16, 1.1)
        giay(p, 1350, 600, 1.35, SAU[:5], dark=dark)
        g = A(p, 1.4, .15)
        fall = A(p, 2.3, .4)
        if q < 2:
            but(p, go(1640, 1500, g), go(560, 700, g), 1.7)
        else:  # Ngòi bút còn cách giấy một chút.
            wob = 8 * math.sin(p.t * 5)
            p.d.ellipse([w * S for w in (1385, 712, 1555, 822)], None, RED, 9 * S)
            but(p, 1550 + wob, 690, 1.7)
    elif k == 2:
        c = [1] * 5 + [1 + clamp((q - 3.4) / .25)]
        ban_dai(p, c, 640, s=.92, mood=(1, 1, 1, 1, 1, 0), hot=5 if q > 3.4 else None, nums=6 if q > 3.72 else int(5 * clamp((q - 3.08) / .3) + 1e-6))
    elif k == 3:
        a, b, c = 480, 960, 1440
        h = A(p, 5.15, .35)
        y = 640
        duong(p, 240, 1680, y, [(a, "bung", "bưng", 0), (b, "ghi", "ghi", 0), (c, "bao", "báo", 0)] if q > 5 else [(a, "bung", "bưng", 0), (c, "bao", "báo", 0)],
              [(a, c, DO)] if q < 5 else [(go(b, a, h) if q > 5 else a, go(c, b, h), DO)], 70, 1.5)
        x = 960 if q < 5 else go(1200, 720, h)
        set_xuong(p, x, y, 1, .85)
    elif k == 4:
        if q < 7 and q < 6.6:
            f = (q - 6) * 2.6 % 1
            left = int((q - 6) * 2.6) % 2
            x = go(520, 1400, f) if not left else go(1400, 520, f)
            nguoi(p, "khoa", x, 440 + 10 * abs(math.sin(p.t * 8)), 1.35, 0, -1 if left else 1)
            for i in range(5):
                p.d.ellipse([w * S for w in (560 + i * 190, 890 + i % 2 * 26, 610 + i * 190, 912 + i % 2 * 26)], FADE)
        else:
            f = A(p, 6.68, .3)
            nguoi(p, "khoa", 330, 420, 1.15, 1, 1)
            if q < 7:
                ban_tay(p, 540, 560, 1.7)
                keu(p, 540, 560, 60, AMBER, 8)
            x1, x2 = go(820, 1420, f), go(1420, 820, f)
            lift = 170 * math.sin(math.pi * f)
            if q < 7:
                the_chu(p, x1, 590 + lift, "bung", "bưng", 1.15)
                the_chu(p, x2, 590 - lift, "ghi", "ghi", 1.15)
            else:
                a, b = A(p, 7.08, .3), A(p, 7.5, .3)
                the_chu(p, 820, 590, "ghi", "ghi", 1.15, GREEN if a == 1 else INK)
                the_chu(p, 1420, 590, "bung", "bưng", 1.15, GREEN if b == 1 else INK)
                if a == 1:
                    p.arrow(1010, 1230, 590)
                    p.tick(960, 440, 44)
                if b == 1:
                    p.tick(1560, 440, 44)
    elif k == 5:
        giay(p, 1080, 590, 1.45, (16,), hot=16 if q > 8.4 else None)
        g = clamp((q - 8.15) / .7)
        x = interp(g, (0, 200), (.55, 700), (1, 440))
        p.ticket(x, 560, 16, 2.2)
        if g > .55:
            keu(p, 790, 560, 50, RED, 8)
        to_(p, 1620, 640, 1.5)
        p.box(1470, 736, 300, 40, WOOD, 12, INK, 6)
        if q > 8.6:
            p.tick(1730, 560, 46)
    elif k == 6:
        nguoi(p, "ban", 960, 440 + 18 * abs(math.sin(p.t * 4)) * (q > 9.4), 1.5, 1 if q > 9.4 else 0, 0)
        a = .5 + .5 * math.sin(p.t * 3)
        bieu(p, "ghi", 540, 560 - 20 * (a > .5), 1.6)
        bieu(p, "bung", 1400, 560 - 20 * (a <= .5), 1.6)
        if q > 9.45:
            p.tick(960, 235, 44)
    elif k == 7:
        nguoi(p, "ban", 480, 470, 1.15, 1, 1)
        nguoi(p, "son", 1240, 430 + 26 * abs(math.sin(p.t * 4.5)), 1.5, 1, -1)
        nguoi(p, "khoa", 850, 500, 1.0, 1, 0)
        p.tick(1500, 330, 60)
    else:
        canh_cua(p, 1180, 620, .98)
        f = A(p, 11.15, .4)
        n = 3 * clamp((q - 12.15) / .6) if q > 12.1 else 0
        giay(p, 1180, go(1250, 580, f), 1.3, (), title=n)
        nguoi(p, "khoa", 480, 440, 1.3, 1, 1)
        if q > 12:
            g = A(p, 12.8, .12)
            but(p, 1010 + 330 * clamp((q - 12.1) / .65) + 210 * g, 400 + 8 * math.sin(p.t * 22) * (1 - g) + 260 * g, 1.4)
            if q > 12.9:
                keu(p, 1180, 580, 390, AMBER, 12)
        elif f == 1:
            chi_tay(p, "khoa", 480, 440, 930, 420, 1.3)


def scene_empty_table(p, v, u, L):
    q = p.q
    k = p.stage(1, 3, 4, 6, 7, 8, 11, 13, 14, 17, 19, 20, 22, 23)
    if k == 0:
        flash = math.sin(p.t * 9) > .8
        p.box(300, 210, 1320, 760, mix(TOI, WHITE, .35 if flash else 0), 26, INK, 8)
        mua(p, 330, 240, 1260, 700, 40)
        f = (q * 1.8) % 1
        set_(p, 700, 430, 1.1 * (f < .5) + .01)
        set_(p, 1240, 480, 1.3 * (f > .45) + .01)
        p.box(948, 210, 24, 760, WOOD, 4, INK, 5)
    elif k == 1:
        canh_cua(p, 960, 620, .98)
        giay(p, 960, 590, 1.35, SAU[:5] if q > 2 else SAU[:max(0, int(6 * (q - 1.3)))], title=3)
        if q > 2:
            f = A(p, 2.1, .35)
            p.ticket(go(1950, 1530, f), 560, 16, 2.5)
        else:
            keu(p, 960, 590, 400, AMBER, 12) if q < 1.6 else None
    elif k == 2:
        p.box(1240, 230, 460, 420, mix(TOI, BLUE, .25), 16, INK, 7)
        mua(p, 1260, 250, 420, 380, 18)
        ai(p, "be", 800, 450, 1.35, 0, 1 if math.sin(p.t * 1.6) > -.3 else 0)
        ban_an(p, 800, 800, 1000)
        p.ticket(1080, 760, 16, 1.2)
        cho_trong(p, 800, 722, 1.1, FADE)
    elif k == 3:
        dark = q > 4.82
        dien(p, not dark)
        if q < 5:
            f, g = A(p, 4.08, .2), A(p, 4.55, .25)
            giay(p, 1420, 580, 1.15, SAU if q > 4.38 else SAU[:5], title=3, dark=dark)
            if q < 4.55:
                nguoi(p, "khoa", 760, 420, 1.3, 0, 1)
                noi_(p, 380, 720, 1.2)
                lua(p, 380, 750, 270, True, 1.2)
                but(p, go(1690, 1500, f) + (16 * math.sin(p.t * 16) if f == 1 else 0), go(640, 772, f), 1.5, -.75)
            else:
                cam(p, "khoa", 760, go(450, 420, g), 1.3, 0, -1)
        else:
            f = clamp((q - 5.1) / .45)
            nguoi(p, "khoa", 700, 450 + 60 * f, 1.3, -1, 1)
            chi_tay(p, "khoa", 700, 450 + 60 * f, 1010, 620 + 30 * f, 1.3)
            if f < 1:
                a = go(1060, 1310, f)
                to_(p, a, 560 - 140 * math.sin(math.pi * min(1, f * 1.1)) + 320 * f * f, 1.4, False)
            else:
                g = A(p, 5.55, .2)
                p.d.ellipse([w * S for w in (1310 - 330 * g, 872, 1310 + 330 * g, 960)], mix(AMBER, WHITE, .3), INK, 5 * S)
                for i in range(6):
                    p.line([(1060 + i * 90, 905 + 14 * math.sin(i)), (1120 + i * 90, 920 - 10 * math.sin(i * 2))], WHITE, 8)
                for a, b, c in ((1190, 850, .3), (1330, 842, -.2), (1440, 858, .5)):
                    p.poly([(a - 58, b), (a + 40, b - 34 + 40 * c), (a + 60, b + 44), (a - 20, b + 56)], RED)
            set_(p, 1560, 340, .7)
    elif k == 4:
        nguoi(p, "khoa", 460, 450, 1.35, 1, 1)
        p.box(860, 220, 900, 600, WHITE, 120, FADE, 8)
        for i, r in enumerate((22, 14)):
            p.disc(790 - i * 60, 560 + i * 14, r, WHITE, FADE, 5)
        may_chu(p, 1130, 480, .95, 1)
        f = A(p, 6.3, .35)
        p.ticket(go(1240, 1540, f), go(560, 480, f), 16, 1.9)
        if q > 6.75:
            p.tick(1650, 400, 42)
    elif k == 5:
        f = A(p, 7.1, .5)
        x = go(420, 1200, f)
        nguoi(p, "khoa", x, 440 + 8 * abs(math.sin(p.t * 9)) * (f < 1), 1.35, 1, 1)
        mx = 1480 if f < .97 else 1400
        cay_lau(p, mx, 330, 850)
        if f > .97:
            chi_tay(p, "khoa", x, 440, 1395, 560, 1.35)
    elif k == 6:
        if q < 9:
            on = q > 8.45
            nguoi(p, "son", 760, 430, 1.35, 0, 1)
            noi_(p, 1180, 720, 1.5, on)
            lua(p, 1180, 760, 340, on, 1.4)
            if q > 8.2:
                chi_tay(p, "son", 760, 430, 1010, 810, 1.35)
            if on:
                keu(p, 1180, 700, 230)
        else:
            may_chu(p, 1580, 420, 1.0, 0)
            nguoi(p, "son", 380, 420, 1.15, 0, 1)
            f = clamp((q - 9.1) / .6)
            h = clamp((q - 10.3) / .5)
            the6(p, 250, 830, 285, 0, 1.6, f=f, seen=int(6 * h + 1e-6))
            if q >= 10:  # Tờ giấy nhỏ, nhìn thoáng qua; chưa nhấn số nào.
                giay(p, 960, 440, .9, SAU, title=3)
    elif k == 7:
        bep(p, "son", 420, 420, 1.2)
        for i in range(4):
            f = A(p, 11.1 + i * .2, .2)
            if q < 12:
                if f:
                    x = 850 + i * 270
                    p.ticket(x, 400, 17 + i, 1.7 * max(.05, f))
                    if f == 1:
                        to_(p, x, 640, 1.15)
        if q >= 12:
            p.box(660, 760, 1200, 40, NIGHT, 14, INK, 5)
            for i in range(5):
                x = 700 + ((q - 12) * 520 + i * 260) % 1240
                if x < 1800:
                    to_(p, x, 688, 1.1)
    elif k == 8:
        p.box(420 + 9, 232, 1080, 720, mix(PAPER, INK, .25), 24)
        p.box(420, 220, 1080, 720, TOI, 24, INK, 8)
        roll = p.t * 1.6
        for i in range(9):
            cy = 290 + ((i * 74 - roll * 74) % 660)
            j = int((i * 74 - roll * 74) // 660) * -9 + i
            p.disc(490, cy, 12, GREEN)
            p.line([(530, cy), (680, cy)], mix(FADE, TOI, .35), 12)
            p.line([(720, cy), (900 + j * 97 % 420, cy)], mix(FADE, TOI, .5), 12)
        p.box(424, 224, 1072, 40, TOI, 20)
        p.box(424, 896, 1072, 40, TOI, 20)
        if q > 13.45:
            p.tick(1500, 260, 70)
    elif k == 9:
        be_mood = -1
        look = 14 * math.sin(p.t * 7) if 16.15 < q < 16.7 else 0
        ai(p, "be", 1160 + look, 450, 1.35, be_mood, -1 if q < 16 else 0)
        ban_an(p, 1160, 800, 1060)
        for i in range(4):  # Ống đũa.
            p.line([(1500 + i * 12, 720), (1490 + i * 18, 600)], mix(WOOD, INK, .3), 9)
        p.box(1480, 690, 74, 112, mix(BLUE, WHITE, .5), 10, INK, 5)
        p.box(822, 690, 62, 112, "#5A3022", 12, INK, 5)  # Chai nước tương.
        p.box(840, 652, 26, 44, "#5A3022", 4, INK, 5)
        p.box(836, 640, 34, 20, RED, 4, INK, 4)
        f = A(p, 14.05, .3)
        x = go(-160, 370, f)
        nguoi(p, "khoa", x, 440, 1.25, 0 if q < 16.4 else -1, 1)
        cay_lau(p, x + 175, 420, 870)
        if 15 <= q < 16:
            chu(p, 760, 250, "ăn xong rồi hả?", 62, tail=(480, 380))
        if q > 16.3:
            cho_trong(p, 1160, 724, 1.2 + .06 * math.sin(p.t * 6))
    elif k == 10:
        mid = so_mo(p, 250, 230, 520, SAU, 6, 116, (16,) if q > 17.35 else ())
        if q < 18:
            lx = 480
            lens(p, lx, interp(q, (17.1, mid(0)), (17.5, mid(5))), 84)
            nguoi(p, "khoa", 1300, 440, 1.3, 0, -1)
            if q > 17.65:
                p.tick(1010, 480, 64)
        else:
            may_chu(p, 1540, 420, .95, 0)
            for i in range(2):
                f = A(p, 18.1 + i * .35, .25)
                if f:
                    p.ticket(1010, 420 + i * 270, 16, 2.6 * max(.05, f))
    elif k == 11:
        may_chu(p, 340, 500, 1.05, 0)
        ai(p, "be", 1560, 440, 1.1, -1, -1)
        p.box(1340, 720, 440, 40, WOOD, 12, INK, 5)
        cho_trong(p, 1560, 656, 1.0)
        g = (p.t * .55) % 1
        x = interp(g, (0, 560), (.5, 830), (.62, 830), (1, 560))
        p.ticket(x, 560, 16, 1.7)
        p.box(930, 330, 200, 500, mix(PAPER, NIGHT, .55), 20, NIGHT, 6)  # Có gì đó chắn giữa đường, chưa biết là gì.
        hoi(p, 1030, 580, 200, WHITE)
    elif k == 12:
        if q < 21:
            canh_cua(p, 1360, 620, .9)
            f = A(p, 20.3, .3)
            nguoi(p, "khoa", go(420, 640, f), 440, 1.35, 0 if q < 20.6 else -1, -1 if q < 20.3 else 1)
            giay(p, 1355, 570, .8, SAU, title=3)
        else:
            z = A(p, 21.02, .25)
            s = go(.8, 1.62, z)
            may_chu(p, 250, 420, .72, 0)
            giay(p, 1130, 600, s, SAU, title=3, hot=16 if q > 21.35 else None)
            if q > 21.35:  # Kafka chìa thẻ 16, tờ giấy chặn lại.
                g = clamp((q - 21.4) / .3)
                x = interp(g, (0, 380), (.6, 660), (1, 560))
                p.ticket(x, 720, 16, 2.0)
                if g > .55:
                    h = A(p, 21.55, .08)
                    p.line([(830, 750), (go(830, 740, h), 740)], INK, 60)
                    p.line([(830, 750), (go(830, 740, h), 740)], GIAY, 46)
                    p.disc(go(830, 716, h), 736, 46, GIAY, INK, 6)
                    for i in range(4):
                        p.line([(716 - 24 + i * 16, 706), (716 - 26 + i * 17, 662)], INK, 18)
                        p.line([(716 - 24 + i * 16, 706), (716 - 26 + i * 17, 662)], GIAY, 10)
            if q > 21.75:
                but(p, 1470, 860, 1.6)
                mat(p, "khoa", 1680, 480, 100, -1, -1)
    elif k == 13:
        ban_dai(p, L.ban["so-ghi-truoc"], 640, s=.92, who=(0, 1, 2, 3, 4, "be"), mood=(1, 1, 1, 1, 1, -1), hot=5 if q > 22.5 else None,
                nums=5 * clamp((q - 22.1) / .35) if q < 22.6 else 6)
    else:
        may_chu(p, 340, 480, 1.0, 1)
        p.tick(340, 740, 60)
        if q > 23.3:
            giay(p, 900, 450, .95, SAU, title=3)
            p.tick(900, 740, 60)
        if q > 23.6:
            ai(p, "be", 1520, 420, 1.15, -1, 0)
            ban_an(p, 1520, 716, 620)
            cho_trong(p, 1520, 648, 1.05 + .05 * math.sin(p.t * 6))


def scene_full_circle(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 3, 4, 6, 7, 8, 11, 12, 14, 16)
    if k == 0:
        f = A(p, .05, .35)
        eat = q > .6
        ai(p, "be", 1160, 450 + (10 * abs(math.sin(p.t * 5)) if eat else 0), 1.35, 1 if eat else 0, -1 if not eat else 0)
        ban_an(p, 1160, 800, 1000)
        if f < 1:
            cam(p, "khoa", go(120, 640, f), 430, 1.25, 0, 1, 60)
        else:
            nguoi(p, "khoa", 480, 430, 1.25, 1 if q > .85 else 0, 1)
            to_(p, 1160, 722, 1.35)
            if eat:
                g = abs(math.sin(p.t * 2.5))
                for i in (0, 1):
                    p.line([(1240 + i * 16, 700 - 130 * g), (1360 + i * 16, 560 - 130 * g)], mix(WOOD, INK, .3), 10)
    elif k == 1:
        for i, ten in enumerate(("son", "chi", "sep", "ban", "khoa")):
            x = 240 + i * 360
            nguoi(p, ten, x, 560, 1.0, -1 if q < 1.5 else 1, (1 if i < 2 else -1) if q < 1.5 else 0)
            if q < 1.5 and int(p.t * 3 + i) % 3 == 0:
                p.box(x - 60, 330, 120, 76, WHITE, 30, INK, 5)
                p.line([(x - 26, 368), (x + 26, 368)], RED, 11)
        if q > 1.5:
            f = A(p, 1.5, .2)
            p.box(960 - 250 * f, 330 - 90 * f, 500 * f, 180 * f, WHITE, 24, INK, 7)
            if f == 1:
                p.text(960, 328, "thà dư", 110, GREEN)
    elif k == 2:  # Đi hết một vòng thì về lại chỗ thiếu.
        cx, cy, r = 960, 600, 320
        f = A(p, 2.1, .75)
        a0 = math.pi / 2
        p.d.arc([w * S for w in (cx - r, cy - r, cx + r, cy + r)], 0, 360, XAM, 26 * S)
        p.d.arc([w * S for w in (cx - r, cy - r, cx + r, cy + r)], 90, 90 + 360 * f, AMBER, 26 * S)
        for ang, kind in ((90, 0), (200, 2), (320, "g")):
            x, y = cx + r * math.cos(math.radians(ang)), cy + r * math.sin(math.radians(ang))
            p.disc(x, y, 112, PAPER, INK, 6)
            if kind == "g":
                bieu(p, "ghi", x, y, 1.05)
            elif kind:
                for i in (-1, 1):
                    p.bowl(x + i * 46, y - 10, .72)
            else:
                cho_trong(p, x, y - 10, 1.05)
        ang = a0 + 2 * math.pi * f
        mat(p, "khoa", cx + (r - 215) * math.cos(ang), cy + (r - 215) * math.sin(ang) - 40, 66, -1 if f > .9 else 0)
    elif k == 3:
        f = A(p, 3.1, .5)
        nguoi(p, "khoa", 480, 420, 1.25, -1, 1)
        ban_an(p, 1160, 880, 1200)
        if f < 1:
            canh_cua(p, 1600, 560, .62)
        giay(p, go(1560, 1130, f), go(470, 640, f), go(.7, 1.0, f), SAU, title=3, tape=f < .3)
    elif k == 4:
        swap = A(p, 5.02, .25)
        a, b = go(520, 1400, swap), go(1400, 520, swap)
        lift = 130 * math.sin(math.pi * swap)
        p.box(690, 455, 540, 50, DO, 0)
        for x in (690, 1230):
            p.line([(x, 425), (x, 535)], RED, 9)
        the_chu(p, a, 480 - lift, "ghi", "ghi", 1.05)
        the_chu(p, b, 480 + lift, "bung", "bưng", 1.05)
        if q < 5:
            g = A(p, 4.4, .2)
            set_xuong(p, 960, 470, A(p, 4.25, .15), .8)
            if g:
                p.box(660, 830, 600, 44, WOOD, 12, INK, 6)
                cho_trong(p, 960, 755, 1.2)
        else:
            g = A(p, 5.45, .2)
            set_xuong(p, 960, 470, A(p, 5.35, .15), .8)
            p.box(660, 830, 600, 44, WOOD, 12, INK, 6)
            for i in (-1, 1):
                if g:
                    to_(p, 960 + i * 90, 755, 1.15)
    elif k == 5:
        nguoi(p, "khoa", 480, 440, 1.3, -1, 1)
        nguoi(p, "ban", 1440, 440, 1.3, 0, -1)
        giay(p, 960, 700, .95, SAU, title=3, tape=False)
        if q > 6.25:
            hoi(p, 960, 340, 200)
    elif k == 6:  # Đặt cây bút vào chỗ nào cũng vướng.
        y = 620
        duong(p, 240, 1680, y, [(560, "nau", "nấu", 0), (960, "bung", "bưng", 0), (1400, "bao", "báo", 0)], (), 64, 1.4)
        spots = (400, 760, 1180, 1560)
        i = min(3, int((q - 7.05) / .22)) if q > 7.05 else 0
        f = clamp((q - 7.05 - .22 * i) / .22)
        for j in range(i + (f > .7)):
            p.tick(spots[j], y, 40, False)
        x = go(spots[max(0, i - 1)], spots[i], min(1, f * 2))
        but(p, x, y - 40 - 40 * math.sin(math.pi * min(1, f * 2)), 1.5)
    elif k == 7:
        if q < 9:
            f = A(p, 8.05, .25)
            the_chu(p, 560, go(1200, 590, f), "bung", "bưng", 1.25)
            g = clamp((q - 8.08) / .6)
            ai(p, "chi16", 1620, 420, 1.05, 1 if g == 1 else 0, -1 if g < 1 else 0)
            p.box(1400, 716, 440, 40, WOOD, 12, INK, 5)
            if g < 1:
                cam(p, "khoa", go(920, 1270, g), 430 + 10 * abs(math.sin(p.t * 8)), 1.15, 0, 1)
            else:  # Đặt tô xuống bàn khách là hết việc bưng.
                nguoi(p, "khoa", 1190, 430, 1.15, 1, 1)
                to_(p, 1590, 652, 1.1)
        else:
            f = A(p, 9.05, .25)
            g = A(p, 10.3, .35)
            a, b = go(560, 745, g), go(1360, 1175, g)  # Đẩy sát tới mấy vẫn còn một khe.
            the_chu(p, a, 590, "bung", "bưng", 1.25)
            the_chu(p, b, go(1200, 590, f), "ghi", "ghi", 1.25)
            if q < 10:  # Rời chỗ bưng, đi qua chỗ ghi, cầm bút lên viết.
                h = clamp((q - 9.2) / .4)
                nguoi(p, "khoa", go(860, 1010, h), 560 + 8 * abs(math.sin(p.t * 9)) * (0 < h < 1), .9, 0, 1)
                if h == 1:
                    but(p, 1330 + 34 * math.sin(p.t * 11), 640 + 12 * math.sin(p.t * 5), 1.2, -2.3)
            if q > 10.1:
                p.box(a + 190, 565, b - a - 380, 50, DO, 0)
                for x in (a + 190, b - 190):
                    p.line([(x, 400), (x, 780)], RED, 9)
            if q > 10.65:
                keu(p, 960, 300, 40, RED, 8)
                p.line([(960, 340), (960, 400)], RED, 12)
    elif k == 8:
        w = (q - 11) * 2.6
        n = int(w)
        f = part(w - n, .55, 1)
        pos = n + f
        side = n % 2
        a = go(560, 1360, f) if not side else go(1360, 560, f)
        lift = 90 * math.sin(math.pi * f)
        p.box(740, 415, 440, 46, DO, 0)
        the_chu(p, a, 440 - lift, "bung", None, .95)
        the_chu(p, 1920 - a, 440 + lift, "ghi", None, .95)
        ai(p, "be" if side ^ (f > .5) else "chi16", 960, 700, .85, -1 if side ^ (f > .5) else 0, 0)
        p.box(700, 896, 520, 38, WOOD, 12, INK, 5)
        if side ^ (f > .5):
            cho_trong(p, 960, 842, .8)
        else:
            for i in (-1, 1):
                p.bowl(960 + i * 62, 846, .8)
    elif k == 9:
        giay(p, 560, 590, 1.35, (16,), hot=None, tape=False)
        if q < 13:
            for i in (-1, 1):  # Tờ giấy có mắt, chỉ dòm nét mực.
                p.disc(540 + i * 66, 440, 50, WHITE, INK, 6)
                p.disc(540 + i * 66 + 16, 464, 20, INK)
            g = A(p, 12.1, .3)
            but(p, go(860, 725, g) + 10 * math.sin(p.t * 18), go(560, 745, g), 1.5)
            to_(p, 1400, 640, 1.5)
        else:
            for i in (-1, 1):
                p.disc(540 + i * 66, 440, 50, WHITE, INK, 6)
                p.disc(540 + i * 66 + 16, 464, 20, INK)
            f = A(p, 13.2, .4)
            to_(p, 1400 + 200 * f, 640 + 120 * f, 1.5 * (1 - .3 * f), False)
            if f > .5:
                p.d.ellipse([w * S for w in (1330, 880, 1760, 950)], mix(AMBER, WHITE, .3), INK, 5 * S)
            if q > 13.55:
                cho_trong(p, 1330, 640, 1.4)
        p.box(1180, 736, 420, 40, WOOD, 12, INK, 6)
    elif k == 10:
        ke_chen(p, 1300, 430, 3, 1.0)
        nguoi(p, "chi", 1130, 440, 1.2, 1, -1 if q > 14.35 else 1)
        lk = 1 if q > 15.25 else -1
        nguoi(p, "khoa", 330, 460, 1.1, 0, lk)
        nguoi(p, "ban", 640, 460, 1.1, 0, 1 if q > 15.4 else 0 if q < 15 else -1)
        if 14.35 < q < 15:
            chu(p, 700, 240, "cho cái tô tự nói?", 62, tail=(1040, 370))
        elif q >= 15:
            f = A(p, 15.1, .25)
            p.disc(1130, 240, 50 * f, AMBER, INK, 6)
            keu(p, 1130, 250, 72, AMBER, 9)
    else:
        n = 6 * clamp((q - 16.08) / .8)
        ke_chen(p, 560, 300, n, 1.5)
        nguoi(p, "chi", 290, 440, 1.2, 1, 1)
        if q > 17:
            g = clamp((q - 17.15) / .7)
            x = interp(g, (0, 1700), (.45, 1340), (1, 1600))
            y = interp(g, (0, 240), (.45, 400), (1, 860))
            chen(p, x, y, 1.5)
            if .4 < g < .7:
                keu(p, 1310, 400, 70, RED, 8)
            if g == 1:
                p.tick(1720, 780, 46, False)


def chen(p, x, y, s=1.0):
    """Cái chén úp."""
    p.d.pieslice([v * S for v in (x - 58 * s, y - 50 * s, x + 58 * s, y + 58 * s)], 180, 360, WHITE, INK, max(3, round(5 * s)) * S)
    p.box(x - 20 * s, y - 60 * s, 40 * s, 14 * s, WHITE, 3, INK, max(3, round(4 * s)))
    p.line([(x - 44 * s, y - 14 * s), (x + 44 * s, y - 14 * s)], BLUE, max(3, round(6 * s)))


def ke_chen(p, x, y, n, s=1.0):
    """Kệ xếp chén: ba cột hai tầng, mỗi ô một cái."""
    w, h = 160 * s, 150 * s
    p.box(x - 16, y - 16, 3 * w + 32, 2 * h + 32, "#B98350", 12, INK, 6)
    for i in range(6):
        a, b = x + i % 3 * w, y + i // 3 * h
        p.box(a + 6, b + 6, w - 12, h - 12, mix("#B98350", INK, .5), 6, INK, 4)
        g = clamp(n - i)
        if g:
            chen(p, a + w / 2, b + h - 34 * s - 90 * (1 - g), .92 * s)


def scene_numbered_slot(p, v, u, L):
    q = p.q
    k = p.stage(6, 7, 8, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 22)
    five = [1] * 5
    if k == 0:
        side = A(p, 3.02, .2) - A(p, 4.0, .15)  # Dạt kệ qua một bên cho khách đứng.
        s = go(1.2, .92, side)
        x, y = go(960 - 3 * 230 * 1.2, 90, side), go(430, 480, side)
        b = 0
        latch = five + [A(p, 2.3, .12)]
        if q < 1:
            y = go(1200, 430, A(p, .08, .4))
            latch = [0] * 6
        elif q < 2:
            latch, b = five + [0], clamp((q - 1.3) / .5) * .999
        elif q < 3:
            b = 1
        if q >= 5:
            latch = [1, 1, 0, 1, 0, 1]
        ke(p, x, y, s, latch=latch, bowls=[0] * 5 + [b if q < 3 else 0], hot=None)
        sx = x + 5.5 * 230 * s
        if 2.3 < q < 3:
            keu(p, sx, y + 110, 170, AMBER, 10)
        if 3 <= q < 4:
            f = A(p, 3.2, .25)
            px = go(1610, 1690, part(q, 3.5, 3.9))
            if f < 1:
                ai(p, "chi16", px, 400, 1.15, 0, -1)
                to_(p, go(sx, px, f), go(660, 602, f) - 160 * math.sin(math.pi * f), 1.15)
            else:
                cam(p, "chi16", px, 400, 1.15, 1, 1)
            if q > 3.5:  # Tô thứ hai đáp xuống thì bị chốt cản.
                g = clamp((q - 3.5) / .4)
                to_(p, sx + 30 * max(0, g - .5), interp(g, (0, 230), (.5, 440), (.75, 350), (1, 365)), 1.1, False)
        if q >= 4:
            for i in range(6):
                on = latch[i] == 1
                if (q < 5) or not on:
                    cx = x + (i + .5) * 230 * s
                    g = A(p, (4 if q < 5 else 5) + .1 + i * .05, .15)
                    if g and on:
                        p.bowl(cx, 280, .8 * g)
                        p.tick(cx + 62, 240, round(28 * g))
                    elif g:
                        cho_trong(p, cx, 280, .95 * g)
    elif k == 1:
        y = 640
        p.box(220, y - 35, 1480, 70, XAM, 35, INK, 6)
        p.line([(960, 420), (960, y + 70)], GREEN, 16)
        ke(p, 845 + 23, 235, .8, (16,), (1,), (1,))
        for j, x in enumerate((540, 1380)):
            g = A(p, 6.3 + j * .3, .2)
            if g:
                set_xuong(p, x, y, g, .85)
                p.box(x - 7, y - 7, 14, 14, INK)
        if q > 6.35:
            cho_trong(p, 540, 830, 1.1)
        if q > 6.65:
            to_(p, 1380, 830, 1.1, False)
            p.tick(1480, 780, 32)
    elif k == 2:
        f = A(p, 7.45, .35)
        a, b = go(560, 960, f), go(1360, 960, f)
        if f < 1:
            p.box(a + 170, 560, max(0, b - a - 340), 50, DO, 0) if b - a > 340 else None
            the_chu(p, a, 590, "bung", "bưng", 1.2)
            the_chu(p, b, 590, "ghi", "ghi", 1.2)
        else:
            ke(p, 960 - 115 * 1.9, 330, 1.9, (16,), (1,), (1,))
            keu(p, 960, 610, 380, AMBER, 12)
    elif k == 3:
        bang_ket_qua(p, q)
    elif k == 4:
        y = 620
        p.box(220, y - 35, 1480, 70, XAM, 35, INK, 6)
        ke(p, 845 + 23, 215, .8, (16,), (0,), (0,))
        p.line([(960, 530), (960, y + 70)], GREEN, 16)
        for j, x in enumerate((540, 1380)):
            g = A(p, 10.15 + j * .35, .3)
            set_xuong(p, x, y, g, 1.0)
            if g == 1:
                p.disc(x, y, 34, AMBER, INK, 6)
    elif k == 5:  # Tắt trước lúc đặt.
        f, g = A(p, 11.35, .1), A(p, 11.66, .18)
        dark = 11.1 < q < 11.38
        dien(p, not dark)
        latch = five + [1 if q > 11.86 else 0]
        ke(p, 270, 520, 1.0, latch=latch, bowls=[0] * 5 + [g])
        if dark:
            set_(p, 960, 330, .8)
            to_(p, 1535, 330, 1.1, False)
        else:
            the6(p, 330, 390, 175, 0, 1.15, f=1 if q > 11.38 else 0, seen=5 if q > 11.55 else 0)
            if 11.5 < q < 11.7:
                noi_(p, 1640, 380, 1.0)
            if q < 11.1:
                to_(p, 1535, 330, 1.1)
        if q > 11.38:  # Tốn thêm một tô: tô lúc nãy bỏ.
            p.bowl(1780, 860, .8, FADE)
            p.tick(1826, 820, 26, False)
        if q > 11.88:
            p.tick(1535, 480, 46)
    elif k == 6:  # Tắt sau lúc đặt.
        dark = 12.2 < q < 12.42
        dien(p, not dark)
        b = A(p, 12.04, .1)
        ke(p, 270, 520, 1.0, latch=five + [1 if q > 12.15 else 0], bowls=[0] * 5 + [b if q < 12.42 else 0])
        if dark:
            set_(p, 960, 330, .8)
        elif q > 12.42:
            the6(p, 385, 390, 230, 0, 1.4, f=clamp((q - 12.44) / .15), seen=int(6 * clamp((q - 12.62) / .3) + 1e-6))
    elif k == 7:
        nguoi(p, "khoa", 520, 440, 1.35, 1, 1)
        nguoi(p, "ban", 1400, 440, 1.35, 1, -1)
        if q < 13.6:
            hoi(p, 960, 420, 220)
        else:
            p.tick(960, 420, round(100 * A(p, 13.6, .2)))
    elif k == 8:
        may_chu(p, 340, 480, 1.0, 1)
        ke(p, 1130, 330, 1.75, (16,), (1,), (1 if q < 14.0 else 0,))
        for i in range(2):
            g = clamp((q - 14.15 - i * .38) / .32)
            if 0 < g < 1:
                p.ticket(interp(g, (0, 560), (.6, 960), (1, 880)), interp(g, (0, 520), (.6, 520), (1, 860)), 16, 1.9)
            elif g == 1:
                p.ticket(640 + i * 260, 880, 16, 1.7, mix(GREEN, WHITE, .75))
                p.tick(640 + i * 260 + 90, 815, 32)
    elif k == 9:
        f = A(p, 15.35, .3)
        for i in range(3):
            g = clamp((q - 15.05) * 8 - i)
            if g:
                p.ticket(560 + i * 400, 400, 16, 2.0 * max(.05, g))
                p.line([(560 + i * 400, 500), (960, 690)], FADE, 7)
        ke(p, 960 - 115 * .95, 690 - 30, .95, (16,), (1,), (0,)) if q < 15.35 else None
        if f:
            p.box(960 - 560 * f, 590, 1120 * f, 220, WHITE, 40, GREEN, 10)
            if f == 1:
                p.text(960, 694, "idempotent", 150, GREEN)
    elif k == 10:
        s = 1.2
        ke(p, 960 - 690 * s, 430, s, latch=(1,) * 6)
        i = int(clamp((q - 16.1) / .8) * 6)
        for j in range(min(6, i + 1)):
            cx = 960 - 690 * s + (j + .5) * 230 * s
            p.box(cx - 74, 430 + 250 * s + 6, 148, 104, None, 14, AMBER, 11)
    elif k == 11:
        lap(p, 420, 620, 1.5, True, True)
        p.box(1230, 210, 400, 780, INK, 50)  # Điện thoại bên nhận: tin nào tới cũng nằm đó, không có ô.
        p.box(1252, 256, 356, 690, WHITE, 24)
        for i in range(2):
            g = clamp((q - 17.12 - i * .3) / .28)
            if g:
                x, y = go(560, 1430, g), go(560, 360 + i * 190, g) - 60 * math.sin(math.pi * g)
                p.box(x - 146, y - 70, 292, 140, mix(BLUE, WHITE, .6), 40, INK, 6)
                p.bowl(x - 78, y - 8, .7)
                for j in range(2):
                    p.line([(x - 10, y - 20 + j * 38), (x + (100 - 46 * j), y - 20 + j * 38)], MUC, 10)
        if q > 17.75:
            hoi(p, 1430, 780, 170)
    elif k == 12:
        bep(p, "son", 420, 430, 1.15)
        bep(p, "khoa", 1500, 430, 1.15)
        for i in (-1, 1):
            f = A(p, 18.1, .2)
            p.ticket(960 + i * 170 * (1 + .3 * f), 420, 16, 1.7)
        if q < 19:
            g = part((p.t * .5) % 1, 0, .8)
            ke(p, 960 - 110, 640, .96, (16,), (0,), (0,))
            for i in (-1, 1):
                to_(p, 960 + i * go(280, 100, g), go(700, 570, g), .9, False)
        else:  # Ai tới trước? Hai tô nhấp nhổm tranh một ô, chưa tô nào xuống.
            ke(p, 960 - 110, 640, .96, (16,), (0,), (0,))
            for i in (-1, 1):
                g = .5 + .5 * i * math.sin(p.t * 3)
                to_(p, 960 + i * go(200, 85, g), go(600, 560, g), .9, False)
            hoi(p, 960, 280, 190)
    elif k == 13:
        nguoi(p, "khoa", 960, 420, 1.5, 1 if q > 21 else 0, 0)
        if q < 21:
            f, g, h = A(p, 20.1, .22), A(p, 20.35, .2), A(p, 20.62, .3)
            w, hh = 330 * (1 - .5 * f), 400 * (1 - .5 * g)
            x, y = go(960, 1060, h), go(740, 690, h)
            sc = go(1, .42, h)
            p.box(x - w * sc / 2, y - hh * sc / 2, w * sc, hh * sc, GIAY, 5, INK, 5)
            if f == 1:
                p.line([(x, y - hh * sc / 2), (x, y + hh * sc / 2)], mix(GIAY, INK, .35), 4)
            for i in (-1, 1):
                ban_tay(p, x + i * (w * sc / 2 + 14), y + 20, 1.5)
        tui(p, 1060, 720, 1.0, q > 20.9)
        if q > 21.5:  # Trả xong món trong bếp, sau cửa đã ló ra hàng khách.
            for i in range(3):
                f = A(p, 21.5 + i * .1, .25)
                if f:
                    ai(p, 2 - i, go(420, 660 - i * 20, f), 330 + i * 250, .55, -1, 1)
        if q > 21.05:
            canh_cua(p, go(-300, 330, A(p, 21.05, .3)), 620, .86)
        if q > 21.1:
            to_(p, 1500, 560, 1.4, False)
            to_(p, 1640, 560, 1.4, False)
            f = A(p, 21.4, .2)
            if f:
                p.tick(1570, 760, max(1, round(74 * f)))
    else:
        for i in range(4):
            f = A(p, 22.05 + i * .12, .3)
            if f:
                ai(p, i, go(1400, 1640 + i % 2 * 150, f), 380 + i // 2 * 330, .62, -1, -1)
        canh_cua(p, 1310, 620, .86)
        nguoi(p, "khoa", go(280, 420, A(p, 22.5, .4)), 440, 1.25, 0, 1)
        nguoi(p, "chi", 900, 420, 1.2, 0, -1)
        w = 40 * math.sin(p.t * 7)
        chi_tay(p, "chi", 900, 420, 725 + w * .5, 560 + w, 1.2, -1)


def tui(p, x, y, s=1.0, full=True):
    """Túi áo có tờ giấy gấp tư ló ra."""
    if full:
        p.box(x - 44 * s, y - 84 * s, 88 * s, 100 * s, GIAY, 4, INK, 5)
        p.line([(x, y - 80 * s), (x, y)], mix(GIAY, INK, .35), 4)
    p.box(x - 66 * s, y - 40 * s, 132 * s, 110 * s, mix(NGUOI["khoa"], INK, .12), 14, INK, 5)


def bang_ket_qua(p, q):
    """Bảng lưu kết quả trong phần mềm: mỗi mã đơn một dòng, dòng trùng thì dội ra."""
    p.box(330, 205, 1100, 740, NIGHT, 30, INK, 8)
    p.box(360, 238, 1040, 674, WHITE, 14)
    rh = 104
    for i, n in enumerate(SAU):
        cy = 268 + rh * (i + .5)
        g = 1 if i < 5 else A(p, 8.2, .3)
        p.box(384, cy - rh / 2 + 6, 992, rh - 12, mix(BLUE, WHITE, .88), 10, mix(BLUE, WHITE, .5), 3)
        if g:
            x = go(1120, 0, g)
            if i == 5 and q >= 9:  # Một lần ghi: món và chốt vào cùng lúc.
                g = A(p, 9.08, .3)
                x = go(1120, 0, g)
            hot = i == 5 and q > 9.4
            if hot:
                p.box(384, cy - rh / 2 + 6, 992, rh - 12, mix(AMBER, WHITE, .5), 10, GREEN, 9)
            p.text(480 + x * (i == 5), cy, n, 64, INK, count=False)
            p.bowl(690 + x * (i == 5), cy - 6, .56)
            p.box(1090 + x * (i == 5), cy - 13, 180, 26, GREEN, 13, INK, 4)
    if 8.55 < q < 9:  # Dòng 16 thứ hai không vào được.
        g = clamp((q - 8.55) / .4)
        x = interp(g, (0, 1900), (.5, 1420), (1, 1530))
        cy = 268 + rh * 5.5
        p.box(x, cy - 44, 360, 88, mix(RED, WHITE, .7), 10, RED, 6)
        p.text(x + 80, cy, 16, 60, INK, count=False)
        p.bowl(x + 210, cy - 6, .5)
        if g > .5:
            p.tick(x + 310, cy, 30, False)
    if q > 9.35:
        keu(p, 1570, 845, 60, GREEN, 8)
        p.tick(1570, 845, 44)


# ---- Phát lại các buổi đo -----------------------------------------------------

XONG = {"don-deu-1": 32.2, "don-deu-3": 10.6, "don-deu-4": 11.2, "mot-khach-1": 32.1, "mot-khach-3": 31.2, "chung-lo-1": 31.0, "chung-lo-3": 30.2}  # rounds.*.cleared_ms


def do_thi(p, b, t, t0, t1, top, x, y, w, h, dark=None, width=13, color=RED):
    """Đường lag thật từ các sự kiện LAG; (x, y) là góc dưới trái. Trả về hai hàm đổi giây và số đơn ra chỗ trên hình."""
    at = lambda v: x + w * (v - t0) / (t1 - t0)
    val = lambda n: y - h * n / top
    if dark:
        p.d.rectangle([v * S for v in (at(dark[0]), y - h - 20, at(min(dark[1], max(t, dark[0]))), y)], mix(PAPER, NIGHT, .3))
    pts = [(at(s), val(n)) for s, _, n in b.lag if t0 <= s <= t]
    if len(pts) > 1:
        if t > b.lag[-1][0]:
            t = b.lag[-1][0]
        pts.append((at(t), pts[-1][1]))
        p.poly([(pts[0][0], y), *pts, (pts[-1][0], y)], mix(PAPER, color, .28))
        p.line(pts, color, width)
    p.line([(x, y - h - 20), (x, y), (x + w, y)], INK, 8)
    return at, val


def xap(p, x, y, n, color=WHITE, cols=10, w=27, h=30, pitch=(30, 34), edge=INK):
    """Đống thẻ xếp từ dưới lên, mỗi hàng mười thẻ là một mẻ; (x, y) là giữa đáy. Thẻ làm rồi thì mất từ trên xuống."""
    left = x - cols * pitch[0] / 2
    for i in range(int(n)):
        a, b = left + i % cols * pitch[0], y - (i // cols + 1) * pitch[1]
        p.box(a, b, w, h, color, 5, edge, 2)


def dau_bep(p, ten, x, y, s=.34):
    """Đầu và khăn, thấp nên đứng vừa trước một thanh giờ."""
    c = {"ba": BA, "tu": TU}.get(ten) or NGUOI[ten]
    p.box(x - 92 * s, y + 70 * s, 184 * s, 72 * s, c, 26 * s, INK, 3)
    if ten != "tu":
        p.poly([(x - 56 * s, y + 80 * s), (x + 56 * s, y + 80 * s), (x, y + 136 * s)], {"son": RED, "khoa": BLUE, "ba": AMBER}[ten])
    p.disc(x, y, 82 * s, SKIN, INK, 3)
    p.box(x - 74 * s, y - 128 * s, 148 * s, 84 * s, WHITE, 30 * s, INK, 3)
    for i in (-1, 1):
        p.disc(x + i * 28 * s, y + 16 * s, 9 * s, INK)


def thanh_gio(p, y, t, done=None, color=AMBER, h=64, x=560, scale=36.0, w=880, size=88, head=None, so=None):
    """Đồng hồ bấm giờ nằm ngang; mọi thanh trong bài cùng một thang giây."""
    p.box(x, y - h / 2, w, h, WHITE, h / 2, INK, 5)
    v = min(t, done) if done else t
    if v > .3:
        p.box(x + 5, y - h / 2 + 5, max(h - 10, (w - 10) * v / scale), h - 10, color, h / 2 - 5)
    if head:
        for i, ten in enumerate(head):
            dau_bep(p, ten, x - 88 - 116 * i, y - 4 + 5 * math.sin(p.t * 7 + i) * (not done or t < done), .66)
    if done and t >= done:
        p.text(x + w + 34, y - 2, (so or comma(done)) + " giây", size, INK if color == AMBER else color, "lm")


BA_NGUOI = ("son", "khoa", "ba")
COT = (420, 960, 1500)


def quan3(p, L, name, t, one=False, rh=56, base=540, sent=(50, 50, 50), folk=BA_NGUOI, xs=COT, w=38):
    """Ba quyển, ba đống thẻ; mỗi thẻ biến mất đúng lúc món ra trong buổi thật. Người đang làm đứng trên quyển của mình."""
    b = L.r[name]
    left = b.left(t, sent)
    running = 0 <= t < b.end
    for k, x in enumerate(xs):
        xap(p, x + 60, base, left[k], mix(MAU[k], WHITE, .35), w=w - 4, h=rh - 6, pitch=(w, rh))
        a = x + 60 - 5 * w - 85
        so_(p, a, base - 84, k, .8)
        if (b.cook(t) == k and running) if one else True:
            dau_bep(p, "khoa" if one else folk[k], a, 285 + (7 * math.sin(p.t * 8 + k) if running and left[k] else 0), .66)
    return left


# ---- Nửa sau: hàng khách ------------------------------------------------------

def scene_the_line_outside(p, v, u, L):
    q, b = p.q, L.r["tat-roi-mo"]
    k = p.stage(1, 2, 3, 5, 7, 8, 9, 15, 16)
    if k == 0:
        f = A(p, .1, .7)
        canh_cua(p, 1500, 620, .92)
        nguoi(p, "chi", go(560, 1000, f), 430 + 8 * abs(math.sin(p.t * 7)) * (f < 1), 1.3, 0, 1)
        nguoi(p, "khoa", go(220, 660, f), 450 + 8 * abs(math.sin(p.t * 7 + 1)) * (f < 1), 1.25, 0, 1)
    elif k == 1:
        nguoi(p, "chi", 420, 440, 1.3, 0, 1)
        f = A(p, 1.05, .2)
        p.box(1200 - 520 * f, 540 - 330 * f, 1040 * f, 660 * f, WHITE, 90, FADE, 8)
        for i, r in enumerate((14, 24)):
            p.disc(590 + i * 46, 440 - i * 10, r * f + .1, WHITE, FADE, 5)
        if f == 1:
            ai(p, "chi16", 1200, 390, 1.05, 0, 0)
            p.box(880, 700, 640, 40, WOOD, 12, INK, 5)
            to_(p, 1110, 636, 1.1)
            g = A(p, 1.5, .25)
            if g:
                to_(p, 1290, go(420, 636, g), 1.1)
    elif k == 2:
        den_tran(p, True)
        f = A(p, 2.05, .3)
        bep(p, "son", 580, 430, 1.1)
        turn = math.sin((q - 2.3) * 14) if q > 2.4 else 0
        ai(p, "ong", go(2050, 1240, f), 440, 1.3, -1 if q > 2.6 else 0, turn)
        ban_an(p, 1240, 790, 900)
        cho_trong(p, 1240, 712, 1.25)
        dong_ho(p, 1640, 520, 88, max(0, q - 2.4) * .9)
    elif k == 3:
        canh_cua(p, 960, 620, .84)
        lit = q < 4
        nguoi(p, "khoa", 400, 430, 1.15, 0, -1)
        p.box(130, 780, 420, 40, WOOD, 12, INK, 5)
        to_(p, 260, 716, 1.1)
        to_(p, 420, 716, 1.1)
        if lit:
            keu(p, 340, 720, 170, AMBER, 9)
        f = A(p, 4.05, .3)
        nguoi(p, "chi", go(1380, 1400, f), 440, 1.1, 0, -1 if q < 4 else 1)
        if q > 4.1:  # Hàng khách bên ngoài.
            for i in range(int(6 * A(p, 4.1, .6) + .5)):
                ai(p, i, 1620 + (i % 2) * 140, 330 + i // 2 * 230, .55, -1, -1)
    elif k == 4:
        p.box(70, 190, 700, 800, TOI, 40)
        nguoi(p, "khoa", 420, 470, 1.15, 0, 0)
        noi_(p, 420, 800, 1.2, False)
        for i in range(3):
            x = 960 + i * 190
            f = A(p, 5.12 + i * .22, .2) if q < 6 else 1
            if not f:
                continue
            ai(p, i, go(2050, x, f), 300, .62, 0, 0)
            if f < 1:
                continue
            r = (p.t * .9 + i * .33) % 1
            p.box(x - 40, 440, 80, 130, INK, 14)
            p.box(x - 32, 450, 64, 104, WHITE if q > 6 else mix(WHITE, FADE, .4), 8)
            p.bowl(x, 488, .42)
            if q >= 6:
                g = r
                p.ticket(go(x, 1650, g), go(560, 730, g) + 90 * math.sin(math.pi * g), None, .85)
        so_(p, 1650, 760, TIM, 1.7)
    elif k == 5:
        nguoi(p, "ban", 380, 430, 1.2, 0, 1)
        ban_an(p, 1160, 830, 1200)
        f, g = A(p, 7.1, .3), A(p, 7.4, .3)
        p.kitchen(900, go(1200, 660, f), True, p.t * .5, .95, False)
        so_(p, 1300, go(1200, 712, g), TIM, 1.1)
        for i in range(2):
            h = A(p, 7.65 + i * .1, .12)
            if h:
                ai(p, i, 1500 + i * 130, 640, .5, 0, -1)
    elif k == 6:  # Mỗi giây bốn khách, bếp làm kịp.
        r = (p.t % 1.0)
        for i in range(4):
            x = 200 + i * 150
            ai(p, i, x, 330, .6, 1, 1)
            g = clamp(r * 1.5 - i * .12)
            if 0 < g < 1:
                p.ticket(go(x, 900, g), go(600, 640, g), None, .9)
        bep(p, "khoa", 1060, 450, 1.25)
        for i in range(4):
            g = clamp((p.t - .5) % 1.0 * 1.9 - i * .28)
            if 0 < g < 1:
                to_(p, go(1200, 1780, g), 650, .95, False)
        dong_ho(p, 400, 800, 105, r)
        if q > 8.6:
            p.tick(1720, 420, 60)
    elif k == 7:
        t = interp(q, (9.1, -7.9), (9.5, 0), (10, .1), (11, 14), (11.9, L.co_so), (14.08, L.co_so), (14.93, 132))
        x, y, w, h = 210, 965, 1560, 330
        at, val = do_thi(p, b, t, -8, 134, 200, x, y, w, h, (0, L.co_so) if t > 0 else None)
        if t >= 0:
            set_(p, at(0) + 34, y - h + 50, .4)
        held = t >= L.co_so
        gx = 375
        p.text(60, y - h - 58, "đơn dồn", 58, RED, "lm")
        if t < 0:
            bep(p, "khoa", gx, 284, .66)
            so_(p, 560, 400, TIM, .8)
        elif not held:  # Bếp sáng đèn mà tay không, quyển còn nằm bên Kafka.
            nguoi(p, "son", gx, 300, .7, 0 if t < 20 else -1, 1)
            tay(p, "son", gx, 300, .7, 1)
        else:  # Anh Sơn là người mở bếp lại, từ cảnh đầu.
            bep(p, "son", gx, 284, .66)
            so_(p, 560, 400, TIM, .8)
        if 0 <= t and q < 13:
            may_chu(p, 1560, 330, .72, 0)
            if not held:
                so_(p, 1310, 370, TIM, .8)
                if q > 10.6:
                    p.box(760, 330, 400, 56, WHITE, 18, INK, 5)
                    p.box(767, 337, max(14, 386 * t / L.co_so), 42, NIGHT, 12)
                    p.line([(1160, 308), (1160, 408)], RED, 10)
                    p.text(960, 260, f"{int(t)}", 100, RED)
        if 12.2 < q < 13:
            p.text(960, 330, 181, 190, RED)
            p.disc(at(L.co_so), val(181), 20 + 4 * math.sin(p.t * 6), RED, INK, 5)
        if q >= 13:  # Khoa nhẩm: dốc lên bao lâu thì xuống bấy lâu.
            f = A(p, 13.1, .5) if q < 14 else 1
            n = 16
            for i in range(int(n * f)):
                a, c = i / n, (i + .55) / n
                p.line([(at(L.co_so * (1 + a)), val(181 * (1 - a))), (at(L.co_so * (1 + c)), val(181 * (1 - c)))], BLUE, 11)
            if q < 14:
                mat(p, "khoa", 1000, 290, 60, 1, -1)
                for i, (word, c) in enumerate((("nghỉ", NIGHT), ("làm bù", BLUE))):  # Hai khúc dài bằng nhau.
                    g = A(p, 13.08 + i * .3, .25)
                    a, z = at(L.co_so * i) + 4, at(L.co_so * (i + 1)) - 4
                    if g:
                        p.box(a, y - h - 92, max(30, (z - a) * g), 66, c, 14, INK, 5)
                    if g == 1:
                        p.text((a + z) / 2, y - h - 60, word, 50, WHITE)
            elif q > 14.35:
                p.tick(at(2 * L.co_so), y - 70, 36, False)
                mat(p, "khoa", 1000, 310, 64, -1, 1)
    elif k == 8:  # Bên này gỡ ra, bên kia vẫn có người bỏ vào.
        x = 960
        n = 60 - int((q - 15) * 12)
        xap(p, x, 930, n, mix(MAU[TIM], WHITE, .35), cols=6, w=62, h=42, pitch=(70, 48))
        p.box(x - 236, 440, 472, 510, None, 20, INK, 8)
        for i in range(2):
            g = (p.t * .9 + i * .5) % 1
            ai(p, i, 300 + i * 190, 330, .7, 0, 1)
            p.ticket(go(490, 940, g), go(560, 420, g) - 110 * math.sin(math.pi * g), None, .9)
        bep(p, "son", 1560, 420, 1.2)
        g = (p.t * 1.4) % 1
        p.ticket(go(1200, 1440, g), go(880, 760, g), None, .9)
    else:  # Sức bếp theo buổi đo: mỗi giây làm chừng sáu đơn, khách mới đã chiếm bốn.
        bep(p, "son", 300, 420, 1.15)
        x, y, w, h = 560, 430, 1240, 150
        f, g = A(p, 16.08, .2), A(p, 16.3, .25)
        z = x + w * 4 / 6
        p.box(x, y, w, h, WHITE, 26, INK, 7)
        if f:
            p.box(x + 7, y + 7, max(40, (w - 14) * f), h - 14, mix(GREEN, WHITE, .2), 20)
        if g:
            p.box(x + 7, y + 7, max(40, (z - x - 7) * g), h - 14, AMBER, 20)
            for i in range(4):
                if g > (i + .8) / 4:
                    ai(p, i, x + 110 + i * 205, 262, .6, 0, 0)
        if q > 16.55:  # Chỉ khúc này gỡ được đống dồn, từng thẻ một.
            n = 50 - int((q - 16.6) * 26) if q > 16.6 else 50
            xap(p, 1050, 985, n, mix(MAU[TIM], WHITE, .35), w=44, h=48, pitch=(50, 56))
            p.box(z - 4, y - 14, x + w - z + 18, h + 28, None, 26, RED, 12)
            j = (p.t * 1.3) % 1
            p.box(go(1290, (z + x + w) / 2, j) - 25, go(730, y + 60, j), 50, 56, mix(MAU[TIM], WHITE, .35), 6, INK, 4)


def scene_bright_but_waiting(p, v, u, L):
    q, b = p.q, L.r["tat-roi-mo"]
    k = p.stage(3, 4, 5, 6, 8, 9, 10, 11, 13)
    if k == 0:
        den_tran(p, True)
        bep(p, "son", 580, 430, 1.1)
        f = A(p, 1.05, .35) if q >= 1 else 0
        if q < 1:
            nguoi(p, "khoa", 960, 430, 1.2, 0, 1)
            ai(p, "ong", 1340, 440, 1.15, -1, -1)
            g = A(p, .3, .4)
            p.disc(1130, 270, 50 * g, AMBER, INK, 6) if g > .2 else None
        else:
            ai(p, "ong", go(2060, 1240, f), 440, 1.3, 1 if q < 2 else -1, -1 if q < 1.7 else math.sin(p.t * 1.5))
            ban_an(p, 1240, 790, 900)
            if f == 1:
                cho_trong(p, 1240, 712, 1.25)
            if q > 1.5 and q < 2:
                p.box(1500, 240, 240, 150, WHITE, 60, INK, 6)
                p.tick(1620, 315, 44)
            if q > 2.2:
                p.box(1490, 220, 300, 190, WHITE, 70, INK, 6)
                mat(p, "ong", 1575, 310, 38, -1)
                p.tick(1700, 310, 46, False)
    elif k == 1:
        t = interp(q, (3.2, L.VAO), (3.9, L.AN))
        x, y, w, h = 210, 945, 1560, 510
        at, val = do_thi(p, b, 132, -8, 134, 200, x, y, w, h, (0, L.co_so), color=mix(RED, PAPER, .25))
        p.d.rectangle([v_ * S for v_ in (at(L.VAO), y - 46, at(t), y - 6)], AMBER)
        p.line([(at(L.VAO), y), (at(L.VAO), val(181))], INK, 6)
        ai(p, "ong", at(L.VAO) + 20 + (at(t) - at(L.VAO)), val(b.total(t)) - 170, .62, -1 if t > 55 else 0, -1)
        p.disc(at(t), val(b.total(t)), 18, AMBER, INK, 5)
        dong_ho(p, 1560, 330, 110, (t - L.VAO) / 60)
        if q > 3.9:
            to_(p, at(L.AN) + 130, val(150) - 40, .8)
    elif k == 2:
        bep(p, "son", 620, 430, 1.25)
        f = A(p, 4.2, .2)
        to_(p, go(780, 1080, f), 640, 1.35)
        dong_ho(p, 1420, 500, 150, .02 * f + .002)
        p.tick(1610, 380, max(1, round(54 * A(p, 4.5, .2))))
    elif k == 3:  # Một trăm tám mươi đơn đứng trước ông khách.
        n = int(180 * clamp((q - 5.05) / .7))
        ai(p, "ong", 1680, 430, 1.0, -1, -1)
        for i in range(n):
            c, r = i // 9, i % 9
            p.box(1500 - (c + 1) * 56, 250 + r * 76, 48, 64, mix(MAU[TIM], WHITE, .35), 7, INK, 3)
        bep(p, "son", 210, 430, .95)
        if n == 180:
            p.text(1680, 860, 180, 120, RED)
    elif k == 4:
        n = 12
        x, y, w, rh = 620, 205, 460, 62
        top = 3
        f = A(p, 6.2, .5)
        h = rh * n + 40
        p.box(x + 9, y + 12, w, h, bong_do(p), 14)
        p.box(x, y, w, h, WHITE, 14, INK, 6)
        p.box(x + 42, y + 20 + rh * top, w - 54, rh * (n - top) * f, mix(RED, WHITE, .72), 8)
        p.box(x, y, 34, h, MAU[TIM], 14, INK, 5)
        for i in range(n):
            cy = y + 20 + rh * (i + .5)
            p.bowl(x + 110, cy - 4, .32, FADE if i < top else RED)
            p.line([(x + 160, cy), (x + w - 60 - i * 37 % 90, cy)], FADE if i < top else mix(INK, WHITE, .4), 9)
        day(p, x + w, y + 20 + rh * top, 1.4)
        if q > 7:  # Ngoặc từ dải tới dòng cuối.
            g = A(p, 7.05, .4)
            a, c = y + 20 + rh * top, y + 20 + rh * n
            bx = x + w + 130
            p.line([(bx, a), (bx + 40, a), (bx + 40, go(a, c, g))], RED, 13)
            if g == 1:
                p.line([(bx + 40, c), (bx, c)], RED, 13)
                p.text(bx + 230, (a + c) / 2, "lag", 170, RED)
        nguoi(p, "ban", 300, 440, 1.1, 0, 1)
    elif k == 5:
        f = A(p, 8.1, .55)
        n = 9
        x, y, w, rh = 420, 240, 520, 76
        so_top = n * f
        h = rh * n + 40
        p.box(x + 9, y + 12, w, h, bong_do(p), 14)
        p.box(x, y, w, h, WHITE, 14, INK, 6)
        if f < 1:
            p.box(x + 42, y + 20 + rh * so_top, w - 54, rh * (n - so_top), mix(RED, WHITE, .72), 8)
        p.box(x, y, 34, h, MAU[TIM], 14, INK, 5)
        for i in range(n):
            cy = y + 20 + rh * (i + .5)
            p.bowl(x + 110, cy - 4, .38, FADE if i < so_top else RED)
            p.line([(x + 170, cy), (x + w - 70, cy)], FADE if i < so_top else mix(INK, WHITE, .4), 9)
        day(p, x + w, y + 20 + rh * so_top, 1.4)
        reng(p, 1400, 440, 1.8, f < 1)
        p.text(1400, 740, 0 if f == 1 else "lag", 200, GREEN if f == 1 else RED)
    elif k == 6:
        x, y = 640, 900
        f = clamp((q - 9.05) / .9)
        pts = [(x + 640 * i / 40, y - 560 * i / 40 - 14 * math.sin(i)) for i in range(int(40 * f) + 1)]
        p.line([(x, y - 640), (x, y), (x + 660, y)], INK, 8)
        if len(pts) > 1:
            p.line(pts, RED, 15)
        a = A(p, 9.3, .2)
        if a:  # Bếp nghỉ.
            p.kitchen(340, 560, False, 0, .85)
        if q > 9.62:  # Đơn vào nhanh hơn bếp làm.
            bep(p, "khoa", 1620, 430, .95)
            for i in range(5):
                g = (p.t * 1.6 + i * .2) % 1
                p.ticket(go(1380, 1580, g), 860 - 40 * (i % 2), None, .8)
    elif k == 7:
        f = A(p, 10.1, .35)
        man_lag(p, go(2500, 1160, f), 490, 1.0, [g * A(p, 10.45 + i * .1, .25) for i, g in enumerate((.35, .8, .5))])
        nguoi(p, "sep", 380, 440, 1.3, 1, 1)
        if f == 1 and q < 10.6:
            chi_tay(p, "sep", 380, 440, 650, 500, 1.3)
    elif k == 8:
        man_lag(p, 1300, 420, .82, (.35, .8, .5))
        nguoi(p, "khoa", 480, 430, 1.4, 0 if q < 12 else -1, 1 if q < 12 else 0)
        f = A(p, 12.15, .3)
        tui(p, 575, 720, 1.05)
        if q > 12:
            c = go(860, 640, f)
            p.line([(640, 640), (c + 60, 740), (590, go(800, 690, f))], INK, 56)
            p.line([(640, 640), (c + 60, 740), (590, go(800, 690, f))], NGUOI["khoa"], 42)
            ban_tay(p, 588, go(800, 684, f), 1.5)
    else:
        f = A(p, 13.1, .3)
        giay(p, go(-300, 430, f), 590, 1.25, SAU, title=3)
        man_lag(p, 1380, 520, .85, (.35, .8, .5))
        if q > 13.45:
            p.line([(765, 500), (855, 500)], INK, 16)
            p.line([(765, 550), (855, 550)], INK, 16)
            hoi(p, 810, 400, 120)


def man_lag(p, x, y, s=1.0, hs=(0, 0, 0), w=1000, h=540):
    """Màn hình của sếp: mỗi quyển một cột cao thấp theo số đơn còn lại."""
    w, h = w * s, h * s
    p.box(x - w / 2 + 9, y - h / 2 + 12, w, h, mix(PAPER, INK, .25), 24)
    p.box(x - w / 2, y - h / 2, w, h, INK, 24)
    p.box(x - w / 2 + 20 * s, y - h / 2 + 20 * s, w - 40 * s, h - 40 * s, WHITE, 12)
    n = len(hs)
    for i in range(n):
        cx = x + (i - (n - 1) / 2) * (w - 40 * s) / n
        so_(p, cx, y + h / 2 - 90 * s, i, .55 * s)
        H = (h - 230 * s) * hs[i] * (1 + .12 * math.sin(p.t * 2.2 + i * 2))  # Con số lên xuống liên tục.
        if H > 4:
            p.box(cx - 70 * s, y + h / 2 - 160 * s - H, 140 * s, H, mix(MAU[i], WHITE, .25), 8, INK, 5)


def hai_so(p, a, b, y=330, hot=None, h=200):
    """Màn hình hai con số: quyển trái, quyển phải."""
    for i, (n, x) in enumerate(((a, 520), (b, 1400))):
        p.box(x - 250 + 8, y - h / 2 + 11, 500, h, mix(PAPER, INK, .25), 24)
        p.box(x - 250, y - h / 2, 500, h, INK, 24)
        p.box(x - 234, y - h / 2 + 16, 468, h - 32, WHITE if hot != i else mix(AMBER, WHITE, .55), 14)
        so_(p, x - 160, y, (XANH, LUC)[i], .7)
        if n is not None:
            p.text(x + 60, y - 4, n, 150, GREEN if n == 0 else RED if n >= 50 else INK)


def noi_ham(p, x, y, s=1.0, hot=True):
    noi_kho(p, x, y, s, None, hot)


def scene_hundred_or_three(p, v, u, L):
    q, b = p.q, L.r["tram-voi-ba"]
    k = p.stage(3, 7, 9, 12, 14, 15, 16, 17, 18, 20, 21, 22)

    def trai(n, y=960, busy=True):  # Trăm món nhanh, một người pha.
        for i in range(int(n)):
            cx, cy = 170 + i % 10 * 44, y - i // 10 * 40
            if (i // 10 + i) % 2:
                coc(p, cx, cy - 12, .28, .9, "#5A3A26")
            else:
                p.d.pieslice([w * S for w in (cx - 17, cy - 30, cx + 17, cy + 10)], 180, 360, HOP, INK, 2 * S)

    def phai(done, t=0.0, faces=True):  # Một món hầm chặn trước hai ly trà đá.
        for i in range(3):
            x = 1090 + i * 290
            if faces:
                ai(p, ("ong" if i == 2 else 1 + i * 3), x, 545, .72, -1 if t > 6 and not done else 0, 0)
                p.box(x - 120, 760, 240, 32, WOOD, 10, INK, 5)
            if done and i:
                coc(p, x, 712, .8, .9)
        if not done:
            noi_ham(p, 1090, 900, .95)
            lua(p, 1090, 948, 220, True, .9)
            for i in (1, 2):
                coc(p, 1090 + i * 290, 910, .95, .12)
        else:
            noi_ham(p, 1090, 712, .6)

    if k == 0:
        hai = (100, 3)
        f = A(p, .02, .2)
        hai_so(p, *hai, y=go(-200, 520, f), hot=0 if 1 < q < 2 else 1 if q > 2 else None, h=360)
        for i, (x, n) in enumerate(((520, 100), (1400, 3))):
            if q > i + 1.2:
                xap(p, x, 960, n, mix(MAU[(XANH, LUC)[i]], WHITE, .35), **(dict(cols=20, w=20, h=26, pitch=(24, 32)) if i == 0 else dict(cols=3, w=110, h=78, pitch=(130, 90))))
    elif k == 1:
        hai_so(p, 100, 3, hot=0 if q < 4 else None)
        if q < 5:
            f = A(p, 3.15, .6)
            nguoi(p, "sep", go(1500, 640, f), 600 + 10 * abs(math.sin(p.t * 9)) * (f < 1), 1.15, 1, -1)
            nguoi(p, "chi", go(1150, 320, f), 610 + 10 * abs(math.sin(p.t * 9 + 1)) * (f < 1), 1.1, 0, -1)
            if q >= 4:
                for i in range(3):
                    p.ticket(1230 + i * 170, 700 + 8 * math.sin(p.t * 3 + i), None, 1.2)
                p.line([(1130, 850), (1670, 850)], FADE, 12)
        else:
            f = A(p, 5.1, .6)
            nguoi(p, "sep", 560, 610, 1.0, 1, -1)
            nguoi(p, "chi", 270, 610, 1.0, 0, -1)
            nguoi(p, "khoa", go(760, 1010, f), 590 + 10 * abs(math.sin(p.t * 9)) * (f < 1), 1.15, 0, 1)
            if q > 5.6:
                for i in range(3):
                    ai(p, ("ong" if i == 2 else 1 + i * 3), 1310 + i * 210, 650, .72, -1, -1)
                    p.box(1215 + i * 210, 850, 190, 30, WOOD, 10, INK, 5)
            if q > 6.1:
                g = A(p, 6.15, .3)
                for i in range(int(8 * g)):
                    p.line([(1120 + i * 22, 604), (1132 + i * 22, 604)], AMBER, 9)
    elif k == 2:
        hai_so(p, 100, 3, hot=0)
        trai(100)
        nguoi(p, "sep", 780, 600, 1.0, 1, -1)
        if q < 8:  # Món nào cũng chớp mắt là xong.
            for i in range(2):
                g = (p.t * 1.7 + i * .5) % 1
                x = go(960, 1560, g)
                (coc(p, x, 640 + 180 * i, 1.0, .9, "#5A3A26") if i else p.d.pieslice([w * S for w in (x - 60, 600, x + 60, 720)], 180, 360, HOP, INK, 5 * S))
        else:
            f = A(p, 8.2, .5)
            ai(p, 0, 1240, 560, 1.0, 1 if f == 1 else 0, -1)
            p.box(1060, 850, 360, 36, WOOD, 10, INK, 5)
            if f == 1:
                coc(p, 1240, 800, 1.0, .9, "#5A3A26")
            dong_ho(p, 1600, 640, 130, L.DOI[0] / 60 * f)
            if f == 1:
                p.text(1650, 860, comma(L.DOI[0]) + " giây", 92, GREEN)
    elif k == 3:
        if q < 11:
            hai_so(p, 100, 3, hot=1)
            f = A(p, 9.1, .3)
            noi_ham(p, 420, go(1200, 700, f), 1.7)
            lua(p, 420, go(1290, 790, f), 380, f == 1, 1.6)
            if q < 10:
                dong_ho(p, 900, 700, 140, 20 / 60 * A(p, 9.4, .4))
            for i in (0, 1):
                g = A(p, 10.08 + i * .12, .15)
                if g:
                    x = go(1950, 850 + i * 250, g)
                    coc(p, x, 760, 1.7, .9)
                    if q > 10.5:  # Trà đá pha sẵn cũng phải đứng sau nồi hầm.
                        p.line([(700, 560), (700, 900)], RED, 14)
            if q > 10.4:
                for i in (0, 1):
                    ai(p, (4, "ong")[i], 1450 + i * 260, 610, .9, -1, -1)
        else:
            f = A(p, 11.15, .6)
            t = L.DOI[1] * f
            for i, (ten, d) in enumerate(((0, L.DOI[0]), ("ong", L.DOI[1]))):
                y = 420 + i * 340
                ai(p, ten, 260, y - 60, .85, -1 if i else 1, 1)
                p.box(460, y - 50, 860 * min(t, d) / L.DOI[1] + 20, 120, RED if i else GREEN, 20, INK, 6)
                if t >= d:
                    p.text(500 + 860 * d / L.DOI[1] + 20, y + 8, comma(d) + " giây", 96, RED if i else GREEN, "lm")
    elif k == 4:
        t = interp(q, (12.05, .3), (12.75, 9.95), (13.05, 10.2), (13.85, 21.0))
        bk = b.books(t)[0]
        hai_so(p, bk[0], bk[1], hot=0 if bk[0] == 0 and q < 13 else 1 if q >= 13 else None)
        done = b.left(t, (100, 3))
        trai(done[0])
        phai(done[1] < 3, t)
        won = bk[0] == 0
        clap = 26 * abs(math.sin(p.t * 6)) if won and q < 13.3 else 60
        nguoi(p, "sep", 760, 570, .85, 1 if won else 0, -1)
        nguoi(p, "chi", 380 if won else 760, 570 if won else 1400, .85, 1, 1)
        if won and q < 13.4:  # Đập tay.
            chi_tay(p, "sep", 760, 570, 594 + clap, 560, .85, -1)
            chi_tay(p, "chi", 380, 570, 546 - clap, 560, .85, 1)
        dong_ho(p, 960, 330, 86, t / 60)
    elif k == 5:
        nguoi(p, "khoa", 430, 450, 1.25, -1, 1 if q < 14.6 else 0)
        ai(p, "ong", 1250 + 10 * math.sin(p.t * 5), 460, 1.35, -1, -1)
        ban_an(p, 1250, 800, 900)
        coc(p, 1250, 755, 1.35, .9)
        noi_ham(p, 1540, 745, .8)
        chu(p, 1230, 250, "trà đá mà cũng hầm?", 62, tail=(1180, 370))
    elif k == 6:
        man_don(p, 960, 500, 3)
        for i in range(3):
            f = A(p, 15.15 + i * .18, .15)
            if f:
                p.ticket(740 + i * 220, 860, None, 1.7 * max(.05, f))
                if f == 1:  # Đếm một, hai, ba: màn hình nói đúng.
                    p.text(740 + i * 220, 860, i + 1, 90, INK)
    elif k == 7:
        nguoi(p, "sep", 380, 460, 1.25, 0, 1)
        p.box(600, 210, 320, 210, WHITE, 70, INK, 6)
        ai(p, 4, 690, 285, .38, -1, 0)
        dong_ho(p, 830, 310, 56, .3)
        f = A(p, 16.45, .3)
        man_don(p, 1420, 640, 3 if f else None)
        if f:
            p.box(1080, 210, 230, 160, WHITE, 60, INK, 6)
            p.ticket(1195, 290, None, 1.2)
    elif k == 8:  # Hàng dài ra hay ngắn lại.
        f = math.sin((q - 17) * 2 * math.pi)
        n = 5 + round(4 * f)
        for i in range(n):
            ai(p, i, 330 + i * 160, 620, .7, 0, -1)
        man_don(p, 960, 330, None, .55, .5 + .45 * f)
        p.line([(300, 900), (330 + 9 * 160, 900)], XAM, 10)
        p.line([(300, 900), (330 + n * 160 - 80, 900)], RED if math.cos((q - 17) * 2 * math.pi) > 0 else GREEN, 14)
    elif k == 9:
        f = A(p, 18.2, .65) if q < 19 else 1
        so_(p, 300, 560, LUC, 1.5)
        x = go(420, 1240, f)
        p.line([(420, 760), (1500, 760)], XAM, 16)
        p.line([(420, 760), (x, 760)], AMBER, 18)
        ai(p, "ong", 1620, 430, 1.05, 1 if q < 19 and f == 1 else -1, -1)
        p.box(1400, 700, 440, 38, WOOD, 12, INK, 5)
        if q < 19:
            if f < 1:
                p.ticket(x, 660, None, 1.4)
            else:
                to_(p, 1620, 640, 1.1)
            dong_ho(p, 860, 400, 150, .45 * f)
        else:
            cho_trong(p, 1620, 640, 1.1)
            dong_ho(p, 860, 400, 150, .45 + (q - 19) * .4)
            keu(p, 860, 400, 180, RED, 10)
    elif k == 10:
        nguoi(p, "khoa", 420, 450, 1.25, 0, 1)
        nguoi(p, "sep", 740, 450, 1.15, 0, -1)
        giay(p, 1210, 580, 1.0, SAU, title=3)
        if q > 20.35:
            p.tick(1210, 880, 46)
        if q > 20.6:
            to_(p, 1600, 560, 1.4)
            p.tick(1600, 740, 46, False)
    elif k == 11:
        man_don(p, 560, 520, 3)
        p.tick(560, 830, 50)
        f = A(p, 21.05, .3)
        ai(p, "ong", go(2100, 1400, f), 430, 1.25, -1, -1)
        ban_an(p, 1400, 780, 780)
        cho_trong(p, 1400, 704, 1.15)
        p.tick(1700, 640, max(1, round(50 * A(p, 21.7, .15))), False)
    else:
        nguoi(p, "sep", 760, 440, 1.45, 0 if q < 22.45 else 1, 1)
        if q > 22.4:
            f = A(p, 22.4, .25)
            chi_tay(p, "sep", 760, 440, 1010, go(820, 560, f), 1.4)
            p.box(975, go(820, 560, f) - 140, 84, 160, INK, 18)
            p.box(985, go(820, 560, f) - 126, 64, 124, WHITE, 8)
        if q > 22.65:
            for i in range(2):
                ai(p, ("ba", "tu")[i], go(2100, 1330 + i * 280, A(p, 22.65 + i * .06, .25)), 460, 1.0, 1, -1)


def man_don(p, x, y, n=None, s=1.0, bar=None):
    """Màn hình một con số, hoặc một cột lên xuống."""
    w, h = 560 * s, 400 * s
    p.box(x - w / 2 + 8, y - h / 2 + 11, w, h, mix(PAPER, INK, .25), 24)
    p.box(x - w / 2, y - h / 2, w, h, INK, 24)
    p.box(x - w / 2 + 18, y - h / 2 + 18, w - 36, h - 36, WHITE, 12)
    if n is not None:
        so_(p, x - 150 * s, y, LUC, .9 * s)
        p.text(x + 80 * s, y - 6, n, round(230 * s), INK)
    if bar is not None:
        p.box(x - w / 2 + 40, y - 34, max(20, (w - 80) * bar), 68, RED, 12, INK, 5)


def scene_fourth_pair_of_hands(p, v, u, L):
    q = p.q
    k = p.stage(1, 4, 6, 7, 8, 9, 11, 13)
    if k == 0:
        nguoi(p, "sep", 960, 440, 1.45, 1, 0)
        f = A(p, .3, .3)
        ai(p, "son", go(-200, 480, f), 500, 1.1, 1, 1)
        ai(p, "ba", go(2120, 1440, f), 500, 1.1, 1, -1)
        p.tick(960, 235, round(44 * f)) if f > .3 else None
    elif k == 1:
        if q < 2:
            g = A(p, 1.1, .6)
            for i, x in enumerate(COT):
                xap(p, x + 60, 640, 50 * g, mix(MAU[i], WHITE, .35), w=34, h=54, pitch=(38, 62))
                so_(p, x - 210, 560, i, .85)
            if q > 1.6:
                p.text(960, 830, 150, 170, INK)
        else:
            one = q < 3
            t = interp(q, (2.08, 0), (2.9, 32.8)) if one else interp(q, (3.1, 0), (3.7, 11.2))
            quan3(p, L, "don-deu-1" if one else "don-deu-3", t, one)
            thanh_gio(p, 690, t if one else 40, XONG["don-deu-1"], head=("khoa",))
            if not one:
                thanh_gio(p, 885, t, 11, GREEN, head=BA_NGUOI[::-1], so="~11")
    elif k == 2:
        if q < 5:
            nguoi(p, "sep", 420, 440, 1.3, 1, 1)
            p.box(560, 530, 84, 160, INK, 18)
            p.box(570, 544, 64, 124, WHITE, 8)
            for i in range(3):
                r = 60 + 46 * ((p.t * 1.2 + i / 3) % 1) * 3
                p.d.arc([w * S for w in (650 - r, 600 - r, 650 + r, 600 + r)], -35, 35, AMBER, 10 * S)
            ai(p, "tu", go(2100, 1360, A(p, 4.35, .4)), 440, 1.3, 1, -1)
        else:  # Đi một vòng tìm việc.
            for i, x in enumerate(COT):
                bep(p, BA_NGUOI[i], x, 325, .78)
                so_(p, x + 170, 380, i, .6)
            f = clamp((q - 5.05) / .85)
            x = go(180, 1660, f)
            y = 760 + 10 * abs(math.sin(p.t * 7))
            ai(p, "tu", x, y, .82, 0 if f < .8 else -1, 1)
            p.line([(x + 92, y + 190), (x + 130, y + 20)], mix(FADE, WHITE, .3), 16)
            p.disc(x + 134, y + 6, 26, mix(FADE, WHITE, .5), INK, 5)
            ban_tay(p, x + 98, y + 160)
    elif k == 3:  # Mỗi quyển chỉ giao cho một người.
        xs = (300, 740, 1180, 1620)
        for i, x in enumerate(xs):
            ai(p, (*BA_NGUOI, "tu")[i], x, 620, 1.0, 0 if i < 3 else -1, 0)
            f = A(p, 6.08 + i * .14, .2)
            if i < 3:
                so_(p, x, 320, i, .95)
                if f:
                    p.line([(x, 425), (x, go(425, 480, f))], MAU[i], 16)
            elif q > 6.6:
                ghost(p, x, 320, 90)
                hoi(p, x, 320, 100)
    elif k == 4:
        t = interp(q, (7.05, 0), (7.6, 11.8))
        quan3(p, L, "don-deu-4", t, xs=(360, 810, 1260), w=26)
        ai(p, "tu", 1705, 310, .85, -1, -1)
        tay(p, TU, 1705, 310, .85, 1)
        if q > 7.62:
            p.text(1500, 380, 0, 170, RED)
        thanh_gio(p, 690, 40, 11, GREEN, head=BA_NGUOI[::-1], so="~11")  # Lượt hai của hai buổi là 10,1 và 10,2 giây: coi như bằng nhau.
        thanh_gio(p, 885, t, 11, GREEN, head=("tu", *BA_NGUOI[::-1]), so="~11")
    elif k == 5:
        nguoi(p, "khoa", 640, 460, 1.3, 0, 1)
        f = A(p, 8.1, .35)
        ai(p, "tu", go(1500, 1180, f), go(380, 470, f), 1.3, -1, -1)
        p.box(380, 830, 1100, 46, WOOD, 14, INK, 6)
        if q > 8.5:
            hoi(p, 1480, 330, 180)
    elif k == 6:
        if q < 10:
            f = clamp((q - 9.05) / .45)
            cam(p, "tu", go(1100, 1660, f), 440 + 8 * abs(math.sin(p.t * 8)) * (f < 1), 1.1, 1, 1)
            nguoi(p, "sep", 300, 440, 1.2, 0, 1)
            for i in range(3):
                g = A(p, 9.5 + i * .1, .12)
                if g:
                    so_(p, 600 + i * 210, 330, i, .8 * g)
                    ai(p, BA_NGUOI[i], 600 + i * 210, 610, .75 * max(.05, g), 0, 0)
        else:
            for i, x in enumerate(COT):
                ai(p, BA_NGUOI[i], x, 420 + 16 * abs(math.sin(p.t * 4 + i)), 1.2, 1, 0)
                so_(p, x, 700, i, 1.0)
                g = A(p, 10.15 + i * .2, .15)
                if g:
                    p.tick(x + 90, 610, round(42 * g))
    elif k == 7:
        ring_ = q < 12
        x = 420 + (12 * math.sin(p.t * 40) if ring_ else 0)
        may_ban(p, x, 660, 1.6, ring_)
        if ring_:
            f = A(p, 11.15, .55)
            sx = go(1640, 900, f)
            nguoi(p, "sep", sx, 440 + 9 * abs(math.sin(p.t * 9)) * (0 < f < 1), 1.35, 0, -1)
            if f > .5:
                chi_tay(p, "sep", sx, 440, go(sx - 170, 600, f), go(740, 560, f), 1.35, -1)
        else:
            nguoi(p, "thinh", 1150, 440, 1.3, 1, -1)
            for i in range(4):
                f = A(p, 12.3 + i * .12, .15)
                if f:
                    tho_ho(p, 1450 + i % 2 * 200, 400 + i // 2 * 280, .7 * f)
    else:
        n = int(150 * clamp((q - 13.06) / .6))
        for i in range(n):
            p.bowl(190 + i % 25 * 64, 640 + i // 25 * 60, .46)
        p.text(960, 400, max(n, 1), 280, RED)


def tho_ho(p, x, y, s):
    """Thợ công trường: mũ bảo hộ vàng."""
    if s < .3:
        return
    man(p, x, y, "#6E8CA0", s, False, 0, 0)
    p.d.pieslice([v * S for v in (x - 92 * s, y - 104 * s, x + 92 * s, y + 60 * s)], 180, 360, AMBER, INK, max(3, round(5 * s)) * S)
    p.box(x - 108 * s, y - 30 * s, 216 * s, 18 * s, AMBER, 8 * s, INK, max(3, round(4 * s)))


def may_ban(p, x, y, s=1.0, on=False):
    """Điện thoại bàn ở quầy."""
    p.poly([(x - 130 * s, y + 80 * s), (x - 90 * s, y - 30 * s), (x + 90 * s, y - 30 * s), (x + 130 * s, y + 80 * s)], NIGHT)
    p.line([(x - 130 * s, y + 80 * s), (x - 90 * s, y - 30 * s), (x + 90 * s, y - 30 * s), (x + 130 * s, y + 80 * s), (x - 130 * s, y + 80 * s)], INK, 6)
    p.disc(x, y + 28 * s, 36 * s, WHITE, INK, 5)
    up = 26 * s if on else 0
    p.box(x - 130 * s, y - 84 * s - up, 260 * s, 36 * s, RED, 18 * s, INK, 6)
    for i in (-1, 1):
        p.box(x + i * 106 * s - 34 * s, y - 78 * s - up, 68 * s, 52 * s, RED, 14 * s, INK, 6)
    if on:
        for i in range(2):
            r = (190 + 44 * i) * s
            for a in (-40, 180):
                p.d.arc([v * S for v in (x - r, y - r, x + r, y + r)], a, a + 40, AMBER, 11 * S)


def dau_thinh(p, x, y, s, color=WHITE):
    """Thẻ đơn đứng tên chú Thịnh."""
    p.box(x - 60 * s + 4, y - 44 * s + 6, 120 * s, 88 * s, mix(PAPER, INK, .22), 10)
    p.box(x - 60 * s, y - 44 * s, 120 * s, 88 * s, color, 10 * s, INK, 4)
    mat(p, "thinh", x, y - 12 * s, 26 * s)


def dao(p, x, y, f, s=1.0):
    """Mài dao: lưỡi dao kéo qua kéo lại trên hòn đá."""
    p.box(x - 130 * s, y, 260 * s, 44 * s, FADE, 8, INK, 5)
    dx = 60 * s * f
    p.poly([(x - 110 * s + dx, y - 6 * s), (x + 90 * s + dx, y - 6 * s), (x + 90 * s + dx, y - 56 * s), (x - 60 * s + dx, y - 50 * s)], mix(FADE, WHITE, .65))
    p.line([(x - 110 * s + dx, y - 6 * s), (x + 90 * s + dx, y - 6 * s), (x + 90 * s + dx, y - 56 * s), (x - 60 * s + dx, y - 50 * s), (x - 110 * s + dx, y - 6 * s)], INK, 5)
    p.box(x + 90 * s + dx, y - 56 * s, 96 * s, 34 * s, mix(WOOD, INK, .55), 8, INK, 5)
    ban_tay(p, x + 140 * s + dx, y - 38 * s, 1.1 * s)


def scene_one_name_one_book(p, v, u, L):
    q = p.q
    k = p.stage(2, 5, 7, 9, 10, 11, 13, 14, 15)
    if k == 0:
        for i, x in enumerate(COT):
            f = A(p, .04 + i * .1, .2)
            if q < 1:
                ai(p, BA_NGUOI[i], x, go(1200, 440, f), 1.1, 1, 0)
                so_(p, x, go(1400, 660, f), i, .95)
            elif i == 1:
                bep(p, "khoa", x, 420, 1.3)
                mo_hoi(p, x, 420, 1.3)
            else:
                ai(p, BA_NGUOI[i], x, 440, 1.0, 0, 0)
    elif k == 1:
        look = -1
        bep(p, "khoa", 1300, 420, 1.2, q < 4 or q > 4.6, 0 if q < 4 else -1, look if q > 2.4 else 0)
        mo_hoi(p, 1300, 420, 1.2)
        ss = math.sin(p.t * 6)
        if q < 3:  # Chỉ nghe tiếng.
            for i in range(3):
                r = 70 + 60 * i + 20 * ss
                p.d.arc([w * S for w in (560 - r, 620 - r, 560 + r, 620 + r)], -40, 40, mix(PAPER, NIGHT, .8 - .2 * i), 12 * S)
        else:
            nguoi(p, "son", 520, 420, 1.25, 0 if q < 4 else 1, 0 if q < 4 else 1)
            dao(p, 520, 760, ss, 1.2)
            n = 3 if q > 3.6 else 2 if q > 3.3 else 1
            for i in range(n if q < 4 else 0):
                p.line([(840 + i * 52, 540), (826 + i * 52, 640)], RED, 16)
        if q >= 4:
            hoi(p, 930, 330, 180)
    elif k == 2:
        if q < 6:
            nguoi(p, "son", 480, 430, 1.25, 1, 1)
            so_trang(p, 1150, 570, A(p, 5.15, .35), XANH, 1.3)
            nguoi(p, "khoa", 1680, 520, .95, -1, -1)
        else:
            for i, (ten, c) in enumerate((("son", XANH), ("ba", LUC))):
                x = 520 + i * 880
                ai(p, ten, x, 350, .95, 0, 0)
                so_trang(p, x, 800, 1 if i == 0 else A(p, 6.1, .35), c, .85)
    elif k == 3:
        if q < 8:
            n = int(24 * clamp((q - 7.05) / .8))
            for i in range(n):
                dau_thinh(p, 270 + i % 8 * 198, 320 + i // 8 * 230, 1.35)
        else:
            nguoi(p, "thinh", 300, 440, 1.15, 0, 1)
            for i in range(3):
                so_(p, 1580, 330 + i * 250, i, .95)
            for i in range(3):
                f = clamp((q - 8.1 - i * .2) / .4)
                if f:
                    dau_thinh(p, go(520, 1360 - i * 150, f), 580, 1.3)
            p.line([(560, 700), (1400, 700)], MAU[TIM], 14)
            p.poly([(1450, 700), (1400, 672), (1400, 728)], MAU[TIM])
    elif k == 4:
        n = int(150 * clamp((q - 9.05) / .8))
        for i, x in enumerate(COT):
            so_(p, x, 880, i, 1.0)
        xap(p, COT[1], 760, n, mix(MAU[TIM], WHITE, .35), w=34, h=26, pitch=(38, 32))
        if n < 150:
            for i in range(3):
                g = (p.t * 1.5 + i / 3) % 1
                dau_thinh(p, 960 + (i - 1) * 130, go(200, 700 - n * 2, g), .9)
        ai(p, "son", 420, 440, .9, 0, 1)
        ai(p, "ba", 1500, 440, .9, 0, -1)
    elif k == 5:
        so_(p, 960, 640, TIM, 1.9)
        nguoi(p, "khoa", 960, 330, .95, -1, 0)
        for i, ten in ((-1, "son"), (1, "ba")):
            f = abs(math.sin((q - 10) * 6))
            ai(p, ten, 960 + i * 560, 440, 1.15, -1, -i)
            chi_tay(p, ten, 960 + i * 560, 440, 960 + i * go(400, 270, f), 640, 1.15, -i)
            p.line([(960 + i * 225, 480), (960 + i * 225, 820)], RED, 16)
    elif k == 6:
        if q < 12:
            t = interp(q, (11.05, 0), (11.85, 32))
        else:
            t = 32
        quan3(p, L, "mot-khach-3", t, rh=22, sent=(0, 150, 0))
        thanh_gio(p, 690, t, XONG["mot-khach-3"], RED, head=BA_NGUOI[::-1])
        if q >= 12:
            thanh_gio(p, 885, interp(q, (12.05, 0), (12.45, 33)), XONG["mot-khach-1"], AMBER, head=("khoa",))
    elif k == 7:
        w = 860
        p.box(530 + 9, 222, w, 750, mix(PAPER, INK, .25), 22)
        p.box(530, 210, w, 750, WHITE, 22, INK, 6)
        p.box(530, 210, w, 70, BLUE, 22, INK, 6)
        for i in range(3):
            cy = 400 + i * 225
            if i:
                p.line([(560, cy - 112), (530 + w - 30, cy - 112)], mix(BLUE, WHITE, .72), 4)
            f = A(p, 13.1 + i * .2, .15)
            mat(p, BA_NGUOI[i], 690, cy - 26, 42)
            so_(p, 960, cy, i, .85)
            if f:
                p.tick(1240, cy, round(56 * f))
    elif k == 8:
        f = A(p, 14.1, .45)
        for i, x in enumerate((480, 960, 1440)):
            so_(p, x, 860, i, 1.0)
            H = 520 * f if i == 1 else 0
            if H > 6:
                p.box(x - 105, 735 - H, 210, H, RED, 12, INK, 6)
            p.line([(x - 130, 738), (x + 130, 738)], INK, 8)
            if q > 14.6 and i != 1:
                p.text(x, 640, 0, 150, FADE)
        if q > 14.6:
            p.text(960, 735 - 260, 150, 100, WHITE)
    else:
        canh_cua(p, 1380, 560, .82)
        p.box(300, 880, 1420, 50, mix(FADE, WHITE, .3), 8, INK, 6)
        f = A(p, 15.05, .25)
        nguoi(p, "khoa", 640, go(420, 600, f), 1.2, -1, 0)
        mo_hoi(p, 640, go(420, 600, f), 1.2)
        if q > 15.4:
            chu(p, 1080, 300, "xin nghỉ phép!", 74, tail=(740, 510))


def so_trang(p, x, y, f, k, s=1.0):
    """Quyển mở ra, hai trang trắng tinh."""
    w, h = 250 * s, 330 * s
    if f < .05:
        so_(p, x, y, k, 1.6 * s)
        return
    for i in (-1, 1):
        ww = w * (f if i < 0 else 1)
        a = x - ww if i < 0 else x
        p.box(a - 8, y - h / 2 - 8, ww + 16, h + 16, MAU[k], 12, INK, 6)
        p.box(a + 4, y - h / 2 + 6, max(4, ww - 8), h - 12, WHITE, 6)
        for j in range(5):
            if ww > 80:
                p.line([(a + 26, y - h / 2 + (j + 1) * h / 6), (a + ww - 26, y - h / 2 + (j + 1) * h / 6)], mix(BLUE, WHITE, .8), 3)


def scene_one_oven(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 3, 5, 8, 10, 11, 13, 14, 16)
    if k == 0:
        for i in range(3):
            f = A(p, .04 + i * .12, .25)
            khay(p, go(-300, 420 + i * 540, f), 700, 1.6, MAU[i])
            if f == 1:
                p.steam(420 + i * 540, 620, p.t * .6 + i)
        p.box(130, 764, 1660, 46, WOOD, 14, INK, 6)
    elif k == 1:
        nguoi(p, "sep", 380, 430, 1.25, 1, 1)
        for i in range(3):
            y = 320 + i * 235
            f = A(p, 1.12 + i * .22, .15)
            so_(p, 860, y, i, .9)
            xap(p, 1180, y + 70, 40, mix(MAU[i], WHITE, .35), h=30, pitch=(30, 36))
            if f:
                p.tick(1500, y, round(58 * f))
    elif k == 2:
        for i, x in enumerate(COT):
            ai(p, BA_NGUOI[i], x, 420 + 5 * math.sin(p.t * 8 + i), 1.15, 0, 0)
            mo_hoi(p, x, 420, 1.15)
            khay(p, x, 700, 1.3, MAU[i])
            for j in (-1, 1):
                ban_tay(p, x + j * 172, 726, 1.1)
            if q > 2.55:
                p.tick(x + 150, 320, 38)
    elif k == 3:
        nguoi(p, "sep", 560, 430, 1.3, 1 if q < 4.4 else 0, 1 if q > 4.4 else 0)
        left = clamp(1 - (q - 3.2) / .9) if q < 4.1 else 0
        am_tra(p, 860, 690, 1.3, left, q < 4)
        ban_an(p, 760, 780, 900)
        coc(p, 1080, 712, 1.25, clamp((q - 3.3) / .3) if q < 4 else clamp(1 - (q - 4.05) / .2), "#B7C46A")
        if q > 4.25:
            for i in range(4):
                f = A(p, 4.25 + i * .08, .15)
                if f:
                    ai(p, i, go(2050, 1360 + i % 2 * 260, f), 330 + i // 2 * 330, .8, -1, -1)
    elif k == 4:
        if q < 6:
            nguoi(p, "khoa", 480, 440, 1.3, 0, 1)
            f = A(p, 5.2, .3)
            for i in range(3):
                mat(p, BA_NGUOI[i], 1080 + i * 270, 330, 62)
            p.line([(980, 440), (980 + 760 * f, 230)], RED, 14) if f else None
            if q > 5.5:
                khay(p, 1340, 760, 1.6, MAU[TIM])
                keu(p, 1340, 745, 175, AMBER, 7)
        else:
            f = clamp((q - 6.1) / 1.8)
            x = go(420, 1240, f)
            khay(p, x + 330, 760, 1.5, MAU[TIM])
            nguoi(p, "khoa", x, 430 + 8 * abs(math.sin(p.t * 6)), 1.2, 0, 1)
            p.box(100, 830, 1760, 36, NIGHT, 14, INK, 5)
            for i in range(7):
                a = 140 + (i * 260) % 1720
                p.disc(a, 896, 22, FADE, INK, 5)
            if q > 7.3:  # Gần như chỉ có mỗi việc nướng.
                g = A(p, 7.15, .25)
                bx = x + 370
                p.box(bx - 150 * g, 420 - 120 * g, 300 * g, 240 * g, WHITE, 60 * g, INK, 6)
                if g == 1:
                    for i in range(3):
                        a = bx - 64 + i * 64
                        p.poly([(a - 34, 500), (a, 370 - 14 * math.sin(p.t * 9 + i * 2)), (a + 34, 500)], AMBER)
    elif k == 5:
        lo(p, 1560, 560, 1.15, True, MAU[LUC])
        f = clamp((q - 8.05) / .4)
        p.box(100, 760, 1210, 36, NIGHT, 14, INK, 5)
        if q > 8.5:
            khay(p, 1090, 700, 1.05, MAU[XANH])
        khay(p, go(200, 740, f), 700, 1.05, MAU[TIM])
        nguoi(p, "khoa", go(60, 540, f) - 60, 340, .95, 0 if f < 1 else -1, 1)
        if q >= 9:
            nguoi(p, "son", 1060, 330, .95, -1, -1 if q > 9.4 else 1)
            keu(p, 1090, 700, 170, AMBER, 9) if q < 9.5 else None
        for i in range(3 if f == 1 else 0):
            p.disc(690 + i * 46, 880, 12 + 3 * math.sin(p.t * 5 - i), FADE)
    elif k == 6:
        t = (p.t * .55)
        c = int(t) % 3
        lo(p, 960, 560, 1.55, True, MAU[c])
        g = t % 1
        for j in range(2):
            x = go(380 - 260 * j, 640 - 260 * j, part(g, .75, 1)) if j == 0 else 160
            if j == 0:
                khay(p, x - 80, 720, .95, MAU[(c + 1) % 3])
        khay(p, 1620, 720, .95, MAU[(c + 2) % 3])
        p.tick(1700, 620, 34)
        if q > 10.5:
            p.text(960, 920, 1, 130, RED)
    elif k == 7:  # Một đơn: làm và đứng đợi.
        a, b = L.MOT_DON
        x, sc = 420, 1960
        for i, (d, y) in enumerate(((a, 380), (b, 700))):
            f = A(p, 11.1 + i * .3, .3)
            heads = ("khoa",) if i == 0 else BA_NGUOI
            for j, ten in enumerate(heads):
                mat(p, ten, 300 - j * 92, y - 20, 42)
            w = sc * d * f
            if w > 20:
                p.box(x, y - 65, min(w, sc * a), 130, GREEN, 14, INK, 6)
                if w > sc * a:
                    p.box(x + sc * a - 3, y - 65, w - sc * a + 3, 130, mix(RED, WHITE, .15) if q > 12 else mix(GREEN, WHITE, .5), 14, INK, 6)
        khay(p, x + sc * a / 2, 385, .85, MAU[TIM], True)
        if q > 11.7:
            khay(p, x + sc * a / 2, 705, .85, MAU[TIM], True)
        if q > 12.1:
            for i in range(3):
                if q > 12.15 + i * .24:
                    khay(p, x + sc * a + 140 + i * 236, 705 + 4 * math.sin(p.t * 3 + i), .7, MAU[i])
            p.box(x + sc * a - 18, 610, sc * (b - a) + 36, 180, None, 24, RED, 12)
    elif k == 8:
        t = interp(q, (13.05, 0), (13.8, 32))
        quan3(p, L, "chung-lo-3", t)
        thanh_gio(p, 690, t, XONG["chung-lo-1"], AMBER, head=("khoa",))
        thanh_gio(p, 885, t, XONG["chung-lo-3"], RED, head=BA_NGUOI[::-1])
    elif k == 9:
        f = A(p, 14.15, .35)
        if q < 15:
            if f < .5:
                lo(p, 960, 470, 1.1 * (1 - f), True)
            else:
                kho(p, 960, 450, 1.5 * f)
            for i, x in enumerate(COT):
                p.kitchen(x, 850, True, p.t * .5 + i, .62) if i != 1 else p.kitchen(x, 880, True, p.t * .5, .62)
            for i, (a, b_) in enumerate((((500, 730), (760, 560)), ((960, 770), (960, 660)), ((1420, 730), (1160, 560)))):
                g = (p.t * .8 + i / 3) % 1
                p.line([a, b_], FADE, 8)
                p.disc(go(a[0], b_[0], g), go(a[1], b_[1], g), 18, AMBER, INK, 4)
        else:
            lo(p, 1590, 560, 1.05, True, MAU[TIM])
            for i, ten in enumerate(BA_NGUOI):  # Quán ba quyển, vậy là ba người xếp hàng trước một lò.
                f = A(p, 15.02 + i * .22, .25)
                if f:
                    x = go(-200, 1180 - i * 380, f)
                    ai(p, ten, x, 420 + 8 * abs(math.sin(p.t * 8)) * (f < 1), 1.1, -1, 1)
                    khay(p, x, 700, 1.1, MAU[i])
    else:
        nguoi(p, "khoa", 620, 440, 1.35, 0, 1)
        mo_hoi(p, 620, 440, 1.35)
        a = .5 * math.sin(p.t * 9)
        hx, hy = 860, 640
        p.line([(750, 620), (hx, hy)], INK, 60)
        p.line([(750, 620), (hx, hy)], NGUOI["khoa"], 44)
        p.poly([(hx, hy), (hx - 110 + 80 * a, hy - 210), (hx + 60 + 80 * a, hy - 230), (hx + 130 + 60 * a, hy - 130)], "#D9A15B")
        ban_tay(p, hx, hy, 1.4)
        nguoi(p, "sep", 1380, 440, 1.3, 0 if q < 16.5 else -1, -1)
        if q > 16.45:
            p.poly([(1130, 210), (1092, 284), (1168, 284)], BLUE)
            p.disc(1130, 296, 40, BLUE)
            p.text(1130, 420, "≠", 150, RED, count=False)
            p.tick(1130, 600, 46)


def am_tra(p, x, y, s, left, pour):
    """Ấm trà; left là phần còn lại."""
    dx = -8 if pour else 0
    p.disc(x + dx, y, 78 * s, WHITE, INK, 6)
    if left > .02:
        a = math.pi * .5 * left  # Nửa góc của phần nước còn trong ấm.
        p.poly([(x + dx + 66 * s * math.sin(a * j / 8), y + 66 * s * math.cos(a * j / 8)) for j in range(-8, 9)], "#B7C46A")
    p.line([(x + dx + 70 * s, y), (x + dx + 128 * s, y - 52 * s)], INK, round(24 * s))
    p.line([(x + dx + 72 * s, y - 2), (x + dx + 126 * s, y - 50 * s)], WHITE, round(13 * s))
    p.box(x + dx - 32 * s, y - 100 * s, 64 * s, 26 * s, FADE, 10, INK, 5)
    p.d.arc([v * S for v in (x + dx - 130 * s, y - 46 * s, x + dx - 50 * s, y + 46 * s)], 80, 280, INK, 12 * S)


def kho(p, x, y, s=1.0):
    """Kho dữ liệu: hình trụ ba tầng."""
    w, h, e = 170 * s, 84 * s, 34 * s
    for i in (2, 1, 0):
        top = y - 126 * s + i * h
        p.box(x - w, top, 2 * w, h, "#8AA0B4", 0, INK, 5)
        p.d.ellipse([v * S for v in (x - w, top + h - e, x + w, top + h + e)], "#8AA0B4", INK, 5 * S)
        p.d.rectangle([v * S for v in (x - w + 4, top + 2, x + w - 4, top + h - 2)], "#8AA0B4")
        p.d.ellipse([v * S for v in (x - w, top - e, x + w, top + e)], mix("#8AA0B4", WHITE, .45), INK, 5 * S)
        p.disc(x - w + 40 * s, top + h * .72, 10 * s, GREEN, INK, 3)


def ba_hoi(p, y, state, s=1.0, xs=(420, 960, 1500), hold=False):
    """Ba chỗ có thể kẹt: cái lò, một quyển, tay người. state: None đang hỏi, True không kẹt, False kẹt ở đây."""
    for i, x in enumerate(xs):
        st = state[i]
        p.box(x - 220 * s + 8, y - 200 * s + 11, 440 * s, 400 * s, mix(PAPER, INK, .22), 26)
        p.box(x - 220 * s, y - 200 * s, 440 * s, 400 * s, WHITE if st is not True else mix(GREEN, WHITE, .85), 26, INK if st is None else GREEN if st else RED, 7 if st is None else 12)
        if i == 0:
            lo(p, x, y, .78 * s, False)
        elif i == 1:
            if hold:  # Cả ba quyển đang nằm trong tay Khoa.
                mat(p, "khoa", x, y - 108 * s, 40 * s)
            for j in range(3):
                so_(p, x + (j - 1) * (112 if hold else 128) * s, y + (92 if hold else 70) * s, j, .62 * s)
                if hold:
                    if j != 1:
                        ban_tay(p, x + (j - 1) * 172 * s, y + 104 * s, 1.5 * s)
                    continue
                xap(p, x + (j - 1) * 128 * s, y - 20 * s, 9, mix(MAU[j], WHITE, .35), cols=3, w=26 * s, h=24 * s, pitch=(31 * s, 30 * s))
        else:
            mat(p, "khoa", x, y - 60 * s, 62 * s, -1 if st is False else 0)
            for j in (-1, 1):
                ban_tay(p, x + j * 120 * s, y + (90 + 14 * math.sin(p.t * 14 + j)) * s, 2.0 * s)
        if st is None:
            hoi(p, x, y - 255 * s, round(110 * s))
        else:
            p.tick(x + 190 * s, y - 180 * s, round(44 * s), st)


def scene_the_right_time(p, v, u, L):
    q, b = p.q, L.r["khach-don-hon-tay"]
    k = p.stage(1, 3, 4, 5, 9, 10, 11, 12, 13, 14, 15, 16)

    def duong_lag(t, x=640, w=1160, h=600, y=940):
        at, val = do_thi(p, b, t, 0, 72, 235, x, y, w, h)
        n = b.total(min(t, 71.1))
        p.disc(at(min(t, 71)), val(n), 18, RED, INK, 5)
        return at, val, n

    if k == 0:
        for i in range(7):
            den_long(p, 210 + i * 250, 300 + 26 * math.sin(i * 1.7), .95)
        p.line([(100, 206), (1820, 206)], INK, 6)
        f = A(p, .15, .5)
        for i in range(3):
            x = 380 + i * 560
            p.box(x - 170, go(1200, 560, f), 340, 300, mix(WOOD, WHITE, .3), 8, INK, 6)
            for j in range(5):
                p.box(x - 200 + j * 80, go(1130, 490, f), 80, 76, RED if j % 2 == i % 2 else WHITE, 6, INK, 4)
            p.disc(x, go(1290, 650, f) + 40, 40, AMBER, INK, 5)
    elif k == 1:
        n = 3 + int(6 * clamp((q - 1.1) / .8))
        bep(p, "khoa", 380, 430, 1.25)
        for i in range(n):
            g = clamp((q - 1.1) / .8 * 6 - i + 3)
            ai(p, i, go(2050, 820 + i % 5 * 220, g), 330 + i // 5 * 330, .8, 0, -1)
        if q > 2.3:
            for i in range(2):
                f = A(p, 2.3 + i * .25, .2)
                p.tick(290 + i * 180, 235, max(1, round(34 * f)))
    elif k == 2:  # Hai người vào, một phần ra.
        r = (p.t * .55) % 1
        for i in range(2):
            g = part(r, i * .12, .5 + i * .12)
            ai(p, i, go(-120, 330 + i * 230, g), 460, .95, 0, 1)
        bep(p, "khoa", 1080, 430, 1.25)
        g = part(r, .5, 1)
        to_(p, go(1240, 1640, g), 640, 1.4)
        if q > 3.45:
            p.text(445, 850, 2, 190, RED)
            p.text(1640, 850, 1, 190, GREEN)
    elif k == 3:
        t = interp(q, (4.08, 0), (4.92, 20))
        duong_lag(t)
        bep(p, "khoa", 330, 430, 1.1)
        mo_hoi(p, 330, 430, 1.1)
    elif k == 4:
        if q < 6:
            f = A(p, 5.1, .25)
            nguoi(p, "sep", 560, 440, 1.35, 0, 1 if q > 5.4 else -1)
            hy = go(840, 600, f)
            p.box(300, 840, 260, 40, WOOD, 10, INK, 5)
            may_ban(p, 400, 770, .75, False)
            chi_tay(p, "sep", 560, 440, 420, go(560, 640, f), 1.3, -1)
            nguoi(p, "khoa", 1500, 460, 1.2, 0, -1)
            if q > 5.5:
                chu(p, 1020, 270, "kẹt ở đâu vậy em?", 64, tail=(690, 400))
        else:
            st = [None, None, None]
            if q > 6.5:
                st[0] = True
            if q > 7.7:
                st[1] = True
            if q > 8.4:
                st[2] = False
            ba_hoi(p, 620, st, 1.2, hold=q > 7.4)
    elif k == 5:
        t = interp(q, (9.25, 20), (9.92, 35.0))
        at, val, n = duong_lag(t)
        p.line([(at(20), 940), (at(20), val(127))], INK, 6)
        ai(p, "sep", 220, 330, .85, -1, 1)
        for i in range(2):
            f = A(p, 9.05 + i * .06, .6)
            ai(p, ("ba", "son")[i], go(-140, 200 + i * 220, f), 700 + 8 * abs(math.sin(p.t * 8 + i)), .8, 0, 1)
        p.text(at(t) - 130, max(330, val(n) - 40), n, 100, RED)
    elif k == 6:
        for i, x in enumerate(COT):
            f = A(p, 10.45 + i * .1, .25)
            ai(p, ("son", "khoa", "ba")[i], x, 420, 1.05, 0, 0)
            so_(p, go(960 + (i - 1) * 150, x, f), go(860, 640, f) + 10 * math.sin(p.t * 4 + i) * (f < 1), i, .85)
        n = int(10 * clamp((q - 10.1) / .85))
        for i in range(n):
            p.ticket(170 + i * 176, 930, None, .95)
    elif k == 7:
        t = interp(q, (11.1, 35.0), (11.9, 69.6))
        at, val, n = duong_lag(t)
        p.line([(at(35.2), 940), (at(35.2), val(224))], INK, 6)
        for i, ten in enumerate(BA_NGUOI):
            ai(p, ten, 220 + i * 210 if i < 2 else 325, 330 if i < 2 else 700, .74, 1, 0)
        for i, (x, y) in enumerate(((220, 480), (430, 480), (325, 850))):
            so_(p, x, y, i, .5)
        p.text(at(40), 260 + 60, 224, 100, RED) if q < 11.5 else None
        if q > 11.88:
            p.tick(1740, 760, 46)
    elif k == 8:
        nguoi(p, "sep", 480, 440, 1.3, 0, 1)
        f, g = A(p, 12.1, .25), A(p, 12.5, .25)
        may_ban(p, 1540, 640, 1.3, False)
        if f:
            hoi(p, 960, 560, round(340 * max(.05, f)))
        if g:
            p.arrow(1120, 1300, 580)
    elif k == 9:
        mat(p, "khoa", 480, 480, 130, 0 if q < 13.5 else 1, 1)
        for j in (-1, 1):
            ban_tay(p, 480 + j * 220, 720 + 16 * math.sin(p.t * 14 + j), 2.6)
        f = A(p, 13.35, .3)
        for i, ten in enumerate(("son", "ba")):
            ai(p, ten, go(2100, 1080 + i * 380, f), 440, 1.2, 1, -1)
            if f == 1:
                so_(p, 1080 + i * 380, 720, (XANH, LUC)[i], .95)
        if q > 13.7:
            p.tick(1290, 300, 60)
    elif k == 10:
        for i in range(3):
            so_(p, 210 + i * 200, 860, i, .8)
        xap(p, 410, 740, 110, mix(MAU[TIM], WHITE, .35), h=30, pitch=(30, 38), cols=8, w=27)
        f = A(p, 14.35, .2)
        if f:
            lo(p, 1330, 700, 1.0, True, MAU[TIM])
        for i in range(3):
            g = A(p, 14.6 + i * .08, .15)
            if g:
                ai(p, ("son", "ba", "tu")[i], (750, 1005, 1690)[i], 400, .8, -1, (-1, 1, -1)[i])
                tay(p, ("son", BA, TU)[i], (750, 1005, 1690)[i], 400, .8, 1)
    elif k == 11:
        ban_an(p, 560, 850, 660)
        p.kitchen(560, 700, True, p.t * .5, .8)
        dong_ho(p, 560, 380, 100, (p.t * .25) % 1)
        f = A(p, 15.45, .3)
        p.kitchen(go(2300, 1340, f), 600, True, p.t * .5, 1.5)
        if f == 1:
            dong_ho(p, 1690, 300, 100, (p.t * .6) % 1)
            p.text(960, 600, "≠", 170, RED, count=False)
    else:
        f = A(p, 16.15, .25)
        cong_dien(p, 520, 560, f, 1.6)
        g = clamp((q - 16.4) / .3)
        xap(p, 1340, 830, 60 * g, mix(MAU[TIM], WHITE, .35), w=36, h=36, pitch=(40, 42))
        so_(p, 1340, 330, TIM, .95) if g < 1 else None
        if q > 16.7:
            y = 900 + 12 * math.sin(p.t * 6)
            p.line([(960, 760), (960, y)], GREEN, 22)
            p.poly([(960, y + 60), (900, y - 10), (1020, y - 10)], GREEN)


def cong_dien(p, x, y, f, s=1.0):
    """Cầu dao: f là đã gạt xuống bao nhiêu."""
    p.box(x - 120 * s, y - 170 * s, 240 * s, 340 * s, WHITE, 20, INK, 7)
    p.box(x - 40 * s, y - 110 * s, 80 * s, 220 * s, NIGHT, 14, INK, 5)
    cy = go(y - 70 * s, y + 70 * s, f)
    p.box(x - 66 * s, cy - 32 * s, 132 * s, 64 * s, GREEN if f < .5 else RED, 14, INK, 6)
    ban_tay(p, x + 74 * s, cy + 10 * s, 1.7 * s)


def xoay(p, x, y, r, w=16):
    """Vòng xoay chờ."""
    p.d.arc([v * S for v in (x - r, y - r, x + r, y + r)], 0, 360, XAM, w * S)
    a = p.t * 260 % 360
    p.d.arc([v * S for v in (x - r, y - r, x + r, y + r)], a, a + 95, BLUE, w * S)


def may_me(p, x, y, s=1.0, again=False):
    """Điện thoại của mẹ cô bé: đặt món rồi, máy cứ xoay."""
    p.box(x - 130 * s, y - 230 * s, 260 * s, 460 * s, INK, 40 * s)
    p.box(x - 112 * s, y - 196 * s, 224 * s, 390 * s, WHITE, 18 * s)
    p.bowl(x, y - 128 * s, .85 * s)
    xoay(p, x, y + 6 * s, 50 * s, round(15 * s))
    p.box(x - 84 * s, y + 96 * s, 168 * s, 70 * s, GREEN if again else FADE, 34 * s, INK, 5)


def nha(p, x, y, s=1.0):
    """Căn nhà của cô bé; (x, y) là giữa thân nhà."""
    p.poly([(x - 160 * s, y - 90 * s), (x, y - 210 * s), (x + 160 * s, y - 90 * s)], RED)
    p.line([(x - 160 * s, y - 90 * s), (x, y - 210 * s), (x + 160 * s, y - 90 * s), (x - 160 * s, y - 90 * s)], INK, max(4, round(7 * s)))
    p.box(x - 130 * s, y - 90 * s, 260 * s, 210 * s, WHITE, 4, INK, max(4, round(6 * s)))


def ham_xe(p, x=60, y=190, w=1800, h=810):
    """Dưới hầm xe: tối, cột bê tông có vạch vàng đen."""
    p.box(x, y, w, h, mix(NIGHT, WHITE, .12), 30)
    for cx in (x + 110, x + w - 190):
        p.box(cx, y, 80, h, mix(FADE, NIGHT, .3), 0, INK, 5)
        for i in range(4):
            p.box(cx + 3, y + h - 230 + i * 50, 74, 26, AMBER if i % 2 == 0 else INK, 0)
    p.line([(x + 210, y + h - 60), (x + w - 210, y + h - 60)], mix(NIGHT, INK, .4), 8)


def song(p, x, y, s, bars):
    for i in range(4):
        h = (30 + 26 * i) * s
        p.box(x + i * 40 * s, y - h, 28 * s, h, WHITE if i < bars else mix(NIGHT, WHITE, .3), 5, INK, 3)


def scene_spinning_circle(p, v, u, L):
    q = p.q
    k = p.stage(1, 3, 5, 6, 8, 9, 11, 12, 13, 14, 16, 17, 18, 19, 20)
    if k == 0:
        trang(p, 1660, 280, 70)
        nguoi(p, "khoa", 420, 460, 1.15, 0, 1)
        f = A(p, .15, .6)
        for i in range(3):
            x = 840 + i * 330
            p.box(x - 140, 740, 280, 38, WOOD, 10, INK, 6)
            p.box(x - 14, 776, 28, 170, mix(WOOD, INK, .35), 4, INK, 4)
            g = clamp(f * 3 - i)
            if g:  # Ghế úp lên bàn.
                y = go(900, 736, g)
                p.box(x - 62, y - 26, 124, 26, GO, 6, INK, 5)
                for j in (-48, 32):
                    p.box(x + j, y - 126, 16, 102, GO, 4, INK, 4)
    elif k == 1:
        man_lag(p, 1060, 560, .95, (.35, .8, .5) if q < 1.2 else (.06, .1, .05))
        f = A(p, 1.3, .4)
        st, sec = clamp((q - 2.12) / .25), clamp((q - 2.42) / .45)
        z = A(p, 2.02, .12)
        gx, gy = go(420, 1520, f), go(720, 520, f)
        if q < 2.05:
            nguoi(p, "khoa", 300, 430, 1.2, 0, 1)
            giay(p, gx, gy, .72, SAU, title=3, ep=True)
        else:
            giay(p, go(gx, 1240, z), go(gy, 590, z), go(.72, 1.62, z), SAU, title=3, strike=st or .001, second=sec, ep=True)
            nguoi(p, "khoa", 420, 450, 1.25, 1 if sec == 1 else 0, 1)
            if sec and sec < 1:
                but(p, 1080 + 330 * ((sec * 2) % 1), 800 + (90 if sec > .5 else 0), 1.4, -.5)
            elif st and st < 1:
                but(p, 960 + 560 * st, 340, 1.4, -.2)
    elif k == 2:
        nguoi(p, "ban", 480, 440, 1.3, 0, 1)
        nguoi(p, "khoa", 1440, 440, 1.3, 0 if q < 4 else 1, -1)
        f = A(p, 4.15, .4) if q >= 4 else 0
        set_(p, 960, 480, go(1.7, .55, f))
        if q > 3.5 and q < 4:
            hoi(p, 1180, 300, 130)
        if f == 1:
            p.tick(1110, 480, 44)
    elif k == 3:
        f = A(p, 5.35, .4)
        p.kitchen(460, 480, q < 5.2, p.t * .5, 1.1, q < 5.2)
        p.kitchen(1460, 480, q > 5.7, p.t * .5, 1.1, q > 5.7)
        so_(p, go(460, 1460, f), 850 - 90 * math.sin(math.pi * f), TIM, 1.05)
        if q > 5.2:
            set_(p, 250, 330, .55)
    elif k == 4:
        ring_ = q < 7
        may_ban(p, 420 + (12 * math.sin(p.t * 40) if ring_ else 0), 700, 1.5, True)
        if ring_:
            nguoi(p, "khoa", 1200, 440, 1.3, 0, -1)
        else:
            ai(p, "me", 1130, 440, 1.3, 0, -1)
            f = A(p, 7.35, .3)
            if f:
                p.box(1590 - 150 * f, 420 - 150 * f, 300 * f, 330 * f, WHITE, 16, INK, 6)
                if f == 1:
                    ai(p, "be", 1590, 400, .72, 1, 0)
    elif k == 5:
        ham_xe(p)
        ai(p, "me", 760, 460, 1.35, 0, 1)
        p.box(1010, 520, 90, 170, INK, 18)
        p.box(1021, 534, 68, 130, WHITE, 8)
        chi_tay(p, "me", 760, 460, 1040, 690, 1.35)
        song(p, 1260, 560, 1.5, 1 if math.sin(p.t * 4) > 0 else 0)
    elif k == 6:
        ham_xe(p)
        ai(p, "me", 560, 460, 1.3, -1, 1)
        may_me(p, 1160, 600, 1.5)
        f = A(p, 9.2, .3)
        if f:  # Đặt giao về nhà cho con bé.
            nha(p, 1520, 820, .85)
            mat(p, "be", 1520, 800, 32, 0)
            if q < 10:
                g = (p.t * .7) % 1
                to_(p, go(1320, 1440, g), 560 + 60 * g, .6, False)
        if q >= 10:
            hoi(p, 1520, 420, 230, WHITE)
    elif k == 7:
        nguoi(p, "khoa", 400, 440, 1.25, 0 if q < 11.7 else -1, 1)
        n = 7
        x, y, w, rh = 820, 215, 620, 104
        p.box(x + 9, y + 12, w, rh * n + 40, mix(PAPER, INK, .25), 14)
        p.box(x, y, w, rh * n + 40, WHITE, 14, INK, 6)
        p.box(x, y, 34, rh * n + 40, MAU[TIM], 14, INK, 5)
        for i in range(n):
            cy = y + 20 + rh * (i + .5)
            if i < n - 1:
                p.bowl(x + 130, cy - 6, .52)
                p.line([(x + 210, cy), (x + w - 80 - i * 47 % 110, cy)], mix(INK, WHITE, .45), 11)
            if i:
                p.line([(x + 50, cy - rh / 2), (x + w - 14, cy - rh / 2)], mix(BLUE, WHITE, .7), 3)
        lens(p, x + 330, interp(q, (11.1, y + 80), (11.65, y + 20 + rh * (n - .5))), 74)
        if q > 11.7:
            p.tick(x + w + 110, y + 20 + rh * (n - .5), 50, False)
    elif k == 8:  # Còn đang đi, hay không bao giờ tới?
        may_me(p, 230, 560, .85)
        so_(p, 1690, 560, TIM, 1.35)
        for i, y in enumerate((370, 770)):
            p.line([(400, 560), (560, y), (1360, y), (1540, 560)] if i == 0 else [(400, 560), (560, y), (980, y)], XAM, 26)
        g = (p.t * .22) % 1
        p.ticket(go(560, 1360, g), 370, None, 1.3)
        if q > 12.45:
            f = clamp((q - 12.5) / .35)
            x = go(560, 1000, f)
            if f < 1:
                p.ticket(x, 770, None, 1.3 * (1 - .5 * f))
            else:
                for i in range(7):
                    a = i * 2 * math.pi / 7
                    p.disc(1060 + 60 * math.cos(a), 770 + 60 * math.sin(a), 9, FADE)
                hoi(p, 1060, 770, 90)
    elif k == 9:
        f = A(p, 13.15, .2)
        nguoi(p, "ban", 960, 440, 1.5, 0, 0 if q < 13.5 else math.sin(p.t * 2))
        if q < 13.5:
            p.disc(960, 513, 20 * f, INK)
            ban_tay(p, 1200, go(760, 560, f), 1.7)
        else:
            ban_tay(p, 1060, 545, 1.7)
            for i in range(3):
                p.disc(1300 + i * 70, 330 + 10 * math.sin(p.t * 5 - i), 18, FADE)
    elif k == 10:
        y = 620
        may_me(p, 230, 560, .85)
        so_(p, 900, 560, TIM, 1.35)
        ai(p, "be", 1680, 420, .95, 1, 0)
        p.box(1500, 660, 360, 36, WOOD, 10, INK, 5)
        to_(p, 1680, 610, .9)
        f = A(p, 14.15, .55)
        p.line([(1040, y), (1480, y)], XAM, 34)
        if f:
            p.line([(1040, y), (go(1040, 1480, f), y)], GREEN, 34)
        if q < 15:
            p.line([(380, y), (740, y)], mix(PAPER, INK, .06), 34)
        else:  # Khúc chưa ai ngó tới.
            g = A(p, 15.1, .4)
            for i in range(int(9 * g)):
                p.line([(390 + i * 40, y), (406 + i * 40, y)], RED, 30)
            if g == 1:
                hoi(p, 560, 460, 190)
                p.box(360, 560, 410, 120, None, 40, RED, 9)
    elif k == 11:
        ham_xe(p)
        ai(p, "me", 480, 460, 1.2, -1, 1)
        may_me(p, 1160, 600, 1.55, True)
        ngon_tay(p, 1270 + 20 * math.sin(p.t * 2), 830 + 26 * math.sin(p.t * 3), 1.3)
    elif k == 12:
        nguoi(p, "khoa", go(420, 330, A(p, 17.1, .3)), 440, 1.2, 0, 1)
        ke(p, 690, 380, 1.15, (None,) * 4, (1, 1, 0, 0), (0,) * 4, hot=2 + int(p.t * 1.2) % 2 if q > 17.4 else None)
    elif k == 13:
        s = 1.35
        ke(p, 960 - 1.5 * 230 * s, 480, s, (None,) * 3, (1, A(p, 18.5, .08), A(p, 18.88, .08)), (0, clamp((q - 18.3) / .2), clamp((q - 18.68) / .2)))
        for i, c in enumerate((AMBER, BLUE)):
            f = A(p, 18.06 + i * .38, .2)
            if f:
                x = 960 + i * 230 * s
                p.box(x - 80, 480 + 264 * s, 160, 80, c, 10, INK, 5)
                if q < 18.32 + i * .38:
                    p.box(x - 95, 240, 190, 120, c, 12, INK, 6)
    elif k == 14:
        p.poly([(420, 420), (1060, 190), (1700, 420)], RED)
        p.line([(420, 420), (1060, 190), (1700, 420), (420, 420)], INK, 9)
        p.box(500, 420, 1120, 590, WHITE, 6, INK, 9)
        p.box(1330, 480, 210, 200, TOI, 8, INK, 7)  # Cửa sổ đêm.
        trang(p, 1435, 560, 36)
        p.line([(1435, 480), (1435, 680)], WOOD, 8)
        ai(p, "be", 940, 560, 1.15, -1, 1 if math.sin(p.t * 1.5) > 0 else -1)
        p.box(640, 840, 640, 42, WOOD, 12, INK, 6)
        for i in (680, 1204):
            p.box(i, 880, 32, 126, mix(FADE, INK, .1), 0, INK, 4)
        cho_trong(p, 940, 772, 1.05 + .06 * math.sin(p.t * 5))
        f = A(p, 19.1, .3)
        p.ticket(250, 560, None, 1.6)
        p.line([(150, 640), (150 + 200 * f, 640 - 160 * f)], RED, 16) if f else None
    else:
        ham_xe(p, 60, 190, 1180, 810)
        ai(p, "me", 390, 460, 1.1, -1, 1)
        may_me(p, 860, 600, 1.4, True)
        ngon_tay(p, 950, 790 + 24 * math.sin(p.t * 2.4), 1.25)
        so_mo(p, 1400, 340, 330, (1, 2, 3, 4, 5), None, 96, shown=0)
        for i in range(5):
            cy = 360 + 96 * (i + .5)
            c = 0 if i < 4 else .7
            p.bowl(1495, cy - 6, .46, mix(RED, WHITE, c))
            p.line([(1560, cy), (1680, cy)], mix(mix(INK, WHITE, .45), WHITE, c), 10)
        hoi(p, 1565, 945, 120)


def ngon_tay(p, x, y, s=1.0):
    """Ngón tay lơ lửng trên nút."""
    p.line([(x, y), (x + 120 * s, y + 110 * s)], INK, round(66 * s))
    p.line([(x, y), (x + 120 * s, y + 110 * s)], SKIN, round(52 * s))
    p.disc(x - 2 * s, y - 2 * s, 12 * s, WHITE, INK, 3)


# ĐĂNG KÝ
NEW = {name[6:]: scene for name, scene in list(globals().items()) if name.startswith("scene_")}
KE_THUA = {"empty_table"}  # Bài 03 cũng có cảnh tên này; mỗi lần dựng chỉ nạp một bài nên bài 08 dùng hình của mình.
if clash := {n for n in NEW.keys() - KE_THUA if diner.SCENES.get(n, NEW[n]) is not NEW[n]}:
    raise ValueError(f"Trùng tên cảnh: {clash}")
diner.SCENES.update(NEW)
