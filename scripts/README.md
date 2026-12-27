# Bastidores do perfil / Behind the profile

A trilha usa os dias e os níveis de atividade exibidos no [calendário público do GitHub](https://github.com/users/Neckermen/contributions), sem login ou token. A posição dos quadrados acompanha as semanas e os dias da semana da grade original; quando há mais de 24 dias ativos, o pistoleiro acerta uma amostra para encurtar o ciclo.

```sh
python3 scripts/generate-contribution-trail.py
```

O robô em [trilha.yml](../.github/workflows/trilha.yml) roda isso a cada três horas e só publica quando algo muda. Ele assina como `github-actions[bot]`, para a atualização não contar como contribuição.

O movimento é SVG (SMIL), sem JavaScript no README. Com a preferência de movimento reduzido, o visitante vê o calendário parado. O pistoleiro e o deserto foram modelados em three.js: `arte/cena.html` é a cena e `arte/render.py` gera as imagens (precisa de `npm i three@0.170`, Playwright e Pillow, na mesma pasta).

**In English:** A 3D view of the public contribution calendar, redrawn every three hours by a GitHub Actions job that signs as the bot, so it does not count as a contribution. It doesn't change GitHub's native calendar.

[Gerador / Generator](generate-contribution-trail.py) · [Perfil / Profile](https://github.com/Neckermen) · [Exemplo que inspirou a seção / Inspiration](https://github.com/GabrielaZanetti/animacaoCobrinha)

## Cartões / Cards

`generate-cards.py` desenha os três cartões coloridos do perfil. Ele usa a fonte Archivo, que está no [repositório do laboratório](https://github.com/Neckermen/Neckermen-Research/tree/main/docs/assets/fonts).

```sh
pip install fonttools brotli
python3 scripts/generate-cards.py ../Neckermen-Research/docs/assets/fonts/archivo.woff2
```

**In English:** `generate-cards.py` draws the three coloured cards, using the Archivo font from the lab repository.
