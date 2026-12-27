#!/usr/bin/env python3
"""Desenha os cartões do perfil. O texto vira contorno, para ficar igual em qualquer aparelho.

Uso: python3 scripts/generate-cards.py CAMINHO/archivo.woff2
A fonte Archivo (licença OFL) está em docs/assets/fonts do repositório Neckermen-Research. Precisa de fonttools e brotli.
"""
from pathlib import Path
import sys
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

OUT = Path(__file__).resolve().parent.parent / "assets"
BLUE, NAVY, PINK, WHITE, PALE = "#1d4ed8", "#12294f", "#ffb3d3", "#ffffff", "#dfe8ff"
font = lambda weight, width: instantiateVariableFont(TTFont(sys.argv[1]), {"wght": weight, "wdth": width})
BOLD, PLAIN = font(740, 116), font(450, 100)


def words(f, s, x, y, size, fill):
    k, cmap, gs, out = size / f["head"].unitsPerEm, f.getBestCmap(), f.getGlyphSet(), []
    for ch in s:
        pen, g = SVGPathPen(gs), gs[cmap[ord(ch)]]
        g.draw(pen)
        out.append(f'<path transform="translate({x:.1f} {y}) scale({k:.4f} {-k:.4f})" d="{pen.getCommands()}"/>')
        x += g.width * k
    return f'<g fill="{fill}">{"".join(out)}</g>'


def square(x, y, s, fill, line=None):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" fill="{fill}"' + (f' stroke="{line}" stroke-width="2"/>' if line else "/>")


def board(x, y, step, cols, rows, seeds):
    """O quadro do site: rosa é número inicial, branco dá para alcançar somando, vazio é impossível."""
    ok, out = [False] * (cols * rows + 1), []
    for n in range(1, len(ok)):
        ok[n] = n in seeds or any(n > s and ok[n - s] for s in seeds)
        c, r = (n - 1) % cols, (n - 1) // cols
        out.append(square(x + c * step, y + r * step, step - 6, PINK if n in seeds else WHITE if ok[n] else "none", None if ok[n] else "#6f92f0"))
    return "".join(out)


def card(name, w, h, bg, art, title, lines, size):
    y = 46 + size
    text = "".join(words(BOLD, t, 36, y + i * size * 1.02, size, WHITE) for i, t in enumerate(title))
    y += (len(title) - 1) * size * 1.02 + 38
    text += "".join(words(PLAIN, t, 36, y + i * 27, 20, PALE) for i, t in enumerate(lines))
    alt = " ".join(title) + ". " + " ".join(lines)
    (OUT / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{alt}"><title>{alt}</title><rect width="{w}" height="{h}" fill="{bg}"/>{art}{text}</svg>\n', encoding="utf-8")


# Laboratório: o quadro de números
card("card-lab", 960, 250, BLUE, board(618, 38, 44, 7, 4, {4, 7, 10}), ["Neckermen", "Research Lab"], ["22 estudos em português e inglês,", "cada um com seus limites"], 48)
# Aprender: máquinas com defeito que ainda parecem perfeitas
dots = "".join(square(330 + c * 26 + (0 if (c * 3 + r * 7) % 11 == 0 else 5), 34 + r * 26 + (0 if (c * 3 + r * 7) % 11 == 0 else 5), 20 if (c * 3 + r * 7) % 11 == 0 else 10, WHITE if (c * 3 + r * 7) % 11 == 0 else PINK) for c in range(5) for r in range(7))
card("card-learn", 472, 250, "#a3155a", dots, ["Aprenda", "mexendo"], ["Cinco experimentos", "para tocar e testar"], 40)
# BSL5: o tamanho de cada compressor nos mesmos 86 arquivos
sizes = [("XZ", 2884556, "#6fb5ab"), ("BSL5", 2236278, WHITE)]
bars = "".join(f'<rect x="{318 + i * 66}" y="{214 - 150 * b / sizes[0][1]:.1f}" width="54" height="{150 * b / sizes[0][1]:.1f}" fill="{f}"/>' + words(PLAIN, n, 318 + i * 66, 236, 17, WHITE) for i, (n, b, f) in enumerate(sizes))
card("card-bsl", 472, 250, "#0a6b62", bars, ["BSL5"], ["Compressor que", "aprende enquanto lê"], 40)
