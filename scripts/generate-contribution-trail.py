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

def render(cells, first, last, palette):
    bg, edge, muted, *rest = palette
    levels, amber, coat, scarf, face = rest[:5], *rest[5:]
    cols = max(c for c,r in cells)+1
    width = 53 + 16*cols
    baseline = 167
    X = lambda c: 32+c*16
    Y = lambda r: 34+r*16
    targets = sorted((c,r) for (c,r),(_,level) in cells.items() if level)
    # Keep the artwork lightweight for very busy calendars; every cell stays faithful to the source.
    if len(targets) > 24:
        targets = [targets[round(i*(len(targets)-1)/23)] for i in range(24)]
    shots = {key:1.40+0.74*i for i,key in enumerate(targets)}
    total = 2.85 + .74*len(targets)
    def animate(attr, vals, ts, mode="linear"):
        assert len(vals)==len(ts) and all(a<b for a,b in zip(ts,ts[1:]))
        return f'<animate attributeName="{attr}" values="{";".join(map(str,vals))}" keyTimes="{";".join(f"{t/total:.7f}" for t in ts)}" dur="{total:.2f}s" calcMode="{mode}" repeatCount="indefinite"/>'
    def gate(t):
        return animate("opacity",[0,0,1,1,0,0],[0,t,t+.045,t+.13,t+.22,total])
    def text(x,y,s):
        return f'<text x="{x}" y="{y}">{s}</text>'
    el = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="196" viewBox="0 0 {width} 196" role="img" aria-labelledby="name desc">',
          '<title id="name">Trilha de contribuições / Contribution trail</title>',
          '<desc id="desc">Cópia dos dias e das intensidades do calendário público do GitHub. Um pistoleiro em pixel art apaga quadradinhos que correspondem a dias ativos.</desc>',
          '<style>@media (prefers-reduced-motion: reduce) { .motion { display:none } }</style>',
          f'<rect x="1" y="1" width="{width-2}" height="194" rx="10" fill="{bg}" stroke="{edge}"/>',
          f'<g fill="{muted}" font-family="system-ui,sans-serif" font-size="10">']
    months = {}
    for (c,r),(day,_) in sorted(cells.items()):
        months.setdefault((day.year,day.month),c)
    prev=-4
    for (_,m),c in months.items():
        if c-prev >= 3 and c < cols-1:
            el.append(text(X(c),23,MONTHS[m-1])); prev=c
    for row, label in [(1,"Seg"),(3,"Qua"),(5,"Sex")]:
        el.append(text(8,Y(row)+9,label))
    el.append(text(32,184,f"{first:%d/%m/%Y} a {last:%d/%m/%Y} · calendário público"))
    el.append('</g>')
    for (c,r), (day, level) in sorted(cells.items()):
        x,y=X(c),Y(r)
        el.append(f'<rect x="{x}" y="{y}" width="12" height="12" rx="2" fill="{levels[level]}"><title>{day.isoformat()} · nível {level}/4</title></rect>')
        if (c,r) in shots:
            t=shots[c,r]
            el.append(f'<rect class="motion" x="{x}" y="{y}" width="12" height="12" rx="2" fill="{levels[0]}" opacity="0">'+
                       animate("opacity",[0,1,1,0],[0,t+.16,total-.13,total],"discrete")+'</rect>')
    path_t, path_x = [0],[32]
    for (c,r),t in shots.items():
        x,y=X(c)+6,Y(r)+6
        path_t.extend([t-.12,t+.26]); path_x.extend([x-15,x-15])
        el.append(f'<g class="motion" opacity="0"><path d="M{x} {baseline-10}L{x} {y}" stroke="{amber}" stroke-width="1.5" stroke-dasharray="4 7"/>'+
                  f'<path d="M{x-8} {y}h16M{x} {y-8}v16" stroke="{amber}" stroke-width="1.6"/>'+gate(t)+'</g>')
    path_t.append(total);path_x.append(path_x[-1])
    el.append(f'<path d="M32 170H{width-22}" stroke="{edge}"/>')
    if shots:
        el.append(f'<g class="motion" transform="translate(0 {baseline})"><g shape-rendering="crispEdges">'+
          f'<animateTransform attributeName="transform" type="translate" values="{";".join(f"{x} 0" for x in path_x)}" keyTimes="{";".join(f"{t/total:.7f}" for t in path_t)}" dur="{total:.2f}s" repeatCount="indefinite"/>'+
          f'<path d="M2-22h8v2h2v3h3v3H0v-3h2zM4-8h8v7H3v-3H1v-4zM4-1h3v3H3zm6 0h3v3h-4z" fill="{coat}"/>'+
          f'<path d="M5-14h7v4H5z" fill="{face}"/><path d="M4-11h9v3H4z" fill="{scarf}"/>'+
          f'<path d="M11-10h6v2h-6z" fill="{amber}"/></g></g>')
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
