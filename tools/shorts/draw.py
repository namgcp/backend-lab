"""Six small scene templates; all editorial copy comes from story.json."""
import math
import textwrap
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BG, INK, LIGHT, MUTED = '#F4F0E6', '#18323D', '#FFFCF5', '#596B70'
TEAL, ORANGE, GRID, PALE = '#116E63', '#D45B2F', '#DEDCD1', '#DDE9DC'
SAFE = (64, 100, 926, 1618)

@lru_cache(None)
def font(size, bold=False):
    return ImageFont.truetype(f"/System/Library/Fonts/Supplemental/Arial{' Bold' if bold else ''}.ttf", size)


@lru_cache(None)
def mono(size):
    return ImageFont.truetype('/System/Library/Fonts/Supplemental/Courier New Bold.ttf', size)


def text(d, x, y, value, size=40, color=INK, bold=False, center=False):
    f = font(size, bold)
    if center:
        x -= d.textlength(value, font=f) / 2
    bounds = d.textbbox((round(x), round(y)), value, font=f, anchor='lt')
    if not (bounds[0] >= SAFE[0] and bounds[2] <= SAFE[2] and bounds[1] >= SAFE[1] and bounds[3] <= SAFE[3]):
        raise ValueError(f'Chữ tràn vùng an toàn: {value!r}, {bounds}')
    d.text((round(x), round(y)), value, font=f, fill=color, anchor='lt')


def wrap(value, width=780, size=46):
    """Giữ số dòng ít nhất, rồi chia đều để không có dòng chỉ một chữ."""
    lines = _wrap(value, width, size)
    while len(lines) > 1 and width > 300:
        width -= 20
        try:
            narrower = _wrap(value, width, size)
        except ValueError:
            break
        if len(narrower) > len(lines):
            break
        lines = narrower
    return lines


def _wrap(value, width, size):
    d = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    lines, line = [], ''
    for word in value.split():
        test = (line + ' ' + word).strip()
        if d.textlength(test, font=font(size, True)) > width and line:
            lines.append(line)
            line = word
        else:
            line = test
    lines.append(line)
    if any(d.textlength(line, font=font(size, True)) > width for line in lines):
        raise ValueError(f'Từ quá dài: {value}')
    return lines


def rr(d, box, fill=LIGHT, outline=INK, radius=28, width=3):
    d.rounded_rectangle(tuple(round(v) for v in box), radius=radius, fill=fill, outline=outline, width=width)


def ease(v):
    v = max(0, min(1, v))
    return v * v * (3 - 2 * v)


def arrow(d, a, b, color=TEAL, progress=1):
    x, y = a
    ex, ey = x + (b[0] - x) * progress, y + (b[1] - y) * progress
    d.line((x, y, ex, ey), fill=color, width=7)
    angle = math.atan2(ey - y, ex - x)
    d.polygon([(ex, ey)] + [(ex - 21 * math.cos(angle + s * .55), ey - 21 * math.sin(angle + s * .55)) for s in [-1, 1]], fill=color)


def pill(d, x, y, label, fill=PALE, color=TEAL, size=27):
    width = d.textlength(label, font=font(size, True)) + 34
    rr(d, (x, y, x + width, y + size + 25), fill, None, 12)
    text(d, x + 17, y + 12, label, size, color, True)


def bowl(d, x, y, s=1, color=ORANGE):
    d.pieslice((x-66*s, y-28*s, x+66*s, y+70*s), 0, 180, fill=color)
    d.line((x-68*s, y+20*s, x+68*s, y+20*s), fill=color, width=max(2, int(6*s)))
    for offset in [-25, 0, 25]:
        d.arc((x+(offset-8)*s, y-66*s, x+(offset+8)*s, y-15*s), 80, 265, fill=color, width=max(2, int(4*s)))


def actor(d, x, y, data, active=False, closed=False):
    color = ORANGE if active else INK
    if data['icon'] == 'phone':
        rr(d, (x, y, x+250, y+445), color, color, 36)
        rr(d, (x+13, y+17, x+237, y+428), LIGHT, LIGHT, 26)
        rr(d, (x+80, y+22, x+170, y+43), INK, INK, 8)
        bowl(d, x+125, y+167, .85)
        text(d, x+125, y+260, data['screen'], 32, INK, True, True)
        rr(d, (x+22, y+335, x+228, y+400), ORANGE, None, 15)
        text(d, x+125, y+354, data['button'], 24, LIGHT, True, True)
    elif data['icon'] == 'kafka':
        # Cùng hình cuốn sổ với cảnh store để người xem nhận ra Kafka.
        rr(d, (x, y+30, x+280, y+400), INK if closed else TEAL, None, 20)
        rr(d, (x+42, y+48, x+262, y+382), GRID if closed else LIGHT, None, 10)
        for n in range(6):
            d.ellipse((x-12, y+68+n*54, x+18, y+92+n*54), outline=INK, width=4)
        text(d, x+152, y+85, 'KAFKA', 44, MUTED if closed else TEAL, True, True)
        if closed:
            pill(d, x+62, y+210, data['off'], INK, LIGHT, 26)
    else:
        rr(d, (x, y+100, x+280, y+360), LIGHT, color, 12)
        d.polygon([(x-10, y+100), (x+28, y+30), (x+252, y+30), (x+290, y+100)], fill=color)
        for n in range(6):
            d.rectangle((x+n*280/6, y+100, x+(n+1)*280/6, y+135), fill=ORANGE if n%2 == 0 else LIGHT)
        if closed:
            rr(d, (x+25, y+155, x+255, y+315), GRID, INK, 4)
            for n in range(5):
                d.line((x+30, y+170+n*28, x+250, y+170+n*28), fill=MUTED, width=2)
            pill(d, x+39, y+210, data['off'], INK, LIGHT, 26)
        else:
            bowl(d, x+140, y+235, .9, TEAL)
    pill(d, x-2, y+480, data['label'], TEAL if active else PALE, LIGHT if active else TEAL, 25)


def ticket(d, x, y, label, s=1):
    rr(d, (x+6, y+8, x+300*s+6, y+155*s+8), '#C9C9BC', None, 12)
    rr(d, (x, y, x+300*s, y+155*s), LIGHT, ORANGE, 12)
    for n in range(1, 8):
        d.ellipse((x+n*300*s/8-5, y+155*s-4, x+n*300*s/8+5, y+155*s+5), fill=BG)
    text(d, x+150*s, y+35*s, label, round(32*s), ORANGE, True, True)
    for n in range(2):
        d.line((x+30*s, y+(96+n*25)*s, x+270*s, y+(96+n*25)*s), fill=GRID, width=4)


def node(d, y, data, active=False):
    rr(d, (220, y, 866, y+152), TEAL if active else LIGHT, TEAL if active else INK, 25)
    color = LIGHT if active else INK
    text(d, 260, y+26, data['label'], 46, color, True)
    text(d, 260, y+94, data['sub'], 28, color)


def flow(d, scene, local, beat_index):
    data = scene['visual']
    mode = data['mode']
    if mode == 'pair':
        active = min(beat_index, 2)
        actor(d, 120, 570, data['actors'][0], active in (0, 2))
        actor(d, 590, 650, data['actors'][1], active in (1, 2))
        d.line((478, 565, 478, 1160), fill=GRID, width=3)
        # The outline and underline follow the side currently being narrated.
        since = local-data['beat_offsets'][min(active, len(data['beat_offsets'])-1)]
        if active < 2:
            x, y = (120, 1125) if active == 0 else (590, 1205)
            d.line((x, y, x+250*ease(since/.8), y), fill=ORANGE, width=7)
        else:
            # Both apps are visible while the data-exchange question is posed.
            rr(d, (420, 780, 540, 920), BG, None)
            text(d, 480, 790, '?', 95, ORANGE, True, True)
        if active == 0:
            radius = 12+26*ease(min(since, 1.2)/1.2)
            d.ellipse((245-radius, 940-radius, 245+radius, 940+radius), outline=ORANGE, width=4)
        elif active == 1:
            offset = 35*(1-ease(since/1.1))
            rr(d, (668, 1010+offset, 790, 1090+offset), LIGHT, TEAL, 10)
            for n in range(3):
                d.line((685, 1028+n*20+offset, 774, 1028+n*20+offset), fill=TEAL, width=3)
        text(d, 493, 1250, data['note'], 36, INK, True, True)
    elif mode == 'store':
        rr(d, (145, 570, 860, 1250), '#B9C6B8', None)
        rr(d, (125, 550, 840, 1230), TEAL, None)
        rr(d, (163, 584, 806, 1196), LIGHT, None, 12)
        d.rectangle((163, 584, 200, 1196), fill=PALE)
        for n in range(7):
            d.arc((110, 620+n*78, 187, 658+n*78), 90, 290, fill=INK, width=6)
        text(d, 250, 635, data['label'], 64, TEAL, True)
        text(d, 250, 735, data['sub'], 27, MUTED, True)
        ticket(d, 290, 880-65*(1-ease(local/1.1)), data['payload'], 1.25)
        text(d, 493, 1150, data['note'], 27, TEAL, center=True)
    elif mode == 'read':
        rr(d, (220, 550, 866, 890), TEAL, None, 25)
        node(d, 550, data['nodes'][0], True)
        # Keep the original visible; a second representation arrives at the reader.
        ticket(d, 405, 730, data['payload'], .8)
        arrow(d, (300, 1040), (300, 730), INK, ease(local/.8))
        text(d, 112, 890, data['request'], 28, INK, True)
        arrow(d, (760, 870), (760, 1040), ORANGE, ease((local-.5)/.9))
        node(d, 1105, data['nodes'][1], beat_index >= 1)
        if local > .6:
            ticket(d, 575, 945+45*ease((local-.6)/1.2), data['payload'], .72)
        if beat_index >= 1:
            pill(d, 365, 905, data['retained'], PALE, TEAL, 27)
    else:
        active = data['focus'][beat_index]
        for n, row in enumerate(data['nodes']):
            node(d, 550+n*290, row, n == active)
            text(d, 82, 598+n*290, data['steps'][n], 28, TEAL if n == active else MUTED, True)
        arrow(d, (543, 716), (543, 821))
        arrow(d, (543, 1006), (543, 1111))
        phase = ease((local % 1.7)/1.7)
        y = (736 if active < 2 else 1026) + 62*phase
        rr(d, (520, y-17, 566, y+17), ORANGE, None, 5)


def frame(story, scene, index, absolute, timeline):
    local = absolute - scene['start']
    beats = scene['beats']
    beat_index = next((i for i,b in enumerate(beats) if b['start'] <= absolute < b['end']), len(beats)-1)
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    for x in range(38, W, 44):
        for y in range(34, H, 44):
            d.ellipse((x, y, x+2, y+2), fill=GRID)
    d.rectangle((0, 0, 13, H), fill=TEAL)
    text(d, 76, 114, story['brand'], 32, INK, True)
    text(d, 218, 120, story['strapline'], 22, MUTED, True)
    pill(d, 790, 103, story['episode'], INK, LIGHT)
    d.line((76, 176, 914, 176), fill=INK, width=2)
    text(d, 76, 222, scene['label'], 26, TEAL, True)
    for j, line in enumerate(scene['title']):
        size = 74
        while d.textlength(line, font=font(size, True)) > 838 and size > 44:
            size -= 1
        text(d, 72, 290+j*90, line, size, INK, True)
    kind, data = scene['type'], scene['visual']
    if kind in ('flow', 'recap'):
        data = dict(data, beat_offsets=[b['start']-scene['start'] for b in beats])
        flow(d, dict(scene, visual=data), local, beat_index)
    elif kind == 'direct_error':
        actor(d, 112, 585, data['actors'][0], True)
        actor(d, 590, 665, data['actors'][1], closed=True)
        arrow(d, (382, 840), (552, 840), ORANGE, ease(local/.7))
        if local > .7:
            d.line((526, 807, 570, 873), fill=ORANGE, width=9)
            d.line((570, 807, 526, 873), fill=ORANGE, width=9)
        text(d, 493, 1215, data['error'], 43, ORANGE, True, True)
        text(d, 493, 1280, data['note'], 27, MUTED, center=True)
    elif kind == 'log':
        rows = data['rows']
        active = min(beat_index, 2)
        marks = []
        for n, row in enumerate(rows):
            start = beats[min(n, len(beats)-1)]['start']-scene['start']
            if local < start:
                continue
            y = 566+n*310+18*(1-ease((local-start)/.4))
            rr(d, (76, y, 914, y+264), INK, ORANGE if active in (n, 2) else None, 24, 5)
            text(d, 108, y+25, data['labels'][n], 28, '#ABD6C5', True)
            text(d, 108, y+79, f"+{row['giay']:.3f} s", 29, '#D3DBD7')
            # Preserve every character and space, including the original log prefix.
            text(d, 108, y+150, row['dong'], 42, LIGHT, True)
            token = data['highlight']
            x = 108+d.textlength(row['dong'].split(token)[0], font=font(42, True))
            width = d.textlength(token, font=font(42, True))
            marks.append((x+width, y+207))
            amount = ease((local-start)/.7)
            if amount:
                d.line((x, y+207, x+width*amount, y+207), fill='#FFAE74', width=6)
        if beat_index >= 2 and len(marks) == 2:
            a, b = marks
            progress = ease((absolute-beats[2]['start'])/1.1)
            route = [a, (890, a[1]), (890, b[1]), b]
            length = sum(math.dist(x, y) for x, y in zip(route, route[1:]))
            left = length*progress
            for start, end in zip(route, route[1:]):
                segment = math.dist(start, end)
                amount = min(1, left/segment)
                if amount > 0:
                    d.line((*start, start[0]+(end[0]-start[0])*amount, start[1]+(end[1]-start[1])*amount), fill='#FFAE74', width=4)
                left -= segment
        text(d, 76, 1215, data['source_label'], 28, MUTED)
        text(d, 76, 1263, data['run_label']+' '+data['run'], 28, MUTED)
    elif kind == 'code':
        lines = textwrap.dedent('\n'.join(data['lines'])).splitlines()
        size = next((n for n in range(38, 23, -1) if max(mono(n).getlength(line) for line in lines) <= 770), None)
        if size is None:
            raise ValueError(f"Code quá dài để đọc trên điện thoại (tối đa khoảng 53 ký tự mỗi dòng): {data['source_label']}")
        rr(d, (76, 550, 914, 690+len(lines)*60), INK, None, 24)
        text(d, 105, 580, data['source_label'], 28, '#ABD6C5', True)
        active = data['focus'][beat_index]
        for n, line in enumerate(lines):
            y = 680+n*60
            if n == active:
                rr(d, (92, y-28, 898, y+28), '#28505A', None, 8)
            d.text((110, y), line, font=mono(size), fill=LIGHT if n == active else '#8FA3A6', anchor='lm')
    elif kind == 'question':
        actor(d, 120, 590, data['actors'][0], closed=True)
        actor(d, 620, 590, data['actors'][1], beat_index >= 1)
        text(d, 493, 1180, data['question'], 62, ORANGE, True, True)
        text(d, 493, 1280, data['next'], 30, INK, True, True)
    pill(d, 76, 1358, scene['tag'], INK if kind in ('log','code') else PALE, LIGHT if kind in ('log','code') else TEAL, 23)
    lines = wrap(beats[beat_index]['subtitle'])
    if len(lines) > 2:
        raise ValueError(f"Phụ đề quá hai dòng: {beats[beat_index]['subtitle']}")
    rr(d, (64, 1444, 926, 1608), INK, None, 25)
    yy = 1475 if len(lines) == 2 else 1503
    for line in lines:
        text(d, 495, yy, line, 46, LIGHT, True, True)
        yy += 57
    count = len(timeline['scenes'])
    step = 838/count
    progress = local/(scene['end']-scene['start'])
    for n in range(count):
        x = 76+n*step
        amount = 1 if n < index else ease(progress) if n == index else 0
        rr(d, (x, 1660, x+step-16, 1667), GRID, None, 3)
        if amount:
            rr(d, (x, 1660, x+max(3, (step-16)*amount), 1667), TEAL, None, 3)
    return im


def storyboard(images, path):
    sheet = Image.new('RGB', (1080, math.ceil(len(images)/4)*480), BG)
    for i, im in enumerate(images):
        sheet.paste(im.resize((270, 480), Image.Resampling.LANCZOS), ((i%4)*270, (i//4)*480))
    sheet.save(path, quality=95)
