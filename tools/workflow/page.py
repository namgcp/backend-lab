"""Tạo trang HTML cho người dùng đọc và theo dõi, từ đúng dữ liệu của quy trình.

Trang nằm ở review/ (không đưa vào git). File .md chỉ dành cho AI; người dùng đọc trang này.
"""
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
        html.append(f'<article class="scene">{image}<div><h3>Cảnh {i}. {e(" ".join(scene["title"]))}</h3><p class="kind">{TYPES[scene["type"]]}</p><ol>{"".join(lines)}</ol></div></article>')
    return "".join(html)


def draft(text):
    out = []
    for line in text.splitlines():
        if m := re.match(r"\d+\. \[(.+?)\] Tiêu đề: (.+)", line):
            out.append(f"<h4>{e(m[2].replace(' / ', ' '))}</h4>")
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
    bars = "".join(f'<tr><th scope="row">{name}</th><td>{num(first["scores"][win][k])}</td><td class="bar"><i style="width:{last["scores"][k]*10}%"></i><b>{num(last["scores"][k])}</b></td></tr>' for k, name in PEOPLE.items())
    fixed = "".join(f"<li>{e(x)}</li>" for r in rounds[:-1] for x in r["must_fix"])
    weak = "".join(f"<li>{e(x)}</li>" for x in last.get("open_suggestions", []))
    drafts = "".join(f'<details><summary>Bản {k}: {e(v)} <span>{votes.count(k)}/{len(votes)} phiếu</span></summary><div class="draft">{draft((path.with_suffix("") / f"{k}.md").read_text())}</div></details>' for k, v in first["candidates"].items() if (path.with_suffix("") / f"{k}.md").is_file())
    return f'''<section class="band tint"><h2>Bản {win} được chọn với {votes.count(win)}/{len(votes)} phiếu</h2>
<div class="cols"><div><table><thead><tr><th>Góc nhìn</th><th>Bản đầu</th><th>Bản gửi bạn</th></tr></thead><tbody>{bars}</tbody></table>
<p class="note">Thang 10, sau {len(rounds)} vòng chấm. Người chấm là agent, không phải khán giả thật.</p></div>
<div><h3>Đã sửa theo góp ý</h3><ul>{fixed}</ul>{f"<h3>Còn lưu ý</h3><ul>{weak}</ul>" if weak else ""}</div></div>
<h3>Ba bản ban đầu</h3>{drafts}</section>'''


def episode_block(plan, ep, active):
    n = ep["number"]
    folder = flow.video_dir(n)
    story = json.loads((folder / "story.json").read_text())
    md = flow.content_file(n).read_text()
    s = state(plan, ep)
    video = ""
    if ep["video_status"] == "published":
        video = f'<p><a href="{e(ep["youtube"]["url"])}">Xem trên YouTube</a></p>'
    elif ep.get("video_sha") and flow.video_file(n).is_file():
        shutil.copy(flow.video_file(n), OUT / f"{n:02}.mp4")
        video = f'<video controls playsinline preload="metadata" poster="{n:02}-01-01.jpg" src="{n:02}.mp4" width="1080" height="1920"></video>'
    approval = ep.get("video_approval") or ep.get("content_approval")
    said = f'<p class="note">Bạn đã duyệt {"video" if ep.get("video_approval") else "nội dung"} ngày {when(approval["at"])}: “{e(approval["user_statement"])}”</p>' if approval else ""
    notes = [h for h in ep.get("history", []) if h.get("note")]
    asked = "<h3>Góp ý của bạn</h3><ul>" + "".join(f"<li>{e(h['note'])} <small>{when(h['at'])}</small></li>" for h in notes) + "</ul>" if notes else ""
    if active:
        limits = "".join(f"<li>{e(x)}</li>" for x in bullets(md, "Giới hạn của kết luận"))
        goals = "".join(f"<li>{e(x)}</li>" for x in bullets(md, "Mục tiêu"))
        return f'''<section class="band" id="duyet"><h2>Tập {n:02}. {e(story["title"])}</h2>{said}{asked}{video}
<p class="note">Chạm vào từng câu để xem khung hình của câu đó.{"" if video else " Đây là hình thử, chưa có giọng đọc."}</p>
<div class="scenes">{scenes(n, story, folder)}</div></section>
{review(n)}
<section class="band"><div class="cols"><div><h2>Tập này dạy gì</h2><ul>{goals}</ul></div><div><h2>Giới hạn đã ghi rõ</h2><ul>{limits}</ul></div></div></section>'''
    return f'''<article class="past"><div>{video}</div><div><h3>Tập {n:02}. {e(story["title"])}</h3><p><span class="chip {s}">{STATES[s]}</span></p>{said}{asked}
<details><summary>Đọc kịch bản</summary><div class="scenes">{scenes(n, story, folder)}</div></details></div></article>'''


def headline(plan, ep):
    if not ep:
        return "Chưa có việc nào chờ bạn", ""
    n, s = ep["number"], state(plan, ep)
    if ep["video_status"] == "awaiting_approval":
        return f"Video tập {n:02} chờ bạn duyệt", f"Bản {ep['video_version']}. Nghe hết một lượt, rồi nhắn “duyệt video” hoặc góp ý trong chat với Claude."
    if s == "ask":
        return f"Nội dung tập {n:02} chờ bạn duyệt", f"Bản {ep['content_version']}. Đọc các cảnh bên dưới, rồi nhắn “duyệt nội dung” hoặc góp ý theo số cảnh trong chat với Claude."
    return f"Đang làm tập {n:02}", "Chưa có gì cần bạn duyệt lúc này."


def main():
    plan = flow.load()
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    eps = plan["episodes"]
    made = [ep for ep in eps if list((flow.SERIES / "videos").glob(f"{ep['number']:02}-*/story.json")) and list((flow.SERIES / "content").glob(f"{ep['number']:02}-*.md"))]
    active = next((ep for ep in made if state(plan, ep) in ("ask", "work")), None)
    title, sub = headline(plan, active)
    count = {k: sum(state(plan, ep) == k for ep in eps) for k in STATES}
    facts = [(count["done"], "đã đăng YouTube"), (count["ready"], "đã duyệt, chờ đăng"), (count["ask"], "chờ bạn duyệt"), (len(eps), "tập cả series")]
    past = "".join(episode_block(plan, ep, False) for ep in reversed(made) if ep is not active)
    road = "".join(f'<section><h3>Chặng {c["number"]}. {e(c["title"])}</h3><ol>' + "".join(f'<li><span>{ep["number"]:02}. {e(ep["title"])}</span> <span class="chip {state(plan, ep)}">{STATES[state(plan, ep)]}</span></li>' for ep in eps if ep["chapter"] == c["number"]) + "</ol></section>" for c in plan["chapters"])
    page = Path(__file__).with_name("page.html").read_text()
    for key, value in {"TITLE": e(title), "SUB": e(sub), "FACTS": "".join(f"<div><dd>{a}</dd><dt>{b}</dt></div>" for a, b in facts), "TIME": datetime.now().strftime("%H:%M ngày %d/%m/%Y"),
                       "LINK": '<a href="#duyet">Xem bản chờ duyệt</a>' if active else "", "ACTIVE": episode_block(plan, active, True) if active else "", "PAST": past, "ROAD": road}.items():
        page = page.replace("{{" + key + "}}", value)
    (OUT / "index.html").write_text(page)
    print(json.dumps([{"as": p.name, "path": str(p)} for p in sorted(OUT.iterdir())], ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
