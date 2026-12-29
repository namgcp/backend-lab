"""Hình giải thích bằng vai trò, thẻ đơn và trạng thái; không hiển thị source code."""
import math
from PIL import Image, ImageDraw, ImageFont

BG = "#F8F5EE"
INK = "#18363B"
TEAL = "#14816D"
ORANGE = "#EF8A50"
RED = "#C95C49"
MUTED = "#667B7C"
PALE = "#DFECE5"
LINE = "#CDD8D2"
WHITE = "#FFFFFF"
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


class Canvas:
    def __init__(self):
        self.im = Image.new("RGB", (1920, 1080), BG)
        self.d = ImageDraw.Draw(self.im)

    def text(self, xy, value, size=32, fill=INK, bold=False, anchor=None):
        font = ImageFont.truetype(BOLD if bold else FONT, size)
        self.d.text(xy, str(value), font=font, fill=fill, anchor=anchor)

    def wrap(self, xy, value, width, size=32, fill=INK, bold=False, limit=4):
        font = ImageFont.truetype(BOLD if bold else FONT, size)
        lines, current = [], ""
        for word in str(value).split():
            candidate = (current + " " + word).strip()
            if font.getlength(candidate) > width and current:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
        if len(lines) > limit:
            raise ValueError(f"Chữ quá dài cho hình giải thích: {value}")
        for i, line in enumerate(lines):
            self.text((xy[0], xy[1] + i * (size + 10)), line, size, fill, bold)
        return len(lines) * (size + 10)

    def pill(self, box, value, fill=PALE, ink=TEAL, size=27):
        self.d.rounded_rectangle(box, radius=24, fill=fill)
        self.text(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), value, size, ink, True, "mm")

    def arrow(self, x1, y1, x2, y2, color=TEAL, dotted=False):
        if dotted:
            count = max(2, int(math.dist((x1, y1), (x2, y2)) / 26))
            for i in range(count):
                if i % 2 == 0:
                    a, b = i / count, (i + 1) / count
                    self.d.line((x1 + (x2-x1)*a, y1 + (y2-y1)*a, x1+(x2-x1)*b, y1+(y2-y1)*b), fill=color, width=8)
        else:
            self.d.line((x1, y1, x2, y2), fill=color, width=9)
        theta = math.atan2(y2-y1, x2-x1)
        self.d.polygon([(x2, y2), (x2-26*math.cos(theta-.5), y2-26*math.sin(theta-.5)), (x2-26*math.cos(theta+.5), y2-26*math.sin(theta+.5))], fill=color)

    def ticket(self, x, y, order="ĐƠN HÀNG", small=False, fill=WHITE):
        w, h = (190, 105) if small else (340, 200)
        self.d.rounded_rectangle((x, y, x+w, y+h), radius=16, fill=fill, outline=INK, width=3)
        self.d.line((x+22, y+int(h*.35), x+w-22, y+int(h*.35)), fill=LINE, width=2)
        self.text((x+22, y+13), order, 27 if small else 40, INK, True)
        self.text((x+22, y+int(h*.48)), "Đơn mới" if small else "Một record", 24 if small else 29, MUTED)
        return w, h

    def phone(self, x, y, active=True):
        color = INK if active else MUTED
        self.d.rounded_rectangle((x, y, x+210, y+285), radius=30, fill=WHITE, outline=color, width=7)
        self.d.rounded_rectangle((x+18, y+30, x+192, y+252), radius=12, fill=PALE if active else "#E8E9E5")
        self.d.line((x+80, y+16, x+130, y+16), fill=color, width=5)
        self.d.arc((x+44, y+90, x+166, y+166), 0, 180, fill=ORANGE, width=8)
        self.d.line((x+44, y+128, x+166, y+128), fill=ORANGE, width=5)
        for dx in (75, 105, 135):
            self.d.arc((x+dx-8, y+62, x+dx+8, y+103), 70, 270, fill=ORANGE, width=3)
        self.pill((x+36, y+192, x+174, y+231), "ĐẶT MÓN", TEAL if active else MUTED, WHITE, 20)

    def broker(self, x, y, active=True, order=None):
        color = TEAL if active else RED
        self.d.rounded_rectangle((x, y, x+280, y+270), radius=26, fill=WHITE, outline=color, width=7)
        self.text((x+140, y+38), "KAFKA", 36, color, True, "mm")
        for i in range(3):
            top = y+85+i*48
            self.d.rounded_rectangle((x+36, top, x+244, top+35), radius=8, fill=PALE if active else "#F1DFD8")
            self.d.ellipse((x+48, top+12, x+59, top+23), fill=color)
            self.d.line((x+79, top+18, x+220, top+18), fill=color, width=3)
        if order:
            self.ticket(x+45, y+122, order, small=True, fill="#FFF2D9")
        if not active:
            self.d.line((x+100, y+105, x+180, y+185), fill=RED, width=11)
            self.d.line((x+180, y+105, x+100, y+185), fill=RED, width=11)

    def kitchen(self, x, y, active=True, status="TẠM DỪNG"):
        color = TEAL if active else MUTED
        self.d.rounded_rectangle((x, y+54, x+280, y+260), radius=14, fill=WHITE, outline=color, width=6)
        self.d.polygon([(x-20,y+58),(x+35,y),(x+245,y),(x+300,y+58)], fill=color)
        for i in range(6):
            self.d.rectangle((x+i*47, y+58, x+i*47+44, y+102), fill=ORANGE if active and i%2==0 else PALE)
        self.d.rectangle((x+20,y+199,x+260,y+230), fill=color)
        self.d.arc((x+82,y+125,x+198,y+195),0,180,fill=ORANGE if active else MUTED,width=7)
        self.d.line((x+82,y+159,x+198,y+159),fill=ORANGE if active else MUTED,width=5)
        if not active:
            self.pill((x+57,y+116,x+223,y+171),status,"#E7E9E4",MUTED,23)

    def tick(self, x, y, ok=True):
        color = TEAL if ok else RED
        self.d.ellipse((x-30,y-30,x+30,y+30),fill=PALE if ok else "#F7DFD5")
        if ok:
            self.d.line((x-15,y,x-3,y+12,x+17,y-14),fill=color,width=6)
        else:
            self.d.line((x-12,y-12,x+12,y+12),fill=color,width=5)
            self.d.line((x+12,y-12,x-12,y+12),fill=color,width=5)


def journey(c, v, phase):
    broker_on = v.get("broker_on", True)
    consumer_on = v.get("consumer_on", True)
    c.phone(220, 350)
    c.broker(815, 350, broker_on, v.get("order") if phase >= 1 and broker_on else None)
    c.kitchen(1420, 365, consumer_on, v.get("consumer_label","TẠM DỪNG"))
    c.arrow(460, 475, 775, 475, TEAL if broker_on else RED, not broker_on)
    c.arrow(1130, 475, 1380, 475, TEAL if consumer_on and broker_on else MUTED, not (consumer_on and broker_on))
    if v.get("order") and phase == 0:
        c.ticket(485, 358, v["order"], small=True, fill="#FFF2D9")
    if v.get("order") and phase == 2 and consumer_on and broker_on:
        c.ticket(1470, 255, v["order"], small=True, fill="#FFF2D9")
    for x, name, role in [(325,"ĐẶT MÓN","Producer"),(955,"KAFKA","Broker"),(1560,"ỨNG DỤNG BẾP","Consumer")]:
        c.text((x,713),name,29,INK,True,"mm")
        c.text((x,755),role,25,MUTED,False,"mm")
    if not broker_on:
        c.pill((790,265,1120,315),"NƠI NHẬN ĐANG DỪNG","#F7DFD5",RED,23)
    elif not consumer_on:
        c.pill((1310,265,1810,315),"BÊN ĐỌC TẠM THỜI KHÔNG CHẠY","#E8E9E4",MUTED,23)


def evidence(c, v, data, phase):
    refs = v["refs"]
    selected = [data["observations"][i] for i in refs]
    c.text((110,265),"ĐỐI CHIẾU CÙNG MỘT MÃ ĐƠN",24,TEAL,True)
    show_first_only = phase == 0 or (v.get("defer_results") and phase == 1)
    visible = selected[:1] if show_first_only else selected[:2]
    for n, event in enumerate(visible):
        x = 170+n*860
        c.d.rounded_rectangle((x,335,x+720,760),radius=28,fill=WHITE,outline=LINE,width=3)
        ok = event["event"] in ("SENT","RECEIVED")
        c.tick(x+70,400,ok)
        label = {"SENT":"Bên gửi ghi nhận", "RECEIVED":"Bên nhận đọc được", "SEND_FAILED":"Bên gửi báo lỗi"}.get(event["event"], event["event"])
        c.text((x+125,379),label,34,INK,True)
        c.text((x+55,472),event["orderId"],76,TEAL if ok else RED,True)
        c.text((x+55,581),event["event"],31,MUTED,True)
        c.wrap((x+55,638),event["value"],610,26,MUTED,limit=2)
    if len(selected)==1:
        c.broker(1210,390,False)


def timeline(c, v, data, phase):
    titles = ["BẾP ĐÃ DỪNG", "GỬI ĐƯỢC ĐƠN", "MỞ LẠI BẾP", "ĐỌC ĐÚNG ĐƠN"]
    xs = [255,725,1195,1665]
    c.d.line((255,460,1665,460),fill=LINE,width=9)
    for i,(x,ref) in enumerate(zip(xs,v["refs"])):
        if i > phase + 1:
            c.d.ellipse((x-24,436,x+24,484),fill=LINE)
            continue
        event = data["observations"][ref]
        color = MUTED if i==0 else TEAL
        c.d.ellipse((x-58,402,x+58,518),fill=color)
        c.text((x,460),str(i+1),44,WHITE,True,"mm")
        c.text((x,565),titles[i],27,INK,True,"mm")
        if event["orderId"] != "-":
            c.ticket(x-95,625,event["orderId"],small=True,fill="#FFF2D9")
    c.text((960,325),"Giữ cùng một Kafka và dữ liệu của lượt thử",33,TEAL,True,"mm")


def comparison(c, v, data, phase):
    headers = ["ĐIỀU KIỆN", "BÊN GỬI", "BÊN NHẬN"]
    for x,h in zip([135,820,1370],headers): c.text((x,280),h,27,TEAL,True)
    rows = [("Cả ba bên đang chạy","Gửi được","Đọc được"),("Bếp tạm dừng","Gửi được","Đọc sau khi mở lại"),("Kafka dừng","Báo lỗi","Không kết luận xử lý")]
    # Các mốc bắt buộc có trong bằng chứng của ba điều kiện.
    required = {"SENT","RECEIVED","CONSUMER_STOPPED","BROKER_STOPPED","SEND_FAILED"}
    if not required.issubset({data["observations"][i]["event"] for i in v["refs"]}):
        raise ValueError("Bảng đối chiếu thiếu bằng chứng")
    for i,row in enumerate(rows):
        if i > phase:
            continue
        y=360+i*142
        c.d.rounded_rectangle((95,y,1825,y+115),radius=20,fill=WHITE if i%2==0 else PALE)
        c.text((135,y+34),row[0],35,INK,True)
        c.tick(763,y+57,i!=2)
        c.text((820,y+34),row[1],33,INK)
        c.text((1370,y+34),row[2],30,INK)


def cards(c, v, phase):
    items=v["items"]
    gap=44
    width=(1730-gap*(len(items)-1))/len(items)
    for i,item in enumerate(items):
        x=95+i*(width+gap)
        c.d.rounded_rectangle((x,340,x+width,730),radius=28,fill=WHITE,outline=LINE,width=3)
        c.d.ellipse((x+32,375,x+112,455),fill=TEAL if i<=phase else PALE)
        c.text((x+72,415),str(i+1),36,WHITE if i<=phase else TEAL,True,"mm")
        c.wrap((x+35,495),item["title"],width-70,38,INK,True,limit=2)
        c.wrap((x+35,608),item["detail"],width-70,29,MUTED,limit=3)


def receipt(c, v, phase):
    c.broker(220,390,True)
    c.d.rounded_rectangle((720,325,1190,730),radius=26,fill=PALE)
    c.text((955,353),"ĐƠN CÒN ĐƯỢC LƯU",26,TEAL,True,"mm")
    c.ticket(785,405,v.get("order","ĐƠN HÀNG"),fill="#FFF2D9")
    c.arrow(550,505,760,505)
    c.text((1320,380),"Dữ liệu còn được giữ",37,INK,True)
    c.wrap((1320,454),"Consumer quay lại có thể đọc theo cấu hình phù hợp.",450,32,MUTED)
    if phase >= 2:
        c.pill((1270,650,1770,715),"KHÔNG GIỮ MÃI MÃI","#F7DFD5",RED,26)


def outcome(c, v, phase):
    c.ticket(175,345,v.get("order","MỘT ĐƠN HÀNG"),fill="#FFF2D9")
    if phase == 0:
        c.arrow(555,450,1000,450)
        c.broker(1060,345,True)
        c.text((1200,680),"Nơi nhận và lưu dữ liệu",31,TEAL,True,"mm")
        return
    c.arrow(555,450,760,450)
    for x,title,body,ok in [(800,"ĐÃ GỬI VÀO KAFKA","Kết quả của thao tác gửi",True),(800,"NGHIỆP VỤ ĐÃ XONG?","Cần bằng chứng xử lý riêng",False)]:
        if not ok and phase < 2:
            continue
        y=330 if ok else 590
        c.d.rounded_rectangle((x,y,1775,y+180),radius=26,fill=WHITE,outline=LINE,width=3)
        if ok:
            c.tick(x+65,y+85,True)
        else:
            c.d.ellipse((x+35,y+55,x+95,y+115),fill="#E7EBE5")
            c.text((x+65,y+85),"?",39,MUTED,True,"mm")
        c.text((x+125,y+40),title,36,TEAL if ok else MUTED,True)
        c.text((x+125,y+100),body,29,MUTED)


def render(story, scene, number, data, phase=1):
    c=Canvas()
    v=scene["visual"]
    c.text((86,43),"KAFKA  /  TỪ MỘT ĐƠN HÀNG",25,TEAL,True)
    c.text((1820,43),f"BÀI 01 · {number:02}",25,MUTED,True,"ra")
    c.wrap((86,112)," ".join(scene["title"]),1745,60,INK,True,limit=2)
    kind=v["layout"]
    if kind=="journey": journey(c,v,phase)
    elif kind=="evidence":
        if v.get("defer_results") and phase == 0:
            journey(c,{"broker_on":v.get("starting_state")!="broker_off","consumer_on":True},0)
        else:
            evidence(c,v,data,phase)
    elif kind=="timeline": timeline(c,v,data,phase)
    elif kind=="comparison": comparison(c,v,data,phase)
    elif kind=="receipt": receipt(c,v,phase)
    elif kind=="outcome": outcome(c,v,phase)
    elif scene["id"]=="first-guide":
        journey(c,{"broker_on":True,"consumer_on":phase>=1,"consumer_label":"CHƯA BẬT","order":"DH-001" if phase==2 else None},phase)
    elif kind=="exercise":
        journey(c,{"broker_on":True,"consumer_on":phase==2,"order":"DH-TU-LAM" if phase>=1 else None},phase)
    elif scene["id"]=="investigate":
        journey(c,{"broker_on":True,"consumer_on":True},phase)
        x=[955,325,1560][phase]
        c.d.ellipse((x-182,300,x+182,674),outline=ORANGE,width=8)
        c.pill((x-115,265,x+115,313),"KIỂM TRA",ORANGE,INK,23)
    elif kind in ("guide","decision","steps"): cards(c,v,phase)
    else: raise ValueError(f"Bố cục không hỗ trợ: {kind}")
    command=v.get("command")
    if v.get("phase_commands"):
        command=v["phase_commands"][phase]
    if command:
        c.d.rounded_rectangle((420,776,1500,842),radius=18,fill=INK)
        c.text((960,809),command,29,WHITE,True,"mm")
    else:
        c.text((960,819),v.get("caption","Sơ đồ minh họa"),26,MUTED,False,"mm")
    c.d.rounded_rectangle((86,882,1834,995),radius=24,fill=PALE)
    c.wrap((119,906),scene["takeaway"],1680,36,INK,True,limit=2)
    c.text((90,1031),"KHUNG HÌNH THỬ · CHƯA CÓ GIỌNG ĐỌC",20,MUTED)
    c.text((1820,1031),"github.com/namgcp/backend-lab" if v.get("show_source") else "Sơ đồ giải thích" if kind not in ("evidence","timeline","comparison") else "Kết quả đối chiếu từ lab Spring",20,MUTED,False,"ra")
    c.d.rounded_rectangle((86,1058,1834,1064),radius=3,fill=LINE)
    c.d.rounded_rectangle((86,1058,86+1748*number/len(story["scenes"]),1064),radius=3,fill=TEAL)
    return c.im
