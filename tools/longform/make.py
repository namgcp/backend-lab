"""Dựng bài Kafka 16:9; --preview chỉ xuất hình, không tạo giọng hoặc MP4."""
import argparse
import importlib
import json
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import diner
import explainer
import minimal

REPO = Path(__file__).resolve().parents[2]
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
MONO = "/System/Library/Fonts/Supplemental/Courier New.ttf"


def drawing(story):
    """Tệp hình của bài: story ghi `drawing`; bài 01 và 02 dùng party.py."""
    return importlib.import_module(story.get("drawing", "party"))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(root):
    story = json.loads((root / "story.json").read_text())
    require(story["format"] == "longform-16:9", "Cần story bài dài 16:9")
    require(720 <= sum(s["duration"] for s in story["scenes"]) <= 1080, "Thời lượng dự kiến phải trong 12–18 phút")
    require(len({s["id"] for s in story["scenes"]}) == len(story["scenes"]), "ID cảnh phải duy nhất")
    evidence = json.loads((root / "evidence.json").read_text())
    if story.get("visual_style") in ("explainer-v2", "motion-v3", "diner-v1"):
        require(story.get("presentation", {}).get("show_source_code") is False, "Video chia sẻ không nhúng source")
        for scene in story["scenes"]:
            require(scene["visual"]["kind"] == "explainer" and "source" not in scene["visual"], "Không đưa code vào hình giải thích")
            require(scene.get("takeaway") and scene.get("beats"), "Cảnh thiếu ý chính hoặc lời")
            for i in scene["visual"].get("refs", []):
                require(0 <= i < len(evidence["observations"]), "Tham chiếu bằng chứng sai")
        return story
    for scene in story["scenes"]:
        require(scene["beats"] and all(b["text"].strip() for b in scene["beats"]), "Cảnh thiếu lời đọc")
        visual = scene["visual"]
        if visual["kind"] == "code":
            source = (root / visual["source"]).resolve()
            require(source.is_relative_to(REPO), "Source phải nằm trong repo")
            lines = source.read_text().splitlines()
            a, b = visual["start_line"], visual["end_line"]
            require(1 <= a <= b <= len(lines) and b - a < 15, "Chọn tối đa 15 dòng code có thật")
            visual["render_lines"] = [line.expandtabs(4) for line in lines[a - 1:b]]
        elif visual["kind"] == "evidence":
            visual["render_lines"] = [f'{evidence["observations"][i]["event"]}  {evidence["observations"][i]["orderId"]}  {evidence["observations"][i]["value"]}' for i in visual["indices"]]
            for i in scene.get("diagnostic_indices", []):
                line = evidence["diagnostics"][i]["line"]
                visual["render_lines"].extend(textwrap.wrap(line[line.index("Couldn't resolve"):], width=98))
        else:
            require(visual["kind"] in ("diagram", "steps", "exercise"), "Loại hình không hỗ trợ")
            visual["render_lines"] = visual["lines"]
        if scene.get("commands"):
            visual["render_lines"] = ["LỆNH CẦN CHẠY:", *scene["commands"], "KẾT QUẢ TỪ LẦN CHẠY:", *visual["render_lines"]]
        require(len(visual["render_lines"]) <= (15 if visual["kind"] == "code" else 12), "Quá nhiều dòng trên hình thử")
    return story


def frame(story, scene, number):
    image = Image.new("RGB", (1920, 1080), "#f6f1e6")
    d = ImageDraw.Draw(image)
    def write(x, y, text, size=30, color="#17313b", bold=False, mono=False):
        font = ImageFont.truetype(MONO if mono else BOLD if bold else FONT, size)
        d.text((x, y), text, font=font, fill=color)
    d.rectangle((0, 0, 20, 1080), fill="#0f6b5c")
    write(72, 40, f"KAFKA / BÀI {story['episode']} / JAVA + SPRING", 28, bold=True)
    write(1470, 40, f"CẢNH {number:02} · HÌNH THỬ", 24)
    for i, line in enumerate(scene["title"]):
        write(72, 110 + 66 * i, line, 52, bold=True)
    d.rounded_rectangle((72, 292, 1848, 858), radius=22, fill="#17313b")
    lines = scene["visual"]["render_lines"]
    code = scene["visual"]["kind"] == "code"
    write(106, 310, scene["visual"].get("label", "SƠ ĐỒ MINH HỌA"), 23, "#abd6c5", bold=True)
    dense = scene["visual"]["kind"] == "evidence" or len(lines) > 9
    size = 25 if code else 29 if dense else 34
    line_height = 31 if code else 40 if dense else 50
    for i, line in enumerate(lines):
        require(d.textbbox((0, 0), line, font=ImageFont.truetype(MONO if code else FONT, size))[2] <= 1680, f"Dòng quá dài ở cảnh {number}")
        write(106, 355 + i * line_height, line, size, "#f6f1e6", mono=code)
    excerpt = textwrap.wrap(scene["beats"][0].get("subtitle", scene["beats"][0]["text"]), width=110)[:2]
    for i, line in enumerate(excerpt):
        write(72, 900 + i * 39, line, 30)
    write(72, 1030, "github.com/namgcp/backend-lab", 23, "#0f6b5c")
    write(1140, 1030, "BỐ CỤC DỰ KIẾN · CHƯA CÓ GIỌNG ĐỌC", 23)
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_dir", type=Path)
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--sample", type=int, metavar="N", help="Chỉ dựng N cảnh đầu có giọng vào artifacts/sample để nghe thử")
    args = parser.parse_args()
    root = args.video_dir.resolve()
    story = load(root)
    if not args.preview:
        import produce
        produce.build(root, story, args.sample)
        return
    evidence = json.loads((root / "evidence.json").read_text())
    out = root / "artifacts" / "preview"
    out.mkdir(parents=True, exist_ok=True)
    thumbs = []
    for old in out.glob("*.png"):
        old.unlink()
    lunch = drawing(story).load(evidence["events"]) if story.get("visual_style") == "diner-v1" else None
    for i, scene in enumerate(story["scenes"], 1):
        if story.get("visual_style") == "diner-v1":
            for phase, u in enumerate((.2, .55, 1)):
                diner.draw(scene, u, lunch).save(out/f"{i:02}-{scene['id']}-phase-{phase+1}.png")
            im = diner.draw(scene, scene["visual"].get("cover", diner.COVER.get(scene["visual"]["layout"], 1)), lunch)
        elif story.get("visual_style") == "motion-v3":
            for phase in range(3):
                minimal.render(story,scene,i,evidence,phase)[0].save(out/f"{i:02}-{scene['id']}-phase-{phase+1}.png")
            im, _ = minimal.render(story,scene,i,evidence,1)
        elif story.get("visual_style") == "explainer-v2":
            for phase in range(3):
                explainer.render(story, scene, i, evidence, phase).save(out / f"{i:02}-{scene['id']}-phase-{phase+1}.png")
            im = explainer.render(story, scene, i, evidence, 1)
        else:
            im = frame(story, scene, i)
        im.save(out / f"{i:02}-{scene['id']}.png")
        thumbs.append(im.resize((480, 270)))
    sheet = Image.new("RGB", (1920, ((len(thumbs) + 3) // 4) * 270), "#f6f1e6")
    for i, thumb in enumerate(thumbs):
        sheet.paste(thumb, ((i % 4) * 480, (i // 4) * 270))
    sheet.save(out / "storyboard.jpg", quality=88)
    print(f"Preview đạt: {len(thumbs)} cảnh, dự kiến {sum(s['duration'] for s in story['scenes'])} giây; không có giọng hoặc MP4")


if __name__ == "__main__":
    main()
