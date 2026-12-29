"""Đăng video đã được duyệt lên YouTube.

  login            Người dùng tự đăng nhập Google một lần, rồi ghi nhận kênh sẽ đăng.
  publish N        Đăng tập N, chỉ khi video đã được duyệt và file không đổi. Chạy lại an toàn.
  publish N --dry-run   Chỉ in thông tin sẽ đăng.
  record N ID CHẾ_ĐỘ   Ghi lại video đã đưa lên hoặc đổi chế độ bằng YouTube Studio.
"""
import argparse
import json
import os
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "workflow"))
import flow  # noqa: E402

CONFIG = Path(__file__).with_name("channel.json")
SECRETS = Path.home() / ".config" / "videosngan"  # Ngoài repo để không bao giờ bị commit.
SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]


def metadata(n, config):
    folder = flow.video_dir(n)
    data = json.loads((folder / "youtube.json").read_text())
    text = data["description"]
    if config["source_url"]:
        first, _, rest = text.partition("\n\n")
        long = folder.parents[1].name == "longform"
        where = f"kafka-long-{n:02}/series/kafka/longform" if long else f"kafka-{n:02}/series/kafka"
        text = f"{first}\n\nCode chạy thật trong video: {config['source_url']}/tree/{where}/{data['lab']}\n\n{rest}"
    timeline = folder / "artifacts" / "timeline.json"
    if data.get("chapters") and timeline.is_file():
        rows = [f"{int(s['start']) // 60:02}:{int(s['start']) % 60:02} {s['visual']['short_title']}" for s in json.loads(timeline.read_text())["scenes"]]
        text = text.replace("{chapters}", "\n".join(rows))
    flow.need(0 < len(data["title"]) <= 100, "Tiêu đề YouTube phải từ 1 đến 100 ký tự")
    flow.need(len(text.encode()) <= 5000 and not set("<>") & set(data["title"] + text), "Mô tả quá dài hoặc có ký tự < >")
    return {"snippet": {"title": data["title"], "description": text, "tags": data["tags"], "categoryId": config["category_id"], "defaultLanguage": "vi", "defaultAudioLanguage": "vi"},
            "status": {"privacyStatus": config["privacy"], "selfDeclaredMadeForKids": False}}


def write_private(path, text):
    SECRETS.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(text)


def client():
    from google.auth.exceptions import RefreshError
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    token = SECRETS / "token.json"
    flow.need(token.is_file(), "Chưa kết nối YouTube. Người dùng cần làm theo tools/youtube/README.md")
    creds = Credentials.from_authorized_user_file(token, SCOPES)
    if not creds.valid:
        try:
            creds.refresh(Request())
        except RefreshError as e:
            raise flow.Refuse(f"Quyền YouTube đã hết hạn, người dùng cần chạy login lại: {e}")
        write_private(token, creds.to_json())
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def my_channel(api):
    items = api.channels().list(part="snippet", mine=True).execute().get("items", [])
    flow.need(items, "Tài khoản Google này chưa có kênh YouTube. Tạo kênh rồi chạy login lại")
    return items[0]["id"], items[0]["snippet"]["title"]


def login():
    from google_auth_oauthlib.flow import InstalledAppFlow
    secret = SECRETS / "client_secret.json"
    flow.need(secret.is_file(), f"Chưa có {secret}. Xem tools/youtube/README.md")
    creds = InstalledAppFlow.from_client_secrets_file(secret, SCOPES).run_local_server(port=0)
    write_private(SECRETS / "token.json", creds.to_json())
    config = json.loads(CONFIG.read_text())
    channel, title = my_channel(client())
    flow.need(config["channel_id"] in (None, channel), f"CHẶN: vừa đăng nhập kênh {title}, khác kênh đã ghi nhận {config['channel_title']}")
    config["channel_id"], config["channel_title"] = channel, title
    save_config(config)
    print(f"Đã kết nối kênh: {config['channel_title']} ({config['channel_id']})")


def save_config(config):
    CONFIG.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n")


def send(request):
    from googleapiclient.errors import HttpError
    response, failures = None, 0
    while response is None:
        try:
            _, response = request.next_chunk()
        except (HttpError, OSError) as e:
            if isinstance(e, HttpError) and e.resp.status not in (500, 502, 503, 504):
                raise
            failures += 1
            if failures > 6:
                raise
            time.sleep(random.random() * 2 ** failures)
    return response["id"]


def record(n, video_id, privacy):
    plan, config = flow.load(), json.loads(CONFIG.read_text())
    flow.current_format_only(plan)
    ep = flow.episode(plan, n)
    done = ep.setdefault("youtube", {})
    same = done.get("video_id") == video_id
    if not (same and ep["video_status"] == "published"):
        flow.check_publishable(ep, n)
    if not same:
        done.clear()
    done.pop("uploading", None)
    done.update(video_id=video_id, url=f"https://www.youtube.com/watch?v={video_id}", at=flow.now(), privacy=privacy, playlist=bool(config["playlist_id"]), video_sha=ep["video_approval"]["video_sha"])
    ep["video_status"] = "published" if privacy == "public" else "approved"
    flow.record(ep, "youtube_" + privacy, url=done["url"])
    flow.save(plan)
    print(f"Đã ghi tập {n:02}: {done['url']} ({privacy})")


def publish(n, dry_run):
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload
    plan, config = flow.load(), json.loads(CONFIG.read_text())
    flow.current_format_only(plan)
    ep = flow.episode(plan, n)
    done = ep.setdefault("youtube", {})
    if ep["video_status"] != "published":
        flow.check_publishable(ep, n)
    body = metadata(n, config)
    if dry_run:
        print(json.dumps(body, ensure_ascii=False, indent=2))
        return
    flow.need(config["channel_id"], "Chưa kết nối kênh YouTube. Người dùng cần làm theo tools/youtube/README.md")
    api = client()
    flow.need(my_channel(api)[0] == config["channel_id"], "CHẶN: tài khoản đang kết nối không phải kênh đã ghi nhận")
    # Đúng file này đã ở trên YouTube thì chỉ làm nốt danh sách phát và phụ đề.
    if not (done.get("video_id") and done.get("video_sha") == ep["video_approval"]["video_sha"]):
        # Đánh dấu trước khi gửi: nếu chết giữa chừng thì không tự đăng lần hai.
        flow.need(not done.get("uploading"), "CHẶN: lần đăng trước dừng giữa chừng. Kiểm tra kênh xem video đã có chưa rồi mới sửa trạng thái")
        done.clear()
        done["uploading"] = flow.now()
        flow.save(plan)
        media = MediaFileUpload(str(flow.video_file(n)), mimetype="video/mp4", chunksize=1024 * 1024, resumable=True)
        try:
            video_id = send(api.videos().insert(part="snippet,status", body=body, media_body=media))
        except HttpError as e:
            if e.resp.status < 500:  # YouTube từ chối rõ ràng, chắc chắn chưa có video.
                done.pop("uploading")
                flow.save(plan)
            raise
        done.pop("uploading")
        done.update(video_id=video_id, url=f"https://www.youtube.com/watch?v={video_id}", at=flow.now(), privacy=config["privacy"], video_sha=ep["video_approval"]["video_sha"])
        ep["video_status"] = "published" if config["privacy"] == "public" else "approved"
        flow.record(ep, "youtube_" + config["privacy"], url=done["url"])
        flow.save(plan)
    if not done.get("playlist"):
        if not config["playlist_id"]:
            title = "Kafka từ cơ bản đến vận hành | Lý thuyết + Source code POC"
            config["playlist_id"] = api.playlists().insert(part="snippet,status", body={"snippet": {"title": title, "defaultLanguage": "vi"}, "status": {"privacyStatus": config["privacy"]}}).execute()["id"]
            save_config(config)
        api.playlistItems().insert(part="snippet", body={"snippet": {"playlistId": config["playlist_id"], "resourceId": {"kind": "youtube#video", "videoId": done["video_id"]}}}).execute()
        done["playlist"] = True
        flow.save(plan)
    if not done.get("captions"):
        srt = MediaFileUpload(str(flow.video_dir(n) / "artifacts" / "subtitles.vi.srt"), mimetype="application/octet-stream")
        api.captions().insert(part="snippet", body={"snippet": {"videoId": done["video_id"], "language": "vi", "name": "Tiếng Việt"}}, media_body=srt).execute()
        done["captions"] = True
        flow.save(plan)
    print(f"Tập {n:02} đã ở trên YouTube ({done['privacy']}): {done['url']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("login")
    p = sub.add_parser("publish")
    p.add_argument("episode", type=int)
    p.add_argument("--dry-run", action="store_true")
    r = sub.add_parser("record")
    r.add_argument("episode", type=int)
    r.add_argument("video_id")
    r.add_argument("privacy", choices=["private", "unlisted", "public"])
    args = parser.parse_args()
    try:
        if args.command == "login":
            login()
        elif args.command == "record":
            record(args.episode, args.video_id, args.privacy)
        else:
            publish(args.episode, args.dry_run)
    except flow.Refuse as e:
        print(e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
