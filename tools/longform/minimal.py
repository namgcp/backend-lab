"""Khung hình ít chữ: hành động và đối tượng mang nội dung, lời đọc giải thích."""
import math
import re
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
INK = "#F5F1DF"
TEAL = "#62D6BC"
GOLD = "#FFBD76"
RED = "#FF887D"
DIM = "#58717C"
PANEL = "#173B47"


class Canvas:
    def __init__(self):
        self.im = Image.new("RGB", (1920,1080))
        d=ImageDraw.Draw(self.im)
        for y in range(1080):
            t=y/1079
            d.line((0,y,1920,y),fill=(int(6+8*t),int(22+18*t),int(31+18*t)))
        glow=Image.new("RGBA",self.im.size,(0,0,0,0))
        g=ImageDraw.Draw(glow)
        g.ellipse((510,150,1370,990),fill=(27,125,113,52))
        self.im=Image.alpha_composite(self.im.convert("RGBA"),glow.filter(ImageFilter.GaussianBlur(95))).convert("RGB")
        self.d=ImageDraw.Draw(self.im)
        self.words=[]

    def text(self,xy,value,size=35,color=INK,bold=False,anchor="mm"):
        value=str(value)
        self.words.extend(re.findall(r"\S+",value))
        f=ImageFont.truetype(BOLD if bold else FONT,size)
        if f.getlength(value)>1770:
            raise ValueError(f"Dòng chữ quá dài: {value}")
        self.d.text(xy,value,font=f,fill=color,anchor=anchor)

    def check(self,x,y,ok=True,question=False):
        color=DIM if question else TEAL if ok else RED
        self.d.ellipse((x-42,y-42,x+42,y+42),fill=PANEL,outline=color,width=4)
        if question:
            self.text((x,y),"?",53,color,True)
        elif ok:
            self.d.line((x-21,y,x-4,y+20,x+24,y-21),fill=color,width=9)
        else:
            self.d.line((x-20,y-20,x+20,y+20),fill=color,width=8)
            self.d.line((x+20,y-20,x-20,y+20),fill=color,width=8)

    def arrow(self,x1,y,x2,active=True):
        color=TEAL if active else DIM
        if active:
            self.d.line((x1,y,x2,y),fill=color,width=8)
        else:
            for x in range(x1,x2,36): self.d.line((x,y,min(x+17,x2),y),fill=color,width=6)
        self.d.polygon([(x2,y),(x2-25,y-17),(x2-25,y+17)],fill=color)

    def ticket(self,x,y,order="DH-001",scale=1):
        w,h=int(205*scale),int(128*scale)
        self.d.rounded_rectangle((x+8,y+12,x+w+8,y+h+12),radius=17,fill="#06171D")
        self.d.rounded_rectangle((x,y,x+w,y+h),radius=17,fill="#FFE4BA")
        self.d.line((x+20,y+h*.45,x+w-20,y+h*.45),fill="#C9AD83",width=2)
        self.text((x+w/2,y+h*.26),order,int(29*scale),"#173B47",True)
        self.d.arc((x+w*.3,y+h*.53,x+w*.7,y+h*.9),0,180,fill="#D06F35",width=max(3,int(5*scale)))
        self.d.line((x+w*.3,y+h*.71,x+w*.7,y+h*.71),fill="#D06F35",width=max(2,int(3*scale)))

    def phone(self,x,y,active=True):
        edge=TEAL if active else DIM
        self.d.rounded_rectangle((x,y,x+220,y+320),radius=34,fill="#102D38",outline=edge,width=7)
        self.d.rounded_rectangle((x+20,y+37,x+200,y+280),radius=16,fill=PANEL)
        self.d.line((x+82,y+18,x+138,y+18),fill=edge,width=5)
        self.d.arc((x+50,y+99,x+170,y+194),0,180,fill=GOLD,width=9)
        self.d.line((x+50,y+147,x+170,y+147),fill=GOLD,width=5)
        for dx in (78,110,142): self.d.arc((x+dx-8,y+67,x+dx+8,y+110),70,270,fill=GOLD,width=3)
        self.d.rounded_rectangle((x+59,y+226,x+161,y+259),radius=16,fill=edge)
        self.d.polygon([(x+101,y+233),(x+101,y+252),(x+121,y+242)],fill="#102D38")

    def broker(self,x,y,active=True,order=None):
        color=TEAL if active else RED
        self.d.rounded_rectangle((x+9,y+14,x+309,y+314),radius=30,fill="#06171D")
        self.d.rounded_rectangle((x,y,x+300,y+300),radius=30,fill=PANEL,outline=color,width=7)
        self.text((x+150,y+44),"KAFKA",41,color,True)
        for i in range(3):
            a=y+96+i*54
            self.d.rounded_rectangle((x+34,a,x+266,a+38),radius=10,fill="#214E58" if active else "#44383D")
            self.d.ellipse((x+49,a+12,x+63,a+26),fill=color)
            self.d.line((x+85,a+19,x+239,a+19),fill=color,width=3)
        if order: self.ticket(x+48,y+131,order)
        if not active: self.check(x+150,y+172,False)

    def kitchen(self,x,y,active=True,show_pause=True):
        edge=TEAL if active else DIM
        self.d.rounded_rectangle((x,y+55,x+300,y+278),radius=20,fill=PANEL,outline=edge,width=6)
        self.d.polygon([(x-17,y+60),(x+38,y),(x+262,y),(x+317,y+60)],fill=edge)
        for i in range(6): self.d.rectangle((x+i*50,y+60,x+i*50+47,y+103),fill=GOLD if active and i%2==0 else "#31515B")
        self.d.arc((x+87,y+133,x+213,y+212),0,180,fill=GOLD if active else DIM,width=9)
        self.d.line((x+87,y+172,x+213,y+172),fill=GOLD if active else DIM,width=5)
        self.d.rectangle((x+20,y+226,x+280,y+250),fill=edge)
        if not active and show_pause:
            self.d.ellipse((x+103,y+125,x+197,y+219),fill="#102630",outline=DIM,width=3)
            self.d.rectangle((x+130,y+151,x+142,y+193),fill=INK)
            self.d.rectangle((x+159,y+151,x+171,y+193),fill=INK)

    def clock(self,x,y,size=120):
        self.d.ellipse((x-size,y-size,x+size,y+size),outline=GOLD,width=10)
        self.d.line((x,y-size*.64,x,y,x+size*.53,y+size*.25),fill=INK,width=9)

    def folder(self,x,y):
        self.d.rounded_rectangle((x,y+45,x+340,y+255),radius=25,fill=PANEL,outline=TEAL,width=6)
        self.d.rounded_rectangle((x+8,y+10,x+150,y+74),radius=16,fill=TEAL)


def flow(c,v,phase,roles=False):
    on=v.get('broker_on',True)
    reading=v.get('consumer_on',True)
    c.phone(220,350)
    c.broker(810,350,on,v.get('order') if phase>=1 and on else None)
    c.kitchen(1410,365,reading)
    c.arrow(480,510,770,on)
    c.arrow(1150,510,1370,on and reading)
    if v.get('order') and phase==0: c.ticket(495,420,v['order'])
    if v.get('order') and phase==2 and on and reading:
        c.ticket(1455,205,v['order'])
        c.check(1655,330)
    if roles:
        for x,t in [(330,'Producer'),(960,'Broker'),(1560,'Consumer')]: c.text((x,760),t,40,INK,True)
    elif not reading:
        c.text((1560,742),'Tạm dừng',34,DIM,True)


def results(c,v,data,phase):
    if v.get('defer_results') and phase==0:
        flow(c,{'broker_on':v.get('starting_state')!='broker_off','consumer_on':True},0)
        return
    refs=v['refs']
    n=1 if phase==0 or v.get('defer_results') and phase==1 else min(2,len(refs))
    for i,ref in enumerate(refs[:n]):
        e=data['observations'][ref]
        x=330+i*950
        if i==0: c.phone(x,300)
        else: c.kitchen(x-40,330)
        c.ticket(x-30,695,e['orderId'],1.4)
        c.check(x+250,800,e['event']!='SEND_FAILED')
        c.text((x+110,940),'Lỗi' if e['event']=='SEND_FAILED' else 'Gửi' if e['event']=='SENT' else 'Đọc',40,RED if e['event']=='SEND_FAILED' else TEAL,True)
    if len(refs)==1: c.broker(1190,375,False)


def actions(c,scene,v,phase,data):
    id=scene['id']; layout=v['layout']
    if id=='first-guide':
        flow(c,{'broker_on':True,'consumer_on':phase>=1,'order':'DH-001' if phase==2 else None},phase)
    elif layout=='exercise':
        flow(c,{'broker_on':True,'consumer_on':phase==2,'order':'DH-TU-LAM' if phase>=1 else None},phase)
    elif layout=='evidence': results(c,v,data,phase)
    elif layout=='journey':
        copy=dict(v)
        if id=='predict' and phase==0: copy['consumer_on']=True
        flow(c,copy,phase,id in ('roles','recap'))
    elif layout=='outcome':
        c.ticket(220,420,'DH-001',1.3)
        c.arrow(565,510,835)
        c.broker(880,350,True,'DH-001' if phase>=1 else None)
        if phase>=1: c.check(1200,350)
        if phase>=2:
            c.kitchen(1450,365,True)
            c.check(1600,760,question=True)
    elif layout=='timeline':
        c.d.line((260,570,1640,570),fill=DIM,width=8)
        for i,x in enumerate([260,720,1180,1640]):
            c.d.ellipse((x-17,553,x+17,587),fill=TEAL if i<=phase+1 else DIM)
        c.kitchen(110,220,False)
        if phase>=1: c.kitchen(1030,220,True)
        ref=v['refs'][1 if phase<2 else 3]
        c.ticket([615,930,1535][phase],635,data['observations'][ref]['orderId'])
        if phase==2: c.check(1660,835)
    elif layout=='receipt':
        c.d.rounded_rectangle((560,230,1390,850),radius=34,fill=PANEL,outline=TEAL,width=7)
        c.d.line((975,260,975,815),fill=DIM,width=5)
        c.ticket(675,430,v.get('order','DH-002'),1.5)
        c.clock(1230,530,100)
        if phase==2:
            c.text((1225,745),'∞',100,DIM)
            c.d.line((1165,785,1290,710),fill=RED,width=9)
    elif layout=='comparison':
        conditions=[{'broker_on':True,'consumer_on':True,'order':'DH-001'}, {'broker_on':True,'consumer_on':False,'order':'DH-002'}, {'broker_on':False,'consumer_on':True}]
        flow(c,conditions[phase],2)
        c.text((960,855),['Cùng chạy','Bếp nghỉ','Kafka nghỉ'][phase],44,INK,True)
    elif id=='investigate':
        flow(c,{},phase)
        x=[960,330,1560][phase]
        c.d.ellipse((x-195,290,x+195,720),outline=GOLD,width=10)
        c.d.line((x+145,670,x+230,770),fill=GOLD,width=18)
    elif id=='problem':
        c.phone(280,350)
        c.kitchen(1320,365,False)
        c.arrow(545,510,1280,False)
        c.ticket([620,820,960][phase],660,'DH-001')
        c.text((960,380),'?',150,GOLD,True)
    elif id=='prepare':
        c.d.rounded_rectangle((410,245,1510,805),radius=35,fill=PANEL,outline=DIM,width=8)
        c.d.polygon([(410,805),(1510,805),(1620,865),(300,865)],fill=DIM)
        if phase==0: c.folder(790,360); c.text((960,725),'Spring',43,TEAL,True)
        elif phase==1: c.broker(810,340);c.text((960,725),'Docker',43,TEAL,True)
        else: c.kitchen(810,340);c.text((960,725),'Tự thử',43,TEAL,True)
    elif id=='cleanup':
        c.folder(785,350)
        if phase==0:
            c.ticket(850,440,'DH-001')
            c.text((960,760),'Lab 01',45,INK,True)
        elif phase==1:
            c.d.line((870,415,1060,615),fill=RED,width=12)
            c.d.line((1060,415,870,615),fill=RED,width=12)
        else: c.text((960,760),'Xóa dữ liệu',44,RED,True)
    elif id=='tradeoff':
        if phase==0: c.clock(960,510,210)
        elif phase==1: c.folder(790,350);c.ticket(850,445,'DH-001')
        else:
            c.d.line((810,680,1090,370),fill=GOLD,width=55)
            c.d.arc((1020,260,1220,460),35,300,fill=GOLD,width=45)
        c.text((960,850),['Thời điểm','Lưu lại','Vận hành'][phase],48,INK,True)
    else: raise ValueError(f'Cảnh chưa có hành động: {id}')


def render(story,scene,number,data,phase=1,canvas=None):
    c=canvas if canvas is not None else Canvas(); v=scene['visual']
    title=v.get('short_title','')
    if title: c.text((960,105),title,69,INK,True)
    actions(c,scene,v,phase,data)
    command=(v.get('phase_commands') or [v.get('command')]*3)[phase]
    if command:
        c.d.rounded_rectangle((420,970,1500,1038),radius=24,fill=PANEL)
        c.text((960,1004),command,29,TEAL,True)
    if v.get('show_source') and scene['id'] in ('prepare','recap'):
        c.text((960,1015),'github.com/namgcp/backend-lab',28,INK)
    # Mã cảnh để đối chiếu ở trang duyệt; không dùng đoạn mô tả dài trên hình.
    c.text((1845,45),f'{number:02}',25,DIM)
    if len(c.words)>18:
        raise ValueError(f"Cảnh {number} có {len(c.words)} từ trên hình, vượt18")
    return c.im, len(c.words)
