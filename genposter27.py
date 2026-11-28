"""Deterministic 2048px news graphic, reduced to the competition's 1024px PNG."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math

ROOT = Path(__file__).resolve().parent
W = H = 2048
NAVY = (7, 15, 28); PANEL = (13, 27, 42); PANEL2 = (17, 35, 51)
WHITE = (235, 239, 232); MUTED = (145, 160, 166); AMBER = (247, 177, 66)
GOLD = (255, 208, 93); CYAN = (75, 215, 207); GREY = (76, 93, 103)
RED = (215, 93, 72)
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

def font(size, bold=False, mono=False):
    return ImageFont.truetype(MONO if mono else (BOLD if bold else SANS), size)

def fit_text(d, value, max_width, size, minimum=15, bold=False, mono=False):
    while size > minimum and d.textbbox((0, 0), value, font=font(size, bold, mono))[2] > max_width:
        size -= 1
    return font(size, bold, mono)

def wrapped_headline(d, value, max_width, size=24, minimum=15):
    """Return a readable one or two line headline that stays left of its chip."""
    words = value.split()
    while size >= minimum:
        f = font(size, True)
        lines = []; current = ""
        for word in words:
            candidate = (current + " " + word).strip()
            if d.textbbox((0, 0), candidate, font=f)[2] <= max_width or not current:
                current = candidate
            else:
                lines.append(current); current = word
        if current: lines.append(current)
        if len(lines) <= 2:
            return f, lines
        size -= 1
    f = font(minimum, True)
    return f, [value]

def txt(d, xy, value, size, fill=WHITE, bold=False, mono=False, anchor=None):
    d.text(xy, value, font=font(size, bold, mono), fill=fill, anchor=anchor)

def rounded(d, box, fill, outline=None, radius=16, width=2):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def card(d, x, y, w, h, hour, tag, headline, sub, source):
    rounded(d, (x, y, x+w, y+h), PANEL, (37, 62, 75), 12, 2)
    d.rectangle((x, y, x+10, y+h), fill=AMBER)
    txt(d, (x+25, y+13), tag.upper(), 16, AMBER, True)
    chipw = d.textbbox((0,0), source, font=font(14, True))[2] + 22
    chip_left = x+w-chipw-13
    rounded(d, (chip_left, y+9, x+w-13, y+34), (39, 67, 79), None, 10)
    txt(d, (x+w-chipw/2-13, y+21), source, 14, CYAN, True, anchor="mm")
    # Reserve an 8px gap before the chip; headlines can use two lines.
    headline_width = chip_left - 8 - (x+25)
    f, lines = wrapped_headline(d, headline, headline_width)
    if len(lines) == 2:
        f, lines = wrapped_headline(d, headline, headline_width, 18, 15)
    d.multiline_text((x+25, y+36), "\n".join(lines), font=f, fill=(245, 245, 237),
                     spacing=1)
    txt(d, (x-18, y+h//2), hour, 15, AMBER, True, mono=True, anchor="rm")

def tanker(im, d):
    # Dusk sky and dark water behind a compact, readable cinematic hero.
    d.rectangle((1120, 205, 1965, 790), fill=(18, 38, 55))
    for y in range(205, 700, 18):
        # Deep navy at the horizon, warming toward the dusk sun.
        t = (y-205)/495
        c = (int(13 + 48*t), int(26 + 34*t), int(48 + 18*t))
        d.line((1120, y, 1965, y), fill=c, width=18)
    d.ellipse((1520, 300, 1630, 410), fill=(238, 157, 78))
    for y in range(680, 790, 15):
        d.line((1120, y, 1965, y), fill=(18, 44 + (y-680)//5, 58), width=3)
    # Amber radar sweep arc and glow.
    glow = Image.new("RGBA", im.size, (0,0,0,0)); gd = ImageDraw.Draw(glow)
    gd.arc((1200, 250, 1870, 920), 205, 308, fill=(247,177,66,255), width=20)
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(22)))
    d.arc((1200, 250, 1870, 920), 205, 308, fill=GOLD, width=8)
    # Hull mask and horizontal radial-style shading.
    hull = [(1210,560),(1290,525),(1780,525),(1890,584),(1805,665),(1305,665),(1240,620)]
    mask = Image.new("L", (W,H), 0); md = ImageDraw.Draw(mask); md.polygon(hull, fill=255)
    shade = Image.new("RGB", (W,H), (0,0,0)); sd = ImageDraw.Draw(shade)
    for yy in range(510, 690):
        t = abs(yy-600)/100
        col = (int(55-25*t), int(80-35*t), int(87-40*t))
        sd.line((1150, yy, 1910, yy), fill=col)
    im.paste(shade, mask=mask)
    d.line(hull + [hull[0]], fill=(180, 151, 96), width=4)
    # Superstructure, mast, funnel, portholes, and wake.
    d.rectangle((1435, 415, 1620, 545), fill=(35, 60, 69), outline=AMBER, width=3)
    d.rectangle((1470, 350, 1540, 415), fill=(38, 61, 69))
    d.line((1505, 350,1505,270), fill=CYAN, width=4); d.line((1505,285,1570,315), fill=CYAN, width=3)
    d.rectangle((1660, 450, 1725, 540), fill=(44, 48, 49))
    for x in range(1320, 1770, 75):
        d.ellipse((x, 573, x+27, 600), fill=(255, 187, 74), outline=(255, 224, 133), width=2)
    d.polygon([(1230,665),(1850,665),(1910,700),(1170,700)], fill=(25, 55, 72))
    for x in range(1190, 1900, 90): d.line((x,710,x+70,735), fill=(52,113,125), width=3)
    txt(d, (1505, 632), "PACIFIC ARCHER", 25, WHITE, True, anchor="mm")
    txt(d, (1145, 240), "CINEMATIC HERO  /  MARITIME SECURITY", 17, AMBER, True)
    txt(d, (1145, 735), "US disables Iran blockade runner", 31, WHITE, True)
    txt(d, (1145, 772), "A tanker intercept turns a strategic chokepoint into the day's clearest signal.", 17, (190, 204, 204))

def charts(d):
    # Seat arc: 130 dots distributed around a semicircle, with requested groups.
    x,y,w,h = 310,1280,790,250
    rounded(d,(x,y,x+w,y+h),PANEL,(37,62,75),14)
    txt(d,(x+25,y+22),"NZ PARLIAMENT  /  FINAL COUNT",18,CYAN,True)
    cx,cy,r=x+220,y+175,115
    for i in range(130):
        a=math.pi-(math.pi*i/129); px=cx+r*math.cos(a); py=cy-r*math.sin(a)
        c=AMBER if i<65 else GOLD if i<72 else GREY
        d.ellipse((px-6,py-6,px+6,py+6),fill=c)
    txt(d,(x+420,y+92),"65",52,AMBER,True,mono=True); txt(d,(x+515,y+110),"coalition",17,MUTED)
    txt(d,(x+420,y+151),"7",34,GOLD,True,mono=True); txt(d,(x+515,y+166),"gold",17,MUTED)
    txt(d,(x+615,y+92),"58",52,GREY,True,mono=True); txt(d,(x+710,y+110),"other",17,MUTED)
    txt(d,(x+615,y+151),"130 SEATS",20,WHITE,True,mono=True)
    # Candlesticks with volume glow.
    x2=1130; rounded(d,(x2,1280,1965,1530),PANEL,(37,62,75),14)
    txt(d,(x2+25,1302),"SHANGHAI  /  CS 300",18,CYAN,True); txt(d,(x2+620,1300),"+4.34%",31,AMBER,True,mono=True)
    base=1465
    for i,(o,c,hi,lo) in enumerate([(38,54,68,22),(50,42,65,30),(43,69,82,38),(62,75,91,54),(73,88,104,66),(87,108,125,76),(105,120,138,95)]):
        xx=x2+210+i*78
        d.line((xx,base-hi,xx,base-lo),fill=CYAN,width=4)
        d.rectangle((xx-18,base-max(o,c),xx+18,base-min(o,c)),fill=AMBER if c>=o else RED)
        d.rectangle((xx-18,base+25,xx+18,base+25+(i+2)*7),fill=(67,117,113))
    txt(d,(x2+25,1495),"volume +17.6%",17,AMBER,True,mono=True)

def draw():
    im=Image.new("RGBA",(W,H),NAVY+(255,)); d=ImageDraw.Draw(im)
    # restrained grid and safe margins
    for x in range(90,1970,110): d.line((x,180,x,1990),fill=(17,34,47),width=1)
    for y in range(180,1990,110): d.line((90,y,1970,y),fill=(17,34,47),width=1)
    d.line((90,158,1958,158),fill=AMBER,width=4)
    txt(d,(92,74),"THE LANTERN WIRE",38,CYAN,True)
    txt(d,(1955,78),"Friday 27 November 2026",25,WHITE,True,anchor="ra")
    txt(d,(92,190),"Friday 27 November 2026 · the world's news in one signal",27,MUTED)
    # Hour rail and labels, all within left margin.
    railx=150; d.line((railx,270,railx,1260),fill=(87,61,34),width=10)
    d.line((railx,270,railx,1260),fill=AMBER,width=3)
    for i in range(9):
        yy=270+i*124; d.ellipse((railx-11,yy-11,railx+11,yy+11),fill=AMBER)
        if i%3==0: txt(d,(railx-30,yy),f"{i*3:02d}:00",18,WHITE,True,mono=True,anchor="rm")
    txt(d,(97,1240),"UTC",18,AMBER,True)
    txt(d,(195,270),"HOUR RAIL",18,AMBER,True)
    tanker(im,d)
    # Fifteen compact cards in two clean columns.
    stories=[
      ("00:00","WELLINGTON","NZ final count lands","65 / 130 seats counted","NZ NEWS"),("02:00","GAZA","10 killed in Gaza","Abu Nada among the dead","FIELD"),
      ("04:00","KYIV","155 drones; 110 downed","Overnight air defence report","UKRAINE"),("05:30","SHANGHAI","CS 300 closes +4.34%","Asian equities extend rally","MARKETS"),
      ("07:00","MOMBASA","123 deaths reported","Coastal disaster response grows","AFRICA"),("08:30","BERLIN","EUR 556bn · 317–260","Bundestag budget vote","EUROPE"),
      ("10:00","NEW YORK","800,000 dark / 1,700 flights","Storm disrupts US northeast","WEATHER"),("11:30","CANADA","Bill 21 upheld","Top court ruling published","COURTS"),
      ("13:00","TOKYO","Inflation reaches 2.9%","Prices stay above target","JAPAN"),("14:30","LONDON","Migration: 77,000","New figures prompt debate","UK"),
      ("16:00","MELBOURNE","AFL flag: 44–18","A decisive grand final margin","SPORT"),("17:30","NEW DELHI","GDP growth at 6.5%","India keeps its pace","INDIA"),
      ("19:00","UGANDA","mRNA Ebola trial begins","Clinical research milestone","SCIENCE"),("21:00","BRASILIA","Jobless rate ties 5.1%","Brazil watches rates","BRAZIL"),
      ("23:00","DOHA","Qatar GP practice","Lights on under the floodlights","SPORT"),]
    for i,s in enumerate(stories):
        col=i%2; row=i//2; card(d,310+col*410,360+row*92,385,78,*s)
    charts(d)
    # Day in numbers LCD strip.
    rounded(d,(90,1560,1958,1770), (9,22,34), (103,74,35), 12)
    txt(d,(115,1588),"THE DAY IN NUMBERS",20,AMBER,True)
    nums=[("10","KILLED GAZA"),("+4.34%","CS 300"),("155","DRONES"),("EUR 556bn","BUNDESTAG"),("65/130","SEATS"),("77,000","MIGRATION")]
    for i,(n,l) in enumerate(nums):
        xx=115+i*305; txt(d,(xx,1625),n,34,GOLD,True,mono=True); txt(d,(xx,1673),l,16,MUTED,True,mono=True)
    # Date anchor and ticker have safe bottom margins.
    rounded(d,(90,1795,1958,1880),PANEL2,(37,62,75),10)
    txt(d,(112,1822),"DATE ANCHOR",17,AMBER,True)
    txt(d,(315,1822),"NZ final count published Friday 27 Nov; Canada's top court ruled on Bill 21 Friday",18,WHITE)
    d.rectangle((90,1905,1958,1982),fill=(20,39,50))
    ticker="VERIFIED SIGNALS · GAZA 10 · HORMUZ BLOCKADE RUNNER HIT · CS 300 +4.34% · 155 DRONES DOWNED 110 · BUNDESTAG EUR556BN · STORM 800K DARK"
    f=fit_text(d,ticker,1820,20,13,True,True); d.text((102,1944),ticker,font=f,fill=CYAN)
    return im.convert("RGB").resize((1024,1024),Image.Resampling.LANCZOS)

if __name__ == "__main__":
    image=draw(); out=ROOT/"poster.png"; image.save(out,format="PNG",optimize=False,compress_level=9)
    print(f"wrote {out} ({image.size[0]}x{image.size[1]})")
