# Bastidores do perfil / Behind the profile

**Commit Frontier** é uma cena em pixel art. Seis células representam seis commits reais de um instantâneo do acervo público. A disposição da grade é ilustrativa; não usa contribuições privadas nem se atualiza sozinha.

O README carrega o SVG como imagem. Os disparos, os alvos e as faíscas são animações nativas de SVG (SMIL) com um ciclo de nove segundos. As versões sem movimento não têm marcação de animação.

Para regenerar as quatro imagens da capa e os dois cartões, passando seis hashes do acervo público:

```sh
node scripts/generate-frontier.mjs $(git -C /caminho/para/Neckermen-Research log -6 --format=%h)
```

[Gerador / Generator](generate-frontier.mjs) · [Capa anterior / Previous cover](../assets/research-flow-light.svg) · [Voltar ao perfil / Back to profile](https://github.com/Neckermen)

In English: the six public commits are a snapshot. The grid layout is illustrative, not a GitHub contribution calendar. The generated SVG runs natively in the browser, with separate still images for reduced motion.
