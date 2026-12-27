"""Original procedural motion graphics. All quoted logs come from supplied evidence."""
import json
import math
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "artifacts"
W, H, FPS = 1080, 1920, 30
BG, INK, LIGHT, MUTED = "#F4F0E6", "#18323D", "#FFFCF5", "#596B70"
TEAL, ORANGE, GRID, PALE = "#116E63", "#D45B2F", "#DEDCD1", "#DDE9DC"
SAFE = (64, 110, 926, 1618)


@lru_cache(None)
def font(size, bold=False):
    return ImageFont.truetype(f"/System/Library/Fonts/Supplemental/Arial{' Bold' if bold else ''}.ttf", size)


def text(d, x, y, value, size=40, color=INK, bold=False, center=False):
    f = font(size, bold)
    if center:
        x -= d.textlength(value, font=f) / 2
    bounds = d.textbbox((round(x),round(y)),value,font=f,anchor="lt")
    assert bounds[0] >= SAFE[0] and bounds[2] <= SAFE[2] and bounds[1] >= SAFE[1]-10 and bounds[3] <= SAFE[3], (value,bounds)
    d.text((round(x), round(y)), value, font=f, fill=color, anchor="lt")


def wrap(d, value, width=780, size=46):
    lines, line = [], ""
    for word in value.split():
        test = (line + " " + word).strip()
        if d.textlength(test, font=font(size, True)) > width and line:
            lines.append(line)
            line = word
        else:
            line = test
    return lines + [line]


def rr(d, box, fill=LIGHT, outline=INK, radius=28, width=3):
    d.rounded_rectangle(tuple(round(v) for v in box), radius=radius, fill=fill, outline=outline, width=width)


def arrow(d, a, b, color=TEAL, width=7, progress=1):
    x, y = a
    ex, ey = x + (b[0]-x)*progress, y + (b[1]-y)*progress
    d.line((x, y, ex, ey), fill=color, width=width)
    angle = math.atan2(ey-y, ex-x)
    points = [(ex, ey)] + [(ex-21*math.cos(angle+s*.55), ey-21*math.sin(angle+s*.55)) for s in [-1,1]]
    d.polygon(points, fill=color)


def ease(v):
    v = max(0, min(1, v))
    return v*v*(3-2*v)


def bowl(d, x, y, scale=1, color=ORANGE):
    s = scale
    d.pieslice((x-66*s, y-28*s, x+66*s, y+70*s), 0, 180, fill=color)
    d.line((x-68*s, y+20*s, x+68*s, y+20*s), fill=color, width=max(2,int(6*s)))
    d.line((x-24*s,y+66*s,x+24*s,y+66*s),fill=color,width=max(2,int(7*s)))
    for offset in [-25,0,25]:
        d.arc((x+(offset-8)*s,y-66*s,x+(offset+8)*s,y-15*s),80,265,fill=color,width=max(2,int(4*s)))


def ticket(d, x, y, scale=1, label=True):
    w, h = 300*scale, 220*scale
    rr(d,(x+8,y+10,x+w+8,y+h+10),fill="#C9C9BC",outline=None,radius=12)
    rr(d,(x,y,x+w,y+h),fill=LIGHT,outline=ORANGE,radius=12,width=3)
    for n in range(1,8):
        d.ellipse((x+n*w/8-6*scale,y+h-5*scale,x+n*w/8+6*scale,y+h+7*scale),fill=BG)
    if label:
        text(d,x+22*scale,y+23*scale,"ĐƠN ĐỒ ĂN",round(23*scale),MUTED,True)
        text(d,x+22*scale,y+70*scale,"DH-001",round(45*scale),ORANGE,True)
        text(d,x+22*scale,y+137*scale,"Phở bò",round(33*scale),INK,True)
    else:
        for n in range(3):
            d.line((x+20*scale,y+(45+n*45)*scale,x+w-20*scale,y+(45+n*45)*scale),fill=ORANGE,width=max(2,round(7*scale)))


def phone(d,x,y,s=1):
    rr(d,(x,y,x+270*s,y+480*s),INK,INK,36)
    rr(d,(x+13*s,y+17*s,x+257*s,y+462*s),LIGHT,LIGHT,26)
    rr(d,(x+85*s,y+22*s,x+185*s,y+43*s),INK,INK,8)
    bowl(d,x+135*s,y+180*s,s)
    text(d,x+135*s,y+282*s,"Phở bò",round(34*s),INK,True,True)
    rr(d,(x+32*s,y+357*s,x+238*s,y+425*s),ORANGE,ORANGE,15)
    text(d,x+135*s,y+376*s,"ĐẶT MÓN",round(24*s),LIGHT,True,True)


def kitchen(d,x,y,s=1,closed=False):
    rr(d,(x,y+70*s,x+300*s,y+350*s),LIGHT,INK,12)
    d.polygon([(x-12*s,y+70*s),(x+30*s,y),(x+270*s,y),(x+312*s,y+70*s)],fill=INK)
    for n in range(6):
        d.rectangle((x+n*50*s,y+70*s,x+(n+1)*50*s,y+108*s),fill=ORANGE if n%2==0 else LIGHT)
    if closed:
        rr(d,(x+25*s,y+128*s,x+275*s,y+298*s),GRID,INK,4)
        for n in range(5):
            d.line((x+30*s,y+(145+n*30)*s,x+270*s,y+(145+n*30)*s),fill=MUTED,width=2)
        text(d,x+150*s,y+204*s,"ĐÃ TẮT",round(32*s),INK,True,True)
    else:
        bowl(d,x+150*s,y+202*s,s,TEAL)
    d.line((x-20*s,y+353*s,x+320*s,y+353*s),fill=INK,width=round(8*s))


def pill(d,x,y,label,fill=PALE,color=TEAL,size=27):
    w=d.textlength(label,font=font(size,True))+34
    rr(d,(x,y,x+w,y+size+25),fill,None,12)
    text(d,x+17,y+12,label,size,color,True)


def node(d,y,label,sub,active=False):
    rr(d,(220,y,866,y+152),TEAL if active else LIGHT,TEAL if active else INK,25)
    color=LIGHT if active else INK
    text(d,260,y+26,label,46,color,True)
    text(d,260,y+94,sub,28,color)


def flow(d,t,active=0):
    for n,(y,label,sub) in enumerate([(560,"ĐẶT MÓN","Chương trình gửi"),(850,"KAFKA","Nhận và lưu dữ liệu"),(1140,"BẾP","Chương trình nhận")]):
        node(d,y,label,sub,n==active)
        text(d,91,y+48,["GỬI","LƯU","LẤY"][n],29,TEAL if n==active else MUTED,True)
    arrow(d,(543,725),(543,831),TEAL,6)
    arrow(d,(543,1016),(543,1121),TEAL,6)
    phase=(t*.28)%1
    if active in [0,1]:
        cy=748+72*ease(phase)
    else:
        cy=1032+68*ease(phase)
    rr(d,(521,cy-17,565,cy+17),ORANGE,ORANGE,5)


def background(scene,index):
    im=Image.new("RGB",(W,H),BG)
    d=ImageDraw.Draw(im)
    for x in range(38,W,44):
        for y in range(34,H,44):
            d.ellipse((x,y,x+2,y+2),fill=GRID)
    # Empty right/bottom margins are deliberate Shorts UI clearance.
    d.rectangle((0,0,13,H),fill=TEAL)
    text(d,76,114,"KAFKA",32,INK,True)
    text(d,218,120,"/ HỌC TỪ MỘT ĐƠN ĐỒ ĂN",22,MUTED,True)
    pill(d,790,103,"01",INK,LIGHT,27)
    d.line((76,176,914,176),fill=INK,width=2)
    text(d,76,222,scene["label"],26,TEAL,True)
    for j,line in enumerate(scene["title"]):
        size=74
        while d.textlength(line,font=font(size,True))>838:
            size-=1
        text(d,72,290+j*90,line,size,INK,True)
    tag="TRÍCH LOG CHẠY THẬT" if scene["id"]=="proof" else "SƠ ĐỒ MINH HỌA"
    pill(d,76,1358,tag,INK if scene["id"]=="proof" else PALE,LIGHT if scene["id"]=="proof" else TEAL,23)
    return im


def frame(scene,index,local,absolute,timeline,evidence):
    im=background(scene,index)
    clean=im.copy() if local<.35 else None
    d=ImageDraw.Draw(im)
    key=scene["id"]
    duration=scene["end"]-scene["start"]
    p=local/duration
    if key=="hook":
        phone(d,110,565,.95)
        kitchen(d,591,893,.90)
        # Animated dotted route raises the question without implying a direct call.
        for n in range(12):
            y=625+n*23
            d.ellipse((692,y,699,y+7),fill=ORANGE if n/12<ease(p*2) else GRID)
        text(d,690,535,"?",105,ORANGE,True,True)
        ticket(d,410+12*math.sin(local),720+12*math.sin(local*.8),.55)
        # Tap pulse is visual only; narration is the sole audio track.
        tap=(local%2)/2
        radius=14+tap*32
        if local<2:
            d.ellipse((239-radius,938-radius,239+radius,938+radius),outline=ORANGE,width=3)
        pill(d,111,1110,"CHƯƠNG TRÌNH ĐẶT MÓN",PALE,TEAL,24)
        pill(d,598,1271,"BẾP",PALE,TEAL,24)
    elif key=="cast":
        phone(d,120,568,.86)
        kitchen(d,578,690,.92)
        pill(d,112,1084,"BÊN GỬI",ORANGE,LIGHT,30)
        pill(d,578,1084,"BÊN NHẬN",TEAL,LIGHT,30)
        d.line((480,570,480,1124),fill=GRID,width=3)
        text(d,493,1224,"Hai chương trình riêng",42,INK,True,True)
    elif key=="send":
        flow(d,local,0)
    elif key=="store":
        # A retained receipt inside a journal is a metaphor, explicitly labeled.
        x,y=140,555
        rr(d,(x+22,y+20,874,1250),"#B9C6B8",None,25)
        rr(d,(x,y,852,1230),TEAL,TEAL,25)
        rr(d,(x+38,y+34,818,1196),LIGHT,None,12)
        d.rectangle((x+38,y+34,x+74,1196),fill=PALE)
        for n in range(7):
            yy=y+80+n*83
            d.arc((x-16,yy,x+60,yy+38),90,290,fill=INK,width=6)
        text(d,255,635,"KAFKA",64,TEAL,True)
        text(d,255,722,"NHẬN & LƯU DỮ LIỆU",27,MUTED,True)
        arrival=ease(local/1.25)
        ticket(d,300,850-60*(1-arrival),1.25)
        text(d,496,1150,"Ví như một cuốn sổ chung",27,TEAL,False,True)
    elif key=="take":
        node(d,550,"KAFKA","Đơn được lưu lại",True)
        # The request points from kitchen toward Kafka; the order returns to kitchen.
        arrow(d,(345,945),(345,744),INK,6,ease(local/1.1))
        text(d,140,815,"Bếp đọc",29,INK,True)
        arrow(d,(724,744),(724,945),ORANGE,6,ease((local-.7)/1.2))
        text(d,756,810,"Đơn",28,ORANGE,True)
        kitchen(d,235,970,.85)
        ticket(d,600,1030+8*math.sin(local),.8)
    elif key=="proof":
        rows=[evidence["log"][n] for n in scene["evidence_log_indices"]]
        for n,row in enumerate(rows):
            y=574+n*315
            rr(d,(76,y,914,y+262),INK,None,24)
            text(d,108,y+26,["BÊN ĐẶT MÓN","BÊN BẾP"][n],28,"#ABD6C5",True)
            text(d,108,y+79,f"+{row['giay']:.3f} s",29,"#D3DBD7")
            # Exact complete source line, including spaces; no synthesized terminal output.
            line=row["dong"]
            text(d,108,y+152,line,42,LIGHT,True)
            before=line.split("DH-001")[0]
            xx=108+d.textlength(before,font=font(42,True))
            length=d.textlength("DH-001",font=font(42,True))
            d.line((xx,y+205,xx+length*ease((local-n*.6)/.9),y+205),fill="#FFAE74",width=6)
        text(d,76,1222,"Nguồn: evidence.json",28,MUTED)
        text(d,76,1268,"Lần chạy "+evidence["run"],28,MUTED)
    elif key=="recap":
        flow(d,local,min(2,int(p*3)))
        text(d,493,462,"Không gọi trực tiếp nhau",32,TEAL,True,True)
    elif key=="question":
        kitchen(d,121,580,1.12,True)
        phone(d,621,576,.85)
        pill(d,114,1030,"TẮT TRƯỚC",INK,LIGHT,25)
        pill(d,616,1030,"ĐẶT SAU",ORANGE,LIGHT,25)
        text(d,493,1155,"Đơn có mất không?",65,ORANGE,True,True)
        text(d,493,1263,"Tập 02 · Bạn tự kiểm chứng",30,INK,True,True)
    if clean is not None:
        box=(64,515,926,1335)
        im.paste(Image.blend(clean.crop(box),im.crop(box),ease(local/.35)),box)
        d=ImageDraw.Draw(im)
    # Captions are tied to individual measured utterances, never guessed by scene length.
    beat=next((b for b in scene["beats"] if b["start"]<=absolute<b["end"]),scene["beats"][-1])
    lines=wrap(d,beat["text"])
    assert len(lines)<=2,(beat["text"],lines)
    rr(d,(64,1444,926,1608),INK,None,25)
    yy=1475 if len(lines)==2 else 1503
    for line in lines:
        text(d,495,yy,line,46,LIGHT,True,True)
        yy+=57
    # Chapter rail, well above bottom controls. No essential text beyond the safe zone.
    for n in range(len(timeline["scenes"])):
        x=76+n*106
        amount=1 if n<index else ease(p) if n==index else 0
        rr(d,(x,1660,x+87,1667),GRID,None,3)
        if amount>0:
            rr(d,(x,1660,x+max(6,87*amount),1667),TEAL,None,3)
    return im


def stamp(s):
    ms=round(s*1000)
    h,ms=divmod(ms,3600000)
    m,ms=divmod(ms,60000)
    sec,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{sec:02},{ms:03}"


def main():
    timeline=json.loads((OUT/"timeline.json").read_text())
    evidence=json.loads((ROOT.parent/"evidence.json").read_text())
    scenes=timeline["scenes"]
    subtitles=[]
    d=ImageDraw.Draw(Image.new("RGB",(W,H)))
    for s in scenes:
        for b in s["beats"]:
            lines=wrap(d,b["text"])
            assert len(lines)<=2
            assert max(d.textlength(line,font=font(46,True)) for line in lines)<=780
            subtitles.append(f"{len(subtitles)+1}\n{stamp(b['start'])} --> {stamp(b['end'])}\n"+"\n".join(lines))
    (OUT/"subtitles.vi.srt").write_text("\n\n".join(subtitles)+"\n",encoding="utf-8")
    # Save full size frames, plus contact sheet, before the expensive encode.
    review=OUT/"frames"
    review.mkdir(exist_ok=True)
    thumbs=[]
    for i,s in enumerate(scenes):
        t=(s["start"]+s["end"])/2
        im=frame(s,i,t-s["start"],t,timeline,evidence)
        im.save(review/f"{i+1:02}-{s['id']}.png")
        thumb=im.resize((270,480),Image.Resampling.LANCZOS)
        thumbs.append(thumb)
    sheet=Image.new("RGB",(1080,960),BG)
    for i,im in enumerate(thumbs):
        sheet.paste(im,((i%4)*270,(i//4)*480))
    sheet.save(OUT/"storyboard.jpg",quality=95)
    if "--preview" in sys.argv:
        print("Previews and subtitle layout checks passed.")
        return
    ff=imageio_ffmpeg.get_ffmpeg_exe()
    # Normalize clean narration; no music or generated sound bed.
    subprocess.run([ff,"-hide_banner","-loglevel","error","-y","-i",str(OUT/"narration-raw.wav"),
        "-af","loudnorm=I=-16:TP=-1.5:LRA=7","-ar","48000","-c:a","pcm_s24le",str(OUT/"narration-hai-dang.wav")],check=True)
    frames=math.ceil(timeline["duration"]*FPS)
    args=[ff,"-hide_banner","-loglevel","warning","-y","-f","rawvideo","-vcodec","rawvideo","-pix_fmt","rgb24",
          "-s",f"{W}x{H}","-r",str(FPS),"-i","pipe:0","-i",str(OUT/"narration-hai-dang.wav"),
          "-map","0:v:0","-map","1:a:0","-c:v","libx264","-preset","fast","-crf","18","-pix_fmt","yuv420p",
          "-c:a","aac","-b:a","192k","-ar","48000","-af","apad","-t",str(frames/FPS),
          "-movflags","+faststart","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",str(OUT/"video.mp4")]
    with (OUT/"encode.log").open("w") as log:
        proc=subprocess.Popen(args,stdin=subprocess.PIPE,stderr=log)
        try:
            index=0
            for f in range(frames):
                t=f/FPS
                while index<len(scenes)-1 and t>=scenes[index]["end"]:
                    index+=1
                im=frame(scenes[index],index,t-scenes[index]["start"],t,timeline,evidence)
                proc.stdin.write(im.tobytes())
                if f%300==0:
                    print(f"Rendering {f}/{frames} frames",flush=True)
        finally:
            proc.stdin.close()
        assert proc.wait()==0,"Encoding failed; inspect encode.log"
    (OUT/"production.json").write_text(json.dumps({"frames":frames,"fps":FPS,"duration":frames/FPS,"resolution":[W,H],
        "source_evidence_run":evidence["run"],"source_evidence_log_indices":[1,2],"music":False,"essential_content_safe_box":SAFE},indent=2))
    print(f"Rendered {frames/FPS:.3f} seconds",flush=True)


if __name__=="__main__":
    main()
