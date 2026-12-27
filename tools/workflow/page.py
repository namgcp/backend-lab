"""Tạo trang HTML cho người dùng đọc và theo dõi, từ đúng dữ liệu của quy trình.

Một trang duy nhất chứa toàn bộ series theo thứ tự học. Trang nằm ở review/ (không đưa vào git).
Lệnh in các file đã đổi từ lần đăng trước; đăng xong chạy lại với --published để ghi nhớ.
"""
import hashlib
import json
import re
import shutil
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
    path = flow.SERIES / "content" / "reviews" / f"{n:02}.json"
    if not path.is_file():
        return ""
    data = json.loads(path.read_text())
    rounds = data["rounds"]
    first, last = rounds[0], rounds[-1]
    votes = list(first["votes"].values())
    win = max(sorted(set(votes)), key=votes.count)
    bars = "".join(f'<tr><th scope="row">{name}</th><td>{num(first["scores"][win][k])}</td><td class="bar"><i style="width:{last["scores"][k]*10}%">{num(last["scores"][k])}</i></td></tr>' for k, name in PEOPLE.items())
    fixed = "".join(f"<li>{e(x)}</li>" for r in rounds[:-1] for x in r["must_fix"])
    weak = "".join(f"<li>{e(x)}</li>" for x in last.get("open_suggestions", []))
    drafts = "".join(f'<details><summary>Bản {k}: {e(v)} <span>{votes.count(k)}/{len(votes)} phiếu</span></summary><div class="draft">{draft((path.with_suffix("") / f"{k}.md").read_text())}</div></details>' for k, v in first["candidates"].items() if (path.with_suffix("") / f"{k}.md").is_file())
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
        return f"Video tập {n:02} chờ bạn duyệt", f"Bản {ep['video_version']}. Nghe hết một lượt, rồi nhắn “duyệt video” hoặc góp ý trong chat với Claude."
    if s == "ask":
        return f"Nội dung tập {n:02} chờ bạn duyệt", f"Bản {ep['content_version']}. Đọc các cảnh bên dưới, rồi nhắn “duyệt nội dung” hoặc góp ý theo số cảnh trong chat với Claude."
    return f"Đang làm tập {n:02}", "Chưa có gì cần bạn duyệt lúc này."


def digests():
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.iterdir())}


def main():
    if "--published" in sys.argv:
        PUBLISHED.parent.mkdir(exist_ok=True)
        PUBLISHED.write_text(json.dumps(digests()))
        return
    plan = flow.load()
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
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
    page = Path(__file__).with_name("page.html").read_text()
    links = "".join(f'<a href="#chang-{c["number"]}">Chặng {c["number"]}</a>' for c in plan["chapters"])
    link = f'<a href="#tap-{active["number"]:02}">Tới tập {active["number"]:02}</a>' if active else ""
    for key, value in {"TITLE": e(title), "SUB": e(sub), "FACTS": "".join(f"<div><dd>{a}</dd><dt>{b}</dt></div>" for a, b in facts), "TIME": datetime.now().strftime("%H:%M ngày %d/%m/%Y"),
                       "LINK": link, "LINKS": links, "ROAD": road}.items():
        page = page.replace("{{" + key + "}}", value)
    (OUT / "index.html").write_text(page)
    old = json.loads(PUBLISHED.read_text()) if PUBLISHED.is_file() else {}
    new = digests()
    print(json.dumps({"files": [{"as": k, "path": str(OUT / k)} for k, v in new.items() if old.get(k) != v], "remove": sorted(old.keys() - new.keys())}, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
