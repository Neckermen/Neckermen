# Bastidores do perfil / Behind the profile

A trilha usa os dias e os níveis de atividade exibidos no [calendário público do GitHub](https://github.com/users/Neckermen/contributions), sem login ou token. A posição dos quadrados acompanha as semanas e os dias da semana da grade original; quando há mais de 24 dias ativos, o pistoleiro acerta uma amostra para encurtar o ciclo.

```sh
python3 scripts/generate-contribution-trail.py
```

As duas imagens têm movimento em SVG (SMIL), sem JavaScript no README. Com a preferência de movimento reduzido, o visitante vê apenas o calendário estático. Os arquivos são um instantâneo e só mudam quando o gerador roda novamente.

**In English:** This is an animated snapshot of the profile's public contribution calendar. It doesn't change GitHub’s native calendar. Run the generator above to refresh the data.

[Gerador / Generator](generate-contribution-trail.py) · [Perfil / Profile](https://github.com/Neckermen) · [Exemplo que inspirou a seção / Inspiration](https://github.com/GabrielaZanetti/animacaoCobrinha)

## Cartões / Cards

`generate-cards.py` desenha os três cartões coloridos do perfil. Ele usa a fonte Archivo, que está no [repositório do laboratório](https://github.com/Neckermen/Neckermen-Research/tree/main/docs/assets/fonts).

```sh
pip install fonttools brotli
python3 scripts/generate-cards.py ../Neckermen-Research/docs/assets/fonts/archivo.woff2
```

**In English:** `generate-cards.py` draws the three coloured cards, using the Archivo font from the lab repository.
