# Revisão crítica (Etapas 6 e 7)

O objetivo é achar o que o usuário acharia ao assistir, antes dele. Você vê o
vídeo por quadros; então olhe muitos, com intenção.

## 1. Rascunho (antes do render final)
- `check` sem erros; leia cada aviso (texto pequeno, contraste, quadro parado,
  clipe passando do fim) e corrija ou justifique.
- `snapshot` em 2–3 instantes de cada cena: entrada, momento principal, saída.

## 2. Depois do render
```bash
python3 <SKILL>/scripts/revisar.py renders/video.mp4 --por-cena 3 --cada 4
```
Leia `revisao/relatorio.md` e **abra todas as folhas** (`folha-geral.jpg` e
`folha-<cena>.jpg`). Escreva `revisao/critica.md` com uma linha por defeito:
`C07 · 1:42 · grave · ficha cobre o rosto do retrato · mover ficha para a direita`.

## O que procurar
**Regras fixas**
- Algo com cara de "feito no paint": formas soltas fingindo objeto, boneco,
  ícone, seta colorida, emoji (o relatório acusa emoji no texto; os quadros
  mostram o resto).
- Ilustração gerada com defeito: texto errado, mãos, rosto plástico, bandeira
  trocada, marca d'água.

**Imagem**
- Elemento cortado na borda, texto atrás de outro, ficha sobre rosto, legenda
  ilegível sobre foto clara, texto < 28 px.
- Quadro vazio ou parado por mais de ~4 s; transição seca demais; preto entre
  cenas (o relatório lista pretos > 0,5 s).
- Mapa: borda aparecendo no zoom, rótulo sobre rótulo, legenda com cor que não
  bate, cidade falada sem rótulo, mapa que não mostra o que a fala diz.
- Foto que não é do que a fala diz (ponte errada, cidade errada), crédito
  faltando (o relatório acusa fotos sem crédito registrado).
- Repetição: a mesma imagem ou o mesmo movimento em cenas seguidas.
- Consistência do estilo: fonte fora do estilo, cor fora da paleta.

**Tempo e som**
- Imagem chegando antes ou depois da palavra (compare o instante do quadro com
  o `.words.json`).
- Loudness fora de -16 a -14 LUFS; silêncio longo não intencional; trilha
  cobrindo a voz; efeito em cima de palavra importante; música cortando seco.
- Duração total longe do alvo da sabatina.

**História**
- Final conforme a sabatina ("continua…", "fim", créditos); nenhuma chamada de
  YouTube se não pedida (o relatório acusa as frases comuns).
- Algo que a narração promete e a imagem não mostra.

## Corrigir e entregar
Corrija os graves e médios, rode `build.py`, `check`, renderize de novo e
revise de novo só as cenas mexidas. Na entrega, diga em poucas linhas o que a
revisão achou, o que foi corrigido e o que ficou (com o porquê). Não declare
o vídeo perfeito: diga o que você conferiu.
