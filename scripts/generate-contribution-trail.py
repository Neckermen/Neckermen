#!/usr/bin/env python3
"""Render an unauthenticated GitHub contribution calendar, with no tokens."""
import argparse
import base64
from datetime import date
from html.parser import HTMLParser
import json
import math
from pathlib import Path
import random
import re
from urllib.request import Request, urlopen

HANDLE = "Neckermen"
SOURCE = f"https://github.com/users/{HANDLE}/contributions"
ROOT = Path(__file__).resolve().parent.parent
MONTHS = ("Jan","Fev","Mar","Abr","Mai","Jun","Jul","Ago","Set","Out","Nov","Dez")
ART = Path(__file__).resolve().parent / "arte"
THEMES = {
    "dark": dict(levels=("#322a52","#0e6b3a","#1f9a4b","#35c862","#6dfb8d"), slab="#1b1533", lip="#2a2148", side="#120d24",
                 ink="#d9cdf5", pill="#120d24", edge="#4a3a66", shot="#fff1a8"),
    "light": dict(levels=("#e6e2ea","#9be9a8","#40c463","#30a14e","#216e39"), slab="#ffffff", lip="#eadfe2", side="#cdbcc4",
                  ink="#4b3646", pill="#fff8ee", edge="#d8bfa6", shot="#fffbe0"),
}
HEIGHTS = (0, 10, 18, 28, 40)
MAX_SHOTS = 18
MID = 'text-anchor="middle"'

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

def shade(color, amount):
    """Clareia (amount > 0) ou escurece (amount < 0) uma cor."""
    end = 255 if amount > 0 else 0
    return "#" + "".join(f"{round(v+(end-v)*abs(amount)):02x}" for v in bytes.fromhex(color[1:]))

def embed(name):
    return "data:image/webp;base64," + base64.b64encode((ART/name).read_bytes()).decode()

def render(cells, first, last, name):
    p = THEMES[name]
    W, H, SIZE = 940, 306, 118           # SIZE: lado de cada quadro do pistoleiro
    FEET, SPEED = 281, 285               # chão e pixels por segundo
    TILE, DX, DY = 12, 3.8, -8           # largura do bloco e profundidade em perspectiva
    cols = max(c for c,r in cells)+1
    left = (W-(cols*16+30))/2
    at = lambda c,r: (left+c*16+(6-r)*5, 101+r*11)
    aims = {int(a): xy for a,xy in json.loads((ART/"mira.json").read_text())["muz"].items()}
    active = sorted(k for k,(_,level) in cells.items() if level)
    # Os dias mais antigos levam tiro; os mais recentes, e os que sobrarem, caem na voadora final.
    targets = active[:len(active)-max(1,len(active)//3)] if active else []
    if len(targets) > MAX_SHOTS:
        targets = [targets[round(i*(len(targets)-1)/(MAX_SHOTS-1))] for i in range(MAX_SHOTS)]
    kicked = [k for k in active if k not in targets]

    # 1. Roteiro: correr até perto do alvo, mirar, atirar; no fim, tocar o chapéu e sair.
    t, x, path, frames, running, shots, lift = 0, -SIZE, [(0,-SIZE)], [], [], [], [(0,0)]
    def run_to(goal):
        nonlocal t, x
        if goal-x < 5: return
        span, start, k = max(.16,(goal-x)/SPEED), t, 0
        path.append((t,x))
        while t+k*.065 < start+span:
            frames.append((t+k*.065, k%8)); k += 1
        t, x = start+span, goal
        path.append((t,x)); running.append((start,t))
    for c,r in targets:
        bx,by = at(c,r); level = cells[c,r][1]
        tx,ty = bx+8, by-HEIGHTS[level]*.55-3
        run_to(min(W-SIZE+14, max(x, tx-138, -12)))
        muzzle = lambda a: (x+aims[a][0]*SIZE, FEET-SIZE*.965+aims[a][1]*SIZE)
        def miss(a):
            mx,my = muzzle(a)
            return abs(a-math.degrees(math.atan2(my-ty,tx-mx)))
        a = min(aims, key=miss); f = 8+2*(a//10-1)
        frames += [(t,f),(t+.24,f+1),(t+.38,f)]
        shots.append(dict(key=(c,r),level=level,fire=t+.24,hit=t+.33,start=muzzle(a),end=(tx,ty)))
        t += .6
    slam, spot = None, (0,0)
    if kicked:                           # parar, virar para o calendário, saltar e chutar a plataforma
        goal = min(W-SIZE-8, at(*kicked[-1])[0]-SIZE*.95)
        run_to(max(x, goal))
        frames += [(t,30),(t+.22,32),(t+.36,33),(t+.55,34),(t+.8,35),(t+.93,36),(t+1.3,37),(t+1.42,34),(t+1.56,33),(t+1.68,32),(t+1.8,30),(t+1.95,39)]
        slam = t+1.0
        lift += [(t+.78,0),(t+.92,-44),(slam,-50),(t+1.28,-46),(t+1.42,0)]
        path += [(t+.78,x),(slam,x+22),(t+1.28,x+20),(t+1.42,x+8)]
        x += 8; spot = (x+14+SIZE*.86, 187); t += 3.1
    else:
        frames += [(t,30),(t+.3,31)]; t += 1.25
    regrow = t
    run_to(W+10)
    total = max(t, regrow+1.7)+.35
    lift.append((total,0))
    path.append((total,x))

    # 2. Ferramentas de animação (SMIL: a única que funciona dentro de uma imagem no README).
    def keys(points):
        """Ordena, prende em [0, total] e afasta tempos repetidos."""
        out = []
        for when,value in points:
            when = max(0,min(total,when))
            if out and when <= out[-1][0]+1e-4: when = out[-1][0]+.001
            out.append((when,value))
        if out[0][0] > 0: out.insert(0,(0,out[0][1]))
        out[-1] = (total,out[-1][1]) if out[-1][0] >= total-.002 else out[-1]
        if out[-1][0] < total: out.append((total,out[-1][1]))
        return out
    def timing(points, mode="linear"):
        q = keys(points)
        return (f'values="{";".join(str(v) for _,v in q)}" keyTimes="{";".join(f"{w/total:.5f}" for w,_ in q)}" '
                f'dur="{total:.2f}s" calcMode="{mode}" repeatCount="indefinite"')
    anim = lambda attr,points,mode="linear": f'<animate attributeName="{attr}" {timing(points,mode)}/>'
    move = lambda kind,points,mode="linear",extra="": f'<animateTransform attributeName="transform" type="{kind}" {timing(points,mode)} {extra}/>'
    show = lambda a,b,fade=.05: anim("opacity",[(0,0),(a-.001,0),(a,1),(b-fade,1),(b,0)])
    n = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
    def block(w,h,dx,dy,color):
        return (f'<path d="M0 0V{n(-h)}H{n(w)}V0z" fill="{color}"/>'
                f'<path d="M0 {n(-h)}l{n(dx)} {n(dy)}h{n(w)}l{n(-dx)} {n(-dy)}z" fill="{shade(color,.38)}"/>'
                f'<path d="M{n(w)} 0l{n(dx)} {n(dy)}v{n(-h)}l{n(-dx)} {n(-dy)}z" fill="{shade(color,-.36)}"/>')

    el = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="name desc">',
        '<title id="name">Trilha de contribuições</title>',
        '<desc id="desc">Num deserto em 3D, cada dia ativo do calendário público de Neckermen é uma torre verde. Um pistoleiro derruba as torres a tiros e termina com uma voadora.</desc>',
        '<style>.still{display:none}@media (prefers-reduced-motion:reduce){.motion{display:none}.still{display:inline}}</style>',
        f'<defs><clipPath id="frame"><rect width="{W}" height="{H}" rx="14"/></clipPath><clipPath id="cell"><rect width="{SIZE}" height="{SIZE}"/></clipPath>',
        f'<image id="sprites" width="{SIZE*8}" height="{SIZE*5}" href="{embed("pistoleiro.webp")}"/>',
        '<radialGradient id="flash"><stop stop-color="#fff"/><stop offset=".35" stop-color="#ffe27a"/><stop offset="1" stop-color="#ff7a2f" stop-opacity="0"/></radialGradient>',
        f'<linearGradient id="trace" x1="-46" x2="0" y1="0" y2="0" gradientUnits="userSpaceOnUse"><stop stop-color="{p["shot"]}" stop-opacity="0"/><stop offset="1" stop-color="{p["shot"]}"/></linearGradient>']
    for level in range(1,5):
        el.append(f'<g id="t{level}">{block(TILE,HEIGHTS[level],DX,DY,p["levels"][level])}</g><g id="d{level}"><g transform="translate(-3.5 3)">{block(5.5,5.5,2,-2.6,p["levels"][level])}</g></g>')
    el += ['</defs><g clip-path="url(#frame)">', f'<image width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice" href="{embed(f"deserto-{name}.webp")}"/>']

    # 3. A plataforma com o calendário: mesmas semanas e dias da grade do GitHub.
    x0,x1,yb,yf = left-9, left+cols*16+4, 86, 174
    if slam:
        quake = [(0,"0 0"),(slam,"0 0"),(slam+.04,"3 -9"),(slam+.1,"-3 4"),(slam+.17,"2 -4"),(slam+.25,"-1 2"),(slam+.34,"0 0")]
        el.append(f'<g>{move("translate",quake)}')
    else: el.append('<g>')
    el.append(f'<ellipse cx="{W/2}" cy="207" rx="{W/2-8}" ry="13" fill="#1a0b1e" opacity=".32"/>'
        f'<path d="M{n(x0)} {yf}l42 {yb-yf}H{n(x1+42)}L{n(x1)} {yf}z" fill="{p["slab"]}"/><path d="M{n(x0)} {yf}H{n(x1)}v24H{n(x0)}z" fill="{p["lip"]}"/>'
        f'<path d="M{n(x1)} {yf}l42 {yb-yf}v24l-42 {yf-yb}z" fill="{p["side"]}"/>')
    el.append(f'<path fill="{p["levels"][0]}" d="'+"".join(f"M{n(at(*k)[0])} {n(at(*k)[1])}l{DX} {DY}h{TILE}l{-DX} {-DY}z" for k in sorted(cells))+'"/>')
    el.append(f'<g fill="{p["ink"]}" font-family="system-ui,sans-serif" font-size="11" font-weight="600">')
    months, prior = {}, -4
    for (c,r),(day,_) in sorted(cells.items()): months.setdefault((day.year,day.month),c)
    for (_,m),c in months.items():
        if c-prior >= 3 and c < cols-1:
            el.append(f'<text x="{n(at(c,6)[0])}" y="190">{MONTHS[m-1]}</text>'); prior = c
    el.append('</g>')

    # 4. As torres, de trás para a frente. As acertadas somem no tiro e crescem de novo no fim.
    by_key, rng, stars = {s["key"]: s for s in shots}, random.Random(4), []
    for c,r in sorted(active, key=lambda k:(k[1],k[0])):
        px,py = at(c,r); level = cells[c,r][1]; tower = f'<use href="#t{level}"/>'
        place = f'transform="translate({n(px)} {n(py)})"'
        back = regrow+.2+.9*c/cols
        if (c,r) not in by_key:          # voa para o horizonte, girando e encolhendo
            go = slam+.03+math.dist((px,py),spot)/850
            fx, fy, turn, end = (W/2-px)*.3+rng.uniform(-60,60), rng.uniform(-6,16)-py+62, rng.choice((-1,1))*rng.uniform(300,620), go+rng.uniform(.95,1.3)
            wave = [(0,"0 0"),(go,"0 0")]+[(go+(end-go)*q, f"{n(fx*q)} {n(fy*q-4*78*q*(1-q))}") for q in (.12,.25,.4,.55,.7,.85,1)]+[(end+.01,"0 0")]
            el.append(f'<g {place} class="still">{tower}</g><g {place} class="motion"><g>{move("translate",wave)}<g>{move("rotate",[(0,"0"),(go,"0"),(end,n(turn)),(end+.01,"0")])}<g>'
                +move("scale",[(0,"1 1"),(go,"1 1"),(go+.12,"1.25 1.25"),(end,".1 .1"),(end+.01,"1 0"),(back,"1 0"),(back+.2,"1 1.22"),(back+.32,"1 .93"),(back+.42,"1 1")])+tower+'</g></g></g></g>')
            if len(kicked) <= 24:        # brilho de quem sumiu no horizonte
                stars.append(f'<g transform="translate({n(px+fx)} {n(py+fy)})" opacity="0">{show(end-.04,end+.32,.2)}<path d="M0-9L1.6-1.6 9 0 1.6 1.6 0 9-1.6 1.6-9 0-1.6-1.6z" fill="#fff6c8"/></g>')
            continue
        hit = by_key[c,r]["hit"]
        el.append(f'<g {place} class="still">{tower}</g><g {place} class="motion"><g>'
            +move("scale",[(0,"1 1"),(hit,"1 1"),(hit+.001,"1 0"),(back,"1 0"),(back+.2,"1 1.22"),(back+.32,"1 .93"),(back+.42,"1 1")])+tower+'</g></g>')

    el += ['</g>', *stars]

    # 5. Pistoleiro: poeira, sombra e o quadro certo da folha de desenhos em cada instante.
    top = n(FEET-SIZE*.965)
    stage = lambda inner: f'<g transform="translate(0 {top})" clip-path="url(#cell)">{inner}</g>'
    offset = lambda f: f"{-(f%8)*SIZE} {-(f//8)*SIZE}"
    shadow = f'<ellipse cx="{n(SIZE*.49)}" cy="{FEET-1}" rx="25" ry="4.5" fill="#1a0b1e" opacity=".4"/>'
    dust = "".join(f'<circle cx="{n(SIZE*.36)}" cy="{FEET-3}" r="3" fill="#ffe3c0" opacity="0"><animate attributeName="cx" values="{n(SIZE*.36)};{n(SIZE*.36-34)}" dur=".45s" begin="{-i*.15:.2f}s" repeatCount="indefinite"/><animate attributeName="r" values="2;8" dur=".45s" begin="{-i*.15:.2f}s" repeatCount="indefinite"/><animate attributeName="opacity" values=".55;0" dur=".45s" begin="{-i*.15:.2f}s" repeatCount="indefinite"/></circle>' for i in range(3))
    gate = [(0,0)]
    for a,b in running: gate += [(a,1),(b,0)]
    el.append(f'<g class="still" transform="translate(40 0)">{shadow}'+stage(f'<use href="#sprites" transform="translate({offset(30)})"/>')+'</g>')
    el.append(f'<g class="motion"><g>{move("translate",[(w,n(v)+" 0") for w,v in path])}<g opacity="0">{anim("opacity",gate,"discrete")}{dust}</g>{shadow}'
        +f'<g>{move("translate",[(w,f"0 {v}") for w,v in lift])}'+stage(f'<g><use href="#sprites"/>{move("translate",[(w,offset(f)) for w,f in frames],"discrete")}</g>')+'</g></g>')  # o grupo "motion" segue aberto até o fim do passo 6
    if slam:                             # impacto da voadora
        sx, sy = n(spot[0]), n(spot[1])
        el.append(f'<g class="motion" transform="translate({sx} {sy})"><g opacity="0">{show(slam-.02,slam+.16,.1)}<circle r="34" fill="url(#flash)"/><path d="M0-40L7-11 34-24 13 0 40 13 10 12 6 40-6 13-32 26-13 4-42-8-11-9z" fill="#fff3b0"/></g>')
        for wait,size in ((0,150),(.09,95)):
            a = slam+wait
            el.append(f'<ellipse fill="none" stroke="{p["shot"]}" stroke-width="3.5" opacity="0">{show(a,a+.5,.42)}{anim("rx",[(0,6),(a,6),(a+.5,size)])}{anim("ry",[(0,3),(a,3),(a+.5,size*.36)])}</ellipse>')
        el.append('</g>')

    # 6. Cada tiro: clarão, bala, impacto, cápsula e estilhaços.
    for s in shots:
        (mx,my),(tx,ty),fire,hit = s["start"],s["end"],s["fire"],s["hit"]
        turn = math.degrees(math.atan2(ty-my,tx-mx))
        fly = lambda d,a,b: f'<animateMotion path="{d}" keyPoints="0;0;1;1" keyTimes="0;{a/total:.5f};{b/total:.5f};1" dur="{total:.2f}s" calcMode="linear" repeatCount="indefinite"/>'
        el.append(f'<g opacity="0" transform="translate({n(mx)} {n(my)}) rotate({n(turn)})">{show(fire,fire+.1)}<ellipse cx="8" rx="21" ry="9" fill="url(#flash)"/><circle r="13" fill="url(#flash)"/></g>')
        el.append(f'<g opacity="0">{show(fire,hit+.02,.01)}{fly(f"M{n(mx)} {n(my)}L{n(tx)} {n(ty)}",fire,hit)}<path transform="rotate({n(turn)})" d="M-46 0H0" stroke="url(#trace)" stroke-width="3" stroke-linecap="round"/></g>')
        el.append(f'<circle cx="{n(tx)}" cy="{n(ty)}" r="4" fill="none" stroke="{p["shot"]}" stroke-width="2.5" opacity="0">{show(hit,hit+.3,.25)}{anim("r",[(0,3),(hit,3),(hit+.3,26)])}</circle>')
        el.append(f'<g opacity="0">{show(fire,fire+.5)}{fly(f"M{n(mx-34)} {n(my+8)}q-12-26-26 {n(FEET-my-6)}",fire,fire+.5)}<rect width="5" height="2.6" rx="1" fill="#ffd24a"/></g>')
        for i in range(8):
            vx, up, life = (i-3.5)*13+rng.uniform(-7,7), rng.uniform(24,58), rng.uniform(.62,.9)
            fall = FEET-24+rng.uniform(-8,14)-ty
            spread = f'M{n(tx+rng.uniform(-4,4))} {n(ty+rng.uniform(-8,8))}q{n(vx*.5)} {n(-up*2)} {n(vx)} {n(fall)}'
            el.append(f'<g opacity="0">{show(hit,hit+life,.16)}{fly(spread,hit,hit+life)}<g>{move("rotate",[(0,0),(hit,0),(hit+life,round(vx*9))])}<use href="#d{s["level"]}"/></g></g>')
    # Um rolo de mato passa pela frente.
    hops = "".join(f"q45 {-26+7*(i%2)} 90 0" for i in range(12))
    el.append(f'<g><animateMotion path="M-60 {FEET+7}{hops}" dur="11s" repeatCount="indefinite"/><g fill="none" stroke="#c08a58" stroke-width="1.6"><animateTransform attributeName="transform" type="rotate" values="0;360" dur="1.5s" repeatCount="indefinite"/>'
        '<circle r="9"/><path d="M-8-3Q0 8 8-4M-6 6Q2-10 6 6M-9 1Q0-7 9 2M0-9Q-7 0 1 9M3-8Q9 3-2 8"/></g></g></g>')

    # 7. Rodapé: datas e placar.
    pill = lambda x,w: f'<rect x="{x}" y="10" width="{w}" height="22" rx="11" fill="{p["pill"]}" opacity=".82"/>'
    text = lambda x,s,extra="": f'<text x="{x}" y="25" {extra}>{s}</text>'
    el.append(f'<g fill="{p["ink"]}" font-family="system-ui,sans-serif" font-size="11.5" font-weight="600">{pill(12,164)}{text(24,f"{first:%d/%m/%Y} a {last:%d/%m/%Y}")}')
    goal = len(active); marks = [(0,0)]+[(i+1,s["hit"]) for i,s in enumerate(shots)]+([(goal,slam+.3)] if slam else [])
    el.append(pill(W-122,110)+f'<g class="still">{text(W-67,f"{len(active)} dias ativos",MID)}</g><g class="motion">')
    for step,(i,begin) in enumerate(marks):
        end = marks[step+1][1] if step+1 < len(marks) else regrow+.6
        points = [(0,1),(end,0),(regrow+.6,1)] if i == 0 and goal else [(0,1)] if i == 0 else [(0,0),(begin,1),(end,0)]
        el.append(f'<g opacity="{int(i==0)}">{anim("opacity",points,"discrete")}{text(W-67,f"Alvos {i}/{goal}",MID)}</g>')
    el.append('</g></g></g>')
    el.append(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="13.5" fill="none" stroke="{p["edge"]}"/></svg>')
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
    for name in THEMES:
        (ROOT/"assets"/f"contribution-trail-{name}.svg").write_text(render(cells,first,last,name),encoding="utf-8")
    print(f"{len(cells)} dates, {sum(level>0 for _,level in cells.values())} active days; {first} through {last}")
if __name__=="__main__":
    main()
