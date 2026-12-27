"""Render original motion graphics from measured POC evidence, source, and local TTS.

No stock footage, music, or invented terminal output. Diagram scenes are labeled.
"""
import json
import math
from pathlib import Path
import subprocess

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "artifacts"
W, H, FPS = 1080, 1920, 30
BG, PANEL, BORDER = "#0A1020", "#111D31", "#26374B"
WHITE, MUTED, TEAL, RED, AMBER = "#F4F7FC", "#92A8C1", "#55EBC1", "#FF758A", "#FFD27A"


def font(size, bold=False, mono=False):
    paths = (["/System/Library/Fonts/Menlo.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"] if mono else
             [f"/System/Library/Fonts/Supplemental/Arial{' Bold' if bold else ''}.ttf", f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if bold else ''}.ttf"])
    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    raise FileNotFoundError("Install Arial / Menlo (macOS) or DejaVu Sans + Sans Mono (Linux)")


def write(draw, xy, text, size=34, fill=WHITE, bold=False, mono=False):
    if mono and not str(text).isascii():
        mono = False  # Menlo lacks several Vietnamese glyphs; use Arial for those labels.
    draw.text(xy, str(text), font=font(size, bold, mono), fill=fill, stroke_width=0)


def wrap(draw, text, width, size=40, bold=False):
    lines, line = [], ""
    for word in text.split():
        candidate = f"{line} {word}".strip()
        if line and draw.textlength(candidate, font=font(size, bold)) > width:
            lines.append(line)
            line = word
        else:
            line = candidate
    if line:
        lines.append(line)
    return lines


def card(draw, box, outline=BORDER, fill=PANEL):
    draw.rounded_rectangle(box, radius=28, fill=fill, outline=outline, width=2)


def amount(value):
    return f"{value:,}".replace(",", ".") + "đ"


def balance(draw, y, value, count, accent, label="SỐ DƯ VÍ THỬ NGHIỆM"):
    card(draw, (80, y, 970, y + 245), outline=accent)
    write(draw, (112, y + 24), label, 25, MUTED, True)
    write(draw, (110, y + 65), amount(value), 109, accent, True)
    write(draw, (115, y + 190), f"Số lần trừ tiền: {count}", 31, WHITE)


def logbox(draw, y, title, rows, accent=TEAL):
    height = 90 + len(rows) * 58
    card(draw, (80, y, 970, y + height))
    write(draw, (112, y + 23), title, 25, accent, True)
    for i, (key, value) in enumerate(rows):
        write(draw, (112, y + 81 + i * 58), key, 25, MUTED, mono=True)
        write(draw, (520, y + 81 + i * 58), value, 28, WHITE, mono=True)
    return y + height


def flow(draw, y, active=None, fail=False):
    for i, name in enumerate(["KAFKA", "CONSUMER", "POSTGRESQL"]):
        x = 80 + 306 * i
        accent = (RED if fail else TEAL) if i == active else BORDER
        card(draw, (x, y, x + 278, y + 102), outline=accent)
        write(draw, (x + 19, y + 32), name, 28, WHITE, True)
        if i < 2:
            write(draw, (x + 284, y + 34), "›", 32, MUTED)


def codebox(draw, y):
    source = (ROOT / "payment.py").read_text().splitlines()
    start = next(i for i, line in enumerate(source) if '"""INSERT INTO processed_payments' in line)
    selected = source[start:start + 5]
    card(draw, (80, y, 970, y + 410), outline=TEAL)
    write(draw, (112, y + 24), "payment.py  /  SQL THỰC TẾ", 26, TEAL, True)
    for i, line in enumerate(selected):
        cleaned = line.strip().removeprefix('"""').removesuffix('",').removesuffix('""')
        # These are literal consecutive lines of the source; only Python string delimiters are removed.
        write(draw, (108, y + 92 + i * 51), start + i + 1, 22, MUTED, mono=True)
        write(draw, (165, y + 90 + i * 51), cleaned, 27, TEAL if i == 3 else WHITE, mono=True)
    write(draw, (112, y + 354), "PRIMARY KEY (payment_id)", 27, AMBER, mono=True)


def caption_pages(draw, scene, duration):
    # Short reading blocks; times are interpolated within a synthesized scene.
    # Scene boundaries themselves follow measured WAV lengths.
    sentences = scene["caption"].split(". ")
    pages = []
    for sentence in sentences:
        text = sentence if sentence.endswith(".") else sentence + "."
        lines = wrap(draw, text, 840, size=40)
        if len(lines) > 3:
            # Split long sentences into groups of two lines for mobile reading.
            for i in range(0, len(lines), 2):
                pages.append(" ".join(lines[i:i + 2]))
        else:
            pages.append(text)
    total_words = sum(len(page.split()) for page in pages)
    schedule, cursor = [], 0.0
    for page in pages:
        end = cursor + duration * len(page.split()) / total_words
        schedule.append((cursor, end, page))
        cursor = end
    return schedule


def base_scene(scene, i, evidence):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    # Quiet technical grid, with generous space around the evidence.
    for x in range(30, W, 60):
        for y in range(30, H, 60):
            d.ellipse((x, y, x + 2, y + 2), fill="#19283B")
    write(d, (80, 82), "BACKEND LAB", 30, WHITE, True)
    write(d, (788, 85), "KAFKA / 01", 24, MUTED, True)
    write(d, (80, 180), scene["eyebrow"], 26, TEAL, True)
    size = 80
    while any(d.textlength(line, font=font(size, True)) > 885 for line in scene["title"].splitlines()):
        size -= 2
    for n, line in enumerate(scene["title"].splitlines()):
        write(d, (76, 258 + n * 97), line, size, WHITE, True)
    u, s = evidence["cases"]["unsafe"], evidence["cases"]["safe"]
    key = scene["id"]
    if key == "hook":
        flow(d, 532)
        write(d, (80, 700), "1 MESSAGE", 71, TEAL, True)
        write(d, (80, 805), "2 CHARGES", 94, RED, True)
        card(d, (80, 1005, 970, 1205))
        write(d, (115, 1035), "CÓ POC CHẠY ĐƯỢC", 39, WHITE, True)
        write(d, (115, 1102), "Crash → restart → kiểm tra số dư", 32, MUTED)
    elif key == "setup":
        balance(d, 530, u["before"]["balance_vnd"], 0, TEAL)
        logbox(d, 822, "PAYLOAD ĐÃ GỬI · 1 RECORD", [("amount", "100000 VND"), ("partition", 0), ("offset", 0)])
        write(d, (85, 1175), "Producer đã bật enable.idempotence", 29, MUTED)
        write(d, (85, 1225), "Lỗi vẫn xảy ra ở phía consumer.", 29, AMBER)
    elif key == "debit":
        flow(d, 532, 2)
        balance(d, 694, u["after_crash"]["balance_vnd"], u["after_crash"]["charge_count"], TEAL)
        logbox(d, 992, "LOG POC · CÁC TRƯỜNG ĐƯỢC CHỌN", [("event", "db_committed"), ("result", "charged"), ("offset", 0)])
    elif key == "crash":
        card(d, (80, 530, 970, 720), outline=TEAL)
        write(d, (112, 562), "POSTGRESQL", 29, MUTED, True)
        write(d, (112, 617), "COMMIT THÀNH CÔNG", 48, TEAL, True)
        card(d, (80, 765, 970, 955), outline=RED)
        write(d, (112, 795), "CONSUMER PROCESS", 29, MUTED, True)
        write(d, (112, 851), "os._exit(23)", 53, RED, True, mono=True)
        logbox(d, 1000, "CHECKPOINT ĐỌC TỪ KAFKA", [("committed offset", u["after_crash"]["committed_next_offset"]), ("DB balance", amount(u["after_crash"]["balance_vnd"]))], RED)
    elif key == "replay":
        balance(d, 530, u["after_restart"]["balance_vnd"], u["after_restart"]["charge_count"], RED)
        first, second = u["first_process"][0], u["second_process"][0]
        logbox(d, 820, "CÙNG TOPIC, PARTITION, OFFSET", [("process 1 offset", first["offset"]), ("process 2 offset", second["offset"]), ("partition", second["partition"]), ("same payment_id", str(first["payment_id"] == second["payment_id"]).upper())], RED)
        write(d, (83, 1198), "Topic: " + u["topic"], 24, MUTED, mono=True)
    elif key == "ordering":
        write(d, (82, 530), "SƠ ĐỒ TÌNH HUỐNG", 26, MUTED, True)
        for y, title, desc, col in [(610, "01  COMMIT OFFSET", "Kafka ghi nhận đã đi qua bản ghi", TEAL), (840, "02  PROCESS CRASH", "Tiến trình chết trước khi lưu DB", RED), (1070, "03  RESTART", "Bắt đầu sau bản ghi chưa xử lý", AMBER)]:
            card(d, (80, y, 970, y + 175), outline=col)
            write(d, (110, y + 25), title, 38, col, True)
            write(d, (110, y + 94), desc, 31, WHITE)
    elif key == "fix":
        codebox(d, 540)
        card(d, (80, 1000, 970, 1240), outline=TEAL)
        write(d, (112, 1032), "CÙNG MỘT DB TRANSACTION", 37, TEAL, True)
        write(d, (112, 1100), "Ghi khóa  +  trừ tiền  +  ghi ledger", 34, WHITE)
        write(d, (112, 1165), "Trùng khóa → bỏ qua lần xử lý lặp", 32, MUTED)
    elif key == "safe":
        balance(d, 530, s["after_restart"]["balance_vnd"], s["after_restart"]["charge_count"], TEAL)
        second = s["second_process"]
        logbox(d, 825, "LOG POC · SAU KHI RESTART", [("record offset", second[0]["offset"]), ("result", second[1]["result"]), ("next offset", second[2]["next_offset"])])
        write(d, (83, 1180), "DB commit → Kafka offset commit", 32, TEAL, True)
    elif key == "atomic":
        for y, title, data, col in [(540, "CODE CŨ · 2 LẦN TRỪ", u["after_restart"], RED), (825, "BẢN SỬA · 1 LẦN TRỪ", s["after_restart"], TEAL)]:
            balance(d, y, data["balance_vnd"], data["charge_count"], col, title)
        write(d, (84, 1145), "Crash trong DB transaction:", 31, MUTED)
        write(d, (84, 1200), "khóa = 0 · ledger = 0 · tiền nguyên vẹn", 31, TEAL)
    elif key == "close":
        card(d, (80, 530, 970, 780), outline=TEAL)
        write(d, (112, 555), str(len(evidence["checks"])), 120, TEAL, True)
        write(d, (310, 589), "KIỂM TRA ĐẠT", 42, WHITE, True)
        write(d, (113, 715), "Kafka thật + PostgreSQL thật", 31, MUTED)
        for n, label in enumerate(["Crash sau khi DB commit", "Đọc lại cùng Kafka record", "Rollback cả khóa và số dư", "8 yêu cầu đồng thời"]):
            y = 850 + n * 75
            d.ellipse((90, y + 9, 120, y + 39), outline=TEAL, width=2)
            d.line([(97, y + 23), (103, y + 29), (114, y + 17)], fill=TEAL, width=3)
            write(d, (140, y), label, 36, WHITE)
        write(d, (85, 1200), "Source + lệnh chạy + evidence.json", 34, TEAL, True)
    write(d, (80, 1345), "KẾT QUẢ POC THẬT" if key not in ("ordering", "fix") else "MINH HỌA CƠ CHẾ", 23, TEAL, True)
    write(d, (80, 1385), "Run " + evidence["run_id"] + "  ·  ví thử nghiệm", 23, MUTED, mono=True)
    d.line((80, 1440, 970, 1440), fill=BORDER, width=2)
    write(d, (80, 1780), "SOURCE CODE POC ĐI KÈM VIDEO", 25, MUTED, True)
    write(d, (80, 1830), "Hải Đăng · VieNeu local  /  Backend Lab", 22, MUTED)
    return im


def timestamp(seconds):
    millis = round(seconds * 1000)
    h, millis = divmod(millis, 3600000)
    m, millis = divmod(millis, 60000)
    s, millis = divmod(millis, 1000)
    return f"{h:02}:{m:02}:{s:02},{millis:03}"


def main():
    evidence = json.loads((OUT / "evidence.json").read_text())
    voice = json.loads((OUT / "voice-metadata.json").read_text())
    story = json.loads((ROOT / "story.json").read_text())
    if len(evidence["checks"]) < 14:
        raise ValueError("POC checks must pass before rendering")
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    output = OUT / "kafka-double-charge-hai-dang.mp4"
    command = [ffmpeg, "-y", "-hide_banner", "-loglevel", "warning", "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(OUT / "narration-hai-dang.wav"), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-movflags", "+faststart", "-shortest", str(output)]
    process = subprocess.Popen(command, stdin=subprocess.PIPE)
    srt, cursor, frame_cursor, index = [], 0.0, 0, 1
    thumbnails = []
    try:
        for i, (scene, audio) in enumerate(zip(story, voice["segments"], strict=True)):
            if scene["id"] != audio["id"] or scene["speech"] != audio["speech"]:
                raise ValueError("Voice cache is stale; regenerate audio")
            base = base_scene(scene, i, evidence)
            duration = audio["duration_seconds"]
            pages = caption_pages(ImageDraw.Draw(base), scene, audio["audio_seconds"])
            for a, b, text in pages:
                srt.append(f"{index}\n{timestamp(cursor+a)} --> {timestamp(cursor+b)}\n{text}\n")
                index += 1
            end_frame = round((cursor + duration) * FPS)
            for local in range(end_frame - frame_cursor):
                im = base.copy()
                draw = ImageDraw.Draw(im)
                t = local / FPS
                page = next((text for a, b, text in pages if a <= t < b), pages[-1][2])
                lines = wrap(draw, page, 840, 40)
                y = 1515 + (3 - len(lines)) * 12
                for line in lines:
                    write(draw, (90, y), line, 40, WHITE)
                    y += 56
                for n in range(len(story)):
                    x = 80 + n * 90
                    draw.rounded_rectangle((x, 1733, x + 76, 1739), radius=3, fill=TEAL if n < i else BORDER)
                    if n == i:
                        draw.rounded_rectangle((x, 1733, x + max(4, round(76 * min(1, t / duration))), 1739), radius=3, fill=TEAL)
                # A restrained pulse ties the on-screen evidence to this scene.
                r = 5 + round(2 * math.sin(t * 4))
                draw.ellipse((947 - r, 1357 - r, 947 + r, 1357 + r), fill=TEAL)
                if local == round(duration * FPS / 2):
                    im.save(OUT / f"scene-{i:02d}.jpg", quality=90)
                    thumbnails.append(im.resize((270, 480)))
                process.stdin.write(im.tobytes())
            cursor += duration
            frame_cursor = end_frame
            print(f"Rendered {i+1}/{len(story)}: {scene['id']}", flush=True)
    finally:
        process.stdin.close()
        result = process.wait()
    if result:
        raise RuntimeError(f"ffmpeg exited {result}")
    (OUT / "subtitles.vi.srt").write_text("\n".join(srt), encoding="utf-8")
    contact = Image.new("RGB", (270 * 5, 480 * 2), BG)
    for i, thumb in enumerate(thumbnails):
        contact.paste(thumb, ((i % 5) * 270, (i // 5) * 480))
    contact.save(OUT / "storyboard.jpg", quality=93)
    (OUT / "production.json").write_text(json.dumps({"video": output.name, "resolution": [W, H], "fps": FPS, "duration_seconds": cursor, "voice": voice["voice"], "poc_run": evidence["run_id"], "checks_passed": len(evidence["checks"]), "caption_timing": "WAV-measured scene boundaries; word-count interpolation within each scene", "music": None, "listening_review": "Pending human review; generation and technical checks are automated."}, indent=2, ensure_ascii=False) + "\n")
    print(output, flush=True)


if __name__ == "__main__":
    main()
