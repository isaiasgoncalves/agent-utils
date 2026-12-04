# Recursos (Etapa 4)

Toda imagem que aparece é foto real, ilustração gerada com acabamento, mapa de
dados reais ou tipografia. Antes de usar, **abra a imagem (Read) e confira**.

## Fotos e objetos reais — Wikimedia Commons
`prompts/fotos.json`:
```json
{"marginal": "File:Traffic_jam_Marginal_Pinheiros_6122_SAO_07_2009.jpg",
 "caminhao-pipa": "search:caminhão-pipa",
 "botijao": "search:botijão de gás GLP"}
```
`python3 <SKILL>/scripts/baixar_wikimedia.py prompts/fotos.json --pasta fotos`
(use `--pasta objetos` para objetos recortáveis). Prefira `File:` exato quando
souber; a busca devolve o primeiro com licença aceita (CC0, domínio público,
BY, BY-SA; nunca NC/ND). Grava `assets/<pasta>/orig/` e `creditos.json`.
Depois trate: recorte para 16:9 ou para a moldura, cor do estilo
(`magick in.jpg -resize 1920x1080^ -gravity center -extent 1920x1080 -modulate 100,70 out.jpg`,
ou `npx hyperframes media-treatment` para grão e grade) e grave em
`assets/<pasta>/<nome>.jpg`. Objeto com fundo: recorte com `/media-use` (cutout).
Crédito na tela quando a foto ocupa o quadro (`foto(..., cred="Autor, licença")`).

## Ilustrações — Gemini (imagem)
`prompts/imagens.json`:
```json
{"general": {"tipo": "retrato", "prompt": "Three-quarter portrait of a fictional ... Vertical 3:4."},
 "general-corpo": {"tipo": "retrato", "prompt": "Full-body portrait of THIS character (keep the face exactly as in the reference) ...", "ref": "assets/gerado/general.png"},
 "cedula": {"tipo": "cedula", "prompt": "Text exactly: 'REINO DO SIARÁ', 'DEZ JANGADAS'. Vignette of a jangada ... Wide 2:1."},
 "bandeira-x": {"tipo": "bandeira", "prompt": "Flag of ...: royal blue field, centered gold crown ..."}}
```
`python3 <SKILL>/scripts/gerar_imagens.py [nome ...]`. O `tipo` puxa o prefixo
do estilo (`estilo.json → ilustracao`); o script acrescenta "sem emoji, sem
clip-art, sem marca d'água". Escreva o prompt em inglês, descrevendo
composição, luz, enquadramento e proporção. Texto dentro da imagem: escreva
`Text exactly: '...'` e confira letra por letra. Personagem recorrente: gere o
retrato base e passe `ref` nas outras. Pessoa real: use foto real, não gere.
Se ficou com cara de IA genérica (rosto plástico, mãos erradas), refaça com
mais especificidade de época, material e luz, ou troque por foto.

## Efeitos sonoros — Freesound via Openverse
`prompts/sfx.json`: `{"sirene": ["police siren", 2, 15]}` (termo em inglês,
duração mín./máx. em s). `python3 <SKILL>/scripts/baixar_sfx.py prompts/sfx.json`.
Sem manifesto baixa os efeitos que os componentes tocam (typing, whoosh-short,
carimbo, impacto, whoosh-cinematic). Saída normalizada em `assets/sfx/`,
créditos em `fontes.json`. A skill `media-use` também tem um pacote local de
efeitos (`~/.claude/skills/media-use/audio/assets/sfx/`): copie para
`assets/sfx/<nome>.mp3` quando servir.

## Trilha
Só os MP3s do usuário (ou silêncio). Copie para `assets/trilha/<nome>.mp3`
(nome curto, sem espaço). Em cada cena, `s.musica = ("nome", segundo_inicial)`;
cenas seguidas com o mesmo nome viram um bloco contínuo com fade. Volume em
`audio.trilha_volume` (0,2 debaixo da voz). Escolha o trecho (segundo inicial)
ouvindo onde a música tem a energia da cena.

## Mapas
Ver `mapas.md`.
