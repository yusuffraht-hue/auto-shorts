"""Original, offline, allow-listed illustrations for source-checked explainers.

Visuals explain ideas rather than imitate scenes or characters from the work.
Input is a finite cue label, not an image prompt, URL, or imported asset.
"""
from PIL import Image, ImageDraw, ImageFont

SIZE = (540,960)
INK = "#f5eddb"
DARK = "#13212f"
GOLD = "#f5c875"
TEAL = "#7fdbc4"
LILAC = "#938ebc"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def horizon(d, r):
    x,y,X,Y=r
    d.rectangle(r,fill="#5684a6")
    d.ellipse((X-72,y+17,X-28,y+61),fill=GOLD)
    d.polygon([(x,Y-19),(x+(X-x)*.29,y+(Y-y)*.45),(x+(X-x)*.56,Y-42),
               (x+(X-x)*.79,y+(Y-y)*.35),(X,Y-23),(X,Y),(x,Y)],fill="#2e6170")
    d.polygon([(x,Y-18),(x+(X-x)*.46,Y-35),(X,Y-25),(X,Y),(x,Y)],fill=TEAL)


def frame(d, r, *, painted=False):
    x,y,X,Y=r
    d.rounded_rectangle(r,radius=14,fill="#b27057",outline=GOLD,width=5)
    inside=(x+17,y+17,X-17,Y-17)
    d.rectangle(inside,fill="#1a3543")
    if painted:
        horizon(d,inside)


def person(d, x,y,c, scale=1):
    s=lambda x,y:(x0+x*scale,y0+y*scale)
    x0,y0=x,y
    d.ellipse((*s(-22,-72),*s(22,-28)),fill=c)
    d.rounded_rectangle((*s(-30,-24),*s(30,60)),radius=max(2,int(17*scale)),fill=c)
    d.line((*s(-9,43),*s(-12,87)),fill=c,width=max(2,int(13*scale)))
    d.line((*s(9,43),*s(12,87)),fill=c,width=max(2,int(13*scale)))


def portal(d, x,y, c):
    d.rounded_rectangle((x,y,x+104,y+220),radius=8,fill="#1f3b4b",outline=c,width=10)
    d.rounded_rectangle((x+15,y+18,x+90,y+210),radius=2,fill=c)
    d.arc((x-16,y-13,x+125,y+231),185,265,fill=c,width=3)


def illustrated(d, cue):
    if cue == "frame_world":
        frame(d,(65,170,475,574),painted=True)
        for x in (103,437):
            d.line((x,597,270,645),fill="#50717b",width=3)
    elif cue == "art_class":
        d.rectangle((78,211,465,533),fill="#264351",outline=TEAL,width=3)
        frame(d,(193,257,349,461),painted=True)
        d.line((215,461,161,613,267,502,378,613,329,464),fill=GOLD,width=11)
        d.line((151,491,388,491),fill=GOLD,width=8)
    elif cue == "fire_smoke":
        d.rectangle((139,254,406,590),fill="#a44842",outline=GOLD,width=9)
        d.rectangle((162,277,383,590),fill="#2b374a")
        for x,y in [(207,414),(274,384),(320,431),(352,363)]:
            d.polygon([(x-48,590),(x-31,y+46),(x,y),(x+18,y+66),(x+45,553),(x+38,590)],fill="#ee8652")
        for x,y,r in [(223,311,76),(333,261,70),(268,211,61)]:
            d.ellipse((x-r,y-r,x+r,y+r),fill="#545064",outline=LILAC,width=2)
    elif cue == "inside_portrait":
        frame(d,(258,173,463,586),painted=True)
        person(d,155,407,INK)
        person(d,335,378,GOLD,.68)
        d.line((184,412,280,386),fill=TEAL,width=7)
        d.polygon([(291,382),(264,375),(271,401)],fill=TEAL)
    elif cue == "make_life":
        for x,c in [(155,GOLD),(384,TEAL)]:
            d.ellipse((x-72,342,x+72,486),outline=c,width=4)
        d.ellipse((133,401,180,433),fill=GOLD)
        d.line((384,462,384,363),fill=TEAL,width=8)
        d.ellipse((339,377,385,421),fill="#6baa76")
        d.ellipse((379,359,430,401),fill="#9dddb5")
        d.line((239,415,304,415),fill=INK,width=5)
        d.polygon([(317,415),(296,404),(296,426)],fill=INK)
    elif cue == "linked_portals":
        portal(d,95,270,TEAL)
        portal(d,338,270,GOLD)
        d.arc((148,177,390,467),190,350,fill=INK,width=8)
        d.polygon([(390,302),(369,287),(389,272)],fill=INK)
        d.line((121,527,419,527),fill="#5b6e8d",width=4)
    elif cue == "paint_to_build":
        d.ellipse((78,284,348,500),fill="#ac755f",outline=GOLD,width=8)
        for x,y,c in [(135,408,INK),(203,341,TEAL),(268,306,LILAC),(297,369,GOLD)]:
            d.ellipse((x-25,y-22,x+25,y+22),fill=c)
        d.line((349,370,432,468),fill=INK,width=12)
        d.polygon([(431,467),(456,486),(438,506),(414,484)],fill=TEAL)
        d.line((89,537,469,537),fill="#5b6e8d",width=4)
    elif cue == "choose_paths":
        frame(d,(59,216,481,551),painted=True)
        for coords,c in [([(270,516),(270,427),(194,354),(117,354)],INK),
                         ([(270,516),(270,427),(340,349),(432,349)],GOLD)]:
            d.line(coords,fill=c,width=10,joint="curve")
        d.ellipse((104,343,129,368),fill=INK)
        d.ellipse((420,337,445,362),fill=GOLD)
    elif cue == "meeting_paths":
        for y in (395,485):
            d.line((68,y,469,y),fill="#567888",width=5)
        person(d,153,361,TEAL)
        person(d,382,361,GOLD)
        d.line((188,391,353,391),fill=INK,width=5)
        d.ellipse((251,374,285,408),fill=INK)
    elif cue == "frame_as_door":
        frame(d,(114,157,425,609),painted=True)
        d.polygon([(131,265),(221,295),(221,588),(131,591)],fill="#242e4a",outline=INK,width=4)
        d.polygon([(247,593),(326,593),(451,713),(353,713)],fill=TEAL)
        d.ellipse((369,231,390,252),fill=GOLD)
    else:
        raise ValueError(f"Unknown Analysis illustration cue: {cue!r}")


CUES= frozenset({"frame_world","art_class","fire_smoke","inside_portrait","make_life",
                "linked_portals","paint_to_build","choose_paths","meeting_paths","frame_as_door"})


def draw_card(path, cue):
    if not isinstance(cue,str) or cue not in CUES:
        raise ValueError("Unknown Analysis illustration cue")
    im=Image.new("RGB",SIZE,DARK)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((28,96,512,808),radius=24,fill="#1c2d3c",outline="#4a6572",width=2)
    # Caption renderer covers around 71% height; keep substantive pictures above it.
    illustrated(d,cue)
    label=ImageFont.truetype(FONT,22)
    d.text((270,121),"INK  /  WORLD",font=label,fill="#b6c5c1",anchor="ma")
    im.save(path,format="PNG")
