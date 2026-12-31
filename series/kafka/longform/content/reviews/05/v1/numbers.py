"""Đếm lại số liệu bài 05 từ sự kiện trong JSON, độc lập với phần tổng kết của Java, rồi đối chiếu hai bên.

python3 numbers.py [lượt-1.json] [lượt-2.json]
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FILES = sys.argv[1:] or [ROOT / "videos/05-which-setting/settings.json", ROOT / "labs/05-which-setting/artifacts/settings-run2.json"]
NAMES = ["ten-binh-thuong", "ten-theo-id", "ten-tach-id", "ten-bien-moi-truong"]
KITCHEN = ["khong-ghi", "sai-tang", "sai-chinh-ta", "dung-cho", "tang-chung", "hai-dong-mot-tep", "bien-moi-truong", "ghi-trong-code"]


def diff(plain, spring):
    return {k: (plain.get(k), spring.get(k)) for k in sorted(plain.keys() | spring.keys()) if plain.get(k) != spring.get(k)}


for n, path in enumerate(FILES, 1):
    data = json.loads(Path(path).read_text())
    assert data["passed"]
    print(f"\n######## Lượt {n}: {data['run']} | {data['runtime']}")
    events = data["events"]

    def of(name, kind):
        return [e for e in events if e["round"] == name and e["event"] == kind]

    print("\n-- Giá trị có hiệu lực, do chính client in ra khi khởi động")
    for kind, spring_round, plain_id in (("ConsumerConfig", "khong-ghi", "consumer-tran"), ("ProducerConfig", "nhu-cu", "producer-tran")):
        plain = next(e for e in of("chung", "CONFIG") if e["client"] == kind and e["who"] == plain_id)
        spring = next(e for e in of(spring_round, "CONFIG") if e["client"] == kind)
        assert plain["printed"] == len(plain["values"]) and spring["printed"] == len(spring["values"])
        print(f"   {kind}: client in {spring['printed']} dòng; trần {plain['printed']}. Khác nhau (trần, Spring):")
        for k, v in diff(plain["values"], spring["values"]).items():
            print("     ", k, v)

    print("\n-- a) Tệp ghi tên nhóm tich-diem")
    for name in NAMES:
        java = data["rounds"][name]
        cooked, points = {e["order"] for e in of(name, "COOKED")}, {e["order"] for e in of(name, "POINT")}
        real = {e["values"]["group.id"] for e in of(name, "CONFIG")}
        assert len(cooked) == len(of(name, "COOKED")) == java["cooked"] and len(points) == len(of(name, "POINT")) == java["points"]
        assert sorted(real) == java["effective_group"] and len(cooked | points) == 120
        assert real == {"tich-diem"} or not cooked & points
        print(f"   {name}: client xưng {real}; bếp nấu {len(cooked)}/120, bếp không thấy {120 - len(cooked)}; tích điểm nhận {len(points)}")
        for e in of(name, "ORIGIN"):
            print("      khai ở:", e["name"], "=", e["value"], "|", e["origin"])
        for e in of(name, "MEMBERS"):
            print("       Kafka trả lời, nhóm", e["group"], e["members"])
        print("       dòng WARN trở lên:", len(of(name, "LOG")), "| dòng UNUSED:", len(of(name, "UNUSED")))

    print("\n-- b) Bếp phụ vào giữa buổi")
    for name in KITCHEN:
        java = data["rounds"][name]
        cooked = of(name, "COOKED")
        start = cooked[0]["ms"] - data["work_ms"]
        end = max(e["ms"] for e in cooked) - start
        arrived = of(name, "ARRIVED")[0]["ms"]
        given = min(e["ms"] for e in of(name, "ASSIGNED") if e["who"] == "bep-2")
        value = {int(e["values"]["max.poll.records"]) for e in of(name, "CONFIG") if e["client"] == "ConsumerConfig"}
        polls = Counter(e["who"] for e in of(name, "POLLED"))
        share = Counter(e["who"] for e in cooked)
        biggest = max(e["orders"] for e in of(name, "POLLED"))
        times = Counter(e["order"] for e in cooked)
        assert [end, given - arrived, sorted(value), dict(sorted(share.items())), biggest] == [
            java["finished_ms"], java["helper_waited_ms"], java["effective_max_poll_records"], java["per_kitchen"], java["biggest_poll"]]
        assert len(times) == 400
        first = [e["orders"] for e in of(name, "POLLED")][0]
        print(f"   {name}: hiệu lực {value}; mẻ đầu {first}, lớn nhất {biggest}; số mẻ {dict(polls)}; bếp phụ tới lúc {arrived - start}, "
              f"chờ {given - arrived}; xong {end}; chia {dict(share)}; đơn nấu hai lần {sum(c > 1 for c in times.values())}")
        for e in of(name, "ORIGIN"):
            print("      khai ở:", e["name"], "=", e["value"], "|", e["origin"])
        print("      factory của Spring giữ:", of(name, "FACTORY")[0]["max.poll.records"])
        for e in of(name, "UNUSED")[:1]:
            print("      ", e["level"], e["message"], f"({len(of(name, 'UNUSED'))} dòng)")
        print("       dòng WARN trở lên:", len(of(name, "LOG")))

    print("\n-- c, d) Khách đặt món")
    for name in [r for r in data["rounds"] if r not in KITCHEN + NAMES]:
        java = data["rounds"][name]
        said = {e["order"]: e for e in of(name, "REPLIED")}
        read = {e["order"]: e for e in of(name, "READ")}
        ok = [o for o, e in said.items() if e["reply"] == "da-nhan"]
        lost = [o for o in ok if o not in read]
        assert [len(said), len(ok), len(read), lost] == [java["pressed"], java["told_received"], java["in_book"], java["told_received_but_lost"]]
        assert all(e["bytes"] == said[o]["bytes"] for o, e in read.items())
        print(f"   {name}: bấm {len(said)}, báo đã nhận {len(ok)}, báo lỗi {len(said) - len(ok)}, trong sổ {len(read)}, nói đã nhận mà mất {lost}")
        config = next(e for e in of(name, "CONFIG") if e["client"] == "ProducerConfig")["values"]
        print("      max.request.size có hiệu lực:", config["max.request.size"])
        for e in of(name, "DESCRIBED"):
            print("      ", e["who"], e["name"], "=", e["value"], e["source"], e["chain"])
        address = of(name, "ADDRESS")[0]
        print("       hỏi", address["asked"], "được trả lời", address["told"])
        for kind in ("REPLIED", "SENT_FAILED"):
            for e in of(name, kind):
                if e.get("error"):
                    print(f"       {kind} {e['order']} sau {e['after']} ms: {e['error'][:230]}")
        for line, count in Counter((e["level"], e["logger"], e["message"][:150]) for e in of(name, "LOG")).items():
            print("       log", count, line)
        big = {o: e["bytes"] for o, e in said.items() if e["bytes"] > 1_000_000}
        print("       đơn lớn:", big, "| mất:", [k for k in said if k not in read])
