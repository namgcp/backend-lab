"""Trạng thái từng tập và hai cửa duyệt. Trạng thái lưu trong series/kafka/MASTER-PLAN.json.

Các lệnh *-approve chỉ chạy khi người dùng thật sự nói duyệt; QUOTE là nguyên văn lời họ.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SERIES = REPO / "series" / "kafka"
PLAN = SERIES / "MASTER-PLAN.json"


class Refuse(Exception):
    pass


def need(ok, message):
    if not ok:
        raise Refuse(message)


def load():
    return json.loads(PLAN.read_text())


def save(plan):
    tmp = PLAN.with_suffix(".tmp")
    tmp.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n")
    os.replace(tmp, PLAN)


def episode(plan, n):
    need(1 <= n <= len(plan["episodes"]), f"Không có tập {n}")
    return plan["episodes"][n - 1]


def only(folder, pattern, what):
    found = sorted(folder.glob(pattern))
    need(len(found) == 1, f"Cần đúng một {what}, tìm thấy {len(found)}: {folder}/{pattern}")
    return found[0]


def production_root():
    path = SERIES / "MASTER-PLAN.json"
    folder = json.loads(path.read_text()).get("production_root", "") if path.is_file() else ""
    root = (SERIES / folder).resolve()
    need(root.is_relative_to(SERIES.resolve()), "Vùng sản xuất phải nằm trong series/kafka")
    return root


def content_file(n):
    return only(production_root() / "content", f"{n:02}-*.md", "file nội dung")


def video_dir(n):
    return only(production_root() / "videos", f"{n:02}-*/story.json", "story.json").parent


def script_sha(n):
    """Phần người dùng duyệt ở cửa nội dung: tiêu đề, loại cảnh, lời đọc, phụ đề.

    Nhãn, hình và tốc độ giọng không nằm trong mã này, nên sửa được ở vòng duyệt video.
    """
    s = json.loads((video_dir(n) / "story.json").read_text())
    script = [s["title"]] + [[c["type"], c["title"], [[b["text"], b.get("subtitle", b["text"])] for b in c["beats"]]] for c in s["scenes"]]
    if s.get("format") == "longform-16:9":
        script.append([s.get("visual_style"), s.get("presentation")])
        script.append([[c.get("commands", []), c["visual"], c.get("diagnostic_indices", [])] for c in s["scenes"]])
        evidence_path = video_dir(n) / "evidence.json"
        inputs = {"evidence.json": file_sha(evidence_path)}
        evidence = json.loads(evidence_path.read_text())
        if s.get("lab"):
            need(evidence.get("passed") and evidence.get("cleanup") == "make down completed", "Lab chưa đạt hoặc chưa dọn môi trường")
            for name, expected in evidence["source_sha256"].items():
                path = (video_dir(n) / s["lab"] / name).resolve()
                need(path.is_relative_to(REPO.resolve()), "Source bằng chứng nằm ngoài repo")
                actual = file_sha(path)
                need(actual == expected, f"Source đã đổi sau khi chạy lab: {name}; chạy lại trước khi gửi duyệt")
                inputs[str(path.relative_to(REPO.resolve()))] = actual
        for c in s["scenes"]:
            if c["visual"]["kind"] == "code":
                path = (video_dir(n) / c["visual"]["source"]).resolve()
                inputs[str(path.relative_to(REPO.resolve()))] = file_sha(path)
        script.append(inputs)
    return hashlib.sha256(json.dumps(script, ensure_ascii=False).encode()).hexdigest()


def video_file(n):
    return video_dir(n) / "artifacts" / "video.mp4"


def file_sha(path):
    need(path.is_file(), f"Chưa có {path.resolve().relative_to(REPO.resolve())}")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def outlined_only(plan, n):
    first, last = (plan.get("master_plan_approval") or {}).get("approved_episodes", [0, 0])
    return not first <= n <= last


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def current_format_only(plan):
    need(not plan.get("format_change"), "CHẶN: đang chuyển sang video khoảng 15 phút và làm lại từ tập 01; cần duyệt lộ trình mới trước khi làm tiếp")


def format_proposal(plan):
    change = plan.get("format_change") or plan["approved_proposal"]
    path = REPO / change["proposal_path"]
    need(file_sha(path) == change["proposal_sha"], "Đề xuất định dạng đã đổi; chạy format-propose lại để ghi nhận đúng bản")
    return json.loads(path.read_text())


def approve_format(plan, text):
    need(plan.get("format_change", {}).get("status") == "awaiting_plan_approval", "Không có lộ trình mới đang chờ duyệt")
    proposal = format_proposal(plan)
    change = plan["format_change"]
    archive = SERIES / "archive" / f"shorts-v{plan['version']}" / "plan.json"
    need(not archive.exists(), "Đã có lịch sử bản ngắn; không ghi đè")
    archive.parent.mkdir(parents=True, exist_ok=True)
    archive.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n")
    archive_name = str(archive.resolve().relative_to(REPO.resolve()))
    approved = dict(proposal_path=change["proposal_path"], proposal_sha=change["proposal_sha"])
    series_name = plan["series"]
    plan.clear()
    plan.update(series=series_name, version=proposal["version"], status="master_plan_approved", production_root="longform",
        format=proposal["format"], stack=proposal["stack"], chapters=proposal["chapters"], archived_plan=archive_name,
        approved_proposal=approved, master_plan_approval=dict(version=proposal["version"], at=now(), approved_episodes=[1, len(proposal["episodes"])],
        proposal_sha=approved["proposal_sha"], user_statement=text), episodes=[dict(ep, content_status="not_started", content_approval=None,
        video_status="awaiting_content_approval", video_approval=None, history=[]) for ep in proposal["episodes"]])


def propose_format(plan, path, text, restart_statement):
    path = path.resolve()
    need(path.is_relative_to(SERIES.resolve()), "Đề xuất phải nằm trong series/kafka")
    proposal = json.loads(path.read_text())
    need(proposal["version"] > plan["version"], "Đề xuất cần phiên bản mới hơn lộ trình hiện tại")
    fmt, eps = proposal["format"], proposal["episodes"]
    need(fmt["restart_episode"] == 1, "Lần chuyển này phải làm lại từ tập 01")
    need(fmt["target_seconds"] == 900 and fmt["range_seconds"][0] <= 900 <= fmt["range_seconds"][1], "Định dạng mới cần mục tiêu khoảng 15 phút")
    need([ep["number"] for ep in eps] == list(range(1, len(eps) + 1)), "Số bài mới phải liên tiếp từ 01")
    covered = sorted(n for ep in eps for n in ep["legacy_episodes"])
    need(covered == [ep["number"] for ep in plan["episodes"]], "Đề xuất phải ánh xạ mỗi chủ đề cũ đúng một lần")
    for ep in eps:
        need(all(1 <= n < ep["number"] for n in ep["prerequisites"]), "Không dùng bài chưa học làm điều kiện đầu vào")
    chapter_numbers = []
    for chapter in proposal["chapters"]:
        inside = list(range(chapter["first_episode"], chapter["last_episode"] + 1))
        need(all(eps[n - 1]["chapter"] == chapter["number"] for n in inside), "Phân chặng không khớp các bài")
        chapter_numbers.extend(inside)
    need(chapter_numbers == list(range(1, len(eps) + 1)), "Các chặng phải phủ đủ các bài theo thứ tự")
    cursor = 0
    for section in proposal["episode_one"]["sections"]:
        need(section["start"] == cursor and section["end"] > cursor, "Timeline bài 01 phải liên tục và đúng thứ tự")
        cursor = section["end"]
    need(cursor == fmt["target_seconds"], "Timeline đề cương bài 01 chưa khớp mục tiêu thời lượng")
    previous = plan.get("format_change", {})
    plan["format_change"] = dict(status="awaiting_plan_approval", version=proposal["version"], requested_at=now(),
        user_statement=text, restart_statement=restart_statement, proposal_path=str(path.relative_to(REPO.resolve())), proposal_sha=file_sha(path),
        previous_status=previous.get("previous_status", plan["status"]))
    plan["status"] = "format_change_awaiting_plan_approval"


def record(ep, step, **data):
    ep.setdefault("history", []).append({"at": now(), "step": step, **data})


PERSPECTIVES = {"nguoi_moi", "ky_su", "nguoi_luot", "bien_tap"}


def check_review(n):
    """Nội dung phải qua vòng nhiều bản, nhiều góc nhìn trước khi tới tay người dùng."""
    path = production_root() / "content" / "reviews" / f"{n:02}.json"
    need(path.is_file(), f"CHẶN: chưa có kết quả chấm nhiều góc nhìn {path.relative_to(REPO.resolve())}")
    rounds = json.loads(path.read_text())["rounds"]
    first, last = rounds[0], rounds[-1]
    need(len(first["candidates"]) >= 3, "CHẶN: vòng đầu cần ít nhất ba bản khác nhau")
    need(set(first["votes"]) >= PERSPECTIVES and set(first["votes"].values()) <= set(first["candidates"]), "CHẶN: vòng đầu cần đủ phiếu của bốn góc nhìn")
    need(len(rounds) >= 2 and set(last["scores"]) >= PERSPECTIVES, "CHẶN: bản đã sửa chưa được cả bốn góc nhìn chấm lại")
    need(not last["must_fix"], f"CHẶN: còn lỗi phải sửa: {last['must_fix']}")
    need(last["script_sha"] == script_sha(n), "CHẶN: kịch bản đã đổi sau lần chấm cuối")


def content_ready(plan, ep, n, _):
    need(not outlined_only(plan, n), f"Tập {n} mới duyệt khung; cần duyệt chi tiết chặng trước")
    need(ep["content_status"] != "approved" or ep["content_approval"]["script_sha"] != script_sha(n), "Kịch bản này đã được duyệt rồi")
    content_file(n)
    check_review(n)
    ep.update(content_status="awaiting_approval", content_approval=None, video_status="awaiting_content_approval", video_approval=None,
              content_version=ep.get("content_version", 0) + 1, content_sha=script_sha(n))
    record(ep, "content_ready", version=ep["content_version"])


def content_changes(plan, ep, n, text):
    need(ep["content_status"] == "awaiting_approval", f"Nội dung đang ở trạng thái {ep['content_status']}")
    ep["content_status"] = "changes_requested"
    record(ep, "content_changes", note=text)


def content_approve(plan, ep, n, text):
    need(ep["content_status"] == "awaiting_approval", f"Nội dung đang ở trạng thái {ep['content_status']}")
    need(ep["content_sha"] == script_sha(n), "Kịch bản đã đổi sau khi gửi duyệt; chạy content-ready và gửi lại")
    ep.update(content_status="approved", video_status="ready_to_produce",
              content_approval={"version": ep["content_version"], "script_sha": ep["content_sha"], "at": now(), "user_statement": text})
    record(ep, "content_approve", version=ep["content_version"])


def video_build(plan, ep, n, _):
    need(ep["content_status"] == "approved", "CHẶN: nội dung chưa được duyệt, không dựng video")
    need(ep["content_approval"]["script_sha"] == script_sha(n), "CHẶN: kịch bản khác bản đã duyệt; gửi duyệt lại nội dung")
    need(ep["video_status"] in ("ready_to_produce", "changes_requested", "awaiting_approval"), f"Video đang ở trạng thái {ep['video_status']}")
    builder = "longform" if plan.get("production_root") == "longform" else "shorts"
    result = subprocess.run([sys.executable, str(REPO / "tools" / builder / "make.py"), str(video_dir(n))])
    need(result.returncode == 0, "Dựng video thất bại")
    ep.update(video_status="awaiting_approval", video_approval=None, video_version=ep.get("video_version", 0) + 1, video_sha=file_sha(video_file(n)))
    record(ep, "video_build", version=ep["video_version"])


def video_ready(plan, ep, n, _):
    """Nhận video đã dựng sẵn, không dựng lại; mọi file phải khớp dấu băm ghi lúc dựng xong."""
    need(ep["content_status"] == "approved", "CHẶN: nội dung chưa được duyệt, không nhận video")
    need(ep["content_approval"]["script_sha"] == script_sha(n), "CHẶN: kịch bản khác bản đã duyệt; gửi duyệt lại nội dung")
    need(ep["video_status"] in ("ready_to_produce", "changes_requested", "awaiting_approval"), f"Video đang ở trạng thái {ep['video_status']}")
    done = video_dir(n) / "artifacts" / "render-complete.json"
    need(done.is_file(), "Chưa có video dựng xong; chạy video-build")
    for name, sha in json.loads(done.read_text())["files"].items():
        where = video_dir(n) if name in ("story.json", "evidence.json") else video_dir(n) / "artifacts"
        need(file_sha(where / name) == sha, f"CHẶN: {name} đã đổi sau khi dựng video; chạy video-build")
    ep.update(video_status="awaiting_approval", video_approval=None, video_version=ep.get("video_version", 0) + 1, video_sha=file_sha(video_file(n)))
    record(ep, "video_ready", version=ep["video_version"])


def video_changes(plan, ep, n, text):
    need(ep["video_status"] == "awaiting_approval", f"Video đang ở trạng thái {ep['video_status']}")
    ep["video_status"] = "changes_requested"
    record(ep, "video_changes", note=text)


def video_approve(plan, ep, n, text):
    need(ep["video_status"] == "awaiting_approval", f"Video đang ở trạng thái {ep['video_status']}")
    need(ep["content_status"] == "approved" and ep["content_approval"]["script_sha"] == script_sha(n), "Kịch bản khác bản đã duyệt")
    need(ep["video_sha"] == file_sha(video_file(n)), "File video đã đổi sau khi gửi duyệt; dựng và gửi lại")
    ep.update(video_status="approved", video_approval={"version": ep["video_version"], "video_sha": ep["video_sha"], "at": now(), "user_statement": text})
    record(ep, "video_approve", version=ep["video_version"])


def check_publishable(ep, n):
    need(ep["video_status"] == "approved", f"CHẶN: video chưa được duyệt để đăng ({ep['video_status']})")
    need(ep["video_approval"]["video_sha"] == file_sha(video_file(n)), "CHẶN: file video khác bản đã duyệt")


def next_step(plan):
    """Việc cần làm: đăng hết bản đã duyệt, rồi tới tập đầu tiên chưa duyệt video."""
    if change := plan.get("format_change"):
        return [f"Video khoảng 15 phút, làm lại từ tập 01: lộ trình v{change['version']} CHỜ NGƯỜI DÙNG DUYỆT; các bản ngắn cũ được giữ làm tư liệu"]
    todo = [f"Tập {e['number']:02}: " + ("đã ở trên YouTube, chưa công khai, CHỜ NGƯỜI DÙNG CHO CÔNG KHAI" if e.get("youtube", {}).get("video_sha") == e["video_approval"]["video_sha"] else "video đã duyệt, chờ đăng YouTube") for e in plan["episodes"] if e["video_status"] == "approved"]
    for ep in plan["episodes"]:
        n = ep["number"]
        if ep["video_status"] in ("approved", "published"):
            continue
        if outlined_only(plan, n):
            todo.append(f"Tập {n:02}: chặng {ep['chapter']} mới duyệt khung, xin duyệt chi tiết chặng này")
        elif ep["content_status"] == "awaiting_approval":
            todo.append(f"Tập {n:02}: nội dung v{ep['content_version']} CHỜ NGƯỜI DÙNG DUYỆT")
        elif ep["content_status"] == "changes_requested":
            todo.append(f"Tập {n:02}: sửa nội dung theo góp ý: {ep['history'][-1]['note']}")
        elif ep["content_status"] != "approved":
            todo.append(f"Tập {n:02}: làm POC, viết ba bản, chấm bốn góc nhìn rồi gửi duyệt")
        elif ep["video_status"] == "awaiting_approval":
            todo.append(f"Tập {n:02}: video v{ep['video_version']} CHỜ NGƯỜI DÙNG DUYỆT")
        elif ep["video_status"] == "changes_requested":
            todo.append(f"Tập {n:02}: sửa video theo góp ý: {ep['history'][-1]['note']}")
        else:
            todo.append(f"Tập {n:02}: nội dung đã duyệt, dựng video")
        break
    return todo


COMMANDS = {"content-ready": (content_ready, False), "content-changes": (content_changes, True), "content-approve": (content_approve, True),
            "video-build": (video_build, False),
            "video-ready": (video_ready, False), "video-changes": (video_changes, True), "video-approve": (video_approve, True)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("status")
    sub.add_parser("script-sha").add_argument("episode", type=int)
    p = sub.add_parser("format-propose", help="Ghi nhận yêu cầu đổi định dạng và đề xuất lộ trình, không tự duyệt")
    p.add_argument("proposal", type=Path)
    p.add_argument("text", help="Nguyên văn yêu cầu đổi định dạng")
    p.add_argument("restart_statement", help="Nguyên văn lựa chọn làm lại từ tập 01")
    sub.add_parser("format-approve", help="Duyệt lộ trình mới, lưu lịch sử cũ và mở lại cửa nội dung cho tất cả bài dài").add_argument("text")
    for name, (_, has_text) in COMMANDS.items():
        p = sub.add_parser(name)
        p.add_argument("episode", type=int)
        if has_text:
            p.add_argument("text", help="Nguyên văn lời người dùng")
    args = parser.parse_args()
    plan = load()
    try:
        if args.command == "script-sha":
            print(script_sha(args.episode))
            return 0
        if args.command == "format-approve":
            need(args.text.strip(), "Thiếu lời của người dùng")
            approve_format(plan, args.text)
            save(plan)
        elif args.command == "format-propose":
            need(args.text.strip() and args.restart_statement.strip(), "Thiếu lời của người dùng")
            propose_format(plan, args.proposal, args.text, args.restart_statement)
            save(plan)
        elif args.command != "status":
            current_format_only(plan)
            function, has_text = COMMANDS[args.command]
            need(not has_text or args.text.strip(), "Thiếu lời của người dùng")
            function(plan, episode(plan, args.episode), args.episode, args.text if has_text else None)
            save(plan)
        print("\n".join(next_step(plan)) or "Đã xong toàn bộ")
    except Refuse as e:
        print(e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
