"""Tạo trang HTML cho người dùng đọc và theo dõi, từ đúng dữ liệu của quy trình.

Một trang duy nhất chứa toàn bộ series theo thứ tự học. Trang nằm ở review/ (không đưa vào git).
Lệnh in các file đã đổi từ lần đăng trước; đăng xong chạy lại với --published để ghi nhớ.
"""
import base64
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from html import escape as e
from pathlib import Path

from PIL import Image

import flow

OUT = flow.REPO / "review"
PUBLISHED = flow.REPO / ".cache" / "page-published.json"
PEOPLE = {"nguoi_moi": "Người mới học", "ky_su": "Kỹ sư Kafka", "nguoi_luot": "Người lướt Shorts", "bien_tap": "Biên tập lời đọc"}
TYPES = {"flow": "Sơ đồ", "direct_error": "Sơ đồ", "log": "Log chạy thật", "code": "Mã nguồn", "recap": "Ghi nhớ", "question": "Câu hỏi"}
STATES = {"next": "Chưa làm", "outline": "Mới duyệt khung", "ask": "Chờ bạn duyệt", "work": "Đang làm", "ready": "Chờ đăng", "done": "Đã đăng"}


def state(plan, ep):
    c, v = ep["content_status"], ep["video_status"]
    if v == "published":
        return "done"
    if v == "approved":
        return "ready"
    if "awaiting_approval" in (c, v):
        return "ask"
    if c != "not_started":
        return "work"
    return "outline" if flow.outlined_only(plan, ep["number"]) else "next"


def num(x):
    return f"{x:g}".replace(".", ",")


def when(iso):
    return datetime.fromisoformat(iso).strftime("%d/%m/%Y lúc %H:%M")


def rows(path):
    """Các dòng bảng bắt đầu bằng số tập hoặc số chặng."""
    found = {}
    for line in path.read_text().splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if m := re.match(r"(\d+)\b", cells[0]):
            found[cells[0] if len(cells[0]) == 2 else f"chặng {m[1]}"] = cells
    return found


def bullets(md, heading):
    part = re.search(rf"^## {heading}\n(.*?)(?=^## |\Z)", md, re.M | re.S)
    return [x.replace("**", "").replace("`", "") for x in re.findall(r"^- (.+)$", part[1], re.M)] if part else []


def scenes(n, story, folder):
    """Mỗi cảnh: hình bên trái, từng câu bên phải; chạm vào câu để xem đúng khung của câu đó."""
    frames = next((p for p in (folder / "artifacts/preview/frames", folder / "artifacts/frames") if p.is_dir()), None)
    html = []
    for i, scene in enumerate(story["scenes"], 1):
        lines, first = [], None
        for j, beat in enumerate(scene["beats"], 1):
            source = frames and frames / f"{i:02}-{scene['id']}-{j:02}.png"
            name = ""
            if source and source.is_file():
                name = f"{n:02}-{i:02}-{j:02}.jpg"
                Image.open(source).convert("RGB").crop((0, 0, 1080, 1720)).resize((540, 860)).save(OUT / name, quality=82)
                first = first or name
            words = e(beat.get("subtitle", beat["text"]))
            lines.append(f'<li><button type="button" data-img="{name}" aria-pressed="{str(j == 1).lower()}">{words}</button></li>' if name else f"<li><p>{words}</p></li>")
        image = f'<img src="{first}" width="540" height="860" loading="lazy" alt="Khung hình cảnh {i}">' if first else ""
        html.append(f'<article class="scene">{image}<div><h5>Cảnh {i}. {e(" ".join(scene["title"]))}</h5><p class="kind">{TYPES[scene["type"]]}</p><ol>{"".join(lines)}</ol></div></article>')
    return "".join(html)


def draft(text):
    out = []
    for line in text.splitlines():
        if m := re.match(r"\d+\. \[(.+?)\] Tiêu đề: (.+)", line):
            out.append(f"<h5>{e(m[2].replace(' / ', ' '))}</h5>")
        elif m := re.match(r"\s+- (.+)", line):
            out.append(f"<p>{e(m[1])}</p>")
    return "".join(out)


def review(n):
    path = flow.production_root() / "content" / "reviews" / f"{n:02}.json"
    if not path.is_file():
        return ""
    data = json.loads(path.read_text())
    rounds = data["rounds"]
    first, last = rounds[0], rounds[-1]
    votes = list(first["votes"].values())
    win = max(sorted(set(votes)), key=votes.count)
    people = PEOPLE | ({"nguoi_luot": "Người học video dài"} if data.get("format") == "longform-16:9" else {})
    bars = "".join(f'<tr><th scope="row">{name}</th><td>{num(first["scores"][win][k])}</td><td class="bar"><i style="width:{last["scores"][k]*10}%">{num(last["scores"][k])}</i></td></tr>' for k, name in people.items())
    fixed = "".join(f"<li>{e(x)}</li>" for r in rounds[:-1] for x in r["must_fix"])
    weak = "".join(f"<li>{e(x)}</li>" for x in last.get("open_suggestions", []))
    candidate_folder = path.parent / data.get("candidate_folder", path.stem)
    drafts = "".join(f'<details><summary>Bản {k}: {e(v)} <span>{votes.count(k)}/{len(votes)} phiếu</span></summary><div class="draft">{draft((candidate_folder / f"{k}.md").read_text())}</div></details>' for k, v in first["candidates"].items() if (candidate_folder / f"{k}.md").is_file())
    return f'''<section><h4>Chấm điểm: bản {win} được chọn với {votes.count(win)}/{len(votes)} phiếu</h4>
<div class="cols"><div><table><thead><tr><th>Góc nhìn</th><th>Bản đầu</th><th>Bản gửi bạn</th></tr></thead><tbody>{bars}</tbody></table>
<p class="note">Thang 10, sau {len(rounds)} vòng chấm. Người chấm là agent, không phải khán giả thật.</p></div>
<div><h5>Đã sửa sau khi chấm</h5><ul>{fixed}</ul>{f"<h5>Còn lưu ý</h5><ul>{weak}</ul>" if weak else ""}</div></div>
<h5>Các bản ban đầu</h5>{drafts}</section>'''


def episode(plan, ep, need, poc, active):
    n, s = ep["number"], state(plan, ep)
    plan_facts = [("Cần biết trước", re.sub(r"^(\d)", r"Tập \1", need[3])), ("Kiểu thí nghiệm", f"{poc[2]}, bối cảnh {poc[3][0].lower() + poc[3][1:]}"), ("Thí nghiệm lên video", poc[4]), ("Người xem thử thêm", poc[5]), ("Hình ảnh", poc[6])]
    facts = "".join(f"<div><dt>{a}</dt><dd>{e(b)}</dd></div>" for a, b in plan_facts)
    body = f'<section><h4>Kế hoạch</h4><dl class="plan">{facts}</dl></section>'
    if list((flow.SERIES / "videos").glob(f"{n:02}-*/story.json")) and list((flow.SERIES / "content").glob(f"{n:02}-*.md")):
        body = made(plan, ep, n, active) + body
    after = f'<p><a href="#tap-{n+1:02}">Tiếp: tập {n+1:02}</a></p>' if n < len(plan["episodes"]) else ""
    return f'''<details class="ep" id="tap-{n:02}"{" open" if active else ""}><summary><b>{n:02}</b><span>{e(ep["title"])}</span><i class="chip {s}">{STATES[s]}</i></summary><div class="body">{body}{after}</div></details>'''


def made(plan, ep, n, active):
    folder = flow.video_dir(n)
    story = json.loads((folder / "story.json").read_text())
    md = flow.content_file(n).read_text()
    video = ""
    link = f'<p><a href="{e(ep["youtube"]["url"])}">Xem trên YouTube</a>{"" if ep["video_status"] == "published" else " (riêng tư, chỉ bạn xem được)"}</p>' if ep.get("youtube", {}).get("url") else ""
    source = json.loads((flow.REPO / "tools" / "youtube" / "channel.json").read_text())["source_url"]
    if link and source:
        lab = json.loads((folder / "youtube.json").read_text())["lab"]
        link += f'<p><a href="{e(source)}/tree/kafka-{n:02}/series/kafka/{e(lab)}">Code của tập trên GitHub</a></p>'
    if ep["video_status"] == "published":
        video = link
    elif ep.get("video_sha") and flow.video_file(n).is_file():
        shutil.copy(flow.video_file(n), OUT / f"{n:02}.mp4")
        video = f'<video controls playsinline preload="none" poster="{n:02}-01-01.jpg" src="{n:02}.mp4" width="1080" height="1920"></video>' + link
    approval = ep.get("video_approval") or ep.get("content_approval")
    said = f'<p class="note">Bạn đã duyệt {"video" if ep.get("video_approval") else "nội dung"} ngày {when(approval["at"])}: “{e(approval["user_statement"])}”</p>' if approval else ""
    notes = [h for h in ep.get("history", []) if h.get("note")]
    asked = "<h4>Góp ý của bạn</h4><ul>" + "".join(f"<li>{e(h['note'])} <small>{when(h['at'])}</small></li>" for h in notes) + "</ul>" if notes else ""
    lists = "".join(f"<div><h4>{title}</h4><ul>{''.join(f'<li>{e(x)}</li>' for x in items)}</ul></div>" for title, items in (("Tập này dạy gì", bullets(md, "Mục tiêu")), ("Giới hạn đã ghi rõ", bullets(md, "Giới hạn của kết luận"))) if items)
    video = f"<section><h4>Video</h4>{video}</section>" if video else ""
    return f'''<h3>{e(story["title"])}</h3>{said}{asked}<div class="cols">{lists}</div>{video}
<section><h4>Kịch bản từng cảnh</h4><p class="note">Chạm vào từng câu để xem khung hình của câu đó.{"" if video else " Đây là hình thử, chưa có giọng đọc."}</p>
<div class="scenes">{scenes(n, story, folder)}</div></section>{review(n)}'''


def headline(plan, ep):
    if not ep:
        return "Chưa có việc nào chờ bạn", ""
    n, s = ep["number"], state(plan, ep)
    if ep["video_status"] == "awaiting_approval":
        return f"Video tập {n:02} chờ bạn duyệt", f"Bản {ep['video_version']}. Nghe hết một lượt, rồi nhắn “duyệt video” hoặc góp ý trong chat."
    if s == "ask":
        return f"Nội dung tập {n:02} chờ bạn duyệt", f"Bản {ep['content_version']}. Đọc các cảnh bên dưới, rồi nhắn “duyệt nội dung” hoặc góp ý theo số cảnh trong chat."
    return f"Đang làm tập {n:02}", "Chưa có gì cần bạn duyệt lúc này."


def digests():
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.iterdir())}


def paragraphs(beats):
    """Gom các câu thành đoạn vừa mắt đọc; không đổi chữ nào."""
    groups, words = [[]], 0
    for beat in beats:
        if words > 45:
            groups.append([])
            words = 0
        groups[-1].append(beat["text"])
        words += len(beat["text"].split())
    return "".join(f"<p>{e(' '.join(g))}</p>" for g in groups)


def has_current_video(ep):
    """Video dựng từ kịch bản cũ không hiện khi đang duyệt kịch bản mới."""
    return bool(ep.get("video_sha")) and ep.get("video_status") != "awaiting_content_approval"


def light(movie, limit=32_000_000):
    """Trang chỉ nhận tệp dưới 32 MiB: video nặng hơn thì trang dùng bản nén nhẹ, bản gốc giữ nguyên."""
    if movie.stat().st_size < limit:
        return movie
    copy = movie.with_name("page.mp4")
    if not copy.is_file() or copy.stat().st_mtime < movie.stat().st_mtime:
        sys.path.insert(0, str(flow.REPO / "tools/longform"))
        import produce
        for crf in ("24", "26", "28"):  # Nén vừa đủ nhẹ, không nén quá tay.
            subprocess.run([produce.FF, "-v", "error", "-y", "-i", str(movie), "-c:v", "libx264", "-preset", "fast", "-crf", crf,
                            "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(copy)], check=True)
            if copy.stat().st_size < limit:
                break
    if copy.stat().st_size >= limit:
        raise ValueError(f"{copy} vẫn nặng quá mức trang cho phép")
    return copy


def draft_video(folder):
    """Video nháp dựng thẳng bằng make.py, đúng kịch bản đang có; chưa qua cửa duyệt nào."""
    out, files = folder / "artifacts", [folder / "story.json", folder / "evidence.json"]
    if not all(p.is_file() for p in (out / "video.mp4", out / "validation.json", out / "timeline.json", *files)):
        return False
    checked = json.loads((out / "validation.json").read_text())
    return checked.get("passed") and checked.get("story_evidence_sha256") == hashlib.sha256(b"".join(p.read_bytes() for p in files)).hexdigest()


def longform_content(n):
    found = list((flow.production_root() / "videos").glob(f"{n:02}-*/story.json"))
    if not found:
        return ""
    story_path = found[0]
    story = json.loads(story_path.read_text())
    minimal_view = story.get("visual_style") in ("motion-v3", "diner-v1")
    artifacts = story_path.parent / "artifacts"
    plan = flow.load()
    episode = plan['episodes'][n-1]
    movie = ""
    official = has_current_video(episode) and (artifacts/'video.mp4').is_file()
    if official or draft_video(story_path.parent):
        movie_name = f'long-{n:02}.mp4'
        shutil.copy(light(artifacts/'video.mp4'), OUT/movie_name)
        shutil.copy(artifacts/'subtitles.vi.srt', OUT/f'long-{n:02}.vi.srt')
        validation = json.loads((artifacts/'validation.json').read_text())
        duration = round(validation['duration'])
        actual = json.loads((artifacts/'timeline.json').read_text())
        chapter_links = ''.join(f'<li><a href="#video-{n:02}" onclick="var v=document.getElementById(\'longform-video-{n}\');v.currentTime={s["start"]:.3f};v.play();return false">{int(s["start"])//60:02}:{int(s["start"])%60:02} · {e(s["visual"]["short_title"])}</a></li>' for s in actual['scenes'])
        warnings = ''.join(f'<li>{int(c["at"])//60:02}:{int(c["at"])%60:02} · {e(c["text"])}</li>' for c in validation.get('listen_again', []))
        warning_html = f'<details><summary>Cần nghe kỹ {len(validation["listen_again"])} câu máy nhận dạng chưa rõ</summary><ul>{warnings}</ul></details>' if warnings else ''
        online = episode.get('youtube', {}) if official else {}
        if online.get('url'):
            hidden = '' if online.get('privacy') == 'public' else ' (riêng tư, chỉ bạn xem được)'
            note = f'<a href="{e(online["url"])}">Xem trên YouTube</a>{hidden}. Góp ý theo mốc phút:giây.'
        elif not official:
            note = 'Video nháp, làm trước khi bạn duyệt nội dung. Góp ý được cả lời lẫn hình, theo mốc phút:giây.'
        elif episode.get('video_status') == 'approved':
            note = 'Đã duyệt, chờ đăng YouTube.'
        else:
            note = 'Xem thử nhịp kể, chuyển động và giọng đọc; góp ý theo mốc phút:giây. Video đang chờ bạn duyệt.'
        movie = f'''<section id="video-{n:02}"><h3>Bài {n:02} · {'Video bản ' + str(episode['video_version']) if official else 'Video nháp'}</h3>
<video id="longform-video-{n}" controls playsinline preload="{'metadata' if n <= 2 else 'none'}" {f'poster="long-{n:02}-01.jpg" ' if n <= 2 else ''}src="{movie_name}" width="1920" height="1080" style="display:block;width:100%;max-width:100%;height:auto;aspect-ratio:16/9;background:#06161f"></video>
<p>{duration//60:02}:{duration%60:02} · 1920 × 1080 · Giọng Hải Đăng</p>
<p><a href="{movie_name}" download>Tải MP4</a> · <a href="long-{n:02}.vi.srt" download>Phụ đề rời (tùy chọn)</a></p>
<p>{note}</p><details><summary>Chuyển tới từng phần</summary><ol>{chapter_links}</ol></details>{warning_html}</section>'''
    sections = []
    for i, scene in enumerate(story["scenes"], 1):
        source = story_path.parent / "artifacts" / "preview" / f"{i:02}-{scene['id']}.png"
        picture = ""
        if source.is_file():
            name = f"long-{n:02}-{i:02}.jpg"
            small = Image.open(source).convert("RGB").resize((960, 540))
            if n > 2:  # Nhiều bài nháp cùng lúc: nhúng ảnh vào trang thay vì mỗi bài 64 tệp rời.
                data = io.BytesIO()
                small.save(data, "JPEG", quality=78, optimize=True)
                name = "data:image/jpeg;base64," + base64.b64encode(data.getvalue()).decode()
            else:
                small.save(OUT / name, quality=85)
            picture = f'<img src="{name}" width="960" height="540" loading="lazy" alt="Khung hình thử cảnh {i}" style="width:100%;height:auto;border-radius:10px">'
        phases = []
        for phase in range(1,4):
            phase_source = source.with_name(f"{i:02}-{scene['id']}-phase-{phase}.png")
            if n <= 2 and phase_source.is_file():
                phase_name = f"long-{n:02}-{i:02}-phase-{phase}.jpg"
                Image.open(phase_source).convert("RGB").resize((640,360)).save(OUT/phase_name,quality=85)
                phases.append(f'<figure style="margin:0"><img src="{phase_name}" width="640" height="360" loading="lazy" alt="Nhịp hình {phase} của cảnh {i}" style="width:100%;height:auto;border-radius:8px"><figcaption>Nhịp {phase}</figcaption></figure>')
        phase_html = f'<details><summary>Xem diễn biến hình</summary><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:14px">{"".join(phases)}</div></details>' if phases else ""
        beats = "".join(f'<p>{e(b["text"])}</p>' for b in scene["beats"])
        commands = "\n".join(scene.get("commands", []))
        command_html = f'<p><strong>Lệnh thực hiện:</strong></p><pre style="white-space:pre-wrap">{e(commands)}</pre>' if commands else ""
        if story.get("visual_style") == "diner-v1":
            sections.append(f'<article><h4>{i:02} · {e(scene["visual"]["short_title"])}</h4>{picture}{phase_html}{paragraphs(scene["beats"])}</article>')
        elif minimal_view:
            sections.append(f'<article><h4>{i:02} · {e(scene["visual"]["short_title"])}</h4>{picture}{phase_html}<details><summary>Lời đọc</summary>{beats}</details><details><summary>Ghi chú hình</summary><p>{e(scene.get("direction", ""))}</p></details></article>')
        else:
            sections.append(f'<details><summary>Cảnh {i}. {e(" ".join(scene["title"]))} · dự kiến {scene["duration"]} giây</summary>{picture}{phase_html}{command_html}<p class="note">Hình thử, chưa có giọng đọc. {e(scene.get("direction", ""))}</p>{beats}</details>')
    evidence = story_path.parent / "evidence.json"
    proof = ""
    if evidence.is_file():
        data = json.loads(evidence.read_text())
        rows_ = "".join(f'<tr><td>{e(x["event"])}</td><td>{e(x["orderId"])}</td><td>{e(str(x.get("value", "")))}</td></tr>' for x in data["observations"])
        proof = f'<section><details><summary>Bằng chứng đi kèm — không phải toàn bộ nội dung hiện trong video</summary><p>Mã lần chạy: {e(data["run"])}. Các dòng dưới trích từ lần chạy thật; chỉ mang giá trị trong điều kiện lab.</p><table><thead><tr><th>Sự kiện</th><th>Mã đơn</th><th>Kết quả</th></tr></thead><tbody>{rows_}</tbody></table></details></section>'
    chapters = []
    cursor = 0
    for i, scene in enumerate(story["scenes"], 1):
        end = cursor + scene["duration"]
        chapters.append(f'<li>{cursor//60:02}:{cursor%60:02}–{end//60:02}:{end%60:02} · Cảnh {i}: {e(" ".join(scene["title"]))}</li>')
        cursor = end
    if minimal_view:
        gallery = f'<section><div class="visual-gallery">{"".join(sections)}</div><details><summary>Thời lượng dự kiến</summary><ol>{"".join(chapters)}</ol></details></section>'
        if movie:
            gallery = f'<details><summary>Hình và lời từng cảnh</summary>{gallery}</details>'
        return f'{movie}{gallery}{proof}<details><summary>Kết quả chấm</summary>{review(n)}</details>'
    return f'<section><h4>Kịch bản chi tiết · {len(story["scenes"])} cảnh</h4><p class="note">Mốc thời gian là dự kiến; chưa tạo giọng hoặc dựng video. Mở từng cảnh để đọc lời và xem hình thử.</p><details><summary>Mục lục và thời lượng từng cảnh</summary><ol>{"".join(chapters)}</ol></details>{"".join(sections)}</section>{proof}{review(n)}'


def longform_values(plan, proposal):
    fmt, eps = proposal["format"], proposal["episodes"]
    one = proposal["episode_one"]
    approved = plan.get("production_root") == "longform"
    active = next((ep for ep in plan["episodes"] if ep.get("video_status") not in ("approved", "published")), None) if approved else None
    active_story = None
    if active:
        stories = list((flow.production_root()/"videos").glob(f'{active["number"]:02}-*/story.json'))
        if stories:
            active_story = json.loads(stories[0].read_text())
    focus = bool(active_story and active_story.get("visual_style") in ("motion-v3", "diner-v1"))
    clock = lambda seconds: f"{seconds // 60:02}:{seconds % 60:02}"
    timeline = "".join(f'<tr><th scope="row">{clock(s["start"])}–{clock(s["end"])}</th><td><strong>{e(s["title"])}</strong><p>{e(s["content"])}</p><p class="note">Hình: {e(s["visual"])}</p></td></tr>' for s in one["sections"])
    principles = "".join(f"<li>{e(x)}</li>" for x in proposal["principles"] if not (approved and ("đang chờ bạn duyệt" in x or "Đây là lộ trình và đề cương mới" in x)))
    policy_path = flow.SERIES / "PRESENTATION-POLICY.json"
    if policy_path.is_file():
        policy = json.loads(policy_path.read_text())
        principles = "".join(f"<li>{e(x)}</li>" for x in policy["principles"])
    stack = proposal.get("stack", {})
    stack_fields = [("Ngôn ngữ", "language"), ("Framework", "framework"), ("Kafka", "kafka_library"), ("Build và test", "build"), ("Gửi dữ liệu", "producer"), ("Nhận dữ liệu", "consumer"), ("Cấu hình", "configuration"), ("Database", "database")]
    stack_facts = "".join(f'<div><dt>{label}</dt><dd>{e(stack[key])}</dd></div>' for label, key in stack_fields if key in stack)
    stack_html = f'<section class="band tint" id="source"><h2>Source code dùng Java và Spring</h2><p class="lead">{e(stack.get("scope", ""))}</p><dl class="plan">{stack_facts}</dl><p class="note">{e(stack.get("version_policy", ""))}</p></section>' if stack else ""
    outline = f'<section class="band tint" id="bai-dau"><h2>Bài 01: {e(one["title"])}</h2><p class="lead">{e(one["status"])}. Các mốc là thời lượng dự kiến, chưa phải log hay kết quả đã chạy.</p><p><strong>Chuẩn bị:</strong> {e(one["requirements"])}</p><table class="timeline"><thead><tr><th>Thời gian</th><th>Nội dung và hình ảnh</th></tr></thead><tbody>{timeline}</tbody></table></section>'
    if approved:
        outline = f'<section class="band tint" id="bai-dau"><h2>Bài 01: {e(one["title"])}</h2><p class="lead">Lộ trình đã duyệt. Kịch bản chi tiết, hình thử và bằng chứng của bài nằm cùng mục bên dưới; nội dung và video từng bài được duyệt riêng.</p><p><a href="#tap-01">Tới nội dung chi tiết bài 01</a></p></section>'
    road = f'<section class="band" id="dinh-dang"><h2>Cách làm video dài</h2><ul>{principles}</ul></section>{stack_html}{outline}'
    for chapter in proposal["chapters"]:
        road += f'<section class="band" id="chang-{chapter["number"]}"><h2>Chặng {chapter["number"]}. {e(chapter["title"])}</h2>'
        for ep in eps:
            if ep["chapter"] != chapter["number"]:
                continue
            old = ", ".join(f"{n:02}" for n in ep["legacy_episodes"])
            pre = ", ".join(f"bài {n:02}" for n in ep["prerequisites"]) or "Chưa cần biết Kafka"
            current = plan["episodes"][ep["number"] - 1] if approved else None
            label = STATES[state(plan, current)] if current else "Đề xuất"
            content = longform_content(ep["number"]) if approved and current.get("content_status") != "changes_requested" and not focus else ""
            if approved and current.get("content_status") == "changes_requested":
                content = '<section><h4>Đang sửa theo góp ý của bạn</h4><p>Bản trước đã được rút khỏi phần duyệt. Hướng mới tập trung chia sẻ và hướng dẫn bằng hình có diễn biến; source chỉ làm bằng chứng đi kèm. Bản mới sẽ hiện tại đây sau vòng chấm.</p></section>'
            item_id = f"plan-{ep['number']:02}" if focus and ep['number'] >= active['number'] else f"tap-{ep['number']:02}"
            road += f'''<details class="ep" id="{item_id}"{' open' if ep['number'] == 1 else ''}><summary><b>{ep['number']:02}</b><span>{e(ep['title'])}</span><i class="chip {'ask' if current and state(plan, current) == 'ask' else 'outline'}">{label}</i></summary><div class="body">{content}<dl class="plan">
<div><dt>Mục tiêu sau bài</dt><dd>{e(ep['objective'])}</dd></div><div><dt>Thí nghiệm dự kiến</dt><dd>{e(ep['experiment'])}</dd></div><div><dt>Giới hạn cần kiểm chứng</dt><dd>{e(ep['limit'])}</dd></div><div><dt>Cần biết</dt><dd>{e(pre)}</dd></div><div><dt>Gộp các chủ đề cũ</dt><dd>{old}</dd></div></dl></div></details>'''
        road += "</section>"
    archive = ""
    old_plan = json.loads((flow.REPO / plan["archived_plan"]).read_text()) if plan.get("archived_plan") else plan
    for ep in old_plan["episodes"]:
        n = ep["number"]
        if not ep.get("video_sha"):
            continue
        source = flow.only(flow.SERIES / "videos", f"{n:02}-*/story.json", "story.json").parent / "artifacts" / "video.mp4"
        if source.is_file():
            name = f"short-{n:02}.mp4"
            shutil.copy(source, OUT / name)
            archive += f'<details><summary>Bản ngắn cũ {n:02}: {e(ep["title"])}</summary><p>Tư liệu của định dạng cũ; lời duyệt cũ không áp dụng cho bài dài mới.</p><video controls playsinline preload="none" src="{name}" width="1080" height="1920"></video></details>'
    road += f'<section class="band tint" id="tu-lieu"><h2>Tư liệu đã giữ lại</h2><p>Các MP4, source, log và lịch sử duyệt cũ được giữ nguyên. Video tập 01 trên YouTube vẫn riêng tư.</p>{archive}</section>'
    references = "".join(f'<li><a href="{e(ref["url"], quote=True)}">{e(ref["title"])}</a></li>' for ref in proposal.get("references", []))
    if references:
        road += f'<section class="band"><h2>Tài liệu Spring để đối chiếu</h2><ul>{references}</ul><p class="note">Khi triển khai lab sẽ dùng tài liệu đúng phiên bản dependency đã ghim.</p></section>'
    lo, hi = fmt["range_seconds"]
    title, sub = headline(plan, active) if approved else (f"Lộ trình v{proposal['version']}: video khoảng 15 phút", "Làm lại từ bài 01; source Java và Spring theo yêu cầu của bạn. Đề xuất 24 bài thay cho 45 video ngắn đang chờ duyệt; chưa có kịch bản lời đọc hoặc video dài được duyệt.")
    if approved:
        sub += f' Lộ trình 24 bài Java/Spring đã được duyệt: “{plan["master_plan_approval"]["user_statement"]}”.'
    values = dict(TITLE=e(title), SUB=e(sub),
        FACTS=f'<div><dd>{len(eps)}</dd><dt>{"bài trong lộ trình đã duyệt" if approved else "bài đề xuất"}</dt></div><div><dd>{lo//60}–{hi//60}′</dd><dt>mỗi bài, mục tiêu 15′</dt></div><div><dd>16:9</dd><dt>khung hình</dt></div>',
        TIME=datetime.now().strftime("%H:%M ngày %d/%m/%Y"), LINK='<a href="#tap-01">Xem nội dung bài 01</a>' if approved else '<a href="#bai-dau">Xem cấu trúc bài 01</a>',
        LINKS='<a href="#dinh-dang">Cách làm</a><a href="#source">Java / Spring</a><a href="#bai-dau">Bài 01</a>' + "".join(f'<a href="#chang-{c["number"]}">Chặng {c["number"]}</a>' for c in proposal["chapters"]) + '<a href="#tu-lieu">Tư liệu cũ</a>',
        INTRO="Lộ trình mới gộp đủ 45 chủ đề cũ thành 24 bài thực hành, từ nền tảng đến vận hành. Mỗi bài khoảng 15 phút, có phần giải thích và thao tác để người xem tự làm theo. " + ("Lộ trình đã duyệt; nội dung chi tiết và video từng bài có cửa duyệt riêng." if approved else "Số bài, cách gộp và khung hình ngang là đề xuất để bạn duyệt."), ROAD=road)
    if focus:
        gallery = longform_content(active['number'])
        drafts = [ep for ep in plan["episodes"][active["number"]:] if ep["content_status"] != "changes_requested" and longform_content(ep["number"])]
        more = "".join(f'<details class="band" id="tap-{ep["number"]:02}"><summary>Bài {ep["number"]:02} · {e(eps[ep["number"] - 1]["title"])} · bản nháp chưa duyệt</summary>{longform_content(ep["number"])}</details>' for ep in drafts)
        menu = "".join(f'<a href="#tap-{ep["number"]:02}">Nháp bài {ep["number"]:02}</a>' for ep in drafts)
        values.update(TITLE=f"Kafka {active['number']:02} · Bản v{active['content_version']}",SUB="Lời đọc nằm ngay dưới từng hình. Chưa có giọng hoặc video.",PAGE_CLASS="review-focus",FACTS="",LINK=f'<a href="#tap-{active["number"]:02}">Đọc kịch bản</a>',LINKS=f'<a href="#tap-{active["number"]:02}">Kịch bản</a>{menu}<a href="#plan-all">Lộ trình</a>',ROAD=f'<section class="band" id="tap-{active["number"]:02}">{gallery}</section>{more}<details class="band" id="plan-all"><summary>Lộ trình và tài liệu</summary>{road}</details>')
        asking = state(plan, active) == "ask"
        if asking:
            values.update(TITLE=f"Kafka {active['number']:02} chờ bạn duyệt nội dung", SUB="Lời đọc nằm ngay dưới từng hình. Chưa có giọng hoặc video. Đọc xong nhắn “duyệt nội dung”, hoặc góp ý theo số cảnh.")
        if has_current_video(active):
            values.update(TITLE=f"Kafka {active['number']:02} · Video thử v{active['video_version']}", SUB="Xem video và góp ý theo mốc phút:giây. Chờ bạn duyệt video.", LINK=f'<a href="#video-{active["number"]:02}">Xem video</a>', LINKS=f'<a href="#video-{active["number"]:02}">Video bài {active["number"]:02}</a>{menu}<a href="#plan-all">Lộ trình</a>')
    waiting = next((ep for ep in plan["episodes"] if ep.get("video_status") == "approved" and ep.get("youtube", {}).get("url")), None) if approved else None
    if waiting:
        number, url = waiting["number"], e(waiting["youtube"]["url"])
        if focus and (asking or has_current_video(active)):  # Bài đang chờ duyệt đứng đầu trang; video đã tải lên chỉ còn một đường dẫn.
            values["LINK"] += f' · <a href="{url}">Video bài {number:02} (riêng tư)</a>'
            return values
        values.update(TITLE=f"Kafka {number:02} đã lên YouTube", SUB="Video đang riêng tư, chỉ bạn xem được. Xem hết rồi báo công khai, hoặc góp ý theo mốc phút:giây.", LINK=f'<a href="{url}">Xem trên YouTube</a>')
    return values


def write_page(values):
    page = Path(__file__).with_name("page.html").read_text()
    values.setdefault("PAGE_CLASS", "")
    for key, value in values.items():
        page = page.replace("{{" + key + "}}", value)
    (OUT / "index.html").write_text(page)
    old = json.loads(PUBLISHED.read_text()) if PUBLISHED.is_file() else {}
    new = digests()
    print(json.dumps({"files": [{"as": k, "path": str(OUT / k)} for k, v in new.items() if old.get(k) != v], "remove": sorted(old.keys() - new.keys())}, ensure_ascii=False))


def main():
    if "--published" in sys.argv:
        PUBLISHED.parent.mkdir(exist_ok=True)
        PUBLISHED.write_text(json.dumps(digests()))
        return
    plan = flow.load()
    proposal = flow.format_proposal(plan) if plan.get("format_change") or plan.get("approved_proposal") else None
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    if proposal:
        write_page(longform_values(plan, proposal))
        return
    eps, need, poc = plan["episodes"], rows(flow.SERIES / "ROADMAP.md"), rows(flow.SERIES / "POC-CATALOG.md")
    active = next((ep for ep in eps if state(plan, ep) in ("ask", "work")), None)
    title, sub = headline(plan, active)
    count = {k: sum(state(plan, ep) == k for ep in eps) for k in STATES}
    facts = [(count["done"], "đã đăng YouTube"), (count["ready"], "đã duyệt, chờ đăng"), (count["ask"], "chờ bạn duyệt"), (len(eps), "tập cả series")]
    road = ""
    for c in plan["chapters"]:
        k = c["number"]
        inside = [ep for ep in eps if ep["chapter"] == k]
        approved = "đã duyệt chi tiết" if not flow.outlined_only(plan, c["first_episode"]) else "mới duyệt khung"
        road += f'''<section class="band{" tint" if k % 2 == 0 else ""}" id="chang-{k}"><h2>Chặng {k}. {e(c["title"])}</h2><p class="lead">{e(need[f"chặng {k}"][2])}.</p><p class="note">Tập {c["first_episode"]:02} đến {c["last_episode"]:02}, {approved}.</p>''' + "".join(episode(plan, ep, need[f"{ep['number']:02}"], poc[f"{ep['number']:02}"], ep is active) for ep in inside) + "</section>"
    links = "".join(f'<a href="#chang-{c["number"]}">Chặng {c["number"]}</a>' for c in plan["chapters"])
    link = f'<a href="#tap-{active["number"]:02}">Tới tập {active["number"]:02}</a>' if active else ""
    write_page({"TITLE": e(title), "SUB": e(sub), "FACTS": "".join(f"<div><dd>{a}</dd><dt>{b}</dt></div>" for a, b in facts), "TIME": datetime.now().strftime("%H:%M ngày %d/%m/%Y"),
        "LINK": link, "LINKS": links, "ROAD": road, "INTRO": "45 video ngắn, mỗi video trả lời một câu hỏi về Kafka và có một thí nghiệm chạy thật. Người xem đi từ chỗ chưa biết gì tới lúc vận hành được hệ thống có Kafka."})


if __name__ == "__main__":
    sys.exit(main())
