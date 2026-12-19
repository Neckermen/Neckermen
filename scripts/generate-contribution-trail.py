#!/usr/bin/env python3
"""Render an unauthenticated GitHub contribution calendar, with no tokens."""
import argparse
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.request import Request, urlopen

HANDLE = "Neckermen"
SOURCE = f"https://github.com/users/{HANDLE}/contributions"
ROOT = Path(__file__).resolve().parent.parent
MONTHS = ("Jan","Fev","Mar","Abr","Mai","Jun","Jul","Ago","Set","Out","Nov","Dez")
THEMES = {
    "dark": ("#0d1117","#30363d","#8b949e","#21262d","#0e4429","#006d32","#26a641","#39d353","#ffd080","#d28358","#a75d65","#eed0a9"),
    "light": ("#ffffff","#d0d7de","#57606a","#ebedf0","#9be9a8","#40c463","#30a14e","#216e39","#a14f21","#ab6847","#9e3c4c","#704454"),
}

class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = {}
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        m = re.fullmatch(r"contribution-day-component-([0-6])-(\d{1,2})", a.get("id",""))
        if tag != "td" or not m or "data-date" not in a or "data-level" not in a:
            return
        row, col = map(int, m.groups())
        day, level = date.fromisoformat(a["data-date"]), int(a["data-level"])
        if not (0 <= level <= 4 and 0 <= col < 54) or (col,row) in self.cells:
            raise ValueError("unexpected GitHub grid cell")
        self.cells[col,row] = (day,level)

def parse(html):
    p = Calendar()
    p.feed(html)
    cells = p.cells
    dates = sorted(d for d,l in cells.values())
    if not 360 <= len(cells) <= 378 or any((b-a).days != 1 for a,b in zip(dates,dates[1:])):
        raise ValueError("incomplete calendar; refusing to replace the published SVG")
    return cells, dates[0], dates[-1]

def landscape_png(dark):
    """Return a compact pixel-art panorama as a real, self-contained PNG."""
    import base64
    import math
    import struct
    import zlib

    w, h = 416, 82
    colors = ((31,25,56),(134,75,106),(93,60,110),(165,99,135),(217,143,151)) if dark else (
        (241,196,184),(255,226,180),(194,140,160),(230,176,174),(255,241,216))
    sky_top, sky_bottom, far, near, cloud = colors
    rows = bytearray()
    for y in range(h):
        rows.append(0)
        for x in range(w):
            mix = min(1,y/59)
            c = tuple(round(a*(1-mix)+b*mix) for a,b in zip(sky_top,sky_bottom))
            # Dithered cloud streaks behind the mesas; the contours stay pixel-sharp.
            for cx,cy,rx,ry in ((49,29,23,3),(115,35,29,4),(198,25,41,3),(270,33,29,4),(346,28,31,4),(401,36,24,3)):
                if ((x-cx)/rx)**2+((y-cy)/ry)**2 < 1 and (y<cy+1 or (x+y)%4!=0):
                    c = cloud
                    break
            wave = 57 + round(6*math.sin(x/18) + 5*math.sin(x/10.5) + 3*math.cos(x/6.5))
            plateau = 66 + round(5*math.sin(x/21)+4*math.cos(x/13))
            if y >= wave:
                c = far if y!=wave or (x+y)%3 else near
            if y>=plateau:
                c = near if ((x*5+y*3)%31)>1 else far
            rows.extend(c)
    def chunk(kind, payload):
        return struct.pack(">I",len(payload))+kind+payload+struct.pack(">I",zlib.crc32(kind+payload))
    png = b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(rows,9))+chunk(b"IEND",b"")
    return base64.b64encode(png).decode("ascii")

def render(cells, first, last, palette):
    bg, edge, muted, *rest = palette
    levels, amber, coat, scarf, face = rest[:5], *rest[5:]
    dark = bg != "#ffffff"
    sky, haze, ridge, sand, outline, hatband, moss = (
        ("#241d40","#483051","#493251","#28233e","#141127","#efb463","#83f8ab")
        if dark else ("#f5d5b4","#f9e6d3","#dbaaab","#f0c5a6","#322338","#fac580","#d7ffe4")
    )
    projectile = "#9ee6ff" if dark else "#205ca5"
    raster = landscape_png(dark)
    cols = max(c for c,r in cells)+1
    width, height = 60 + 16*cols, 282
    base = 244
    X = lambda c: 34+c*16
    Y = lambda r: 57+r*16
    targets = sorted((c,r) for (c,r),(_,level) in cells.items() if level)
    if len(targets) > 24:
        targets = [targets[round(i*(len(targets)-1)/23)] for i in range(24)]
    shots = {key:2.2+.96*i for i,key in enumerate(targets)}
    total = 3.95+.96*len(targets)
    def timed(kind, attrs, vals, ts, mode="linear"):
        assert len(vals)==len(ts) and all(a<b for a,b in zip(ts,ts[1:]))
        keys=";".join(f"{t/total:.8f}" for t in ts)
        return f'<{kind} {attrs} values="{";".join(map(str,vals))}" keyTimes="{keys}" dur="{total:.2f}s" calcMode="{mode}" repeatCount="indefinite"/>'
    def anim(attr, vals, ts, mode="linear"):
        return timed("animate", f'attributeName="{attr}"', vals, ts, mode)
    def gate(t, start, full, hold, end):
        return anim("opacity",[0,0,1,1,0,0],[0,t+start,t+full,t+hold,t+end,total])
    def txt(x,y,s,size=10,extra=""):
        return f'<text x="{x}" y="{y}" font-size="{size}" {extra}>{s}</text>'
    def rect(x,y,w,h,c,extra=""):
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" {extra}/>'
    def path(d,c,extra=""):
        return f'<path d="{d}" fill="{c}" {extra}/>'
    # Pixel art uses closed silhouettes, with separately animated scarf, boot, and arm.
    torso = (
        path("M9 0h12v2h3v6h5v4h-6v7h-4v4h4v3h8v-2h7v6h-9v3h-9v6h-3v8h5v4H13v-8h-2v5H8v3H0v-4h4v-8H2V28h2v-7h4v-4h2v-5H4V8h5z",outline)
        +path("M10 2h10v2h2v5h5v2H6V9h4z",coat)+rect(10,7,12,2,hatband)
        +rect(7,9,18,1,hatband)+path("M11 12h11v6h-4v2h-6v-3h-1z",face)
        +rect(15,13,7,2,outline)+rect(19,13,1,1,"#fff2dc")
        +path("M10 19h11v4h-4v3h-6v-2H8v-4h2z",scarf)
        +path("M7 24h4v4h7v-5h4v4h4v4h-7v8H6v-9H4v-4h3z",coat)
        +rect(7,29,3,7,hatband)+rect(12,29,2,7,face)+rect(6,36,13,2,outline)
        +rect(12,36,4,2,hatband)+path("M6 39h11v6h2v4h-5v-7h-3v5H8v2H4v-3h2z",edge)
        +rect(2,48,6,2,outline)+rect(14,48,7,2,outline)
    )
    body = (
        '<g>'+path("M10 20H4v2H0v3h5v-1h5z",scarf)
        +'<animateTransform attributeName="transform" type="rotate" values="0 9 21;-8 9 21;4 9 21;0 9 21" dur=".72s" repeatCount="indefinite"/></g>'
        +torso+'<g>'+rect(22,26,7,4,coat)+rect(28,26,3,3,face)+rect(31,24,8,2,muted)+rect(32,26,4,2,outline)+rect(37,24,2,1,"#fff2dc")+'</g>'
    )
    starts_x=round(width*.18)
    move_t=[0];move_x=[starts_x]
    for (c,r),t in shots.items():
        x=X(c)+6
        pos=max(33,x-82)
        move_t += [t-.10,t+.02,t+.16,t+.38]
        move_x += [pos,pos-3,pos,pos]
    move_t.append(total);move_x.append(move_x[-1])
    gait_t, gait_y = [0], ["0 0"]
    lower = 0
    for t in shots.values():
        upper=t-.10
        k=lower+.13
        while k+.07<upper:
            gait_t.extend([k,k+.07])
            gait_y.extend(["0 -2","0 0"])
            k+=.20
        lower=t+.38
    gait_t.append(total)
    gait_y.append("0 0")
    el = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="name desc">',
        '<title id="name">Trilha de contribuições</title>',
        '<desc id="desc">Um pistoleiro em pixel art cruza o cenário e acerta os alvos verdes nos dias ativos do calendário público de Neckermen.</desc>',
        '<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="'+bg+'"/><stop offset="1" stop-color="'+sky+'"/></linearGradient>',
        '<linearGradient id="sun" x2="0" y2="1"><stop stop-color="'+hatband+'"/><stop offset="1" stop-color="'+scarf+'"/></linearGradient>',
        f'<clipPath id="frame"><rect x="1" y="1" width="{width-2}" height="{height-2}" rx="14"/></clipPath></defs>',
        '<style>@media (prefers-reduced-motion: reduce) { .motion { display:none } }</style>',
        '<g clip-path="url(#frame)">',rect(0,0,width,height,'url(#sky)'),
        '<circle cx="179" cy="197" r="64" fill="url(#sun)" opacity=".86"/>',
        path("M0 220h43l24-26h27l23 19h56l24-25h48l26 21h59l18-17h25l29 31h81l29-29h45l32 24h67l31-34h49l37 28h53l35-18h44v91H0z",ridge),
        path("M0 237h42l32-18h46l29 16h89l39-19h34l24 17h112l35-14h47l31 14h97l35-19h37l27 19h100v56H0z",sand),
        f'<image class="motion" x="-10" y="142" width="{width+30}" height="111" preserveAspectRatio="none" image-rendering="pixelated" opacity=".60" href="data:image/png;base64,{raster}"><animate attributeName="x" values="-10;-23;-10" dur="18s" repeatCount="indefinite"/></image>',
        rect(0,250,width,32,haze),
        path("M69 245v-23h5v7h6v-8h5v13H74v11zm246 1v-31h6v15h7v-9h5v14h-12v11z",edge),
        path("M32 245h33m34 0h34m84-3h32m111 2h37m56 2h24m109-1h43m83 0h24", "none",f'stroke="{muted}" opacity=".42"'),
        rect(18,26,width-36,151,bg,f'rx="11" opacity=".94" stroke="{edge}"'),
        f'<g fill="{muted}" font-family="system-ui,sans-serif" font-size="10">']
    months={}
    for (c,r),(day,_) in sorted(cells.items()):
        months.setdefault((day.year,day.month),c)
    prior=-4
    for (_,m),c in months.items():
        if c-prior >= 2 and c < cols-1:
            el.append(txt(X(c),46,MONTHS[m-1]));prior=c
    el.append(txt(33,270,f"{first:%d/%m/%Y} a {last:%d/%m/%Y} · calendário público",11))
    el.append(txt(width-32,270,"TRILHA DE CONTRIBUIÇÕES",11,'text-anchor="end" letter-spacing="1"'))
    el.append('</g>')
    for (c,r), (day,level) in sorted(cells.items()):
        x,y=X(c),Y(r)
        el.append(f'<rect x="{x}" y="{y}" width="12" height="12" rx="2.4" fill="{levels[level]}"><title>{day.isoformat()} · nível {level}/4</title></rect>')
        if level:
            el.append(f'<circle cx="{x+6}" cy="{y+6}" r="4.0" fill="none" stroke="{moss}" stroke-width="1"/>')
            el.append(f'<circle cx="{x+6}" cy="{y+6}" r="1.45" fill="{moss}"/>')
        if (c,r) in shots:
            t=shots[c,r]
            el.append(f'<rect class="motion" x="{x-0.3}" y="{y-0.3}" width="12.6" height="12.6" rx="2.4" fill="{levels[0]}" opacity="0">'+
                anim("opacity",[0,1,0,0],[0,t+.24,total-.23,total],"discrete")+'</rect>')
    if shots:
        el.append(f'<g class="motion" transform="translate(0 {base-72})"><g>'+
            timed('animateTransform','attributeName="transform" type="translate"',[f"{x} 0" for x in move_x],move_t)
            +f'<ellipse cx="25" cy="72" rx="25" ry="3.8" fill="{outline}" opacity=".33"/>'
            +'<g>'+timed('animateTransform','attributeName="transform" type="translate"',gait_y,gait_t)
            +'<g transform="scale(1.37)" shape-rendering="crispEdges">'+body+'</g></g></g></g>')
    for (c,r),t in shots.items():
        x,y=X(c)+6,Y(r)+6
        sx,sy=max(33,x-82)+51,base-38
        el.append(f'<g class="motion" opacity="0">'+gate(t,-.005,.025,.067,.142)
            +path(f"M{sx-5} {sy}h10m-5-5v10m-3-8 6 6m0-6-6 6","none",f'stroke="{amber}" stroke-width="2"')+'</g>')
        el.append(f'<g class="motion" opacity="0">'+gate(t,.045,.094,.21,.29)
            +f'<path d="M{sx} {sy}L{x} {y}" stroke="{projectile}" stroke-width="1.65" stroke-linecap="round" opacity=".72"/>'
            +f'<circle r="2.6" fill="{projectile}">'+timed('animateTransform','attributeName="transform" type="translate"',[f"{sx} {sy}",f"{sx} {sy}",f"{x} {y}",f"{x} {y}"],[0,t+.06,t+.23,total])+'</circle></g>')
        el.append(f'<g class="motion" transform="translate({x} {y})" opacity="0">'+gate(t,.17,.22,.34,.53)
            +path("M0-13V-7M0 7v6m-13-13h6m14 0h6m-22-9 4 4m10 10 4 4m-18 0 4-4m10-10 4-4","none",f'stroke="{moss}" stroke-width="1.7" stroke-linecap="round"')
            +f'<circle r="4" fill="{amber}"/></g>')
    el.append('</g>')
    el.append(f'<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="14" fill="none" stroke="{edge}"/>')
    el.append('</svg>')
    return "\n".join(el)+"\n"

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("--html", type=Path, help="local copy of the public calendar, for reproducible tests")
    args=cli.parse_args()
    if args.html:
        html=args.html.read_text(encoding="utf-8")
    else:
        with urlopen(Request(SOURCE,headers={"User-Agent":"Neckermen public profile artwork"}),timeout=20) as response:
            html=response.read().decode("utf-8")
    cells,first,last=parse(html)
    for name,palette in THEMES.items():
        (ROOT/"assets"/f"contribution-trail-{name}.svg").write_text(render(cells,first,last,palette),encoding="utf-8")
    print(f"{len(cells)} dates, {sum(level>0 for _,level in cells.values())} active days; {first} through {last}")
if __name__=="__main__":
    main()
