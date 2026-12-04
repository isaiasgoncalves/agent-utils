# Motor HyperFrames (padrão)

Cada cena é uma função Python em `cenas.py` do projeto; `build.py` gera
`compositions/<cena>.html` (uma sub-composição por cena), o `index.html` com as
cenas em sequência, a voz, os efeitos em pistas e a trilha em blocos, e o grão
do estilo por cima. Leia a skill `hyperframes` antes da primeira cena (contrato
de render: tudo determinístico, fontes, caminhos `assets/...`).

```python
from lib import Cena, PAL, proj, municipio, legenda, svg, W_, H_

def c05(s):
    s.musica = ("crusade", 96)                 # assets/trilha/crusade.mp3 a partir de 96 s; None = sem música
    s.data("d", "14 de março de 2067", .4)     # letreiro datilografado
    s.foto("f", "fotos/fortaleza.jpg", 0, kb=(1.0, 1.12), cred="NASA, domínio público")
    t = s.W("milicias")                        # instante em que "milícias" é dita
    s.copia("pipa", "fotos/caminhao-pipa.jpg", 1150, 260, 620, 440, t, legenda="Carro-pipa, Quixadá", rot=2)
    s.carimbo("gt", "GRUPO DE TRABALHO", 140, 760, s.W("47"), tam=52)
    s.som("sirene", s.W("bezerra"), .4)

CENAS = [("C01", c01, {}), ("C02", c02, {"fixo": 6.0}), ..., ("C19", c19, {"lead": 1.2, "tail": 4.0})]
```
Opções da cena: `lead` (silêncio antes da fala, padrão 0,6 s), `tail` (depois,
1,0 s), `fixo` (duração fixa para cena sem fala). Duração = lead + fala + tail.

## Componentes (`scripts/hf/lib.py`)
| chamada | o que é |
|---|---|
| `s.W(palavra, n=1, fim=False, off=0)` | instante da n-ésima vez que a palavra (ou trecho) é dita; sem acento, pelo começo |
| `s.foto(nome, img, t, kb=(1,1.1), pan=(dx,dy), cred=, x,y,w,h)` | foto em tela cheia ou caixa, Ken Burns, crédito |
| `s.moldura(nome, img, x,y,w,h, t, de="right", kb=1.08)` | quadro emoldurado (retrato) |
| `s.copia(nome, img, x,y,w,h, t, legenda=, rot=-3)` | cópia impressa que cai na cena |
| `s.ficha(nome, nome_, titulo, detalhe, t, hold=4.6, bandeira=)` | ficha de personagem (lower third) |
| `s.data(nome, texto, t, x=, y=)` | letreiro de data/lugar datilografado |
| `s.carimbo(nome, texto, x, y, t, tam=56, rot=-6, cor=)` | carimbo que bate |
| `s.painel(nome, rótulo, título, sub, legenda, t, fonte=)` | painel lateral de mapa |
| `s.mapa(nome, mapa)` · `s.pintar(nome, mapa, k, t, dur)` | atlas e pintura da camada k |
| `s.camera(nome, x, y, zoom, t, dur, centro=)` · `camera_set` | câmera no mapa (segura as bordas) |
| `s.contador(nome, ini, fim, t, dur, fmt_js, css)` | número que conta |
| `s.texto(nome, html, css, t, classe="big")` | texto livre |
| `s.cartela(texto)` | cartela central ("fim", "continua…", título) |
| `s.video(nome, arquivo, t, dur)` | clipe mudo (ex.: animação Manim) |
| `s.mostrar(nome, t, de=(dx,dy), saida=, escala=)` | faz aparecer/sumir um elemento já adicionado |
| `s.add(html)` · `s.bg(html)` · `s.tw(js)` · `s.som(nome, t, vol)` | primitivas (`tl` é a timeline GSAP da cena) |
| `proj(mapa, lon, lat)` · `municipio(nome, uf)` · `legenda(*cats)` · `svg(w,h,corpo)` | utilidades |
Ids: use `s.p("x")` para o id real de um elemento (`#c05-x`), sempre único.
Classes do estilo para HTML próprio: `paper`, `wall`, `marble`, `spot`, `vig`,
`card` (`.k`, `.tt`), `big`, `num`, `stamp`, `lbl`, `dsp`, `a` (absoluto), `h` (começa invisível).

## Ciclo
```bash
python3 <SKILL>/scripts/hf/build.py                      # depois de cada mudança
node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs check
node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs snapshot --at 12,18.5,40
node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs render --quality delivery -o renders/video.mp4
```
`build.py` avisa cenas com tempo estimado (sem narração), efeitos ausentes e
trilha não encontrada. O render de 10 min leva dezenas de minutos: rode em
segundo plano e não rode dois renders ao mesmo tempo na máquina.

## Lições do primeiro vídeo (evite de novo)
- Animação tem que nascer da fala (`s.W`), nunca de segundos chutados.
- Uma coisa entra quando é dita e sai quando a fala muda de assunto (`saida=`);
  quadro com 6 elementos parados é cartaz, não cena.
- Texto de leitura ≥ 28 px; crédito pode ser menor (`data-layout-ignore`).
- Câmera em mapa não pode mostrar a borda (o `camera` já limita; com zoom < 1
  ou `limitar=False`, confira no snapshot).
- Cor da legenda = cor do mapa: use `legenda()` em vez de digitar cores.
- Efeito sonoro em toda ação visível importante, baixo (0,2–0,5), e a trilha a
  0,2 debaixo da voz; nada de efeito em cima de palavra-chave.
- Fontes: só as embutidas do HyperFrames resolvem pelo nome (EB Garamond,
  Playfair Display, Inter, Montserrat, Roboto, Lato...). Outra fonte precisa de
  `@font-face` para um arquivo em `assets/fonts/`.
