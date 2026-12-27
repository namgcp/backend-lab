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


def content_file(n):
    return only(SERIES / "content", f"{n:02}-*.md", "file nội dung")


def video_dir(n):
    return only(SERIES / "videos", f"{n:02}-*/story.json", "story.json").parent


def script_sha(n):
    """Phần người dùng duyệt ở cửa nội dung: tiêu đề, loại cảnh, lời đọc, phụ đề.

    Nhãn, hình và tốc độ giọng không nằm trong mã này, nên sửa được ở vòng duyệt video.
    """
    s = json.loads((video_dir(n) / "story.json").read_text())
    script = [s["title"]] + [[c["type"], c["title"], [[b["text"], b.get("subtitle", b["text"])] for b in c["beats"]]] for c in s["scenes"]]
    return hashlib.sha256(json.dumps(script, ensure_ascii=False).encode()).hexdigest()


def video_file(n):
    return video_dir(n) / "artifacts" / "video.mp4"


def file_sha(path):
    need(path.is_file(), f"Chưa có {path.relative_to(REPO)}")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def outlined_only(plan, n):
    first, last = (plan.get("master_plan_approval") or {}).get("approved_episodes", [0, 0])
    return not first <= n <= last


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def record(ep, step, **data):
    ep.setdefault("history", []).append({"at": now(), "step": step, **data})


PERSPECTIVES = {"nguoi_moi", "ky_su", "nguoi_luot", "bien_tap"}


def check_review(n):
    """Nội dung phải qua vòng nhiều bản, nhiều góc nhìn trước khi tới tay người dùng."""
    path = SERIES / "content" / "reviews" / f"{n:02}.json"
    need(path.is_file(), f"CHẶN: chưa có kết quả chấm nhiều góc nhìn {path.relative_to(REPO)}")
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
    result = subprocess.run([sys.executable, str(REPO / "tools" / "shorts" / "make.py"), str(video_dir(n))])
    need(result.returncode == 0, "Dựng video thất bại")
    ep.update(video_status="awaiting_approval", video_approval=None, video_version=ep.get("video_version", 0) + 1, video_sha=file_sha(video_file(n)))
    record(ep, "video_build", version=ep["video_version"])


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
            "video-build": (video_build, False), "video-changes": (video_changes, True), "video-approve": (video_approve, True)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("status")
    sub.add_parser("script-sha").add_argument("episode", type=int)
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
        if args.command != "status":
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
