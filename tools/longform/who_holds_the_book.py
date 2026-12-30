"""Hình bài 07: ai đang cầm sổ. Dùng bộ nét của diner.py, same_name.py, which_setting.py, where_to_resume.py.

Kafka ngồi sau một bức vách, quay lưng về bếp, chỉ nghe các chấm báo. Khoa cũ là cái bóng mờ ôm sổ.
Hai đồng hồ khác dáng: chấm báo + thanh hạn nằm ngang; vòng tròn đếm từ lần lật sổ.
Sổ của anh Sơn màu xanh, sổ của Khoa màu tím; quán ba quyển thêm một quyển màu lục.
Các cảnh thí nghiệm phát lại đúng mốc giây trong evidence.json; cảnh kể chuyện thì không gắn số.
"""
import math

import diner
from diner import AMBER, BLUE, FADE, GREEN, INK, NIGHT, PAPER, RED, WHITE, WOOD, clamp, interp, mix, part
from party import comma, quyen
from same_name import A, GREY, NGUOI, SKIN, ban_an, go, hoi, lap, may, may_chu, nguoi, nha, trang
from which_key import chair, ghost, lens, man
from which_setting import HANH, coc, may_nghi, spring, tay
from where_to_resume import TOI, bep_gas, cau, chu, day, den_tran, man_hinh, set_, toi

S = diner.S
XANH, TIM = 0, 1  # Quyển của anh Sơn, quyển của Khoa.
MAU = (BLUE, "#8A5FB0", "#23808F")
AO = ("#D98BA0", "#C9A84C", "#9BAF6B", "#B98BC9", "#C98F72")  # Khách vô danh, không trùng áo nhân vật.
DAT, NUOC = "#9C4A2B", "#D0702F"  # Nồi đất và nước bò kho.
XAM = mix(PAPER, INK, .17)
MOI = "#C9E2CF"  # Người mới, khăn vàng.
VACH = 1230


# ---- Dữ liệu ----------------------------------------------------------------

class Buoi:
    """Một buổi thật, tính bằng giây từ mốc chính của buổi."""

    def __init__(self, events, zero, before=8, after=80):
        z = zero if isinstance(zero, int) else next(e["ms"] for e in events if e["event"] == "MARK" and e["what"] == zero)
        self.zero = z
        ev = [(round((e["ms"] - z) / 1000, 3), e) for e in sorted(events, key=lambda e: e["ms"])]
        self.mark = {e["what"]: t for t, e in reversed(ev) if e["event"] == "MARK"}
        end = min((t for w, t in self.mark.items() if w.startswith("dong-cua") or w in ("ngung-nhin", "nguoi-moi-ve")), default=after)
        self.end = end
        ev = [(t, e) for t, e in ev if t <= end]
        self.starts = [(t, e["who"], e["order"], e["book"]) for t, e in ev if e["event"] == "START"]
        self.dones = [(t, e["who"], e["order"], e["book"]) for t, e in ev if e["event"] == "DONE"]
        self.beats = {}
        for t, e in ev:
            if e["event"] == "HEARTBEAT":
                self.beats.setdefault(e["who"], []).append(t)
        self.given = [(t, e["who"], e["books"]) for t, e in ev if e["event"] == "ASSIGNED"]
        self.taken = [(t, e["who"], e["books"]) for t, e in ev if e["event"] in ("REVOKED", "LOST")]
        self.group = [(t, [(m["client"][:-2], m["member"], m["books"]) for m in e["members"]]) for t, e in ev if e["event"] == "GROUP"]
        self.segs = {}
        for book in {s[3] for s in self.starts}:
            out = []
            for t, who, order, b in self.starts:
                if b != book:
                    continue
                done = next((d for d, w, o, _ in self.dones if d >= t and w == who and o == order), end)
                if out and out[-1][2] == who and t - out[-1][1] < 2.4:
                    out[-1][1] = max(done, t + .3)
                else:
                    out.append([t, max(done, t + .3), who])
            self.segs[book] = out

    def idle(self, book):
        """Khoảng dài nhất giữa hai lần bắt đầu một đơn của quyển, tính từ quanh mốc chính trở đi."""
        ts = [t for t, _, _, b in self.starts if b == book]
        return max(((b - a, a, b) for a, b in zip(ts, ts[1:]) if b > 0), key=lambda x: x[0])

    def assigned(self, who, book, after=0.0):
        return next(t for t, w, books in self.given if w == who and book in books and t >= after)

    def gone(self, who, after=0.0):
        """Lúc Kafka không còn kể tên người này."""
        return next(t for t, members in self.group if t >= after and who not in [m[0] for m in members])

    def cooked(self, t, book=TIM):
        out = {}
        for d, _, o, b in self.dones:
            if b == book and d <= t:
                out[o] = out.get(o, 0) + 1
        return out

    def open_(self, t, book=TIM):
        """Những đơn đang nấu dở ở giây t: (người, đơn)."""
        out = {(w, o) for s, w, o, b in self.starts if b == book and s <= t}
        for w, o in list(out):
            s = max(x for x, w2, o2, _ in self.starts if (w2, o2) == (w, o) and x <= t)
            if any(s <= d <= t for d, w2, o2, _ in self.dones if (w2, o2) == (w, o)):
                out.discard((w, o))
        return out


class Holder:
    def __init__(self, events):
        rounds = {}
        for e in events:
            rounds.setdefault(e["round"], []).append(e)
        zero = {"mo-lai-mot-minh": "cup-dien", "mo-lai-sau-20-giay": "cup-dien", "chet-roi-mo-lai": "cup-dien", "chet-roi-mo-lai-hop-tac": "cup-dien",
                "chet-khong-mo-lai": "cup-dien", "bang-ten-mo-lai": "cup-dien", "bang-ten-nghi": "tat-dang-hoang", "tat-dang-hoang": "tat-dang-hoang",
                "chet-sau-giay": "cup-dien", "dung-hinh-6": "dung-hinh", "dung-hinh-45": "dung-hinh", "them-nguoi": "don-15-giay", "them-nguoi-hop-tac": "don-15-giay"}
        for name in ("don-lau", "don-lau-noi-gio"):  # Mốc: lúc nồi bò kho được bắc lên lần đầu.
            zero[name] = min(e["ms"] for e in rounds[name] if e["event"] == "START" and e["order"] == 4)
        for name in ("me-muoi", "me-ba", "me-muoi-record"):
            zero[name] = min(e["ms"] for e in rounds[name] if e["event"] == "START")
        self.r = {k: Buoi(rounds[k], z) for k, z in zero.items()}
        d = self.r["don-lau"]
        # Tám lần bắc nồi: (lúc bắc, lúc chín hoặc None, ai nấu).
        self.pots = []
        for s, who, o, _ in d.starts:
            if o == 4:
                self.pots.append((s, next((x for x, w, o2, _ in d.dones if o2 == 4 and w == who and x > s), None), who))
        self.pots_done = [p for p in self.pots if p[1] is not None]
        # Dải chỉ nhích tới đơn đầu của mẻ nấu lại; chỗ bắt đầu đọc của các lần sau cho biết đã lưu tới đâu.
        firsts = [t for t, _, o, _ in d.starts if o == 1]
        self.ribbon_moved = next(x for x, _, o, _ in d.dones if o == 1 and x > firsts[-1])
        # Lúc bếp tự xin ra trong từng lần nấu: người kế được giao sổ ngay sau đó; vòng đếm bắt đầu mười giây trước.
        self.leave = [d.gone("2-khoa", 0)]
        for s, _, who in self.pots[1:]:
            other = "2-khoa" if who == "1-son" else "1-son"
            self.leave.append(next((t - .05 for t, w, bk in d.given if w == other and TIM in bk and t > s + 5), s + 9.9))
        self.other_first = {}
        for t, _, o, b in d.starts:
            if b == XANH:
                self.other_first.setdefault(o, t)
        self.wait1 = self.r["mo-lai-mot-minh"].assigned("2-khoa-lai", 0)
        late = self.r["mo-lai-sau-20-giay"]
        self.reopen, self.wait2 = late.mark["mo 2-khoa-lai"], late.assigned("2-khoa-lai", 0)
        two = next(m for t, m in self.r["mo-lai-mot-minh"].group if t > 0 and len(m) == 2)
        self.codes = [m[1][-4:] for m in two]
        self.cakes = {k: [(t, o) for t, _, o, _ in self.r[k].dones] for k in ("me-muoi", "me-ba", "me-muoi-record")}

    def waiting(self, t):
        """Khách của quyển bên kia chưa ai đụng tới. Khách gọi cách nhau 1,053 giây, đơn 7 tới đơn 77 (sự kiện SENT trong rebalance.json)."""
        sent = 1 + clamp(int((t - .83) / 1.05284) + 1, 0, 71) if t > .83 else 1
        return int(sent - sum(x <= t for x in self.other_first.values()))


def load(events):
    return Holder(events)


# ---- Đồ vật -----------------------------------------------------------------

def so_(p, x, y, k, s=1.0):
    quyen(p, x, y, k, s, False, MAU[k])


def mat(p, ten, x, y, r, mood=0, look=0):
    """Chỉ cái đầu, để đặt trong danh sách và đầu hàng."""
    s = r / 82
    if ten == "moi":
        man(p, x, y, MOI, s, False, mood, look, True)
        p.poly([(x - 62 * s, y + 92 * s), (x + 62 * s, y + 92 * s), (x, y + 150 * s)], AMBER)
    else:
        nguoi(p, ten, x, y, s, mood, look)


def om(p, ten, x, y, s, books=(), mood=0, look=0):
    """Người ôm sổ trước ngực; books là các quyển đang cầm."""
    mat(p, ten, x, y, 82 * s, mood, look)
    n = len(books)
    for i, k in enumerate(books):
        so_(p, x + (i - (n - 1) / 2) * 104 * s, y + 212 * s, k, .74 * s if n == 1 else .62 * s)
    if n:
        w = (66 if n == 1 else 52 + 52 * (n - 1)) * s
        for i in (-1, 1):
            p.disc(x + i * w, y + 226 * s, 21 * s, SKIN, INK, max(2, round(4 * s)))


def dung(p, ten, x, y, s=1.0, f=1.0, mood=0, look=0):
    """Đứng: f = 1 khoanh tay, 0 buông tay."""
    mat(p, ten, x, y, 82 * s, mood, look)
    tay(p, MOI if ten == "moi" else ten, x, y, s, f)


def bong(p, x, y, s=1.0, k=TIM, f=1.0, bg=PAPER):
    """Khoa cũ: cái bóng mờ ôm sổ. f là độ còn rõ, 0 là tan hẳn."""
    y += 8 * s * math.sin(p.t * 1.7)
    if f > .03:
        c, e = mix(bg, NGUOI["khoa"], .6 * f), mix(bg, NIGHT, .62 * f)
        w = max(3, round(6 * s))
        hem = [(x + (-115 + 230 * i / 12) * s, y + (285 + (16 if i % 2 else -10)) * s) for i in range(13)]
        side = [(x + 115 * s, y + 170 * s), (x + 88 * s, y + 108 * s), (x + 40 * s, y + 90 * s), (x - 40 * s, y + 90 * s), (x - 88 * s, y + 108 * s), (x - 115 * s, y + 170 * s)]
        p.poly([*hem, *side], c)
        p.line([*hem, *side, hem[0]], e, w)
        p.disc(x, y, 82 * s, mix(bg, WHITE, .75 * f), e, w)
        p.box(x - 74 * s, y - 128 * s, 148 * s, 84 * s, mix(bg, WHITE, f), 30 * s, e, w)
        for i in (-1, 1):
            p.line([(x + (i * 28 - 11) * s, y + 12 * s), (x + i * 28 * s, y + 18 * s), (x + (i * 28 + 11) * s, y + 12 * s)], e, w)
        p.line([(x - 14 * s, y + 48 * s), (x + 14 * s, y + 48 * s)], e, w)
    if k is not None:
        so_(p, x, y + 212 * s, k, .74 * s)
        if f > .03:
            for i in (-1, 1):
                p.disc(x + i * 66 * s, y + 226 * s, 20 * s, mix(bg, WHITE, .75 * f), mix(bg, NIGHT, .45 * f), max(2, round(4 * s)))


def noi_kho(p, x, y, s=1.0, n=None, hot=True, seed=0):
    """Nồi bò kho bằng đất; (x, y) là giữa thân nồi."""
    w = max(3, round(5 * s))
    for i in (-1, 1):
        p.box(x + (i * 104 - 22) * s, y - 26 * s, 44 * s, 32 * s, DAT, 12 * s, INK, w)
    p.box(x - 96 * s, y - 48 * s, 192 * s, 122 * s, DAT, 40 * s, INK, w)
    p.d.ellipse([v * S for v in (x - 98 * s, y - 74 * s, x + 98 * s, y - 14 * s)], NUOC, INK, w * S)
    for a, b, r, c in ((-44, -46, 13, "#6E3420"), (4, -38, 14, "#6E3420"), (48, -48, 12, "#6E3420"), (-18, -56, 9, "#F0A03C"), (30, -34, 9, "#F0A03C")):
        p.disc(x + a * s, y + b * s, r * s, c)
    if hot:
        p.steam(x, y - 78 * s, p.t * .6 + seed, mix(FADE, INK, .15))
    if n is not None:
        p.text(x, y + 26 * s, n, round(68 * s), WHITE)


def lua(p, x, y, w=240, on=True, s=1.0):
    """Mặt bếp, y là chỗ đặt đáy nồi."""
    if on:
        for i in range(5):
            h = (40 + 12 * math.sin(p.t * 11 + i * 2)) * s
            a = x + (i - 2) * w * .17
            p.poly([(a - 16 * s, y + 46 * s), (a, y + 46 * s - h), (a + 16 * s, y + 46 * s)], AMBER)
    p.box(x - w / 2, y + 44 * s, w, 32 * s, NIGHT, 10 * s, INK, 5)


def nau(p, ten, x, y, s=1.0, busy=True, mood=0, look=0, n=None, food="kho", wet=0.0, seed=0, fire=True):
    """Đứng bếp: người, tay cầm vá, nồi trên lửa."""
    mat(p, ten, x, y + (4 * math.sin(p.t * 6 + seed) if busy else 0), 82 * s, mood, look)
    if wet:
        for a, b, r in ((-66, 182, 24), (62, 190, 28), (-58, 236, 20)):
            p.disc(x + a * s, y + b * s, r * s * wet, mix(BLUE, WHITE, .5))
        for i in range(4):
            g = (p.t * .9 + i * .27) % 1
            p.disc(x + (-1 if i % 2 else 1) * (92 + 50 * g) * s, y + (-50 + 150 * g * g) * s, 9 * s, BLUE)
    py = y + 330 * s
    if food:
        a = p.t * 3 + seed if busy else 1.0
        hx, hy = x + (70 + 34 * math.cos(a)) * s, y + (190 + 10 * math.sin(a)) * s
        p.line([(hx, hy), (x + 34 * math.cos(a) * s, py - 40 * s)], mix(WOOD, INK, .5), round(14 * s))
        p.line([(x + 98 * s, y + 140 * s), (x + 128 * s, y + 186 * s), (hx, hy)], INK, round(44 * s))
        p.line([(x + 98 * s, y + 140 * s), (x + 128 * s, y + 186 * s), (hx, hy)], MOI if ten == "moi" else NGUOI[ten], round(33 * s))
        p.disc(hx, hy, 21 * s, SKIN, INK, max(2, round(4 * s)))
        lua(p, x, py + 72 * s, 250 * s, fire, s)
        if food == "kho":
            noi_kho(p, x, py, s, n, busy, seed)
        else:
            chao_(p, x, py + 10 * s, s, busy)
    else:
        lua(p, x, py + 72 * s, 250 * s, fire, s)


def chao_(p, x, y, s, hot):
    p.d.pieslice([v * S for v in (x - 96 * s, y - 64 * s, x + 96 * s, y + 64 * s)], 0, 180, INK)
    p.box(x - 190 * s, y - 6 * s, 110 * s, 18 * s, INK, 8 * s)
    if hot:
        p.steam(x, y - 20 * s, p.t * .8, mix(FADE, INK, .15))


def dung_im(p, x, y, r=60):
    """Nút tạm dừng."""
    p.disc(x, y, r, NIGHT, INK, 5)
    for i in (-1, 1):
        p.box(x + i * r * .3 - r * .14, y - r * .42, r * .28, r * .84, WHITE, 4)


def tuong(p, x=VACH, y=190, h=820, w=84):
    """Bức vách gạch."""
    c, line = "#C78F6D", mix("#C78F6D", INK, .35)
    p.box(x - w / 2 + 8, y + 10, w, h, mix(PAPER, INK, .22), 8)
    p.box(x - w / 2, y, w, h, c, 8, INK, 6)
    for i in range(1, int(h // 58) + 1):
        cy = y + i * 58
        if cy < y + h - 8:
            p.line([(x - w / 2 + 6, cy), (x + w / 2 - 6, cy)], line, 4)
        a = x + (-16 if i % 2 else 16)
        p.line([(a, cy - 54), (a, min(cy, y + h) - 6)], line, 4)


def tai(p, x, y, s=1.0, hot=0.0):
    p.d.ellipse([v * S for v in (x - 40 * s, y - 60 * s, x + 34 * s, y + 60 * s)], SKIN, INK, round(6 * s) * S)
    p.d.arc([v * S for v in (x - 20 * s, y - 34 * s, x + 20 * s, y + 34 * s)], 90, 290, INK, round(6 * s) * S)
    for i in range(3 if hot > .05 else 0):
        r = (84 + 28 * i) * s
        p.d.arc([v * S for v in (x - r, y - r, x + r, y + r)], 152, 208, mix(PAPER, GREEN, hot), round(9 * s) * S)


def kafka_lung(p, x=1580, y=560, s=.9, mood=0, hot=0.0, look=1):
    """Kafka quay lưng về phía bếp: mặt ngó sang phải, vành tai chĩa về vách."""
    p.kafka(x, y, True, 420 * s, 380 * s)
    for i in (0, 1):
        p.disc(x + (70 + 74 * i) * s, y + 34 * s, 13 * s, INK)
    p.line([(x + 78 * s, y + (104 - 8 * mood) * s), (x + 108 * s, y + (104 + 8 * mood) * s), (x + 138 * s, y + (104 - 8 * mood) * s)], INK, 7)
    tai(p, x - 212 * s, y + 40 * s, s, hot)


def bao(p, a, b, y, f, s=1.0, color=GREEN):
    """Một tiếng báo bay qua vách."""
    if not 0 < f < 1:
        return
    x = go(a, b, f)
    d = 1 if b > a else -1
    for i in (2, 1):
        p.disc(x - d * 36 * i * s, y, (15 - 4 * i) * s, mix(PAPER, color, .75 - .25 * i))
    p.disc(x, y, 22 * s, color, INK, 4)


def nhip(p, x, y, w, t0, t1, t, beats, r=19, color=GREEN, base=True):
    """Dây chấm báo theo giờ thật."""
    at = lambda v: x + w * (v - t0) / (t1 - t0)
    if base:
        p.line([(x, y), (x + w, y)], XAM, 8)
        p.line([(x, y), (clamp(at(t), x, x + w), y)], mix(PAPER, INK, .45), 8)
    for b in beats:
        if t0 <= b <= min(t, t1):
            p.disc(at(b), y, r * (1 + .5 * clamp(1 - (t - b) / .6)), color, INK, 4)
    return at


def thanh(p, x, y, w, f, h=54, cap=True):
    """Thanh hạn chờ: đầy tới vạch thì hết hạn."""
    p.box(x, y - h / 2, w, h, WHITE, h * .3, INK, 5)
    if f > .02:
        p.box(x + 7, y - h / 2 + 7, max(12, (w - 14) * min(f, 1)), h - 14, RED if f >= 1 else NIGHT, h * .2)
    if cap:
        p.line([(x + w, y - h * .85), (x + w, y + h * .85)], RED, 10)


def vong_(p, x, y, r, f, w=None, book=True, k=TIM):
    """Đồng hồ thứ hai: vòng tròn đầy dần từ lần lật sổ; quá giờ thì đỏ hẳn."""
    w = w or max(12, r * .24)
    box = [v * S for v in (x - r, y - r, x + r, y + r)]
    p.disc(x, y, r, WHITE, INK, 5)
    p.d.arc([v + (5 if i < 2 else -5) * S for i, v in enumerate(box)], 0, 360, XAM, round(w * S))
    if f > .004:
        p.d.arc([v + (5 if i < 2 else -5) * S for i, v in enumerate(box)], -90, -90 + 360 * min(f, 1), RED if f >= 1 else AMBER, round(w * S))
    p.disc(x, y, r - w, WHITE, INK, 4)
    if book:  # Trang sổ đang lật.
        q = r * .3
        p.poly([(x, y - q * .7), (x - q * 1.2, y - q), (x - q * 1.2, y + q * .7), (x, y + q)], mix(MAU[k], WHITE, .35))
        p.poly([(x, y - q * .7), (x + q * 1.2, y - q), (x + q * 1.2, y + q * .7), (x, y + q)], MAU[k])


def don_xin(p, x, y, s=1.0):
    """Tờ xin ra khỏi nhóm: hình cánh cửa với mũi tên đi ra."""
    p.box(x - 62 * s + 5, y - 76 * s + 7, 124 * s, 152 * s, mix(PAPER, INK, .25), 8)
    p.box(x - 62 * s, y - 76 * s, 124 * s, 152 * s, WHITE, 8 * s, INK, 5)
    p.box(x - 40 * s, y - 50 * s, 46 * s, 84 * s, mix(WOOD, INK, .2), 4, INK, 3)
    p.line([(x - 14 * s, y - 6 * s), (x + 34 * s, y - 6 * s)], RED, round(11 * s))
    p.poly([(x + 54 * s, y - 6 * s), (x + 26 * s, y - 26 * s), (x + 26 * s, y + 14 * s)], RED)
    p.line([(x - 40 * s, y + 54 * s), (x + 36 * s, y + 54 * s)], FADE, 5)


def phieu(p, x, y, s=1.0, food="hu"):
    """Phiếu báo xong một đơn."""
    p.box(x - 76 * s + 5, y - 52 * s + 7, 152 * s, 104 * s, mix(PAPER, INK, .25), 10)
    p.box(x - 76 * s, y - 52 * s, 152 * s, 104 * s, WHITE, 10 * s, INK, 5)
    if food == "hu":
        p.bowl(x - 28 * s, y - 4 * s, .52 * s)
    elif food == "kho":
        noi_kho(p, x - 28 * s, y - 2 * s, .32 * s, None, False)
    p.tick(x + 40 * s, y, round(25 * s))


def nhom(p, x, y, w, rows, s=1.0, name="nhóm"):
    """Danh sách nhóm của Kafka. rows: (ai, các quyển, mã, gạch 0..1, dời sang phải)."""
    rh = 168 * s
    h = 84 * s + rh * max(2, len(rows))
    p.box(x + 9, y + 12, w, h, mix(PAPER, INK, .25), 22)
    p.box(x, y, w, h, WHITE, 22, INK, 6)
    p.box(x, y, w, 76 * s, BLUE, 22, INK, 6)
    p.text(x + w / 2, y + 36 * s, name, round(46 * s), WHITE)
    for i, (ten, books, code, cross, dx) in enumerate(rows):
        cy = y + 76 * s + rh * (i + .5)
        if i:
            p.line([(x + 24, cy - rh / 2), (x + w - 24, cy - rh / 2)], mix(BLUE, WHITE, .72), 3)
        a = x + 96 * s + dx
        if ten == "bong":
            bong(p, a, cy - 26 * s, .37 * s, None, 1, WHITE)
        elif ten:
            mat(p, ten, a, cy - 26 * s, 31 * s)
        if code:
            p.text(x + w * .47 + dx, cy, code, round(58 * s), mix(NIGHT, WHITE, .3))
        for j, k in enumerate(books):
            so_(p, x + w - (86 + 104 * j) * s + dx, cy, k, .58 * s)
        if cross > 0:
            p.line([(x + 36, cy + 4), (x + 36 + (w - 72) * cross, cy - 4)], RED, 13)


def khach(p, x, y, r, i, mood=0, look=0):
    man(p, x, y, AO[i % 5], r / 82, i % 2 == 1, mood, look)


def ban_doi(p, x, y, s, i, mood=-1, look=0, food=False):
    """Một khách ngồi trước cái đĩa không."""
    khach(p, x, y, 82 * s, i, mood, look)
    p.box(x - 150 * s, y + 210 * s, 300 * s, 34 * s, WOOD, 10 * s, INK, 5)
    if food:
        p.bowl(x, y + 178 * s, .62 * s)
        p.steam(x, y + 158 * s, p.t * .6 + i)
    else:
        p.d.ellipse([v * S for v in (x - 58 * s, y + 188 * s, x + 58 * s, y + 212 * s)], WHITE, INK, 3 * S)


def dau(p, ten, x, y, r):
    """Đầu, mũ và khúc vai: chiếm ít chiều cao nên vẽ được to ở đầu hàng."""
    s = r / 82
    p.box(x - 104 * s, y + 88 * s, 208 * s, 62 * s, NGUOI[ten], 26 * s, INK, max(3, round(5 * s)))
    p.poly([(x - 58 * s, y + 90 * s), (x + 58 * s, y + 90 * s), (x, y + 140 * s)], RED if ten == "son" else BLUE)
    p.disc(x, y, r, SKIN, INK, max(3, round(5 * s)))
    p.box(x - 74 * s, y - 128 * s, 148 * s, 84 * s, WHITE, 30 * s, INK, max(3, round(5 * s)))
    for i in (-1, 1):
        p.disc(x + i * 28 * s, y + 14 * s, 8 * s, INK)
    p.line([(x - 18 * s, y + 46 * s), (x + 18 * s, y + 46 * s)], INK, max(3, round(6 * s)))


def hang(p, b, t, x, w, y, book, t0, t1, h=96, who=None, icon=True, tint=None, to=.74, giu=False):
    """Một quyển theo giờ thật: có người nấu thì tô màu của sổ, nằm không thì xám gạch chéo."""
    at = lambda v: x + w * clamp((v - t0) / (t1 - t0))
    now = at(t)
    p.box(x, y - h / 2, w, h, mix(PAPER, INK, .06), 14)
    segs = b.segs.get(book, [])
    first = max(t0, segs[0][0]) if segs else t0
    if now > at(first) + 8:
        p.box(at(first), y - h / 2, now - at(first), h, mix(MAU[book if tint is None else tint], WHITE, .35) if giu else XAM, 14)
        a = at(first) + 34
        while a < now - 10 and not giu:
            p.line([(a, y + h * .26), (a + 18, y - h * .26)], mix(PAPER, INK, .3), 4)
            a += 40
    for s, e, cook in segs:
        if s < t and e > t0:
            u, v = at(max(s, t0)), at(min(e, t))
            if v - u > 6:
                p.box(u, y - h / 2, v - u, h, MAU[book if tint is None else tint], min(14, (v - u) / 2.2))
    p.box(x, y - h / 2, w, h, None, 14, INK, 5)
    if icon:
        so_(p, x - 40 - 75 * to, y, book if tint is None else tint, to)
        if who:
            dau(p, who, x - 260, y - 2, 78 * to)
    return at


def kim(p, x, y0, y1, color=INK):
    p.line([(x, y0), (x, y1)], color, 7)
    p.poly([(x - 20, y0 - 22), (x + 20, y0 - 22), (x, y0 + 8)], color)


def dem(p, x, y, value, size=130, color=RED, unit="giây"):
    p.text(x, y, value, size, color)
    if unit:
        p.text(x, y + size * .82, unit, round(size * .42), color)


def trang_so(p, x, y, w, rows, ribbon=None, rh=104, k=TIM, hot=None, ticks=(), times=None):
    """Trang sổ mở: mỗi dòng một món; ribbon là số dòng đã báo xong."""
    h = rh * len(rows) + 56
    p.box(x + 9, y + 12, w, h, mix(PAPER, INK, .25), 16)
    p.box(x, y, w, h, WHITE, 16, INK, 6)
    p.box(x, y, 34, h, MAU[k], 16, INK, 5)
    mid = lambda i: y + 28 + rh * (i + .5)
    for i, food in enumerate(rows):
        cy = mid(i)
        if hot == i:
            p.box(x + 46, cy - rh / 2 + 5, w - 60, rh - 10, mix(AMBER, WHITE, .6), 12)
        if i:
            p.line([(x + 50, cy - rh / 2), (x + w - 16, cy - rh / 2)], mix(BLUE, WHITE, .72), 3)
        mon_nho(p, x + 116, cy, rh / 104, food)
        if times is None:
            p.line([(x + 196, cy), (x + w - 130, cy)], mix(INK, WHITE, .55), 9)
            if i in ticks:
                p.tick(x + w - 66, cy, round(27 * rh / 104))
            else:
                p.box(x + w - 90, cy - 24, 48, 48, None, 8, FADE, 5)
    if ribbon is not None:
        day(p, x + w, y + 28 + rh * ribbon, 1.1)
    return mid


def mon_nho(p, x, y, s, food):
    if food == "kho":
        noi_kho(p, x, y, .4 * s, None, False)
    elif food == "ca phe":
        coc(p, x, y + 4 * s, .6 * s, .9, "#5A3A26")
    elif food == "banh":
        banh(p, x, y, .5 * s)
    elif food:
        p.bowl(x, y - 3, .5 * s, {"pho": RED, "bun": "#4F7F5A"}.get(food, RED))


def banh(p, x, y, s=1.0, color=AMBER):
    """Bánh xèo gập đôi."""
    p.d.pieslice([v * S for v in (x - 84 * s, y - 62 * s, x + 84 * s, y + 98 * s)], 180, 360, color, INK, max(2, round(5 * s)) * S)
    for a, b in ((-40, -14), (2, -32), (40, -12)):
        p.disc(x + a * s, y + b * s, 8 * s, mix(color, DAT, .6))


def bong_den(p, dark=False):
    den_tran(p, not dark)


def o_dien(p, x, y, on, s=1.0):
    """Ổ cắm: phích cắm hoặc đã tuột."""
    p.box(x - 44 * s, y - 44 * s, 88 * s, 88 * s, WHITE, 12 * s, INK, 5)
    for i in (-1, 1):
        p.box(x + i * 16 * s - 5 * s, y - 16 * s, 10 * s, 30 * s, INK, 3)
    a, b = (x, y) if on else (x - 130 * s, y + 66 * s)
    p.box(a - 30 * s, b - 26 * s, 60 * s, 52 * s, NIGHT, 10 * s, INK, 4)
    p.line([(a - 30 * s, b), (a - 90 * s, b + 34 * s), (a - 190 * s, b + 40 * s)], NIGHT, round(11 * s))


# ---- Từng cảnh ----------------------------------------------------------------

def ban_thinh(p, n, x=700, y=430, mood=0, look=0, hot=None, s=1.15, dim=False):
    """Bàn chú Thịnh với n nồi bò kho."""
    nguoi(p, "thinh", x, y, s, mood, look)
    ban_an(p, x, 760, 900)
    for i in range(n):
        noi_kho(p, x + (i - 1) * 270, 690 - (26 if hot == i else 0), .95, i + 1, True, i)


def scene_fourth_pot(p, v, u, L):
    q = p.q
    k = p.stage(8, 10, 11, 14, 17, 19)
    if k == 0:
        if q < 1:
            nguoi(p, "thinh", 960, 430, 1.15, 1, 0)
            ban_an(p, 960, 760, 900)
            f = A(p, .15, .35)
            p.box(860, go(1000, 560, f), 200, 170, WHITE, 14, INK, 6)
            noi_kho(p, 960, go(1090, 650, f), .62, None, q > .6)
            return
        mood = 1 if 2 <= q < 4 else -1 if q > 4.35 else 0
        hot = 0 if 2 <= q < 3 else 1 if 3 <= q < 4 else 2 if q < 5 and (q > 4 or q < 2) else None
        n = 2 if q < 1.1 else 3
        nguoi(p, "thinh", 700, 430, 1.15, mood, 1 if q > 5 or 2 <= q < 4 else 0)
        for i in range(n):
            drop = 0
            if i == 2 and q < 2:
                drop = -420 * (1 - A(p, 1.1, .3))
            lift = 34 * math.sin(math.pi * clamp((q - math.floor(q)) / .35)) if hot == i and q >= 2 else 0
            to = 1.0
            if hot is not None and 2 <= q:  # Nồi đang kể to lên, có quầng sáng; hai nồi kia lùi lại.
                g = A(p, math.floor(q) + .04, .15)
                to = 1 + .26 * g if hot == i else 1 - .26 * g
                if hot == i:
                    p.d.ellipse([w * S for w in (430 + i * 270 - 172, 520, 430 + i * 270 + 172, 800)], mix(AMBER, WHITE, .35))
            noi_kho(p, 430 + i * 270, 752 - 62 * to + drop - lift, .95 * to, i + 1, True, i)
        ban_an(p, 700, 760, 900)
        if 4.3 < q:  # Đôi đũa buông xuống mặt bàn.
            g = A(p, 4.3, .25)
            for i in (0, 1):
                y = go(520, 748, g) + i * 9
                p.line([(1010 + 60 * g, y - 60 * (1 - g)), (1130, y)], mix(WOOD, INK, .45), 9)
        if 2 <= q < 4:
            ten = "khoa" if q < 3 else "son"
            f = A(p, int(q) + .05, .35)
            nguoi(p, ten, go(2060, 1500, f), 440, 1.15, 1, -1)
            for a in (-1, 1):
                p.disc(go(2060, 1500, f) + a * 86, 700, 24, SKIN, INK, 5)
            if ten == "son":  # Quà tặng: cái nơ.
                g = A(p, 3.55, .2)
                if g > 0:
                    for a in (-1, 1):
                        p.poly([(700, 590), (700 + a * 74 * g, 556), (700 + a * 74 * g, 624)], RED)
                    p.disc(700, 590, 16, RED, INK, 4)
        if q >= 5:
            f = part(q, 5.05, 5.9)
            x = go(2080, 1480, f)
            nguoi(p, "son", x, 430 + 6 * math.sin(p.t * 9) * (f < 1), 1.15, -1 if q > 7.1 else 0, -1)
            noi_kho(p, x, 700, 1.0, 4, True, 3)
            for a in (-1, 1):
                p.disc(x + a * 112, 700, 26, SKIN, INK, 5)
        if 6.1 < q < 7:
            chu(p, 1020, 262, "một nồi thôi mà?", 64, tail=(830, 380))
        if q > 7.2:
            hoi(p, 1700, 330, 150)
    elif k == 1:  # Trong sổ dòng này vẫn trống.
        trang_so(p, 650, 270, 620, ("pho", "bun", "kho", "ca phe", "pho"), hot=2, rh=118)
        p.box(1180, 270 + 28 + 59 - 24, 48, 48, WHITE, 8, FADE, 5)  # Dòng đầu đã báo: tích nhạt, không giành mắt.
        p.line([(1190, 357), (1201, 369), (1219, 344)], FADE, 8)
        g = .5 + .5 * math.sin(p.t * 6)
        p.disc(1206, 270 + 28 + 118 * 2.5, 48 + 6 * g, None, RED, 9)
        nguoi(p, "son", 330, 460, 1.25, 0, 1)
        if q > 9:
            nguoi(p, "khoa", go(2100, 1590, A(p, 9.02, .35)), 460, 1.25, 0, -1)
    elif k == 2:
        f = part(q, 10, 10.95)
        nguoi(p, "son", go(560, 330, f), 470 + 6 * math.sin(p.t * 9), 1.15, 0, -1)
        noi_kho(p, go(560, 330, f), 750, 1.0, 4)
        g = A(p, 10.25, .35)
        mat(p, "khoa", 1320, 420, 98, 0, 0)
        lua(p, 1320, 840, 320, g == 1, 1.2)
        noi_kho(p, 1320, go(640, 760, g), 1.15, 5, g == 1)
        for a in (-1, 1):
            p.disc(1320 + a * 130, go(640, 760, g), 26, SKIN, INK, 5)
    elif k == 3:
        if q < 13:
            nguoi(p, "thinh", 300, 440, .95, -1, 0)
            ban_an(p, 330, 720, 520)
            for i in range(3):
                noi_kho(p, 170 + i * 160, 676, .58, None, True, i)
            for i in range(6):
                x, y = 1010 + i % 3 * 300, 330 + i // 3 * 340
                ban_doi(p, x, y, .82, i, -1, -1)
                if q < 12:
                    d = (p.t * .5 + i * .3) % 1  # Nuốt nước miếng.
                    p.disc(x + 16, y + 44 + 46 * d, 7, mix(BLUE, WHITE, .3))
            if q > 12:
                f = A(p, 12.05, .3)
                so_(p, 330, go(1100, 890, f), TIM, .85)
                so_(p, 700, go(1300, 560, f), XANH, 1.05)
        else:
            n = round(36 * part(q, 13.15, 13.72))
            for i in range(36):
                x, y = 560 + i % 9 * 144, 270 + i // 9 * 196
                if i < n:
                    khach(p, x, y, 40, i, -1, -1)
            if q > 13.72:
                p.text(270, 560, n, 240, RED)
    elif k == 4:
        wet = part(q, 15, 15.5)
        for x, ten, seed in ((520, "son", 0), (1400, "khoa", 2)):
            nau(p, ten, x, 400, 1.15, True, 0, 0, None, "kho", wet, seed)
        if q > 16:
            f = (p.t * .22) % 1
            a = 2 * math.pi * f
            for i in range(2):
                b0 = (200 if i == 0 else 20)
                p.d.arc([w * S for w in (960 - 190, 520 - 190, 960 + 190, 520 + 190)], b0, b0 + 140, RED, 14 * S)
            for ang in (340, 160):
                r = math.radians(ang)
                ex, ey = 960 + 190 * math.cos(r), 520 + 190 * math.sin(r)
                d = 1 if ang == 340 else -1
                p.poly([(ex + 6 * d, ey + 34 * d), (ex - 34 * d, ey - 14 * d), (ex + 34 * d, ey - 20 * d)], RED)
            trang_nho = 960 + 26 * math.cos(a)
            p.box(trang_nho - 105, 440, 210, 160, WHITE, 14, INK, 6)
            noi_kho(p, trang_nho, 530, .68, None, False)
    elif k == 5:
        if q < 18:
            nguoi(p, "ban", 960, 400, 1.35, 0, 0)
            p.box(560, 800, 800, 44, WOOD, 14, INK, 6)
            lap(p, 960, 690, 1.0)
            for i in range(4):  # Dòng chữ đang gõ.
                w = 150 * clamp((q - 17 - i * .22) / .2)
                if w > 4:
                    p.line([(845, 634 + i * 30), (845 + w * (1 - i % 2 * .35), 634 + i * 30)], GREEN if i % 2 else FADE, 9)
        else:
            nguoi(p, "ban", 960, 430, 1.35, -1, math.sin(p.t * 2.4))
            mat(p, "thinh", 300, 420, 80, -1, 1)
            noi_kho(p, 300, 760, .9)
            mat(p, "son", 1580, 420, 80, 0, -1)
            noi_kho(p, 1580, 760, .9)
            if q > 18.4:
                hoi(p, 960, 235, 120)
    else:
        nguoi(p, "khoa", 560, 450, 1.35, 0, 1)
        nguoi(p, "ban", 1380, 450, 1.35, 0, -1)
        if q < 20:
            f = A(p, 19.1, .3)  # Bóng đèn bật: nhớ ra.
            p.disc(560, 214, 52 * f, AMBER, INK, 5)
            for i in range(5):
                a = math.pi * (1 + i / 4)
                p.line([(560 + 70 * math.cos(a), 214 + 70 * math.sin(a)), (560 + (70 + 30 * f) * math.cos(a), 214 + (70 + 30 * f) * math.sin(a))], AMBER, 9)
        else:
            for i, a in enumerate((20.1, 20.35)):
                f = A(p, a, .15)
                if f:
                    y = 330 + i * 270
                    p.box(970 - 120 * f, y - 90 * f, 240 * f, 180 * f, WHITE, 40, INK, 6)
                    if f == 1:
                        p.text(970, y, "?", 120, RED if i else INK)
            if q > 20.7:
                p.tick(1090, 252, 40)


def scene_two_khoas(p, v, u, L):
    q = p.q
    k = p.stage(3, 5, 7, 8, 10, 11, 16)
    if k == 0:
        dark = 1.1 < q < 1.28
        if dark:
            toi(p)
        if q < 2:
            den_tran(p, not dark)
            lit = q < 1.1
            nguoi(p, "khoa", 660, 450, 1.3, 0 if lit else -1, 1)
            bep_gas(p, 1240, 650, lit, 1.5)
            if lit:
                p.steam(1240, 600, p.t * .8)
            if q > 1.45:  # Cái bếp tắt ngang.
                p.tick(1470, 740, 48, False)
        else:
            t = L.wait1 * clamp((q - 2.12) / .76)
            got = q > 2.89
            if got:
                om(p, "khoa", 460, 440, 1.25, (TIM,), 0, 1)
            else:
                dung(p, "khoa", 460, 440, 1.25, A(p, 2.25, .15), -1 if t > 20 else 0, 1)
            for i in range(6):
                p.ticket(880 + i * 150, 830, None, 1.0)
            if not got:
                so_(p, 1560, 500, TIM, 1.1)
            p.text(1090, 500, int(t), 260, RED)
            p.text(1090, 660, "giây", 72, RED)
    elif k == 1:
        dung(p, "khoa", 560, 460, 1.35, 1, 0, 1)
        if q < 4:
            chu(p, 1010, 270, "đợi ai vậy anh?", 68, tail=(720, 400))
            for i in range(3):  # Ba chỗ đứng bếp, không ai khác.
                p.box(1100 + i * 230, 640, 180, 34, NIGHT, 10, INK, 5)
                ghost(p, 1190 + i * 230, 520, 70)
        else:
            nguoi(p, "ban", 1330, 460, 1.35, 0, -1)
            hoi(p, 790, 300, 130)
            if q > 4.35:
                hoi(p, 1560, 300, 130)
    elif k == 2:
        may_chu(p, 1450, 520, 1.15, 0)
        f = part(q, 5.05, 5.45)
        nguoi(p, "ban", go(420, 860, f), 450, 1.2, 0, 1)
        if q > 6:
            dung(p, "khoa", 330, 480, 1.0, 1, 0, 1)
            chu(p, 1010, 250, "nhóm có ai?", 68, tail=(900, 360))
        elif q > 5.5:
            for i in range(3):
                p.disc(1090 + i * 44, 470 + 8 * math.sin(p.t * 6 - i), 12, FADE)
    elif k == 3:
        may_chu(p, 1560, 560, .95, 0)
        rows = [("khoa", (), None, 0, 0)] * (1 + (q > 7.45))
        nhom(p, 640, 260, 560, rows if q > 7.2 else [], 1.15)
        nguoi(p, "ban", 330, 470, 1.15, -1 if q > 7.5 else 0, 1)
        if q > 7.62:
            p.text(920, 900, 2, 170, RED)
    elif k == 4:
        turn = q < 9
        nguoi(p, "khoa", 760, 460, 1.35, -1, -1 if turn and q > 8.15 else 1)
        if turn:
            ghost(p, 330, 520, 130)
            if q > 8.55:
                hoi(p, 330, 520, 120)
            nguoi(p, "ban", 1430, 460, 1.35, 0, -1)
        else:
            nguoi(p, "ban", 1430, 460, 1.35, -1, -1)
            chu(p, 1140, 262, "đừng giỡn nha anh", 50, tail=(880, 410))
    elif k == 5:  # Quán thu nhỏ đặt trên bàn.
        nguoi(p, "ban", 420, 420, 1.2, 0, 1)
        ban_an(p, 1060, 800, 1200)
        p.kitchen(860, 630, q > 10.35, p.t * .5, .85, False)
        f = A(p, 10.45, .25)
        nhom(p, 1160, go(1100, 330, f), 420, [("bong", (TIM,), None, 0, 0), ("khoa", (), None, 0, 0)][:2 if q > 10.6 else 0], .95)
        if q > 10.8:
            p.tick(1600, 350, 50)
        if q < 10.35:
            set_(p, 1000, 420, .7)
    elif k == 6:
        old = q > 14.15
        c = L.codes if q > 13.15 else (None, None)
        if q < 12:
            f = A(p, 11.15, .3)
            om(p, "khoa", 960, 420, 1.5, (TIM,) if f == 1 else (), 0, 0)
            if f < 1:
                so_(p, 960, go(1200, 738, f), TIM, 1.1)
        else:
            if old:
                if q > 15:  # Bếp đã tắt, tên vẫn còn trong nhóm.
                    p.box(180, 200, 600, 760, mix(PAPER, NIGHT, .28 * A(p, 15.05, .2)), 40)
                bong(p, 480, 400, 1.35, TIM, 1, mix(PAPER, NIGHT, .28 * A(p, 15.05, .2)) if q > 15 else PAPER)
                if q > 15.1:
                    p.box(375, 850, 210, 34, NIGHT, 10, INK, 5)
                    p.tick(600, 866, 32, False)
            else:
                om(p, "khoa", 480, 400, 1.35, (TIM,), 0, 0)
            if q < 15:
                dung(p, "khoa", go(2100, 1420, A(p, 12.02, .3)), 400, 1.35, 0, 0, 0)
                for i, x in enumerate((480, 1420)):
                    if c[i]:
                        p.box(x - 130, 820, 260, 104, WHITE, 16, INK, 6)
                        p.text(x, 868, c[i], 68, NIGHT)
            else:
                nhom(p, 960, 280, 640, [("bong", (TIM,), None, 0, 0), ("khoa", (), None, 0, 0)], 1.2)
                if q > 15.5:
                    p.box(970, 380, 620, 184, None, 16, AMBER, 11)
    else:
        if q < 17:
            may_chu(p, 1450, 540, 1.1, 0)
            dung(p, "khoa", go(-150, 640, A(p, 16.02, .3)), 440, 1.3, 0, 1, 1)
            if q > 16.35:
                hoi(p, 1450, 290, 140)
            if q > 16.6:  # Tờ đơn xin việc.
                f = A(p, 16.6, .25)
                x = go(790, 1060, f)
                p.box(x - 75, 600, 150, 190, WHITE, 10, INK, 6)
                p.disc(x, 652, 26, SKIN, INK, 4)
                for i in range(3):
                    p.line([(x - 45, 704 + i * 26), (x + 45 - i * 14, 704 + i * 26)], FADE, 7)
        else:
            dung(p, "khoa", 620, 440, 1.4, 1, 0 if q < 17.5 else -1, 1)
            bong(p, 1300, 440, 1.4)
            if q > 17.45:
                hoi(p, 960, 400, 190)


def hai_bep(p, dark=False, busy=True, s=.85, xs=(330, 830), y=390, sep=True):
    """Bếp phía trước vách: anh Sơn và Khoa."""
    nau(p, "son", xs[0], y, s, busy, 0, 0, None, "chao")
    nau(p, "khoa", xs[1], y, s, busy and not dark, 0, 0, None, "chao", seed=2, fire=not dark)


def hai_thanh(p, L, t1, t2, y=(430, 800), num=(None, None), tail=True, mark=0.0, dark=True):
    """Hai buổi mở lại: cùng mốc cúp điện, cùng vạch hết hạn. t1, t2 là giây đang phát của từng buổi."""
    x0, x1 = 420, 1560
    at = lambda t: x0 + (x1 - x0) * t / L.wait1
    for i, (t, back) in enumerate(((t1, 0.0), (t2, L.reopen))):
        cy = y[i]
        if t is None:
            continue
        for j in range(3):  # Chấm báo của người cũ, chấm cuối ngay trước lúc cúp điện.
            last = j == 0
            p.disc(x0 - 34 - j * 74, cy, 22 + (7 * mark * (1 + math.sin(p.t * 6)) if last else 0), GREEN, INK, 5)
        if mark and last_ring(mark):
            p.disc(x0 - 34, cy, 46, None, AMBER, 10)
        if t < 0:
            continue
        thanh(p, x0, cy, x1 - x0, t / L.wait1 if t < L.wait1 - .05 else 1, 78)
        if back and dark:  # Hai mươi giây tối đèn.
            w = at(min(t, back)) - x0
            if w > 20:
                p.box(x0, cy + 56, w, 40, TOI, 10)
                if w > 90:
                    set_(p, x0 + 40, cy + 76, .13)
        if t >= back:
            waited = t >= L.wait1 - .05
            fig = om if waited else dung
            fx = at(back) + 60 if i else x0 + 60
            if waited:
                om(p, "khoa", fx, cy - 190, .62, (TIM,), 0, 0)
            else:
                fig(p, "khoa", fx, cy - 190, .62, 1, -1 if t - back > 12 else 0, 1)
        if num[i]:
            p.text(1720, cy, num[i], 130, RED)


def last_ring(mark):
    return mark > .3


def scene_last_heartbeat(p, v, u, L):
    q = p.q
    k = p.stage(1, 5, 8, 11, 17, 19)
    if k == 0:
        dung(p, "khoa", 420, 440, 1.2, 1, 0, 1)
        bong(p, 900, 440, 1.2, TIM, 1 - .5 * A(p, .5, .4) if q > .5 else 1)
        may_chu(p, 1530, 540, 1.05, 0)
        if q > .45:
            hoi(p, 1530, 300, 150)
    elif k == 1:
        f = A(p, 1.1, .5)
        if q < 3:
            hai_bep(p, busy=True)
        else:
            hai_bep(p)
        kafka_lung(p, go(2300, 1590, f), 560, .95, 0, (.5 + .5 * math.sin(p.t * 5)) if q > 2.5 else 0)
        tuong(p, VACH, go(1010, 190, f), 820 * f + 1)
        if 2.05 < q < 2.95:  # Mắt không thấy, tai thì nghe.
            p.d.ellipse([w * S for w in (1500, 224, 1680, 324)], WHITE, INK, 7 * S)
            p.disc(1590, 274, 28, INK)
            g = A(p, 2.2, .15)
            p.line([(1500, 214), (1500 + 180 * g, 214 + 120 * g)], RED, 15)
        if q > 3:
            c = p.t % 3  # Ba giây một tiếng.
            for x, y, d in ((420, 330, 0), (920, 420, 1.3)):
                bao(p, x, 1380, y + 60, ((c - d) % 3) / 1.3, 1.0)
            if q < 4:
                chu(p, 640, 232, "em còn đây", 46, tail=(450, 330) if q < 3.5 else (800, 340))
            else:
                p.text(1590, 860, "heartbeat", 84, GREEN)
                g = max(0, math.sin(p.t * 6)) * .16 + 1  # Trái tim đập theo tiếng báo.
                for a in (-1, 1):
                    p.disc(1590 + a * 27 * g, 256, 31 * g, RED)
                p.poly([(1590 - 55 * g, 270), (1590 + 55 * g, 270), (1590, 270 + 66 * g)], RED)
    elif k == 2:
        kafka_lung(p, 1590, 560, .95)
        tuong(p)
        if q < 6:
            lua(p, 560, 840, 280, q < 5.2, 1.1)
            f = A(p, 5.55, .4)
            x = go(560, -200, f)
            nguoi(p, "khoa", x, 450, 1.2, 1, 1 if q < 5.5 else -1)
            a = math.sin(p.t * 10) * 26 if q < 5.55 else 0  # Vẫy tay chào.
            p.line([(x + 115, 600), (x + 190, 520), (x + 200 + a, 420)], INK, 52)
            p.line([(x + 115, 600), (x + 190, 520), (x + 200 + a, 420)], NGUOI["khoa"], 40)
            p.disc(x + 200 + a, 410, 28, SKIN, INK, 5)
            bao(p, 820, 1390, 470, (q - 5.2) / .4, 1.6, AMBER)
            if q > 5.62:
                p.tick(1590, 860, 48)
        else:
            toi(p, 60, 196, 1110, 810, (560, 420, 1.3) if q < 7 else None)
            bong(p, 560 if q > 7 else 830, 440, 1.15, TIM, 1, TOI) if q > 6.4 else nguoi(p, "khoa", 830, 440, 1.15, -1, 0)
            if q > 7:
                for i in range(6):  # Chỗ đáng lẽ có tiếng báo.
                    p.disc(860 + i * 56, 480, 7, FADE)
                p.text(1590, 860, "…", 120, FADE, count=False)
    elif k == 3:
        x, w, y = 330, 1130, 800
        n = 45 * interp(q, (8.2, .0), (8.9, .12), (9.95, .62), (10.5, 1))
        bong(p, 620, 330, 1.0, TIM, 1)
        kafka_lung(p, 1590, 460, .85, 0)
        tuong(p, VACH, 190, 500)
        for i in range(3):
            p.disc(x - 40 - i * 74, y, 22, GREEN, INK, 5)
        thanh(p, x, y, w, n / 45, 90)
        if q > 9.1:
            p.text(x + w / 2, y + 120, "session timeout", 84)
        if q > 9.55:
            p.text(1640, y, 45, 150, RED)
        if q > 10.5:
            f = A(p, 10.52, .2)
            p.line([(470, 580), (470 + 300 * f, 580 - 260 * f)], RED, 20)
    elif k == 4:
        run = clamp((q - 13.05) / .75)
        if q < 12:
            y = 600
            for i in range(3):
                p.disc(386 - i * 74, y, 22, GREEN, INK, 5)
            thanh(p, 420, y, 1140, 0, 90)
            p.text(1720, y, 45, 140, NIGHT)
            for i, xx in enumerate((420, 800)):
                if q > 11.35 + i * .25:
                    p.poly([(xx, 520), (xx - 32, 460), (xx + 32, 460)], AMBER)
                    p.text(xx, 390 + 8 * math.sin(p.t * 3 + i), "?", 110, RED, count=i == 0)
            return
        t2 = -1 if q < 13.05 else interp(q, (13.1, 0), (13.75, 20), (13.95, 21), (14.9, 21), (15.45, L.wait2))
        hai_thanh(p, L, L.wait1, t2, num=("44", ("24" if q < 16.1 else "44") if q > 15.5 else None))
        if 14.2 < q < 15:
            p.text(1720, 800, "?", 150, RED)
        if q > 16.1:
            p.line([(1560, 330), (1560, 900)], RED, 12)
    elif k == 5:
        if q >= 18:
            hai_thanh(p, L, L.wait1, L.wait2, num=("44", "44"), mark=1)
        if q < 18:  # Phóng vào khúc Khoa mở bếp: thanh đã chạy sẵn, cậu bước vào giữa chừng.
            t = interp(q, (17.02, 17), (17.35, 20), (17.95, 24.2))
            at = lambda v: 240 + 1440 * (v - 16) / 9
            p.box(240, 210, 1440, 760, WHITE, 30)
            p.box(240, 640, 1440, 130, PAPER, 0)
            p.box(240, 640, at(t) - 240, 130, NIGHT, 0)
            p.line([(240, 640), (1680, 640)], INK, 7)
            p.line([(240, 770), (1680, 770)], INK, 7)
            p.box(240, 810, at(min(t, L.reopen)) - 240, 60, TOI, 0)
            set_(p, 330, 840, .2)
            p.box(240, 210, 1440, 760, None, 30, INK, 8)
            if t >= L.reopen:
                p.line([(at(20), 560), (at(20), 890)], AMBER, 10)
                dung(p, "khoa", at(20) + 10, 380, .85, 0, 0, 1)
            f, x, y = A(p, 17.62, .2), 1290, 440
            if q > 17.42:
                p.box(x - 12, y - 78, 24, 24, INK, 5)
                p.disc(x, y, 56, WHITE, INK, 7)
                p.line([(x, y), (x, y - 36)], INK, 8)
                p.line([(x - 60, y - 60), (x - 60 + 120 * f, y - 60 + 120 * f)], RED, 15)
                p.line([(x + 60, y - 60), (x + 60 - 120 * f, y - 60 + 120 * f)], RED, 15)
        else:
            for cy in (430, 800):
                g = (p.t * .6) % 1
                b = cy + 126
                p.line([(386, b), (420 + 1080 * g, b)], AMBER, 12)
                p.poly([(450 + 1080 * g, b), (420 + 1080 * g, b - 22), (420 + 1080 * g, b + 22)], AMBER)
    else:
        s = interp(q, (19, 22), (19.95, 34))
        thanh(p, 330, 860, 1160, s / 45, 90)
        for i in range(3):
            p.disc(290 - i * 74, 860, 22, GREEN, INK, 5)
        kafka_lung(p, 1590, 480, .9)
        tuong(p, VACH, 190, 560)
        x = go(-150, 640, A(p, 19.02, .25))
        nguoi(p, "khoa", x, 430 + (8 * math.sin(p.t * 9) if q > 19.45 else 0), 1.2, -1, 1)
        if q > 19.4:  # Chắp tay năn nỉ.
            for a in (-1, 1):
                p.line([(x + a * 112, 590), (x + a * 96, 680), (x + a * 14, 640)], INK, 50)
                p.line([(x + a * 112, 590), (x + a * 96, 680), (x + a * 14, 640)], NGUOI["khoa"], 38)
                p.box(x + a * 14 - 20, 580, 40, 74, SKIN, 18, INK, 5)


def hai_hang(p, b, t, t0, t1, ys=(306, 516), x=420, w=1180, ten=("son", "khoa"), h=100, giu=False):
    at = hang(p, b, t, x, w, ys[0], XANH, t0, t1, h, ten[0], giu=giu)
    hang(p, b, t, x, w, ys[1], TIM, t0, t1, h, ten[1])
    if t > t0:
        kim(p, at(min(t, t1)), ys[0] - h / 2 - 34, ys[1] + h / 2 + 24)
    if t > 0:
        set_(p, at(0), ys[1] - h / 2 - 48, .36)
    return at


def scene_neighbor_stops(p, v, u, L):
    q = p.q
    k = p.stage(1, 10, 12, 15, 16)
    if k == 0:
        nguoi(p, "ban", 700, 450, 1.35, 1, 1)
        for i in range(2):
            y = 380 + i * 270
            p.box(1050, y - 90, 260, 180, WHITE, 40, INK, 6)
            p.text(1180, y, "?", 120, INK if i == 0 else RED)
        f = A(p, .3, .2)
        if f:
            p.tick(1310, 300, round(46 * f) + 1)
    elif k == 1:
        cut = q > 3.12
        back = q > 4.45
        dark = cut and not back
        if dark:
            toi(p, 1000, 190, 860, 830, (1700, 380, 1.0))
        sx, kx, y, s = 520, 1390, 380, 1.15
        # Anh Sơn: đang nấu, tới câu 7 mới khoanh tay.
        if q < 6.9:
            nau(p, "son", sx, y, s, True, 0, 1 if q > 3.3 else 0, None, "chao")
            so_(p, sx - 250, 640, XANH, .9)
        else:
            dung(p, "son", sx, y, s, 1 if q < 9 else 1 - .6 * A(p, 9.1, .2), 0 if q < 9 else -1, 1)
            lua(p, sx, y + 330 * s + 80, 290, True, s)
            if q > 9:  # Bị đòi lại sổ.
                f = A(p, 9.35, .5)
                so_(p, go(sx - 250, 960, f), go(640, 830, f), XANH, .9)
                if f > .9:
                    p.box(850, 930, 220, 30, WOOD, 8, INK, 5)
        if q < 4.45:
            shake = 26 * math.sin(math.pi * clamp((q - 2.2) / .5)) if q > 2.2 else 0
            nau(p, "khoa", kx + shake, y, s, not cut, -1 if cut else 0, 1 if 2.1 < q < 3 else 0, None, "chao", seed=2, fire=not cut)
        else:
            dung(p, "khoa", kx, y, s, A(p, 5.05, .25), -1 if q < 5 or q > 7.3 else 0, -1 if q > 6.1 else 0)
            lua(p, kx, y + 330 * s + 80, 290, True, s)
        if q < 3.12:
            so_(p, kx + 260, 640, TIM, .9)
        if 2 < q < 5:
            o_dien(p, 1760, 800, q < 2.6 or q > 4.3, .9)
        if 8.05 < q < 9:
            chu(p, 1060, 270, "?", 90, 200, RED, tail=(1280, 370), h=130)
    elif k == 2:
        b = L.r["chet-roi-mo-lai"]
        gap, a, z = b.idle(XANH)
        t = interp(q, (10.1, -5), (10.75, z), (11.0, z), (11.2, z + 1.5))
        at = hai_hang(p, b, t, -6, 52)
        if t > a + 3:
            if q < 11:
                dem(p, 960, 800, comma(min(t, z) - a), 200)
            else:
                p.text((at(a) + at(z)) / 2, 304, comma(z - a), 96, RED)
        if q > 11:
            f = A(p, 11.05, .3)
            for i in range(9):
                khach(p, 200 + i * 118, go(1200, 800, f), 44, i, -1, 1)
            dung(p, "son", go(2100, 1500, f), 750, .72, 1, -1, -1)
            lua(p, 1740, 880, 200, True)
            o_dien(p, 1790, 770, True, .55)
    elif k == 3:
        b = L.r["chet-khong-mo-lai"]
        g = b.assigned("1-son", TIM)
        t = interp(q, (12.15, -5), (12.9, 8), (13.95, 38), (14.55, g + .9), (14.95, b.end))
        at = hai_hang(p, b, t, -6, 52, giu=True)  # Lúc dọn đơn dồn bên quyển kia anh vẫn đang nấu.
        if t < 0:
            nguoi(p, "khoa", 960, 760, .8, 0, 0)
        elif q < 14:
            x = go(960, 2050, A(p, 12.55, .4))
            nguoi(p, "khoa", x, 760, .8, 0, 1)
        if q > 12:
            nau(p, "son", 500, 690, .66, True, 1 if q > 13 else 0, 0, None, "chao")
        if q > 14:
            nhom(p, 900, 690, 520, [("son", (XANH,) if t < g else (XANH, TIM), None, 0, 0), ("bong", (TIM,) if t < g else (), None, clamp((t - b.gone("2-khoa", 0)) / .6), 0)], .82)
    elif k == 4:
        for i, x in enumerate((500, 1420)):  # Đi uống nước; chạy về phụ.
            if i == 0 or q > 15.5:
                p.box(x - 400, 210, 800, 760, WHITE, 30, INK, 6)
        nau(p, "son", 330, 370, .85, True, 1, 0, None, "chao")
        nguoi(p, "khoa", 670, 400, .85, 0, 0)
        coc(p, 670, 660, 1.1, 1 - .6 * clamp((q - 15.05) / .5), "#C98A3C")
        if q > 15.5:
            dung(p, "son", 1240, 400, .85, 1, -1, 1)
            dung(p, "khoa", 1600, 400, .85, 1, -1, -1)
            lua(p, 1240, 730, 210, True)
            lua(p, 1600, 730, 210, True)
    else:
        f = clamp((q - 16.05) / .7) if q < 17 else 1
        nguoi(p, "khoa", 420, 460, 1.3, 0, 1)
        nguoi(p, "son", 1500, 460, 1.3, 0, -1)
        for i in range(18):  # Con đường sổ đi.
            a = i / 17
            p.disc(go(560, 1360, a), 640 - 190 * math.sin(math.pi * a), 8, FADE)
        if q < 17:
            so_(p, go(560, 1360, f), 640 - 190 * math.sin(math.pi * f), TIM, 1.0)
        else:
            so_(p, 1360, 640, TIM, 1.0)
            f = clamp((q - 17.05) / .8)
            noi_kho(p, go(560, 1230, f), 640 - 190 * math.sin(math.pi * f), .9)


def the_ten(p, x, y, s=1.0, name=True):
    """Bảng tên cài áo."""
    p.box(x - 92 * s + 5, y - 46 * s + 7, 184 * s, 100 * s, mix(PAPER, INK, .25), 14)
    p.box(x - 92 * s, y - 46 * s, 184 * s, 100 * s, WHITE, 14 * s, INK, 5)
    p.box(x - 92 * s, y - 46 * s, 184 * s, 26 * s, AMBER, 12 * s, INK, 4)
    if name:
        p.text(x, y + 17 * s, "Khoa", round(48 * s))
    else:
        p.line([(x - 50 * s, y + 18 * s), (x + 50 * s, y + 18 * s)], INK, max(4, round(12 * s)))


def quay_so(p, xanh=None, tim=None, kafka=True, mood=0, thieu=False):
    """Quầy nhận sổ: hai chỗ đặt, Kafka đứng sau."""
    if kafka:
        may_chu(p, 1040, 430, .86, mood)
    p.box(800, 800, 480, 44, WOOD, 12, INK, 6)
    for x in (840, 1200):
        p.box(x, 844, 40, 130, mix(WOOD, INK, .35), 6, INK, 5)
    for i, at in enumerate((xanh, tim)):
        x = 930 + 220 * i
        if at is None:
            p.slot(x - 66, 612, 132, 176)
        else:
            so_(p, x, 700, i, .88)
    if thieu and p.t * 1.6 % 1 < .7:
        p.box(1150 - 80, 598, 160, 200, None, 14, RED, 9)


def scene_hand_it_all_back(p, v, u, L):
    q = p.q
    k = p.stage(1, 3, 9, 11, 13)
    if k == 0:
        nguoi(p, "khoa", 780, 450, 1.35, -1, 0)
        f = A(p, .3, .4)
        nguoi(p, "ban", go(2080, 1180, f), 450, 1.35, 0, -1)
        if f == 1:  # Vỗ vai.
            y = 620 - 12 * abs(math.sin(p.t * 6))
            p.line([(1050, 640), (930, y)], INK, 54)
            p.line([(1050, 640), (930, y)], NGUOI["ban"], 42)
            p.disc(910, y, 28, SKIN, INK, 5)
    elif k == 1:
        may_chu(p, 960, 500, 1.05, 0)
        nguoi(p, "son", 330, 450, 1.1, 0, 1)
        kx = interp(q, (1.1, 2100), (1.28, 1590), (1.36, 1590), (1.5, 2100), (1.78, 2100), (1.95, 1590))  # Vào, rồi ra, rồi lại vào.
        dung(p, "khoa", kx, 450, 1.1, 0, 0, 1 if 1.34 < q < 1.6 else -1)
        if q < 2:  # Cánh cửa bên phải: mũi tên vào, mũi tên ra.
            d = -1 if q < 1.33 or q > 1.7 else 1
            p.poly([(1830 + 44 * d, 900), (1830 - 30 * d, 852), (1830 - 30 * d, 948)], GREEN if d < 0 else RED)
        if q < 2:
            for i, kk in enumerate((XANH, TIM)):
                a = p.t * 1.2 + i * math.pi
                g = A(p, 1.3, .2)
                so_(p, 960 + 90 * g * math.cos(a) + (i - .5) * 170 * (1 - g), 810 + 16 * math.sin(a), kk, .8)
        else:
            a0 = p.t * 70
            for i in range(2):
                p.d.arc([w * S for w in (820, 700, 1100, 920)], a0 + i * 180, a0 + 130 + i * 180, RED, 12 * S)
            for i, kk in enumerate((XANH, TIM)):
                so_(p, 910 + 100 * i, 812, kk, .5)
            p.text(960, 976, "rebalance", 84)
    elif k == 2:
        down = A(p, 4.15, .4)
        deal = A(p, 8.1, .45)
        gone = 1 - A(p, 7.72, .22) if q > 7.7 else 1
        put = down >= 1 and deal == 0
        home = A(p, 7.8, .15)
        quay_so(p, 1 if put else None, 1 if home == 1 and deal == 0 else None, True, 0, 6 < q < 7.75)
        if q < 4.15:
            nguoi(p, "son", 290, 440, 1.1, 0, 1)
            so_(p, 290, 680, XANH, .88)
        elif deal < 1:
            dung(p, "son", 290, 440, 1.1, A(p, 6.9, .2) if q > 6.9 else 0, 0 if q < 7 else -1, 1)
        else:
            om(p, "son", 290, 440, 1.1, (XANH,), -1 if q > 8.65 else 0, 1)
        if deal < 1:
            dung(p, "khoa", 620, 440, 1.0, A(p, 6.9, .2) if q > 6.9 else 0, 0 if q < 7 else -1, 1)
        else:
            om(p, "khoa", 620, 440, 1.0, (TIM,), 0, 1)
        if 0 < down < 1:
            so_(p, go(290, 930, down), go(690, 700, down) + 110 * math.sin(math.pi * down), XANH, .88)
        if 5.1 < q < 6:  # Hai bàn tay trống.
            for a in (-1, 1):
                p.disc(620 + a * 112, 702, 44, None, RED, 8)
        if 0 < deal < 1:
            h = -110 * math.sin(math.pi * deal)  # Đi vòng dưới, không che mặt ai.
            so_(p, go(930, 290, deal), go(700, 690, deal) - h, XANH, .88)
            so_(p, go(1150, 620, deal), 700 - h, TIM, .88)
        if q > 6 and gone > 0 and home < 1:
            bong(p, 1580, 430, 1.2, TIM if home == 0 else None, gone)
        elif 3.2 < q < 6:
            bong(p, 1580, 430, 1.2, TIM, .45)
        if 0 < home < 1:
            so_(p, go(1580, 1150, home), 700, TIM, .88)
        if 3.05 < q < 4:  # Mời đặt sổ lên quầy.
            for i in (0, 1):
                y = 540 + 26 * abs(math.sin(p.t * 5))
                p.poly([(930 + 220 * i, y + 48), (900 + 220 * i, y), (960 + 220 * i, y)], AMBER)
    elif k == 3:
        if q < 10:
            may_chu(p, 960, 460, 1.0, 0)
            p.text(960, 730, "chia hợp tác", 110, GREEN)
            f = A(p, 9.4, .4)
            om(p, "son", 340, 460, 1.1, (XANH,) if f == 1 else (), 1 if f == 1 else 0, 1)
            if f < 1:
                so_(p, go(960, 340, f), go(925, 693, f), XANH, .81)
            dung(p, "khoa", 1580, 460, 1.1, 0, 0, -1)
        else:
            nau(p, "son", 420, 390, 1.1, True, 1, 0, None, "chao")
            so_(p, 700, 640, XANH, .95)
            bong(p, 1180, 400, 1.1, None if q > 10.55 else TIM)
            dung(p, "khoa", 1640, 400, 1.1, 0, 0, -1)
            if q > 10.55:
                f = A(p, 10.55, .35)
                so_(p, go(1180, 1410, f), go(633, 720, f), TIM, .85)
                p.box(1300, 810, 220, 34, WOOD, 8, INK, 5)
            p.tick(790, 540, 38)
    elif k == 4:
        b = L.r["chet-roi-mo-lai-hop-tac"]
        gap, a, z = b.idle(TIM)
        t = interp(q, (11.1, -5), (11.9, 24), (12.1, 28), (12.6, z), (12.9, z + 3))
        at = hai_hang(p, b, t, -6, 52)
        nau(p, "son", 480, 690, .66, True, 1, 0, None, "chao")
        if q < 12:
            dung(p, "khoa", 1500, 710, .72, 1, -1, -1)
        else:
            dem(p, 1000, 760, int(min(t, z) - a), 170)
            (om if t > z else dung)(p, "khoa", 1500, 710, .72, *(((TIM,), 0, 0) if t > z else (1, -1, -1)))
    else:
        f = 1 - part(q, 13.35, 13.85)
        for i, x in enumerate((500, 1420)):  # Kiểu nào cũng có một cái bóng phải tan.
            p.box(x - 400, 210, 800, 760, WHITE, 30, INK, 6)
            if i == 0:
                (om if f <= 0 else dung)(p, "son", x - 190, 400, .95, (XANH,) if f <= 0 else 1, 0, 1)
            else:
                nau(p, "son", x - 190, 380, .95, True, 1, 0, None, "chao")
            bong(p, x + 180, 400, .95, TIM, f, WHITE)
            thanh(p, x - 330, 880, 660, 1 - .72 * f if f > 0 else 1, 50)


def scene_name_badge(p, v, u, L):
    q = p.q
    k = p.stage(2, 4, 6, 8, 9, 10, 12)
    if k == 0:
        nguoi(p, "khoa", 660, 450, 1.35, -1 if q < 1.4 else 0, 1 if q > .3 else 0)
        may_chu(p, 1400, 540, 1.05, 0)
        if q < 1:
            if q > .3:
                hoi(p, 1400, 290, 150)
        else:
            f = A(p, 1.3, .35)
            the_ten(p, go(1000, 690, f), go(880, 690, f), 1.1, f > .95)
    elif k == 1:
        if q < 3:
            the_ten(p, 960, 500, 3.1)
            p.text(960, 830, "static membership", 96)
        else:
            off = 3.15 < q < 3.45
            if off:
                toi(p, 60, 196, 1110, 810)
            if not off:
                lua(p, 640, 880, 320, True, 1.1)
            back = q > 3.45
            got = q > 3.8
            if off:
                nguoi(p, "khoa", 480, 430, 1.15, -1, 1)
                the_ten(p, 480, 612, .85)
            else:
                om(p, "khoa", 480, 430, 1.15, (TIM,) if q < 3.2 or got else (), 0, 1)
                the_ten(p, 480, *((612, .85) if q >= 3.2 and not got else (560, .66)))
            kafka_lung(p, 1590, 540, .92, 1 if back else 0, 1 if 3.5 < q < 3.7 else 0)
            tuong(p)
            if back and not got:
                f = part(q, 3.5, 3.62)
                bao(p, 620, 1380, 560, f, 1.4)
                g = part(q, 3.63, 3.8)
                if g > 0:
                    so_(p, go(1380, 480, g), 680, TIM, .85)
            elif off:
                so_(p, 1590, 880, TIM, .8)
            if got:
                p.tick(1590, 850, 46)
    elif k == 2:
        b = L.r["bang-ten-mo-lai"]
        gap, a, z = b.idle(TIM)
        t = interp(q, (4.1, -4), (4.5, z), (4.65, z + 1), (5.8, 6.4))
        at = hai_hang(p, b, t, -5, 7)
        if q > 4.4:
            p.text((at(a + .1) + at(z)) / 2, 514, 3, 96, RED)
        nau(p, "son", 560, 690, .66, True, 1 if q > 5 else 0, 0, None, "chao")
        if t < 0 or t > z:
            om(p, "khoa", 1360, 700, .72, (TIM,), 0, 0)
        else:
            dung(p, "khoa", 1360, 700, .72, 0, 0, 0)
        the_ten(p, 1570, 760, .9)
        if q > 5.2:  # Anh Sơn huýt sáo.
            for i in range(2):
                f = (p.t * .5 + i * .5) % 1
                x, y = 670 + 70 * f, 690 - 60 * f
                p.disc(x, y, 10, INK)
                p.line([(x + 9, y), (x + 9, y - 36), (x + 24, y - 30)], INK, 5)
    elif k == 3:
        f = A(p, 7.55, .4) if q > 7 else 0
        x = go(560, 900, A(p, 6.5, .3)) + 0 * f
        trang(p, 240, 300, 60)
        lua(p, 330, 860, 300, q < 6.35, 1.1)
        nguoi(p, "khoa", x, 430, 1.2, 1, 1)
        the_ten(p, x, 640, .9)
        kafka_lung(p, 1590, 540, .92)
        tuong(p)
        if q > 7:  # Lời chào đáng lẽ phải có, bị gạch.
            noi_x = 610
            p.box(noi_x - 110, 214, 220, 120, WHITE, 40, INK, 6)
            p.disc(noi_x, 274, 26, AMBER, INK, 4)
            g = A(p, 7.3, .2)
            if g:
                p.line([(noi_x - 110, 214), (noi_x - 110 + 220 * g, 214 + 120 * g)], RED, 15)
                for i in range(5):
                    p.disc(1040 + i * 34, 540, 7, FADE)
    elif k == 4:
        f = interp(q, (8.1, .04), (8.92, 1))
        kafka_lung(p, 1590, 510, .85)
        tuong(p, VACH, 190, 560)
        chair(p, 480, 640)
        the_ten(p, 480, 500, .9)
        so_(p, 860, 540, TIM, 1.15)
        p.box(740, 664, 240, 36, WOOD, 10, INK, 5)
        may_nghi(p, 1590, 238, 220, 124, 1590, 350) if q < 8.55 else None
        if q < 8.55:
            mat(p, "khoa", 1590, 222, 18)
        thanh(p, 330, 870, 1160, f, 90)
        for i in range(3):
            p.disc(290 - i * 74, 870, 22, GREEN, INK, 5)
    elif k == 5:
        for i, name in enumerate(("bang-ten-nghi", "tat-dang-hoang")):
            b = L.r[name]
            y = (390, 740)[i]
            t = 50 if i == 0 else interp(q, (9.2, -4), (9.85, 7.5))
            at = hang(p, b, t, 520, 1240, y, TIM, -5, 50, 130, None)
            if i == 0:
                the_ten(p, 250, y, 1.1)
            else:
                nguoi(p, "khoa", 250, y - 90, .72, 0, 1)
            gap, a, z = b.idle(TIM)
            if t > z + 1:
                mat(p, "son", at(z) + (70 if i else 34), y - 150, 40, 1 if i else 0)
        if q > 9.75:
            p.tick(1700, 740, 44)
    elif k == 6:
        for i, x in enumerate((500, 1420)):
            if i and q < 11:
                continue
            p.box(x - 400, 210, 800, 760, WHITE, 30, INK, 6)
            if i == 0:
                f = (p.t * .35) % 1
                a = 230 * math.cos(2 * math.pi * f)
                nguoi(p, "khoa", x + a, 430, .95, 1, -1 if math.sin(2 * math.pi * f) > 0 else 1)
                the_ten(p, x + a, 600, .72)
                p.tick(x + 330, 280, 42)
                so_(p, x, 860, TIM, .75)
            else:
                chair(p, x - 180, 740)
                the_ten(p, x - 180, 600, .8)
                bong(p, x + 130, 420, 1.0, TIM, A(p, 11.3, .4), WHITE)
                p.tick(x + 330, 280, 42, False)
    else:
        if q < 13:
            for i in range(3):
                x = 420 + i * 540
                f = q > 12.15 + i * .2
                p.box(x - 200, 260, 400, 640, TOI if f else WHITE, 30, INK, 6)
                p.kitchen(x, 600, not f, 0, .8, False)
                o_dien(p, x + 60, 340, not f, .8)
        else:
            den_tran(p)
            nau(p, "khoa", 760, 400, 1.2, True, 0, 1, None, "kho")
            o_dien(p, 1330, 520, True, 1.5)
            if q > 13.35:
                p.tick(1440, 420, 44)
            if q > 13.55:
                hoi(p, 1580, 500, 190)


def dong_bang(p, x, y, s=1.0, live=False, mood=0):
    """Khoa đang nấu tô hủ tiếu; máy đứng hình thì tay, hơi, lửa đều đứng yên."""
    t = p.t
    if not live:
        p.t = 1.35
    p.box(x - 190 * s, y - 160 * s, 400 * s, 640 * s, mix(PAPER, BLUE, .0 if live else .22), 34 * s, None if live else mix(BLUE, PAPER, .3), 7)
    nau(p, "khoa", x, y, s, True, mood, 0, None, "chao", seed=2)
    p.bowl(x + 150 * s, y + 380 * s, .62 * s)
    p.t = t


def cuon_phim(p, b, t, limit, x=330, w=1260, y=860, t0=-2.0, t1=13.5, son=True):
    """Buổi đứng hình theo giờ thật: chấm báo cuối, thanh hạn, lúc tỉnh, ai nấu tô hủ tiếu lúc nào."""
    t1 = 46 if limit > 40 else t1  # Hạn 45 giây vẽ đủ chiều dài, thấy còn xa mới hết.
    at = lambda v: x + w * (v - t0) / (t1 - t0)
    last = b.gone("2-khoa", 0) - limit if limit < 40 else -1.2
    p.line([(x, y), (x + w, y)], XAM, 8)
    e = min(last + limit, t1 + .4)
    n = at(e) - at(last)
    if t > last:
        p.box(at(last), y - 40, n, 80, WHITE, 14, INK, 5)
        g = clamp((t - last) / (e - last))
        if g * n > 26:
            p.box(at(last) + 7, y - 33, (n - 14) * g, 66, RED if t >= last + limit else NIGHT, 10)
        p.line([(at(e), y - 66), (at(e), y + 66)], RED, 10)
    p.disc(at(last), y, 24, GREEN, INK, 5)
    if t >= 12.0:
        for v in [h for h in b.beats.get("2-khoa", ()) if h < t]:
            if v < t1:
                p.disc(at(v), y, 24, GREEN, INK, 5)
    p.poly([(at(min(t, t1)), y - 52), (at(min(t, t1)) - 24, y - 94), (at(min(t, t1)) + 24, y - 94)], INK)
    return at


def scene_six_seconds(p, v, u, L):
    q = p.q
    k = p.stage(1, 4, 6, 10, 13)
    if k == 0:
        dung(p, "sep", 760, 440 + 5 * math.sin(p.t * 9), 1.35, 1, -1, 1)
        x = 1260
        p.disc(x, 520, 190, WHITE, INK, 12)
        a = p.t * 2.2
        p.line([(x, 520), (x + 140 * math.sin(a), 520 - 140 * math.cos(a))], RED, 10)
        p.line([(x, 520), (x + 60, 470)], INK, 14)
        p.disc(x, 520, 14, INK)
    elif k == 1:
        f = A(p, 2.2, .45)
        n = go(45, 6, f)
        nguoi(p, "sep", 420, 400, 1.15, -1 if q < 2 else 0, 1)
        if q > 3:
            nguoi(p, "ban", 1560, 400, 1.15, 0, -1)
        w = 1200 * n / 45
        thanh(p, 420, 820, w, .12 + .6 * clamp(q - 1) if q < 2 else 0, 100)
        if q < 2:
            if q > 1.35:
                p.text(960, 560, 45, 240, RED)
        else:
            if q > 2.62:
                p.text(960, 560, 6, 280, GREEN)
            p.disc(420 + w, 820, 40, SKIN, INK, 6)
            if q < 2.7:
                p.line([(560, 560), (420 + w - 30, 800)], INK, 52)
                p.line([(560, 560), (420 + w - 30, 800)], NGUOI["sep"], 40)
                p.disc(420 + w - 24, 806, 30, SKIN, INK, 5)
        if q > 3.1:  # Chấm báo dày hơn: ba giây còn hai giây.
            g = A(p, 3.3, .35)
            step = go(3, 2, g) * 1200 / 45
            for i in range(int(1200 / step)):
                p.disc(420 + i * step, 960, 13, GREEN, INK, 3)
    elif k == 2:
        b = L.r["chet-sau-giay"]
        gap, a, z = b.idle(TIM)
        t = interp(q, (4.1, -4), (4.45, 1), (4.85, z), (5.1, z + 1.6))
        at = hai_hang(p, b, t, -5, 11)
        if t > z:
            p.text((at(a + .1) + at(z)) / 2, 514, comma(z - a), 100, RED)
            nau(p, "son", 560, 690, .66, True, 1, 0, None, "chao")
            so_(p, 780, 770, XANH, .75)
            so_(p, 910, 770, TIM, .75)
        else:
            nau(p, "son", 560, 690, .66, True, 0, 0, None, "chao")
            so_(p, 780, 770, XANH, .75)
        if q > 5:
            c = abs(math.sin(p.t * 8))
            nguoi(p, "sep", 1360, 720, .78, 1, 0)
            for d in (-1, 1):
                p.disc(1360 + d * (16 + 50 * c), 860, 30, SKIN, INK, 5)
            if c < .3:
                for d in (-1, 0, 1):
                    p.line([(1360 + d * 50, 800), (1360 + d * 84, 760)], AMBER, 9)
    elif k == 3:
        live = q < 6.45
        kafka = q >= 9
        x = 620 if kafka else 760
        if kafka:
            kafka_lung(p, 1590, 540, .92)
            tuong(p)
        if 7 < q < 8:  # Khung phim đứng lại.
            for i in range(9):
                for y in (196, 986):
                    p.box(330 + i * 145, y, 74, 34, INK, 6)
        dong_bang(p, x, 380, 1.15, live)
        if not live:
            dung_im(p, x + 190, 270, 76 if q < 8 else 60)
        if 8 < q < 9:
            man(p, 1360, 440, HANH, 1.2, True, -1 if q > 8.6 else 0, -1)
            p.box(1160, 740, 400, 40, WOOD, 12, INK, 6)
            p.d.ellipse([w * S for w in (1290, 712, 1430, 746)], WHITE, INK, 4 * S)
        if kafka:
            c = A(p, 9.1, .3)
            for i in range(7):  # Tiếng báo tắt dần.
                on = i < 3 and c < .5
                p.disc(850 + i * 44, 470, 15 if on else 8, GREEN if on else FADE, INK if on else None, 3)
    elif k == 4:
        b = L.r["dung-hinh-6"]
        g = b.assigned("1-son", TIM)
        t = interp(q, (10.15, -1.2), (10.4, .6), (10.9, 2.0), (11.2, 3.0), (11.72, b.gone("2-khoa", 0) + .02), (12.1, g), (12.85, 7.3), (12.98, 7.6))
        at = cuon_phim(p, b, t, 6)
        dong_bang(p, 420, 330, .85, t < 0)
        if t >= 0:
            dung_im(p, 565, 240, 48)
        own = t >= g
        if own:
            nau(p, "son", 1330, 330, .85, True, 0, 0, None, "chao")
            p.bowl(1330 + 130, 660, .55)
        else:
            nau(p, "son", 1330, 330, .85, True, 0, 0, None, "chao")
        so_(p, 1110, 520, XANH, .7)
        f = clamp((t - b.gone("2-khoa", 0)) / (g - b.gone("2-khoa", 0)))
        so_(p, go(690, 1000, f), go(470, 520, f) - 70 * math.sin(math.pi * f), TIM, go(.85, .7, f))
        if q < 11 and q > 10.55:
            p.text(895, 500, 12, 190, NIGHT)
        if t > b.gone("2-khoa", 0):  # Tên Khoa bị gạch.
            n = clamp((t - b.gone("2-khoa", 0)) / .2)
            p.line([(280, 640), (280 + 290 * n, 640 - 300 * n)], RED, 17)
    else:
        b = L.r["dung-hinh-6"]
        wake = b.mark["tinh-lai"]
        t = interp(q, (13.05, 9.5), (13.45, wake), (15.95, wake + .05))
        cuon_phim(p, b, t, 6)
        live = t >= wake
        dong_bang(p, 480, 330, .85, live)
        if not live:
            dung_im(p, 625, 240, 48)
            p.line([(340, 640), (630, 340)], RED, 17)
        om(p, "son", 1420, 340, .85, (TIM,), 0, 0)
        p.bowl(1640, 560, .7)  # Tô của anh Sơn đã xong.
        p.steam(1640, 530, p.t * .6)
        if 14 < q < 15:  # Đồng hồ của Khoa: kim chưa nhích.
            p.disc(960, 430, 120, WHITE, INK, 9)
            p.line([(960, 430), (960, 340)], INK, 11)
            p.disc(960, 430, 11, INK)
            if q > 14.4:
                p.text(960, 630, 0, 130, NIGHT)
        if q > 15.1:
            f = A(p, 15.2, .5)
            p.bowl(go(607, 930, f), go(653, 560, f), .7)
            p.steam(go(607, 930, f), go(623, 530, f), p.t * .6)


def hanh(p, x, y, s, n, mood=0, look=0, dua=False):
    """Chị Hạnh và n tô hủ tiếu trước mặt."""
    man(p, x, y, HANH, s, True, mood, look)
    p.box(x - 330 * s, y + 270 * s, 660 * s, 42 * s, WOOD, 12, INK, 6)
    for i in range(n):
        a = x + (i - (n - 1) / 2) * 230 * s
        p.bowl(a, y + 212 * s, 1.0 * s)
        p.steam(a, y + 176 * s, p.t * .6 + i, mix(FADE, INK, .15))
    if dua:
        for i in (0, 1):
            p.line([(x + (130 + 14 * i) * s, y + 80 * s), (x + (60 + 14 * i) * s, y + 200 * s)], mix(WOOD, INK, .45), 8)
        p.disc(x + 128 * s, y + 104 * s, 24 * s, SKIN, INK, 5)


def scene_two_bowls(p, v, u, L):
    q = p.q
    k = p.stage(2, 5, 6, 8, 10, 11, 12, 13, 15)
    if k == 0:
        n = 1 if q < .45 else 2
        hanh(p, 960, 420, 1.2, n, -1 if q > .6 else 0, 0)
        if q > 1:
            f = A(p, 1.05, .25)
            nguoi(p, "son", go(-200, 300, f), 440, 1.0, 0, 1)
            if f == 1:
                p.arrow(450, 690, 690)
        if q > 1.45:
            f = A(p, 1.45, .25)
            nguoi(p, "khoa", go(2120, 1620, f), 440, 1.0, 0, -1)
            if f == 1:
                p.arrow(1470, 1230, 690)
    elif k == 1:
        mood = 0 if q < 3.4 else -1
        if q < 4:
            nguoi(p, "khoa", 520, 440, 1.3, 1 if q < 3 else mood, 1)
            may_chu(p, 1440, 560, 1.1, -1 if q > 3 else 0)
            f = A(p, 2.3, .55) if q < 3 else 1 - A(p, 3.45, .3)
            phieu(p, go(730, 1130, f), 700, 1.3)
            if q > 3.05:
                chu(p, 1330, 270, "không biết người này", 58, tail=(1440, 366))
        else:
            nguoi(p, "khoa", 620, 450, 1.35, -1, 1)
            p.disc(620, 450, 104, mix(WHITE, SKIN, 1 - A(p, 4.1, .4)), INK, 7)  # Mặt trắng bệch.
            for i in (-1, 1):
                p.disc(620 + i * 38 + 19, 469, 10, INK)
            p.line([(590, 520), (620, 510), (650, 520)], INK, 7)
            p.box(520, 277, 200, 114, WHITE, 40, INK, 7)
            nguoi(p, "ban", 1400, 450, 1.35, -1, -1)
            chu(p, 1050, 250, "em là ma hả?", 62, tail=(770, 390))
    elif k == 2:
        nhom(p, 230, 330, 600, [("khoa", (), None, A(p, 5.15, .25), 0), ("son", (XANH, TIM), None, 0, 0)], 1.2)
        hanh(p, 1330, 420, 1.2, 2, -1, 0, q > 5.45)
    elif k == 3:
        nau(p, "khoa", 520, 390, 1.15, True, 0, 0, None, "chao")
        kafka_lung(p, 1590, 540, .92)
        tuong(p, VACH, 190, 820)
        if q < 7:  # Lời báo đụng vách.
            f = (q - 6.1) / .3
            x = go(720, 1090, clamp(f)) - 60 * part(q, 6.5, 6.8)
            phieu(p, x, 560, 1.15)
            if q > 6.42:
                p.tick(1110, 430, 46, False)
        else:
            phieu(p, 1030, 560, 1.15)
            p.tick(1110, 430, 46, False)
            f = part(q, 7.2, 7.8)  # Tô vẫn ra tới bàn, đi dưới lời báo.
            p.bowl(go(700, 1040, f), 850, 1.0)
            p.steam(go(700, 1040, f), 815, p.t * .6)
            p.box(860, 916, 330, 30, WOOD, 10, INK, 5)
    elif k == 4:
        b = L.r["dung-hinh-45"]
        wake = b.mark["tinh-lai"]
        t = interp(q, (8.15, -1.15), (8.4, 0), (8.95, 7), (9.2, 9), (9.45, wake), (9.95, 13.4))
        cuon_phim(p, b, t, 45)
        live = t < 0 or t >= wake
        dong_bang(p, 420, 330, .85, live)
        if not live:
            dung_im(p, 565, 240, 48)
        so_(p, 720, 520, TIM, 1.0)
        nau(p, "son", 1020, 330, .7, True, 0, 0, None, "chao")
        done = b.dones and t >= next(d for d, w, o, bk in b.dones if bk == TIM)
        man(p, 1560, 350, HANH, .85, True, 1 if done else 0, -1)
        p.box(1390, 600, 340, 34, WOOD, 10, INK, 5)
        if done:
            p.bowl(1560, 556, .9)
            p.steam(1560, 526, p.t * .6)
        if q < 9 and q > 8.25:
            p.text(1690, 860, 45, 130, NIGHT)
    elif k == 5:
        nguoi(p, "sep", 640, 440, 1.35, -1, 1)
        a = 14 * math.sin(p.t * 12)
        p.line([(780, 640), (860, 480), (740 + a, 350)], INK, 54)
        p.line([(780, 640), (860, 480), (740 + a, 350)], NGUOI["sep"], 42)
        p.disc(732 + a, 344, 30, SKIN, INK, 5)
        p.text(1280, 480, 45, 280, NIGHT)
        if q > 10.4:
            hoi(p, 1560, 480, 220)
    elif k == 6:
        for i, w in enumerate((420, 980, 700)):
            y = 330 + i * 250
            g = A(p, 11.05 + i * .2, .25)
            if g:
                p.kitchen(330, y, True, p.t * .5, .52, True)
                thanh(p, 540, y + 10, max(60, w * g), .4, 80)
    elif k == 7:
        kafka_lung(p, 1590, 540, .92, 0, 0)
        tuong(p)
        dong_bang(p, 330, 290, .66, False)
        dung_im(p, 440, 225, 36)
        bong(p, 330, 700, .66)
        for y in (400, 790):
            for i in range(9):
                p.disc(600 + i * 64, y, 8, FADE)
            g = A(p, 12.4, .35)
            if g:
                p.line([(590, y + 44), (590 + 540 * g, y + 44)], NIGHT, 9)
    elif k == 8:
        for i, x in enumerate((500, 1420)):
            if i and q < 14:
                continue
            p.box(x - 400, 210, 800, 760, WHITE, 30, INK, 6)
            if i == 0:
                f = A(p, 13.2, .3)
                thanh(p, x - 90, 860, 180, 1 if f == 1 else f, 70)
                g = A(p, 13.5, .3)
                nguoi(p, "khoa", x, 390, 1.05, -1 if g else 0, 0)
                if g:
                    p.line([(x - 125, 690), (x + 125, 290)], RED, 17)
            else:
                f = A(p, 14.1, .7)
                thanh(p, x - 320, 860, 640, f * .96, 70)
                bong(p, x, 380, 1.05, TIM, 1, WHITE)
    else:
        f = part(q, 16.15, 16.8)
        ban_an(p, 960, 760, 1100)
        if q < 16.45:
            for i in (-1, 1):
                p.bowl(960 + i * 200, 670, 1.7)
                p.steam(960 + i * 200, 620, p.t * .6 + i)
        else:
            noi_kho(p, 960, go(500, 672, part(q, 16.45, 16.75)), 1.5)


ME = ("pho", "bun", "kho", "ca phe", "pho")
KHOA, SON = "2-khoa", "1-son"


def lung(p, ten, x, y, s=1.0, busy=True, n=None):
    """Bếp quay lưng: thấy gáy, không thấy mặt; nồi khuất phía trước."""
    w = max(3, round(5 * s))
    noi_kho(p, x + 150 * s, y + 200 * s, .85 * s, n, busy)
    p.box(x - 115 * s, y + 90 * s, 230 * s, 200 * s, NGUOI[ten], 60 * s, INK, w)
    p.line([(x - 60 * s, y + 200 * s), (x + 60 * s, y + 200 * s)], mix(NGUOI[ten], INK, .3), w + 2)
    for i in (-1, 1):
        p.disc(x + i * 82 * s, y + 12 * s, 17 * s, SKIN, INK, w)
    p.disc(x, y, 82 * s, INK)
    p.d.chord([v * S for v in (x - 80 * s, y - 80 * s, x + 80 * s, y + 80 * s)], 35, 145, SKIN)
    p.box(x - 74 * s, y - 128 * s, 148 * s, 84 * s, WHITE, 30 * s, INK, w)
    p.box(x - 62 * s, y + 80 * s, 124 * s, 22 * s, RED if ten == "son" else BLUE, 8)


def may_nho(p, x, y, s=1.0, ring=True):
    """Cái máy nhỏ sau lưng, nói giùm câu "em còn đây"."""
    p.box(x - 80 * s, y - 60 * s, 160 * s, 130 * s, mix(GREEN, WHITE, .55), 18 * s, INK, 5)
    p.disc(x - 26 * s, y + 4 * s, 32 * s, NIGHT, INK, 4)
    p.disc(x - 26 * s, y + 4 * s, 12 * s, WHITE)
    p.disc(x + 44 * s, y - 26 * s, 13 * s, GREEN if ring and p.t % 3 < 1.2 else FADE, INK, 3)
    p.line([(x + 26 * s, y + 24 * s), (x + 60 * s, y + 24 * s)], INK, 5)


def bao_deu(p, a, b, y, s=1.0):
    """Ba giây một tiếng, không lệch nhịp."""
    bao(p, a, b, y, (p.t % 3) / 1.4, s)


def dang_nau(L, who, t):
    """(số thứ tự nồi, lúc bắc, lúc bị cho ra) của nồi người này đang nấu ở giây t."""
    for i, (s, e, w) in enumerate(L.pots):
        if w == who and s <= t and (e is None or t < e):
            return i + 1, s, L.leave[i]


def cam_so(L, t):
    """Ai đang cầm quyển của Khoa: (người trước, người sau, tiến độ chuyền)."""
    who, prev, since = KHOA, KHOA, -9
    for i, lv in enumerate(L.leave[:-1]):
        if t >= lv:
            prev, who, since = L.pots[i][2], L.pots[i + 1][2], lv
    return prev, who, clamp((t - since) / 1.0)


CHO = {KHOA: 400, SON: 1520}


def chuyen(p, L, t, y=380, s=1.0, page=True, mood=(0, 0), rings=True, num=True, hot=None, idle=True):
    """Cả bếp ở giây t của buổi nồi lâu: hai người, hai vòng giờ, quyển sổ và cái dải."""
    for who, ten, m in ((KHOA, "khoa", mood[0]), (SON, "son", mood[1])):
        x, now = CHO[who], dang_nau(L, who, t)
        if now:
            n, start, leave = now
            nau(p, ten, x, y, s, True, m, 0, n if num else None, "kho", seed=n)
            if rings:
                vong_(p, x + (-250 if who == KHOA else 250) * s, y + 20, 92 * s, (t - leave + 10) / 10)
        elif who == SON and t < L.pots[1][0]:
            nau(p, ten, x, y, s, True, m, 0, None, "chao")
        elif idle:
            dung(p, ten, x, y, s, 1, m, 0)
            lua(p, x, y + 402 * s, 250 * s, True, s)
    a, b, f = cam_so(L, t)
    side = lambda w: CHO[w] + (230 if w == KHOA else -230)
    if page:
        trang_so(p, 770, 330, 380, ME, 0 if t < L.ribbon_moved else 1, 92, TIM, hot, (0,) if t >= L.ribbon_moved else ())
    so_(p, go(side(a), side(b), f), 850 + 60 * math.sin(math.pi * f), TIM, .85)


def mo_so(p, ten, x, side, look=0, done=1):
    """Mở sổ ra: dòng bò kho vẫn trống."""
    trang_so(p, 700, 270, 640, ME, done, 118, TIM, 2, tuple(range(done)))
    g = .5 + .5 * math.sin(p.t * 6)
    p.disc(700 + 640 - 66, 270 + 28 + 118 * 2.5, 46 + 7 * g, None, RED, 9)
    nguoi(p, ten, x, 450, 1.25, 0, look)


def scene_still_beating(p, v, u, L):
    q = p.q
    b = L.r["don-lau"]
    beats, out = [x for x in b.beats[KHOA] if 0 < x < 12], L.leave[0]
    k = p.stage(1, 3, 6, 7, 9, 10, 13)
    if k == 0:
        nau(p, "khoa", 760, 400, 1.2, True, 0, 0, None, "kho")
        nguoi(p, "thinh", 1480, 470, .95, 1 if q < .5 else 0, -1)
        ban_an(p, 1480, 740, 520)
    elif k == 1:
        for i, ten in enumerate(("chi", "sep", "ban", "son")):
            nguoi(p, ten, 330 + i * 420, 560, 1.05, 1 if q > 2.35 else 0, 0)
        if 1.3 < q:  # Lời đoán: đứng hình, đứt tiếng, tưởng đã đi.
            p.box(480, 190, 960, 200, WHITE, 60, INK, 6)
            dung_im(p, 640, 290, 62)
            if q > 1.55:
                for i in range(5):
                    p.disc(820 + i * 52, 290, 19 if i < 2 else 8, GREEN if i < 2 else FADE, INK if i < 2 else None, 4)
            if q > 1.75:
                bong(p, 1260, 254, .33, None, 1, WHITE)
        if q > 2.35:
            p.tick(1440, 200, 48)
    elif k == 2:
        t = interp(q, (3.3, -.3), (3.5, -.3), (5.9, 8.9))
        if q < 4:
            nguoi(p, "ban", 420, 440, 1.25, 0, 1)
            x, w = 720, 1000
        else:
            nau(p, "khoa", 420, 300, .9, True, 0, 0, None, "kho")
            kafka_lung(p, 1590, 460, .8, 1 if q > 5 else 0, 1 if q > 4 and any(0 < t - h < .5 for h in beats) else 0)
            tuong(p, VACH, 190, 560)
            x, w = 330, 1260
        y = 860 if q >= 4 else 560
        at = nhip(p, x, y, w, -.5, 10.4, t if q >= 4 else 9, beats, 28)
        if q < 4:
            g = (q - 3) * w * .9
            lens(p, x + g, y, 92)
        else:
            for h in beats:
                bao(p, 640, 1390, 480, (t - h) / 1.3, 1.1)
        if q > 5:
            for i, h in enumerate(beats):
                if q > 5.1 + i * .22:
                    p.tick(at(h), y - 74, 28)
    elif k == 3:
        for i in range(3):
            x = 420 + i * 540
            g = q > 6.05 + i * .25
            p.box(x - 210, 290, 420, 500, WHITE, 30, INK, 6)
            if not g:
                continue
            if i == 0:
                dung_im(p, x, 500, 110)
                p.line([(x - 130, 630), (x + 130, 370)], RED, 22)
            elif i == 1:
                set_(p, x, 490, 1.0)
                p.line([(x - 130, 630), (x + 130, 370)], RED, 22)
            else:
                p.text(x, 440, 45, 150, NIGHT)
                thanh(p, x - 160, 610, 320, .06, 64)
    elif k == 4:
        t = interp(q, (7.05, 7.2), (7.45, out), (7.95, 12.5), (8.9, 13.6))
        gone = clamp((t - out) / .9)
        nau(p, "khoa", 420, 300, .9, q < 8, -1 if q > 8 else 0, 1 if q > 8 else 0, None, "kho")
        if q > 8:  # Cái vá rơi.
            f = A(p, 8.05, .3)
            p.line([(640, go(520, 740, f)), (740, go(500, 746, f))], mix(WOOD, INK, .5), 14)
        nhom(p, 740, 250, 400, [("son", (XANH,), None, 0, 0)] + ([("khoa", (TIM,), None, 0, 0)] if gone < .05 else []), .95)
        if gone >= .05:
            y = go(500, 700, gone)
            p.box(760 - 20 * gone, y, 380, 120, WHITE, 16, RED, 7)
            mat(p, "khoa", 830 - 20 * gone, y + 44, 26)
            so_(p, 1070 - 20 * gone, y + 60, TIM, .48)
        kafka_lung(p, 1590, 460, .8)
        tuong(p, VACH, 190, 560)
        at = nhip(p, 330, 910, 1260, -.5, 14, t, beats, 28)
        if t > out:
            p.line([(at(out), 860), (at(out), 960)], RED, 10)
    elif k == 5:
        nau(p, "khoa", 620, 400, 1.15, True, -1 if q > 9.5 else 0, 1, None, "kho")
        kafka_lung(p, 1560, 640, .95)
        tuong(p, 1180, 190, 820)
        if q > 9.45:
            f = A(p, 9.45, .15)
            may_nghi(p, 1560, 310, 260 * f, 210 * f, 1560, 450)
            if f == 1:
                bong(p, 1560, 282, .4, None, 1, WHITE)
        if q > 9.8:
            hoi(p, 1760, 330, 130)
    elif k == 6:
        if q < 12.5:
            for i, ten in enumerate(("son", "kafka")):
                x = 1000 + i * 520
                if ten == "son":
                    nguoi(p, "son", x, 440, 1.05, 0, -1)
                else:
                    may_chu(p, x, 560, .85, 0)
                a = 11.2 + i * .95
                g = A(p, a, .2)
                if g:
                    p.line([(x - 170, 760), (x - 170 + 340 * g, 760 - 400 * g)], RED, 20)
        else:
            may_chu(p, 1520, 560, .85, 0)
            nguoi(p, "son", 1000, 440, 1.05, 0, -1)
            for x in (1000, 1520):
                p.line([(x - 170, 760), (x + 170, 360)], RED, 20)
        nguoi(p, "ban", 330, 440, 1.15, 0, 1)
        x = interp(q, (10.1, 610), (10.4, 1000), (10.62, 1000), (10.9, 1520), (11, 1520), (11.15, 1000), (11.95, 1000), (12.12, 1520))  # Kính dò từng người.
        lens(p, x, 560, 84)
    else:
        no = math.sin(p.t * 11) if q > 14 else 0
        nau(p, "khoa", 460 + 5 * no, 340, 1.05, q < 14, -1, no, None, "kho")
        kafka_lung(p, 1590, 540, .85)
        tuong(p)
        f = part(q, 13.2, 13.75)
        x = go(640, 1420, f)
        don_xin(p, go(760, 1080, f), 470, 1.25)
        for i in range(9):  # Dấu vết đi ngược về bếp của Khoa.
            a = go(700, 1000, i / 8)
            if a < go(760, 1080, f) - 90:
                p.disc(a, 470, 9, RED)


def scene_second_clock(p, v, u, L):
    q = p.q
    k = p.stage(2, 5, 7, 9, 10, 12, 15)
    if k == 0:
        nau(p, "khoa", 520, 380, 1.15, True, 0 if q > .3 else -1, 0, None, "kho")
        if q < 1:
            nguoi(p, "ban", 1360, 450, 1.2, 1 if q > .4 else 0, -1)
            if q > .4:
                p.tick(940, 420, 70)
        else:
            f = A(p, 1.4, .35)
            may(p, 1300, 520, 1.25, None, True, GREEN, 0, False)
            don_xin(p, go(1300, 1640, f), go(480, 480, f), 1.1 * f + .01) if f > .1 else None
    elif k == 1:
        for i in (0, 1):  # Hai luồng: nấu và báo.
            p.box(120, 200 + i * 410, 1040, 385, WHITE if i == 0 else mix(GREEN, WHITE, .86), 34, INK, 6)
        nau(p, "khoa", 420, 316, .56, True, 0, 0, None, "kho", 1.0 if q > 4 else 0)
        if q > 4:  # Bận cỡ nào: thẻ chồng lên.
            for i in range(6):
                if q > 4.05 + i * .08:
                    p.ticket(760 + i % 3 * 130, 330 + i // 3 * 110, None, .95)
        if q > 3:
            may_nho(p, 420, 800, 1.35)
            bao_deu(p, 560, 1400, 800, 1.2)
        kafka_lung(p, 1600, 620, .85, 0, .8 if q > 3 and 1.2 < p.t % 3 < 1.9 else 0)
        tuong(p)
    elif k == 2:
        t = p.t
        p.t = 1.35
        nau(p, "khoa", 420, 330, 1.0, True, -1, 0, None, "kho")
        p.t = t
        for i in range(3):  # Kẹt cứng: xích quấn.
            p.line([(270, 540 + i * 50), (570, 500 + i * 50)], NIGHT, 11)
        may_nho(p, 820, 780, 1.2)
        bao_deu(p, 930, 1400, 780, 1.2)
        kafka_lung(p, 1600, 620, .85, 1 if q < 6 else 0, .8 if 1.2 < p.t % 3 < 1.9 else 0)
        tuong(p)
        if q > 6.1:
            p.tick(1500, 330, 40)
            p.box(1560, 280, 130, 110, WHITE, 30, INK, 5)
            chao_(p, 1625 + 10, 325, .42, False)
            if q > 6.5:
                hoi(p, 1770, 335, 120)
    elif k == 3:
        f = clamp((q - 8.25) / .7) if q > 8 else .12 * A(p, 7.3, .3)
        vong_(p, 960, 560, 230, f if f < .985 else 0)
        if q < 8.1:
            p.text(960, 910, "max poll interval", 104)
        else:  # Từ lần lật này tới lần lật sau.
            a = 2 * math.pi * f
            mat(p, "khoa", 960 + 310 * math.sin(a), 575 - 300 * math.cos(a), 42)
            if q > 8.93:
                p.tick(1290, 260, 48)
    elif k == 4:
        f = interp(q, (9.05, .5), (9.4, 1.05))
        t = p.t
        if q > 9.05:
            nau(p, "khoa", 420, 370, 1.05, True, 0, 0, None, "kho")
        vong_(p, 150, 330, 100, f)
        go_ = part(q, 9.5, 9.7)
        if go_ > 0:
            don_xin(p, go(640, 960, go_), 380, 1.1)
        g = part(q, 9.72, 9.93)
        nguoi(p, "son", 1560, 440, 1.1, 0, -1)
        so_(p, go(700, 1330, g), 720 - 80 * math.sin(math.pi * g), TIM, 1.0)
    elif k == 5:
        if q < 11:
            n = max(1, round(5 * clamp((q - 10.08) / .5)))  # Năm khúc, mỗi khúc một phút.
            vong_(p, 960, 500, 240, n / 5 - .001)
            for i in range(5):
                a = 2 * math.pi * i / 5
                p.line([(960 + 176 * math.sin(a), 500 - 176 * math.cos(a)), (960 + 240 * math.sin(a), 500 - 240 * math.cos(a))], INK, 9)
            p.text(960, 880, f"{n} phút", 130)
        else:
            f = clamp((q - 11.05) / .6)
            vong_(p, 620, 470, 190, f * 1.05)
            p.text(620, 800, "5 phút", 100, RED if f > .95 else INK)
            noi_kho(p, 1340, 520, 1.9)
            lua(p, 1340, 690, 420, True, 1.2)
            if f > .95:
                p.text(1340, 850, "…", 150, FADE, count=False)
    elif k == 6:
        if q < 13:
            f = clamp(q - 12)
            nguoi(p, "ban", 420, 440 + 70 * f + 10 * math.sin(p.t * 2), 1.3, -1, 1)  # Gục dần.
            noi_kho(p, 1480, 600, 1.7)
            lua(p, 1480, 760, 380)
            p.disc(960, 460, 170, WHITE, INK, 12)  # Kim đồng hồ quay vù vù.
            p.line([(960, 460), (960 + 80 * math.sin(p.t * .5), 460 - 80 * math.cos(p.t * .5))], INK, 14)
            p.line([(960, 460), (960 + 130 * math.sin(p.t * 6), 460 - 130 * math.cos(p.t * 6))], RED, 9)
            p.disc(960, 460, 13, INK)
            for i in range(3):  # Ngáp dài.
                f = (p.t * .35 + i / 3) % 1
                p.disc(550 + 90 * f, 330 - 110 * f, 10 + 12 * f, mix(NIGHT, PAPER, f))
        else:
            f = A(p, 13.15, .25)
            r_ = go(230, 150, f)
            vong_(p, 560, 470, r_, .08)
            noi_kho(p, 1360, 500, go(2.0, 1.25, A(p, 13.6, .2)))
            if f == 1:
                p.text(560, 760, "10 giây", 120)
            else:
                p.text(560, 780, "5 phút", 110)
            if q > 13.75:
                p.text(1360, 760, "15 giây", 120, DAT)
            if q > 14:
                p.text(960, 950, "5 phút", 84, FADE)
                g = A(p, 14.4, .25)
                if g:
                    p.line([(800, 955), (800 + 320 * g, 945)], RED, 12)
    else:
        t = interp(q, (15.05, 8.6), (15.3, 9.6), (15.95, 11.4), (16.95, 13.2))
        n = L.leave[0]
        f = clamp((t - n) / 1.2)
        lung(p, "khoa", 420, 400, 1.15)
        vong_(p, 800, 330, 125, (t - n + 10) / 10)
        if q > 16:  # Nếm: cái muỗng đưa lên.
            y = 430 - 40 * abs(math.sin(p.t * 1.6))
            p.line([(560, 640), (520, y)], mix(WOOD, INK, .5), 13)
            p.disc(520, y, 24, mix(WOOD, INK, .3), INK, 4)
        kafka_lung(p, 1600, 560, .85, 0, .8 * (.8 < f < 1))
        tuong(p, VACH, 190, 470)
        tuong(p, VACH, 800, 210)
        if f > 0:
            don_xin(p, go(860, 1590, f), 730 if f < .85 else go(730, 830, (f - .85) / .15), 1.0)


def scene_passed_along(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 6, 7, 10, 14, 15, 16, 18, 19)
    got = L.r["don-lau"].assigned(SON, TIM, 5)
    if k == 0:
        chuyen(p, L, interp(q, (0, 9.0), (.35, 9.7), (.95, got)), page=True)
    elif k == 1:
        mo_so(p, "son", 1610, 1, -1, 0)
    elif k == 2:
        t = interp(q, (2.05, 10.85), (2.5, 11.2), (3, 11.8), (4, 13.2), (5, 14.5), (5.3, 15.02), (5.95, 15.02))
        chuyen(p, L, min(t, 15.0 if q < 5.3 else 15.02), hot=2 if q < 3 else None)
        if 4 < q < 5:
            for x in (400, 1520):
                r_ = 150 + 12 * math.sin(p.t * 6)
                p.d.ellipse([w * S for w in (x - r_, 710 - r_ * .75, x + r_, 710 + r_ * .75)], None, RED, 9 * S)
        if q > 5.35:
            f = A(p, 5.35, .3)
            noi_kho(p, go(400, 630, f), go(710, 880, f), .85, 1)
            p.tick(go(400, 630, f) + 90, go(710, 880, f) - 76, 34)
    elif k == 3:
        nguoi(p, "thinh", 1480, 420, 1.1, -1 if q > 6.3 else 0, -1)
        ban_an(p, 1480, 740, 640)
        f = A(p, 6.05, .28)
        noi_kho(p, go(700, 1480, f), go(560, 680, f), .95, 1)
        nguoi(p, "khoa", go(700, 460, A(p, 6.35, .2)) if q > 6.35 else go(560, 1080, f) if q < 6.2 else go(1080, 700, A(p, 6.2, .15)), 440, 1.15, 1, 1 if q < 6.3 else 0)
        for i, food in enumerate(("ca phe", "pho")):
            a = 6.45 + i * .15
            if q > a:
                x = 260 + i * 200
                p.box(x - 80, 830, 160, 130, WHITE, 14, INK, 5)
                mon_nho(p, x, 896, 1.1, food)
                if q > a + .1:
                    p.tick(x + 74, 836, 28)
        if q > 6.82:
            phieu(p, 720, 640, 1.2, "kho")
    elif k == 4:
        # Phần mềm trong bếp chặn lời báo, chưa tới Kafka.
        nguoi(p, "khoa", 330, 430, 1.1, -1 if q > 7.4 else 0, 1)
        if q < 9:
            x0 = 860
            f = part(q, 7.08, 7.35)
            g = part(q, 7.42, 7.7)
            may(p, x0, 640, 1.15, None, True, GREEN, -1 if f == 1 else 0, False)
            phieu(p, go(520, x0 - 230, f) - 90 * g, 560, 1.1, "kho")
            if f == 1:
                p.tick(x0, 420, 50, False)
        if q >= 8:
            nhom(p, 1290, 260, 500, [("son", (XANH, TIM), None, 0, 0)] + ([("khoa", (), None, 0, 0)] if q > 9.5 else []), 1.1)
        if q >= 9:
            f = A(p, 9.1, .35)
            x = go(330, 900, f)
            p.box(180, 260, 330, 520, PAPER, 0)
            dung(p, "khoa", x, 430, 1.1, A(p, 9.6, .2), 0, 1)
        else:
            kafka = q < 8
            if kafka:
                kafka_lung(p, 1600, 560, .85)
                tuong(p)
    elif k == 5:
        t = interp(q, (10.05, 15.9), (10.95, 17.0), (12.05, 18.7), (12.6, 20.86), (13.1, 20.86), (13.95, 20.9))
        n, start, leave = dang_nau(L, SON, min(t, 25))
        f = (t - leave + 10) / 10
        dung(p, "khoa", 230, 560, .75, 1, 0, 1)
        nau(p, "son", 860, 390, 1.25, True, 0, 0, n, "kho", seed=n)
        so_(p, 540, 690, TIM, 1.1)
        red = A(p, 12.6, .15)
        beat = 1 + (.04 * math.sin(p.t * 8) if f >= 1 else 0)
        vong_(p, 1480, 450, go(150, 240, red) * beat, f)  # Đồng hồ của anh, to lên khi đỏ.
        if 11.3 < q < 12:
            g = 12 * math.sin(p.t * 6)
            p.d.ellipse([w * S for w in (680 - g, 680 - g, 1040 + g, 960 + g)], None, RED, 9 * S)
        if q > 13.1:  # Lời xin ra đi từ chính bếp của anh, vòng bên dưới đồng hồ.
            g = part(q, 13.12, 13.75)
            for i in range(8):
                a = 1070 + i * 62
                if a < go(1080, 1660, g) - 90:
                    p.disc(a, 850, 9, RED)
            don_xin(p, go(1080, 1660, g), 850, 1.3)
    elif k == 6:
        t = interp(q, (14.02, 21.0), (14.5, 21.9), (15, 21.95))
        chuyen(p, L, t, idle=True)
    elif k == 7:
        mo_so(p, "khoa", 330, -1, 1, 0)
    elif k == 8:
        for i in range(3):
            x = 420 + i * 540
            f = A(p, 16.02 + i * .18, .2)
            if not f:
                continue
            noi_kho(p, x, go(330, 520, f), 1.5, i + 1)
            mat(p, "khoa" if i % 2 == 0 else "son", x - 130, 740, 46, 1)
            if q < 17:
                p.tick(x + 130, 420, 40)
            else:
                g = part(q, 17.1 + i * .1, 17.5 + i * .1)
                phieu(p, x + 60, 780, 1.1, "kho")
                if g:
                    p.line([(x - 30, 780 + 60), (x - 30 + 180 * g, 840 - 120 * g)], RED, 15)
    elif k == 9:
        x, w = 300, 1260
        f = clamp((q - 18.05) / .75)
        noi_kho(p, 170, 400, .85)
        vong_(p, 170, 740, 88, min(f * 1.5, 1))
        p.box(x, 340, w, 120, WHITE, 20, INK, 6)
        p.box(x, 340, max(30, w * f), 120, DAT, 20, INK, 6)
        p.box(x, 680, w * 10 / 15, 120, WHITE, 20, INK, 6)
        p.box(x, 680, max(30, w * min(f, 2 / 3)), 120, RED if f > .66 else AMBER, 20, INK, 6)
        p.line([(x + w * 2 / 3, 300), (x + w * 2 / 3, 840)], RED, 10)
        if q > 18.35:
            p.text(1700, 400, 15, 150, DAT)
        if q > 18.75:
            p.text(1700, 740, 10, 150, RED)
    else:
        ai = ("khoa", "son", "ban", "chi", "sep")
        g = (q - 19.02) * 5.2
        i = min(4, int(max(0, g)))
        f = clamp((g - i) / .35)
        noi_kho(p, 960, 700, 1.25)
        lua(p, 960, 795, 330)
        nguoi(p, ai[i], go(2000, 960, f), 390, 1.1, 0 if g < i + .5 else -1, 0)
        noi_kho(p, 960, 700, 1.25)
        vong_(p, 1400, 480, 130, clamp((g - i) / .7) if i < 4 else 1)
        if g - i > .7 or i == 4:
            p.tick(560, 480, 80, False)


def gantt(p, L, t, y=(330, 520), x=330, w=1400, h=120, count=0, ticks=0, hot=()):
    """Tám lần bắc nồi trên trục giờ thật của 75 giây; người nào nấu nằm hàng người đó."""
    at = lambda v: x + w * v / 76
    for i, ten in enumerate(("khoa", "son")):
        p.box(x, y[i] - h / 2, w, h, mix(PAPER, INK, .06), 14, INK, 4)
        dau(p, ten, x - 130, y[i] - 2, 56)
    for i, (s, e, who) in enumerate(L.pots):
        if s >= t:
            continue
        cy = y[0 if who == KHOA else 1]
        a, b = at(s), at(min(t, e or 99, 75.08))
        done = e is not None and e <= t
        p.box(a, cy - h / 2, max(12, b - a), h, DAT if done or i not in hot else NUOC, 14 if b - a > 30 else 4, INK, 4)
        if i < count:
            if b - a > 90:
                p.text((a + b) / 2 - (34 if i < ticks else 0), cy, i + 1, 70, WHITE)
            else:
                p.text(a - 40, cy, i + 1, 70, DAT)
        if i < ticks and done:
            p.tick((a + b) / 2 + 46, cy, 30)
        if not done and b - a > 60:
            p.steam((a + b) / 2, cy - h / 2 - 8, p.t * .6 + i)
    if t < 75:
        kim(p, at(t), y[0] - h / 2 - 34, y[1] + h / 2 + 20)
    return at


def scene_six_pots(p, v, u, L):
    q = p.q
    end = L.r["don-lau"].end
    k = p.stage(3, 4, 5, 6, 7, 8, 9, 11, 12, 14, 15)
    if k == 0:
        t = interp(q, (.05, 0), (.97, end))
        n8 = int(8 * part_l(q, 1.1, 1.62) + .001) if q > 1 else 0
        n6 = int(6 * part_l(q, 2.05, 2.5) + .001) if q > 2 else 0
        gantt(p, L, t if q < 1 else end, count=n8, ticks=n6)
        if q < 1:
            p.text(960, 800, int(min(t, 75)), 190, NIGHT)
            p.text(960, 940, "giây", 70, NIGHT)
        if n8:
            noi_kho(p, 520, 810, 1.1)
            lua(p, 520, 895, 280)
            p.text(780, 820, n8, 220, DAT)
        if n6:
            p.tick(1190, 820, 72)
            p.text(1420, 820, n6, 220, GREEN)
    elif k == 1:
        f = part_l(q, 3.52, 3.64)  # Dải đang ở đầu quyển, nhích đúng một dòng rồi đứng.
        mid = trang_so(p, 620, 220, 620, ME, f, 140, TIM, 2 if q > 3.72 else None, (0,) if f == 1 else ())
        for i in range(6):
            noi_kho(p, 180 + i % 2 * 210, 390 + i // 2 * 220, .72, None, True, i)
        g = .5 + .5 * math.sin(p.t * 5)
        if q > 3.1:
            p.arrow(1700 + 20 * g, 1430 + 20 * g, 248 + 140 * f, True)
        if q > 3.72:  # Kẹt trước cái nồi.
            p.disc(736, mid(2), 74 + 8 * g, None, RED, 10)
    elif k == 2:
        for i in range(2):
            y = 380 + i * 330
            if i and q < 4.25:
                continue
            p.box(330, y - 130, 1260, 260, WHITE, 30, INK, 6)
            noi_kho(p, 510, y + 6, .95, None, i == 0 or q > 4.4)
            p.text(760, y, 8, 200, DAT)
            p.tick(1080, y, 56)
            p.text(1300, y, 6, 200, GREEN)
    elif k == 3:
        gantt(p, L, end, (300, 470), h=104, count=8, ticks=6, hot=(6, 7))
        for x, ten, n in ((640, "khoa", 7), (1300, "son", 8)):
            f = A(p, 5.15, .25)
            if f:
                nau(p, ten, x, go(1200, 640, f), .72, True, 0, 0, n, "kho", seed=n)
    elif k == 4:
        for r_, food in enumerate(("ca phe", "pho")):
            y = 400 + r_ * 330
            for i in range(6):
                if q > 6.1 + r_ * .25 + i * .06:
                    x = 460 + i * 215
                    p.box(x - 84, y - 110, 168, 220, WHITE, 16, INK, 5)
                    mon_nho(p, x, y, 1.6, food)
        if q > 6.75:
            p.text(210, 560, 6, 260, RED)
    elif k == 5:
        trang(p, 1600, 300, 70)
        khach(p, 960, 430, 100, 6, 0, 0)
        for i in (-1, 1):  # Mắt mở thao láo.
            p.disc(960 + i * 34, 447, 23, WHITE, INK, 4)
            p.disc(960 + i * 34, 447, 10, INK)
        ban_an(p, 960, 760, 1100)
        for i in range(6):
            if q > 7.05 + i * .06:
                coc(p, 590 + i * 148, 706, 1.05, .9 if i > 2 else .4, "#5A3A26", True)
    elif k == 6:
        for i in range(36):
            x, y = 560 + i % 9 * 144, 270 + i // 9 * 196
            f = part(q, 8.02 + i * .012, 8.12 + i * .012)
            if f:
                khach(p, x, y + 40 * (1 - f), 40, i, -1, -1)
        p.text(270, 560, 36, 240, RED) if q > 8.4 else None
    elif k == 7:
        g = A(p, 9.35, .35)
        x = go(520, -200, g)
        nguoi(p, "khoa", x, 420, 1.15, -1, 0)
        a = A(p, 9.6, .3)
        if q < 10:
            om(p, "son", 1240, 420, 1.15, (XANH, TIM) if a == 1 else (XANH,), 0, 0)
            if a < 1:
                so_(p, go(520, 1290, a), 660 - 90 * math.sin(math.pi * a), TIM, .75)
        else:
            nau(p, "son", 1100, 380, 1.15, True, -1, 0, None, "kho", .8)
            so_(p, 1440, 620, XANH, .95)
            so_(p, 1590, 620, TIM, .95)
            vong_(p, 780, 360, 105, clamp((q - 10.05) / .8))
    elif k == 8:
        t = interp(q, (11.05, 42.5), (11.72, end), (12, end))
        n = L.waiting(t)
        for i in range(n):
            p.ticket(280 + i % 12 * 124, 260 + i // 12 * 104, None, .92, mix(BLUE, WHITE, .62))
        for ten, x in (("khoa", 760), ("son", 1160)):
            mat(p, ten, x, 670, 58, -1, 1 if ten == "khoa" else -1)
        noi_kho(p, 960, 820, 1.05)
        lua(p, 960, 902, 290)
        if q > 11.75:
            p.text(1660, 800, 36, 200, RED)
        so_(p, 180, 800, XANH, 1.0)
    elif k == 9:
        x, y, w = 420, 210, 1080
        p.box(x + 9, y + 12, w, 780, mix(PAPER, INK, .25), 20)
        p.box(x, y, w, 780, TOI, 20, INK, 7)
        for i in range(12):
            cy = y + 50 + i * 62
            lit = i in (0, 2, 4, 5, 7, 9, 11)
            j = sum(z < i for z in (0, 2, 4, 5, 7, 9, 11))
            on = lit and q > 12.1 + j * .07
            if on:
                p.box(x + 24, cy - 25, w - 48, 50, mix(AMBER, TOI, .25), 10)
                p.poly([(x + 60, cy - 18), (x + 40, cy + 16), (x + 80, cy + 16)], INK)
            p.line([(x + 110, cy), (x + 420 + i * 97 % 300, cy)], INK if on else mix(FADE, TOI, .5), 9)
        if q > 12.6 and q < 13:
            p.text(1690, 560, 7, 260, AMBER)
        elif q > 13:
            p.text(1690, 420, 7, 200, AMBER)
            p.tick(1690, 660, 62, False)
            g = A(p, 13.25, .2)
            if g:
                p.text(1690, 830, 0, 170, RED)
    elif k == 10:
        f = (q * 2.2) % 1
        spring(p, 560, 560, 1.1, 1, "Spring")
        x, y = 1120, 390
        p.box(x, y, 300, 380, MAU[TIM], 14, INK, 6)  # Lật trang mãi.
        p.box(x + 300, y, 300, 380, WHITE, 14, INK, 6)
        g = math.cos(math.pi * f)
        p.poly([(x + 300, y + 6), (x + 300 + 290 * g, y - 30 * math.sin(math.pi * f)), (x + 300 + 290 * g, y + 380 - 30 * math.sin(math.pi * f)), (x + 300, y + 374)], mix(WHITE, WOOD, .5))
        p.line([(x + 300, y + 6), (x + 300 + 290 * g, y - 30 * math.sin(math.pi * f)), (x + 300 + 290 * g, y + 380 - 30 * math.sin(math.pi * f)), (x + 300, y + 374)], INK, 6)
        p.line([(790, 640), (1000, 640), (1110, 600)], INK, 40)
        p.line([(790, 640), (1000, 640), (1110, 600)], mix(GREEN, WHITE, .4), 28)
    else:
        if q < 16:
            for x, ten, i in ((520, "khoa", 0), (1400, "son", 2)):
                nau(p, ten, x, 390, 1.15, True, 0, 0, None, "kho", 1.0, i)
        else:
            nguoi(p, "khoa", 1420, 460, 1.3, -1, -1)
            nguoi(p, "son", 560, 470 + 6 * math.sin(p.t * 3), 1.3, -1, 1)
            p.box(260, 850, 640, 44, WOOD, 12, INK, 6)
            for a in (-1, 1):  # Chống tay lên bếp.
                p.line([(560 + a * 130, 650), (560 + a * 190, 760), (560 + a * 170, 846)], INK, 54)
                p.line([(560 + a * 130, 650), (560 + a * 190, 760), (560 + a * 170, 846)], WHITE, 42)
            if q > 16.35:
                chu(p, 1010, 250, "càng đỡ càng chết", 60, tail=(720, 400))


def part_l(q, a, b):
    return clamp((q - a) / (b - a))


def giay_ghi(p, x, y, s=1.0):
    """Tờ giấy ghi nhớ của bạn."""
    p.box(x - 330 * s + 9, y - 230 * s + 12, 660 * s, 460 * s, mix(PAPER, INK, .25), 10)
    p.box(x - 330 * s, y - 230 * s, 660 * s, 460 * s, WHITE, 10, INK, 6)
    p.box(x - 60 * s, y - 252 * s, 120 * s, 44 * s, mix(WHITE, AMBER, .3), 4, FADE, 2)


def but(p, x, y):
    p.line([(x, y), (x + 80, y - 120)], AMBER, 18)
    p.poly([(x - 6, y + 12), (x - 12, y - 14), (x + 14, y - 2)], INK)


def scene_enough_time(p, v, u, L):
    q = p.q
    b = L.r["don-lau-noi-gio"]
    done = next(t for t, _, o, _ in b.dones if o == 4)
    last = next(t for t, _, o, _ in b.dones if o == 6)
    k = p.stage(1, 4, 5, 6, 8, 9, 10, 12)
    if k == 0:
        nguoi(p, "ban", 480, 450, 1.3, 1, 1)
        thanh(p, 1080, 340, 520, .1, 80)
        vong_(p, 1340, 660, 190, 1)
        if q > .4:
            g = 12 * math.sin(p.t * 6)
            p.disc(1340, 660, 222 + g, None, AMBER, 13)
    elif k == 1:
        t = 0 if q < 2 else interp(q, (2.05, 0), (2.62, done), (2.9, last - .01), (3.12, last), (3.55, last + .5), (4, 18))
        limit = go(10, 30, A(p, 1.25, .4))
        big = q < 2
        if big:
            vong_(p, 640, 520, 150 + 5 * limit, .06)
            p.text(1300, 440, "30" if limit > 29.5 else 10, 250, GREEN if limit > 29.5 else INK)
            p.text(1300, 640, "giây", 100, GREEN if limit > 29.5 else INK)
        else:
            cooking = t < done
            if cooking:
                nau(p, "khoa", 430, 370, 1.05, True, 0, 0, None, "kho")
            else:
                nguoi(p, "khoa", 430, 370, 1.05, 1, 1)
                lua(p, 430, 795, 260)
                noi_kho(p, go(430, 690, clamp((t - done) / .4)), go(716, 860, clamp((t - done) / .4)), .9)
            vong_(p, 160, 320, 105, (t + .2) / 30)
            trang_so(p, 800, 300, 420, ME, 5 * clamp((t - last) / .5) if t > last else 0, 104, TIM, 2 if t < last else None, tuple(range(5)) if t > last + .5 else ())
            kafka_lung(p, 1640, 620, .72, 1 if q > 2.85 else 0)
            tuong(p, 1420, 190, 820)
            f = part_l(q, 2.68, 2.84)
            bao(p, 640, 1500, 640, f, 1.5, AMBER)
            if q > 2.86:
                p.tick(1640, 360, 58)
    elif k == 2:
        for i, food in enumerate(ME):
            x = 360 + i * 300
            p.box(x - 110, 250, 220, 260, WHITE, 18, INK, 6)
            mon_nho(p, x, 370, 2.0, food)
            if q > 4.05 + i * .1:
                p.tick(x + 100, 260, 40)
        if q > 4.6:
            nhom(p, 640, 590, 640, [("khoa", (TIM,), None, 0, 0), ("son", (XANH,), None, 0, 0)], 1.0)
    elif k == 3:
        x = interp(q, (5.02, 180), (5.9, 1450))
        served = [q > 5.2 + i * .28 for i in range(3)]
        for i in range(3):
            ban_doi(p, 560 + i * 480, 340, .92, i, 0 if served[i] else -1, -1, served[i])
        nguoi(p, "chi", x, 700, .95, 0, 1)
        for i in (-1, 1):
            p.disc(x + i * 66, 890, 22, SKIN, INK, 4)
        p.box(x - 120, 866, 240, 22, NIGHT, 8, INK, 4)
        for i in range(3):
            if not served[i]:
                p.bowl(x - 70 + i * 70, 836, .5)
    elif k == 4:
        nguoi(p, "thinh", 620, 430, 1.1, 0 if q < 7.5 else 1, 1)
        nguoi(p, "chi", 1480, 430, 1.1, 1 if q > 7 else 0, -1)
        ban_an(p, 620, 780, 1040)
        for i in range(6):
            pale = q > 7.45 and i
            noi_kho(p, 200 + i * 168, 722, .68, None, not pale, i)
        if q < 7:
            chu(p, 960, 262, "trả mấy nồi đây?", 60, tail=(740, 380))
            i = int((q - 6) * 7) % 6
            p.poly([(200 + i * 168, 640), (176 + i * 168, 598), (224 + i * 168, 598)], AMBER)
        else:
            chu(p, 1160, 262, "một nồi thôi chú", 60, tail=(1380, 380))
            if q > 7.45:
                p.tick(200, 620, 38)
                for i in range(1, 6):
                    p.line([(140 + i * 168, 780), (260 + i * 168, 670)], FADE, 11)
    elif k == 5:
        f = part_l(q, 8.25, 8.95)
        noi_kho(p, 330, 680, 1.1)
        p.box(170, 762, 320, 32, WOOD, 10, INK, 5)
        mat(p, "khoa", 215, 410, 68, 1, 1)
        mat(p, "son", 455, 410, 68, 1, 1)
        x = go(960, 1560, f)
        nguoi(p, "thinh", x, 420 + 6 * math.sin(p.t * 8), 1.1, 1, 1)
        p.line([(x - 260, 640), (x + 260, 640)], WOOD, 20)  # Đòn gánh.
        for i, (a, c) in enumerate(((-230, 770), (-230, 860), (230, 770), (230, 860))):
            p.line([(x + a, 645), (x + a, c - 40)], INK, 5)
        for a, c in ((-230, 880), (230, 880), (-230, 780), (230, 780)):
            noi_kho(p, x + a, c, .7, None, c < 800)
        noi_kho(p, x, 742, .7)
        for a in (-1, 1):
            p.disc(x + a * 80, 716, 22, SKIN, INK, 4)
    elif k == 6:
        for i in range(5):
            x = 240 + i * 360
            nha(p, x, 560, .82, True)
            if q > 9.08 + i * .1:
                noi_kho(p, x, 800, .66, None, True, i)
        for i in range(3):  # Ba tối.
            if q > 9.5 + i * .14:
                trang(p, 780 + i * 180, 262, 46)
    elif k == 7:
        giay_ghi(p, 960, 560, 1.25)
        f = part_l(q, 10.3, 10.6)
        if f > 0:
            noi_kho(p, 740, 560, 1.0, None, False)
        if q > 10.5:
            p.arrow(880, 1010, 565)
        if q > 10.6:
            vong_(p, 1180, 560, 95 + 25 * A(p, 10.62, .25), .5)
        if q < 11:
            but(p, 700 + 500 * f, 720)
            mat(p, "ban", 280, 420, 105, 1, 1)
        else:
            mat(p, "ban", 280, 420, 105, 1, 1)
            mat(p, "khoa", 1640, 420 + 12 * max(0, math.sin(p.t * 7)), 105, 1, -1)
    else:
        giay_ghi(p, 960, 560, 1.25)
        noi_kho(p, 740, 560, 1.0, None, False)
        p.arrow(880, 1010, 565)
        vong_(p, 1180, 560, 120, .5)
        if q > 12.4:
            hoi(p, 1500, 340, 260)


def trang_banh(p, counts, ribbon, x=640, y=196, w=800, rh=76, hot=None):
    """Mười dòng bánh xèo; mỗi lần làm xong thêm một cái bánh vào dòng đó."""
    h = rh * 10 + 44
    p.box(x + 9, y + 12, w, h, mix(PAPER, INK, .25), 16)
    p.box(x, y, w, h, WHITE, 16, INK, 6)
    p.box(x, y, 34, h, MAU[TIM], 16, INK, 5)
    for i in range(10):
        cy = y + 22 + rh * (i + .5)
        if hot == i:
            p.box(x + 44, cy - rh / 2 + 3, w - 56, rh - 6, mix(AMBER, WHITE, .5), 10)
        if i:
            p.line([(x + 50, cy - rh / 2), (x + w - 16, cy - rh / 2)], mix(BLUE, WHITE, .72), 3)
        n = counts.get(i + 1, 0)
        if n == 0:
            p.line([(x + 80, cy), (x + 330, cy)], FADE, 7)
        for j in range(n):
            banh(p, x + 122 + j * 142, cy + 5, .74, AMBER if n == 1 else mix(AMBER, RED, .45))
    day(p, x + w, y + 22 + rh * ribbon, 1.25)


def scene_whole_batch(p, v, u, L):
    q = p.q
    k = p.stage(1, 3, 4, 6, 8, 9, 10, 11, 14)
    if k == 0:
        f = A(p, .35, .25)
        n = round(go(30, 10, f))
        vong_(p, 560, 470, go(230, 160, f), .06)
        p.text(560, 780, "max poll interval", 82)
        p.text(980, 470, n, 210)
        g = A(p, .72, .2)
        noi_kho(p, go(1420, 2300, g), 560, 1.5)
    elif k == 1:
        if q < 2:
            for i in range(4):
                khach(p, 390 + i * 380, 600, 105, i, 1, 0)
                if q > 1.15 + i * .1:
                    p.box(300 + i * 380, 230, 180, 150, WHITE, 40, INK, 5)
                    banh(p, 390 + i * 380, 306, .72)
        else:
            for i in range(10):
                f = part(q, 2.05 + i * .035, 2.15 + i * .035)
                if f:
                    banh(p, 400 + i % 5 * 280, 370 + i // 5 * 250 + 40 * (1 - f), 1.25)
            if q > 2.55:
                p.text(960, 860, "1,5 giây", 130)
    elif k == 2:
        b = L.r["me-muoi"]
        t = interp(q, (3.05, 0), (3.85, b.end))
        trang_banh(p, b.cooked(t), 0, 540)
        who, since = KHOA, 0
        for g, w, books in b.given:
            if 0 < g <= t and TIM in books:
                who, since = w, g
        f = (t - since) / 9.95
        nau(p, "khoa" if who == KHOA else "son", 290, 420, .95, True, 0, 0, None, "chao")
        vong_(p, 1650, 450, 140, f)
        if q > 3.7:
            p.arrow(1790, 1480, 200, True)
    elif k == 3:
        nguoi(p, "khoa", 330, 400, 1.15, 1 if q > 5.3 else 0, 1)
        m = 0 if q < 4.3 else int(10 * part_l(q, 4.3, 4.85) + .001)
        for i in (-1, 1):  # Hai bàn tay, từng ngón gập lại.
            hx, hy = 330 + i * 120, 700
            for j in range(5):
                kk = j + (0 if i < 0 else 5)
                ln = 26 if kk < m else 74
                a = math.radians(-90 + (j - 2) * 17)
                p.line([(hx, hy), (hx + (34 + ln) * math.cos(a), hy + (34 + ln) * math.sin(a))], INK, 28)
                p.line([(hx, hy), (hx + (34 + ln) * math.cos(a), hy + (34 + ln) * math.sin(a))], SKIN, 19)
            p.disc(hx, hy, 46, SKIN, INK, 5)
        x, w = 640, 960
        for i in range(m if q < 5 else 10):
            p.box(x + i * w / 10, 370, w / 10 - 6, 130, mix(AMBER, WHITE, .55), 12, INK, 4)
            banh(p, x + (i + .5) * w / 10 - 3, 440, .46)
        if q > 4.87:
            p.text(1730, 436, 15, 150)
        if q > 5.05:
            f = A(p, 5.05, .3)
            p.box(x, 620, max(30, (w - 6) * f), 130, DAT, 16, INK, 5)
            noi_kho(p, x + 100, 690, .66, None, True) if f > .3 else None
            if f == 1:
                p.text(1730, 686, 15, 150, DAT)
    elif k == 4:
        if q < 7:
            vong_(p, 1240, 520, 220, .35)
            banh(p, 620, 510, 2.0)
            p.arrow(820, 980, 530, False)
            if q > 6.45:
                p.tick(900, 420, 62, False)
        else:
            f = part_l(q, 7.1, 7.8)
            vong_(p, 1330, 520, 220, f * .999)
            for i in range(10):
                x, y = 330 + i % 5 * 150, 420 + i // 5 * 170
                p.box(x - 66, y - 62, 132, 124, mix(GREEN, WHITE, .62) if f * 10 > i + .5 else WHITE, 14, INK, 5)
                banh(p, x, y + 4, .62)
            p.box(240, 330, 780, 370, None, 30, MAU[TIM], 13)
    elif k == 5:
        f = A(p, 8.35, .4)
        nguoi(p, "ban", 300, 450, 1.15, 0, 1)
        for i in range(10):
            y = 560 + (720 * f if i >= 3 else 0)
            x = 580 + i * 128 if i >= 3 else go(580 + i * 128, 780 + i * 230, f)
            s = 1 if i >= 3 else 1 + .6 * f
            p.box(x - 56 * s, y - 60 * s, 112 * s, 120 * s, WHITE, 14, INK, 5)
            banh(p, x, y + 4, .54 * s)
        if q > 8.6:
            p.text(1010, 300, 3, 200, GREEN)
    elif k == 6:
        b = L.r["me-ba"]
        t = interp(q, (9.05, 0), (9.88, 15.2))
        c = b.cooked(t)
        n = len(c)
        rib = 10 if n == 10 else n // 3 * 3
        trang_banh(p, c, rib, 540)
        nau(p, "khoa", 290, 420, .95, n < 10, 1 if n == 10 else 0, 0, None, "chao")
        polls = [s for s, _, o, _ in b.starts if o in (1, 4, 7, 10) and s <= t]
        vong_(p, 1650, 450, 140, (t - polls[-1]) / 10 if n < 10 else 0)
        if n == 10:
            p.tick(1650, 720, 66)
    elif k == 7:
        nguoi(p, "khoa", 480, 450, 1.3, 0, 1)
        for i in range(3):
            y = 340 + i * 220
            f = part_l(q, 10.35 + i * .15, 10.5 + i * .15)
            if f > 0:
                banh(p, 960, y, .85)
                p.arrow(1080, 1240, y)
                if f >= 1:
                    phieu(p, 1380, y, 1.25, None)
        if q > 10.8:
            hoi(p, 1660, 560, 190)
    elif k == 8:
        b = L.r["me-muoi-record"]
        t = interp(q, (11.4, 0), (11.95, 4.4), (12.85, 16.7))
        c = b.cooked(t)
        lost = next(x for x, w, books in b.taken if x > 1 and w == KHOA)
        rib = len(c) - (1 if c.get(7) == 1 and t >= next(x for x, _, o, _ in b.dones if o == 7) else 0)
        if q < 13.75:  # Cái bánh làm lại chỉ lộ ra khi lời đọc tới.
            c = {o: min(n, 1) for o, n in c.items()}
        trang_banh(p, c, rib, 540, hot=6 if q > 13.72 else None)
        nau(p, "khoa", 290, 420, .95, q > 11.4 and t < 16.6, -1 if lost < t < 12 else 0, 0, None, "chao")
        start = 0 if t < lost else lost + .06
        vong_(p, 1650, 450, 140, 1 if q > 13.12 else min(.98, (t - start) / b.gone(KHOA, 0)) if t < 16.6 else 0)
        if q < 11.4:
            p.text(1650, 740, 10, 150)
        if 13.12 < q < 13.5:  # Cả mẻ vẫn mất chừng đó giây.
            p.text(1650, 740, 15, 170, RED)
        g = A(p, 13.5, .15)
        if g:
            don_xin(p, 1650, go(1200, 760, g), 1.5)
    else:
        giay_ghi(p, 960, 560, 1.35)
        noi_kho(p, 700, 430, .62, None, False)
        p.arrow(800, 900, 430)
        vong_(p, 1010, 430, 58, .5)
        g = A(p, 14.08, .15)
        if g:
            p.line([(620, 440), (620 + 480 * g, 420)], RED, 15)
        if q > 14.3:
            p.text(960, 590, "cả mẻ", 110)
        if q > 14.5:
            p.text(960, 720, "có kịp giờ không?", 74)
        but(p, 1340, 800)
        mat(p, "ban", 280, 420, 100, 0, 1)
        mat(p, "khoa", 1640, 420, 100, 0, -1)


def ba_hang(p, b, t, ys=(290, 450, 610), x=420, w=1180, h=96):
    """Ba quyển; quyển dở tay của Khoa giữ màu tím."""
    for book, y, tint, who in ((0, ys[0], 0, "son"), (1, ys[1], 2, "son"), (2, ys[2], 1, "khoa")):
        at = hang(p, b, t, x, w, y, book, -3, 20, h, who if book != 1 else None, tint=tint, to=.62)
    kim(p, at(t), ys[0] - h / 2 - 30, ys[2] + h / 2 + 20)
    return at


def scene_price_of_patience(p, v, u, L):
    q = p.q
    k = p.stage(1, 3, 4, 5, 6, 7, 9, 10, 12, 13, 15)
    if k == 0:
        nguoi(p, "sep", 480, 450, 1.3, 1, 1)
        f = A(p, .35, .4)
        vong_(p, 1260, 500, go(120, 270, f), .04)
        if q > .55:
            p.text(1260, 880, "một ngày", 120)
    elif k == 1:
        # Bếp kẹt thật, đồng hồ một ngày, sổ không ai được đụng.
        t = p.t
        p.t = 1.35
        nau(p, "khoa", 420, 370, 1.05, True, -1, 0, None, "chao")
        p.t = t
        for i in range(3):
            p.line([(262, 590 + i * 50), (578, 550 + i * 50)], NIGHT, 11)
        so_(p, 700, 640, TIM, 1.0)
        if q < 2:
            f = clamp((q - 1.2) / .6)
            vong_(p, 1240, 480, 200, f * 1.02)
            if f >= .98:
                don_xin(p, 1240, 810, 1.1)
                p.tick(1350, 740, 38)
            nguoi(p, "ban", 1660, 480, .9, 0, -1)
        else:
            f = clamp((q - 2.05) / .9)
            vong_(p, 1240, 520, 200, f * .97)
            a = math.pi * (1 - f)  # Mặt trời đi hết một vòng trời.
            x, y = 1240 + 300 * math.cos(a), 540 - 300 * math.sin(a)
            p.disc(x, y, 52, AMBER, INK, 5)
            if f > .85:
                trang(p, 960, 270, 44)
            dung(p, "son", 1730, 560, .85, 1, -1, -1)
    elif k == 2:
        dung(p, "son", 960, 430, 1.45, 1, -1, 0)
        vong_(p, 1460, 470, 140, .3)
        for i in range(3):
            khach(p, 330 + i * 130, 760, 56, i, -1, 1)
    elif k == 3:
        f = A(p, 4.6, .3)
        nau(p, "khoa", 960, 370, 1.05, True, 0, 0, None, "kho")
        so_(p, 1190, 640, TIM, .85)
        vong_(p, 1240, 330, 95, .03)
        p.text(1470, 330, "5 phút", 74)
        om(p, "son", 360, 400, 1.05, (XANH, 2) if f == 1 else (XANH,), 0, 1)
        if f:
            dung(p, "moi", go(2100, 1730, f), 530, 1.0, 0, 1, -1)
    elif k == 4:
        b = L.r["them-nguoi"]
        gap, a, z = b.idle(0)
        t = interp(q, (5.03, -2.5), (5.2, a + .3), (5.75, z), (5.95, z + 1.2))
        at = ba_hang(p, b, t)
        if t > a + 2:
            dung(p, "son", 640, 800, .62, 1, -1, 0)
            dem(p, 1000, 790, comma(min(t, z) - a), 150)
        else:
            om(p, "son", 640, 800, .62, (XANH, 2) if t < 4.39 else (), 0, 0)
        if t < z:
            nau(p, "khoa", 1640, 770, .52, True, 0, 0, None, "kho")
        else:
            nguoi(p, "khoa", 1640, 790, .62, 0, 0)
    elif k == 5:
        if q < 6.6:
            lung(p, "khoa", 480, 420, 1.2)
        else:
            noi_kho(p, 300, 800, .95)
            nguoi(p, "khoa", 480, 420, 1.2, 0, 1)
        f = A(p, 6.1, .3)
        may_chu(p, 1440, 520, 1.0, 0)
        a0 = p.t * 70  # Biển báo đang chia lại, sau lưng Khoa.
        for i in range(2):
            p.d.arc([w * S for w in (1340, 770, 1540, 970)], a0 + i * 180, a0 + 130 + i * 180, RED, 12 * S)
        so_(p, 1405, 870, XANH, .42)
        so_(p, 1475, 870, 2, .42)
        if f and q < 6.95:
            for i in range(3):
                r_ = 60 + 60 * ((p.t * .8 + i / 3) % 1)
                p.d.arc([w * S for w in (1130 - r_, 520 - r_, 1130 + r_, 520 + r_)], 140, 220, FADE, 9 * S)
        g = part(q, 6.78, 6.95)  # Nấu xong, quay lại, mới trả quyển của mình ra được.
        so_(p, go(780, 1290, g), go(700, 870, g) + 60 * math.sin(math.pi * g), TIM, go(.9, .42, g))
    elif k == 6:
        n = 1 if q < 8 else 1 + 1.6 * part_l(q, 8.1, 8.8)
        may_chu(p, 330, 420, .8, 0)
        f = part_l(q, 7.1, 7.9) if q < 8 else .55
        vong_(p, 840, 420, go(130, 215, (n - 1) / 1.6), f)
        m = 2 if q < 8 else 2 + int(4 * part_l(q, 8.2, 8.75))
        for i in range(min(2, m)):
            dung(p, ("son", "moi")[i], 1330 + i * 330, 380, .85, 1, -1, -1)
        for i in range(m - 2):
            khach(p, 1190 + i * 200, 830, 62, i, -1, -1)
        nau(p, "khoa", 330, 690, .5, True, 0, 0, None, "kho")
    elif k == 7:
        b = L.r["them-nguoi-hop-tac"]
        t = interp(q, (9.05, -2.5), (9.85, 14.6), (9.95, 14.8))
        ba_hang(p, b, t)
        nau(p, "son", 640, 750, .56, True, 1, 0, None, "chao")
        nau(p, "khoa", 1100, 760, .56, True, 0, 0, None, "kho")
        dung(p, "moi", 1500, 780, .6, 1 if t > 3 else 0, 0, -1)
    elif k == 8:
        if q < 11:
            for i, x in enumerate((560, 1360)):
                p.kitchen(x, 560, True, p.t * .5, 1.05, False)
                for j in range(4):
                    a = j * math.pi / 2 + .6 + p.t * .4
                    sx, sy = x + 260 * math.cos(a), 540 + 260 * math.sin(a)
                    g = 14 + 6 * math.sin(p.t * 5 + j)
                    p.line([(sx - g, sy), (sx + g, sy)], AMBER, 7)
                    p.line([(sx, sy - g), (sx, sy + g)], AMBER, 7)
        else:
            p.kitchen(420, 560, True, p.t * .5, 1.05, True)
            nguoi(p, "ban", 1560, 430, 1.1, 0, -1)
            x, y = 1060, 560
            for d in (-1, 1):  # Quyển hướng dẫn mở ra đọc.
                p.poly([(x, y - 130), (x + d * 250, y - 165), (x + d * 250, y + 145), (x, y + 180)], WHITE)
                p.line([(x, y - 130), (x + d * 250, y - 165), (x + d * 250, y + 145), (x, y + 180), (x, y - 130)], INK, 6)
                for i in range(5):
                    n = i + (0 if d < 0 else 5)
                    on = q > 11.1 + n * .075
                    p.line([(x + d * 40, y - 88 + i * 50), (x + d * 210, y - 112 + i * 50)], GREEN if on else FADE, 9)
    elif k == 9:
        for i, n in enumerate((6, 10, 15, 30)):
            x = 360 + i * 400
            p.box(x - 140, 380, 280, 260, WHITE, 16, INK, 6)
            p.text(x, 505, n, 150, NIGHT)
            g = A(p, 12.25 + i * .13, .15)
            if g:
                p.line([(x - 140, 640), (x - 140 + 280 * g, 640 - 260 * g)], RED, 17)
    elif k == 10:
        x, y = 360, 400
        f = part_l(q, 13.15, 13.55)
        for i in range(8):
            if f * 8 > i:
                p.box(x + i * 90, y - 60, 84, 120, mix(GREEN, WHITE, .55), 10, INK, 4)
                p.bowl(x + i * 90 + 42, y - 6, .42, DAT if i == 5 else RED)
        g = part_l(q, 13.6, 13.8)
        if g > 0:
            w = 720 + 190 * (1 if q > 13.8 else g)
            vong_(p, 220, 680, 92, .8)
            p.box(x, 620, w * (g if q < 13.8 else 1), 120, mix(AMBER, WHITE, .3), 16, INK, 6)
            if q > 13.8:  # Khoảng dư.
                p.box(x + 720, 620, 190, 120, mix(GREEN, WHITE, .2), 16, INK, 6)
                p.line([(x + 720, 320), (x + 720, 780)], INK, 7)
        if q > 14:
            h = A(p, 14.05, .35)
            p.box(x + 910, 620, 470 * h, 120, mix(RED, WHITE, .55), 16, INK, 6) if h > .05 else None
            if h == 1:
                p.line([(1310, 790), (1700, 570)], RED, 22)
                p.line([(1310, 570), (1700, 790)], RED, 22)
    else:  # Mời tự nấu: sáu nồi, hướng dẫn ở bên dưới video.
        nguoi(p, "ban", 480, 440, 1.25, 1, 1)
        for i in range(6):
            if q > 15.08 + i * .07:
                noi_kho(p, 1000 + i % 3 * 270, 330 + i // 3 * 230, 1.0, i + 1, True, i)
        if q > 15.55:
            y = 800 + 20 * abs(math.sin(p.t * 4))
            p.line([(1270, y - 80), (1270, y)], AMBER, 24)
            p.poly([(1270, y + 60), (1210, y - 10), (1330, y - 10)], AMBER)
            for i, w in enumerate((640, 440)):  # Phần mô tả bên dưới.
                p.box(950, 910 + i * 44, w, 22, NIGHT if i == 0 else FADE, 10)



def dem_quan(p, moods=(0, 0, 0), looks=(1, 0, -1), food=True):
    """Quán tối: bạn, Khoa, anh Sơn quanh nồi bò kho còn lại."""
    trang(p, 1700, 270, 52)
    for ten, x, m, l in zip(("ban", "khoa", "son"), (420, 960, 1500), moods, looks):
        nguoi(p, ten, x, 440, 1.15, m, l)
    ban_an(p, 960, 800, 1500)
    if food:
        noi_kho(p, 700, 734, .85)
    for x in (420, 1240, 1500):
        p.bowl(x, 760, .55, "#7F9BB3")


def scene_already_served(p, v, u, L):
    q = p.q
    k = p.stage(1, 2, 5, 7, 9, 11, 12)
    if k == 0:
        dem_quan(p, (1, 0, 0) if q > .5 else (0, 0, 0))
    elif k == 1:
        for i, x in enumerate((500, 1420)):
            if i and q < 1.48:
                continue
            p.box(x - 400, 210, 800, 760, WHITE, 30, INK, 6)
            if i == 0:
                bong(p, x, 380, 1.15, TIM, 1, WHITE)
                thanh(p, x - 300, 860, 600, clamp((q - 1.05) / .5) * .8, 64)
            else:
                nau(p, "khoa", x - 170, 370, .95, True, 0, 0, None, "kho")
                vong_(p, x + 230, 380, 100, 1)
                f = A(p, 1.68, .22)
                don_xin(p, x + 110 + 180 * f, 660, 1.15)
    elif k == 2:
        if q < 3:
            dem_quan(p, (0, 0, -1), (1, 1, 0))
            y = 640 + 8 * math.sin(p.t * 2)
            p.bowl(1500, y, .85, "#7F9BB3")
            p.disc(1486, y - 12, 13, "#6E3420")
            p.disc(1516, y - 14, 11, "#E3C48A", INK, 3)
            for i in (-1, 1):
                p.disc(1500 + i * 56, y + 14, 20, SKIN, INK, 4)
        else:
            dem_quan(p, (0, 1 if q < 3.5 else 0, 0), (1, 0, -1))
            if q > 4.2:
                cau(p, 1130, 250, (1010, 360))
    elif k == 3:
        f = part(q, 5.15, 5.7) if q < 6 else part(q, 6.1, 6.6)
        a, b = (560, 1360) if q < 6 else (1360, 560)
        nguoi(p, "khoa", 330, 420, 1.15, 0, 1)
        nguoi(p, "son", 1590, 420, 1.15, 0, -1)
        so_(p, go(a, b, f), 560 - 170 * math.sin(math.pi * f), TIM, 1.0)
        if q > 6:  # Tô phở vẫn ở nguyên trước mặt khách.
            ban_an(p, 960, 880, 520)
            p.bowl(960, 806, 1.1)
            p.steam(960, 770, p.t * .6)
            if q > 6.6:
                hoi(p, 1180, 760, 120)
    elif k == 4:
        dark = q > 8.62
        if dark:
            toi(p, 60, 196, 860, 810, (770, 380, .9))
        khach(p, 1500, 420, 98, 1, 1 if q > 7.6 else 0, -1)
        ban_an(p, 1500, 760, 620)
        f = part(q, 7.08, 7.45)
        g = part(q, 8.05, 8.4)
        x = go(300, 1130, f) if q < 7.6 else go(1130, 420, max(g, 0))
        if dark:
            nguoi(p, "khoa", 420, 440, 1.15, -1, 1)
        else:
            nguoi(p, "khoa", x, 440, 1.15, 0, 1 if q < 8 else -1)
        p.bowl(go(300, 1470, f), go(660, 706, f), .95)
        p.steam(go(300, 1470, f), go(630, 676, f), p.t * .6)
        if q > 7.6:  # Khách đã cầm đũa.
            d = 8 * math.sin(p.t * 7)
            for i in (0, 1):
                p.line([(1640 + 14 * i, 560 + d), (1510 + 14 * i, 690 + d)], mix(WOOD, INK, .45), 9)
            p.disc(1642, 566 + d, 24, SKIN, INK, 5)
        if q > 8.3:
            phieu(p, 640, 660, 1.1)
            if q > 8.75:
                p.line([(560, 710), (720, 610)], RED, 14)
    elif k == 5:
        if q < 10:
            trang_so(p, 860, 260, 640, ("pho", "bun", "pho", "pho", "bun"), 2, 118, TIM, 2, (0, 1))
            g = .5 + .5 * math.sin(p.t * 6)
            if q > 9.4:
                p.disc(860 + 640 - 66, 260 + 28 + 118 * 2.5, 46 + 7 * g, None, RED, 9)
            f = A(p, 9.05, .35)
            om(p, "son", 460, 430, 1.25, (TIM,) if f == 1 else (), 0, 1)
            if f < 1:
                so_(p, go(-100, 460, f), 695, TIM, .92)
        else:
            nau(p, "son", 520, 370, 1.1, True, 0, 1, None, "chao")
            khach(p, 1430, 420, 98, 1, 0 if q < 10.6 else -1, -1)
            ban_an(p, 1430, 760, 640)
            p.bowl(1330, 706, .95)
            f = A(p, 10.4, .4)
            if f:
                p.bowl(go(520, 1540, f), go(620, 706, f), .95)
                p.steam(go(520, 1540, f), go(590, 676, f), p.t * .6)
    elif k == 6:
        p.kitchen(560, 560, True, p.t * .5, 1.2, True)
        for i in range(2):
            f = A(p, 11.1 + i * .25, .25)
            if f:
                p.bowl(1160 + i * 270, 600, 1.35 * f)
                if f == 1:
                    p.steam(1160 + i * 270, 560, p.t * .6 + i)
        p.box(1000, 690, 600, 34, WOOD, 12, INK, 6)
        if q > 11.6:
            p.tick(1300, 830, 56)
    else:
        nguoi(p, "khoa", 420, 440, 1.25, 0, 1)
        if q < 12.45:
            noi_kho(p, 1200, 560, 1.7)
            p.box(900, 690, 600, 34, WOOD, 12, INK, 6)
        else:
            for i in range(2):  # Đơn tới tay hai lần.
                f = A(p, 12.47 + i * .1, .1)
                if f:
                    x = go(700, 960, f)
                    p.box(x - 80, 330 + i * 250, 160, 150, WHITE, 14, INK, 6)
                    p.bowl(x, 396 + i * 250, .72)
            if q > 12.7:
                p.arrow(1080, 1240, 530)
                khach(p, 1500, 400, 90, 1, 0, -1)
                ban_an(p, 1500, 720, 440)
                p.bowl(1500, 668, .9)
            if q > 12.82:
                hoi(p, 1770, 420, 200)


# ĐĂNG KÝ
NEW = {name[6:]: scene for name, scene in list(globals().items()) if name.startswith("scene_")}
if clash := {n for n in NEW if diner.SCENES.get(n, NEW[n]) is not NEW[n]}:
    raise ValueError(f"Trùng tên cảnh: {clash}")
diner.SCENES.update(NEW)
