---
name: produtor-de-video
description: "Produz um vídeo narrado completo sobre QUALQUER tema (documentário histórico, ficção especulativa, explicativo, ciência, economia, biografia, geopolítica, história de uma cidade), com estilo visual e motor trocáveis (HyperFrames por padrão; Manim via manim-explainer-video; ou os dois misturados). Começa por uma sabatina que fecha todas as decisões, depois roteiro e storyboard, narração neural sincronizada palavra a palavra, fotos reais do Wikimedia, ilustrações geradas pelo Gemini, mapas do IBGE e de ruas reais, efeitos do Freesound, trilha com os MP3s do usuário, montagem e revisão crítica antes de entregar. Use SEMPRE que o usuário pedir para fazer, produzir, roteirizar ou montar um vídeo, documentário, episódio, vídeo-ensaio ou animação narrada, mesmo sem dizer 'skill', e quando pedir a Parte II de um vídeo já feito com ela."
---

# Produtor de vídeo

Leva um tema até um MP4 narrado, com créditos. Você é o produtor: decide com o
usuário, escreve, busca e gera os recursos, monta, assiste e corrige.

`<SKILL>` abaixo é a pasta desta skill (a "Base directory" mostrada quando ela
carrega). Rode todos os scripts **na raiz do projeto do vídeo**. A configuração
de cada vídeo fica em `video.config.json` (só o que muda; padrões em
`assets/config_padrao.json`). Se o usuário pedir "outra voz", "sem música",
"outro estilo", mude a config, não os scripts.

## Duas regras fixas (valem para todo vídeo, independentemente da sabatina)

1. **Nada de desenho "feito no paint" nem emoji.** Nada de bonecos de CSS,
   formas geométricas fingindo ser objetos, clip-art, ícones de emoji, setas
   coloridas soltas. Uma pessoa, objeto ou lugar entra como foto real (Wikimedia),
   ilustração gerada com acabamento (Gemini, prompt de estilo), mapa feito de
   dados reais, ou tipografia bem composta. Motivo: o primeiro vídeo desta linha
   foi rejeitado por parecer amador exatamente por isso; o acabamento é o que
   separa um vídeo que se assiste de um que se fecha. Se um assunto não tem
   imagem possível, resolva com tipografia, mapa ou documento (carta, jornal,
   cédula gerados), não com desenho improvisado.
2. **Reassista o vídeo criticamente antes de entregar.** Depois do render,
   extraia quadros (`revisar.py`), olhe as folhas de contato cena a cena, ouça o
   áudio pelas medidas e escreva `revisao/critica.md` com os defeitos e o que
   corrigiu. Você não vê o vídeo de outro jeito: os quadros são seus olhos.
   Entregar sem isso é entregar às cegas. Corrija o que achar e só então entregue,
   dizendo o que ficou de fora.

Todo o resto (estilo serifado, um mapa por cena, final "continua…", sem
chamadas de YouTube, voz Iapetus, duração) é **escolha da sabatina**, com os
padrões dela.

## Fluxo

| Etapa | Saída | Guia |
|---|---|---|
| 0. Ambiente e pasta | projeto HyperFrames + esqueleto | abaixo |
| 1. Sabatina ✋ | `roteiro/briefing.md`, `video.config.json` | `references/sabatina.md` |
| 2. Roteiro e storyboard ✋ | `roteiro/roteiro.md`, `roteiro/storyboard.md`, `narracao.json` | `references/roteiro.md` |
| 3. Narração | `audio/<CENA>.mp3` + `.words.json` | `references/narracao.md` |
| 4. Recursos | fotos, ilustrações, mapas, efeitos, trilha | `references/recursos.md`, `references/mapas.md` |
| 5. Montagem | `cenas.py` → `index.html` | `references/motores/<motor>.md` |
| 6. Rascunho e quadros | check limpo, snapshots olhados | `references/revisao.md` |
| 7. Render, revisão crítica, entrega ✋ | MP4, `revisao/critica.md`, `CREDITOS.md` | `references/revisao.md` |

✋ = o usuário aprova antes de seguir. Entre os ✋, avance sem perguntar.
A fala manda no tempo: a narração é gerada **antes** da montagem e cada
animação é disparada pela palavra que a explica (`s.W("palavra")`). Por isso a
ordem 3 → 5 não se inverte.

### Etapa 0 — Ambiente e pasta
```bash
python3 <SKILL>/scripts/check_env.py          # ferramentas e chaves (só diz se existem)
node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs init <pasta> --skip-skills --skill=hyperframes
python3 <SKILL>/scripts/novo_projeto.py <pasta> --estilo <estilo> --motor <motor>
```
Para o motor `manim` puro, pule o init do HyperFrames e siga `references/motores/manim.md`.
**Chaves de API:** nunca crie, copie, leia em voz alta ou mostre um `.env`. Os
scripts leem `GEMINI_API_KEY` etc. do ambiente ou do `.env` do projeto sem
imprimir. Se faltar, peça ao usuário para copiar o `.env` dele para a pasta (ele
mesmo roda o `cp`). Uma "Parte II" é um projeto novo que reaproveita estilo,
personagens e `prompts/` da Parte I: copie esses arquivos, não o `.env`.

### Etapa 1 — Sabatina
Leia `references/sabatina.md` e faça as perguntas que o pedido não respondeu,
em até 3 rodadas, cada pergunta com sua recomendação. Termina com o briefing
escrito e a config gravada. Sem sabatina fechada, não produza nada: um vídeo de
10 minutos no tom errado custa horas, e as perguntas custam minutos.

### Etapa 2 — Roteiro e storyboard
`references/roteiro.md`. O roteiro é narração por cena (`narracao.json`); o
storyboard diz, para cada cena, o que se vê em cada frase, que recurso cada
imagem exige e de onde ele vem. Mostre os dois ao usuário e espere o ok: é o
último ponto barato para mudar a história.

### Etapa 3 — Narração
```bash
~/.local/share/uv/tools/whisper-ctranslate2/bin/python <SKILL>/scripts/narrar.py   # todas as cenas novas
```
Ouça pelo menos a primeira cena (duração, sotaque, pronúncia). Nomes que a voz
erra vão em `tts.pronuncia` (`{"Lulatron": "Lulatrôn"}`), não no texto.

### Etapa 4 — Recursos
Liste no storyboard cada recurso e busque em lote:
- fotos e objetos reais: `prompts/fotos.json` → `baixar_wikimedia.py`
- ilustrações (retratos, personagens, documentos, cédulas, bandeiras): `prompts/imagens.json` → `gerar_imagens.py`
- mapas de região: `baixar_malhas.py` + `geo/mapas.json` → `mapas.py`; mapa de cidade com ruas: `mapa_ruas.py`
- efeitos: `prompts/sfx.json` → `baixar_sfx.py`
- trilha: os MP3s do usuário em `assets/trilha/` (pergunte quais; não invente música)
Abra (Read) cada imagem baixada ou gerada antes de usá-la: busca acerta a palavra
e erra o assunto, e o gerador às vezes erra texto, mãos e bandeiras.

### Etapa 5 — Montagem
Motor `hyperframes` (padrão): escreva `cenas.py` com os componentes de
`scripts/hf/lib.py` e rode `python3 <SKILL>/scripts/hf/build.py`. API e padrões
em `references/motores/hyperframes.md`. Motor `manim` ou `misto`:
`references/motores/manim.md`. Leia também a skill `hyperframes` antes da
primeira composição (contrato de render).

### Etapa 6 — Rascunho
`npx hyperframes check` sem erros, avisos lidos; `snapshot` em 2–3 instantes de
cada cena; olhe e corrija. Mostre ao usuário um trecho ou as folhas se a
sabatina pediu aprovação de rascunho.

### Etapa 7 — Render, revisão crítica e entrega
```bash
node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs render --quality delivery -o renders/<nome>.mp4
python3 <SKILL>/scripts/revisar.py renders/<nome>.mp4
python3 <SKILL>/scripts/creditos.py "<título>"
```
Siga `references/revisao.md`: olhe todas as folhas, escreva `revisao/critica.md`,
corrija, renderize de novo. Entregue o MP4, os créditos e um resumo honesto da
crítica (o que foi corrigido, o que ficou e por quê). O usuário diz se está bom.

## Estilos e motores

- Estilos prontos em `assets/estilos/`: `documentario-historico` (serifado,
  papel, molduras douradas, grão) e `moderno-limpo` (sem serifa, cartões
  claros). Um estilo novo é uma pasta com `estilo.css` (as mesmas classes) e
  `estilo.json` (fontes, paleta, cores do mapa, prefixos de ilustração, grão).
  Veja `references/estilos.md`; para criar um, copie o mais próximo para
  `estilo/<nome>/` no projeto.
- Motores: `hyperframes` (documentário, ensaio, notícia, história: fotos,
  mapas, tipografia), `manim` (matemática e mecanismos: delega à skill
  `manim-explainer-video`, reaproveitando a sabatina e a narração), `misto`
  (cenas de explicação em Manim viram clipes dentro do HyperFrames).

## Scripts (todos com `--help` no docstring do topo)

| Script | Faz |
|---|---|
| `check_env.py` | confere ffmpeg, magick, chrome, whisper, skill hyperframes, chaves |
| `novo_projeto.py` | esqueleto: cenas.py, narracao.json, prompts/, pastas, .gitignore |
| `narrar.py` | voz por cena + tempo de cada palavra (Gemini, ElevenLabs, OpenAI, edge, comando) |
| `gerar_imagens.py` | ilustrações Gemini com prefixo do estilo e imagem de referência |
| `baixar_wikimedia.py` | fotos/objetos com licença livre e crédito |
| `baixar_sfx.py` | efeitos do Freesound via Openverse, cortados e normalizados |
| `baixar_malhas.py` | malha municipal/estadual do IBGE, países e rios (Natural Earth) |
| `mapas.py` | mapas de atlas por cena, com áreas que se pintam e rótulos |
| `mapa_ruas.py` | mapa de cidade com ruas reais (tiles Esri) no tom do estilo |
| `hf/lib.py`, `hf/build.py` | componentes de cena e montagem do HyperFrames |
| `revisar.py` | quadros por cena, folhas de contato, loudness, silêncios, alertas das regras |
| `creditos.py` | CREDITOS.md com tudo o que entrou |
