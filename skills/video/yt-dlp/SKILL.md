---
name: yt-dlp
description: Baixa vídeos, áudios, legendas, capítulos, miniaturas e metadados do YouTube e de centenas de outros sites com o yt-dlp, pela linha de comando - um trecho só, só o áudio, a melhor qualidade em MP4, uma playlist inteira sem repetir, legendas em português. Também prepara o yt-dlp na primeira vez (runtime JavaScript que o YouTube passou a exigir). Use sempre que a pessoa pedir para baixar, salvar, pegar, extrair o áudio ou as legendas de um link de vídeo, ou trazer um vídeo do próprio canal para editar, mesmo sem citar o yt-dlp.
---

# yt-dlp

Esta skill baixa mídia de um link pela linha de comando. Ela funciona com YouTube, Vimeo, Instagram, X, TikTok, Twitch e muitos outros sites (`yt-dlp --list-extractors`). Tudo pode ser simulado antes, sem baixar nada.

## Antes de baixar: direitos

Baixe só o que a pessoa pode usar:

- vídeos do próprio canal;
- vídeos em Creative Commons ou em domínio público (o campo `%(license)s` mostra a licença);
- material com autorização;
- uso pessoal que os termos do site permitam.

Se ela quiser **reusar** um trecho de terceiros num vídeo publicado, avise que isso pode gerar um aviso de direitos autorais (Content ID) e sugira uma fonte livre. A skill **não contorna DRM**, e um vídeo pago ou protegido não baixa. Nunca use `--cookies-from-browser` sem pedir: essa opção lê a sessão do navegador da pessoa, e só se justifica para baixar conteúdo da própria conta, como um vídeo privado ou não listado do canal dela.

## 0. Preparar (primeira vez)

```bash
python3 <skill>/scripts/preparar.py --testar
```

O comando confere o yt-dlp, o FFmpeg e um runtime JavaScript. Depois, tenta ler um vídeo público de teste, sem baixar nada. O YouTube passou a exigir um desafio em JavaScript, então sem runtime os formatos bons somem:

- Instale o que faltar, **com permissão para cada item**, usando o comando que o script mostrar (winget, brew, uv ou apt). Prefira o `deno` como runtime, porque o yt-dlp já usa o deno sem configurar nada. Se o computador já tiver `node`, ele também serve.
- Se o script listar flags (`--js-runtimes node`, `--remote-components ejs:github`), use essas flags em **todos** os comandos do YouTube abaixo. Elas podem ir no arquivo de configuração do yt-dlp, mas só se a pessoa aceitar.
- O site mudou e o download parou de funcionar? Atualize primeiro: `yt-dlp -U`, ou pelo gerenciador que instalou o yt-dlp.

## 1. Olhar antes de baixar

```bash
yt-dlp --simulate -O "%(title)s · %(duration_string)s · %(uploader)s · %(license)s" URL
yt-dlp -F URL                       # lista os formatos (resolução, codec, tamanho)
yt-dlp --flat-playlist -O "%(playlist_index)s %(title)s" URL_DA_PLAYLIST
```

Mostre à pessoa o título, a duração e o tamanho aproximado, e pergunte antes de baixar algo grande (mais de 1 GB ou uma playlist inteira).

## 2. Receitas

Use `-P` para escolher a pasta. Para editar com a skill `edicao-de-video`, o vídeo vai para `~/Videos/edicao/bruto`.

| Quero | Comando |
| --- | --- |
| Melhor qualidade, em MP4 | `yt-dlp -t mp4 -P ~/Videos/edicao/bruto URL` |
| Até 1080p (menor e mais rápido) | `yt-dlp -t mp4 -S "res:1080" URL` |
| Só o áudio em MP3 | `yt-dlp -t mp3 URL` (ou `-t aac`; outro formato: `-x --audio-format opus`) |
| Só um trecho | `yt-dlp -t mp4 --download-sections "*02:10-03:45" --force-keyframes-at-cuts URL` |
| Só um capítulo | `yt-dlp -t mp4 --download-sections "Introdução" URL` (aceita regex do título do capítulo) |
| Um arquivo por capítulo | `yt-dlp -t mp4 --split-chapters URL` |
| Legendas em português | `yt-dlp --skip-download --write-subs --write-auto-subs --sub-langs "pt.*" --convert-subs srt URL` |
| Legenda embutida no vídeo | `yt-dlp -t mp4 --embed-subs --sub-langs "pt.*" URL` |
| Miniatura | `yt-dlp --skip-download --write-thumbnail --convert-thumbnails png URL` |
| Metadados (descrição, capítulos, tags) | `yt-dlp --skip-download --write-info-json --write-description URL` |
| Playlist ou canal sem baixar repetido | `yt-dlp -t mp4 --download-archive baixados.txt -o "%(playlist_index)03d - %(title)s.%(ext)s" URL` |
| Só o vídeo de um link que tem `&list=` | acrescente `--no-playlist` |
| Live desde o começo | `yt-dlp --live-from-start URL` |
| Nomes sem acento nem espaço | acrescente `--restrict-filenames` |

- O nome do arquivo é controlado com `-o`. O padrão é `%(title)s [%(id)s].%(ext)s`. Para editar, um nome curto ajuda: `-o "%(title).60s.%(ext)s"`.
- `-t mp4` junta o melhor vídeo com o melhor áudio e entrega MP4. Para isso precisa do FFmpeg.
- Para legendas, `--write-subs` pega as que o autor enviou e `--write-auto-subs` pega as automáticas do YouTube, que são mais fracas que o Whisper. Para editar, transcreva com a skill `edicao-de-video`.

## 3. Depois de baixar

Informe onde ficou o arquivo, o tamanho e a duração (`ffprobe -v error -show_entries format=duration -of csv=p=0 arquivo`). Se for para editar, sugira o próximo passo: a skill `edicao-de-video`. Se for uma música para trilha e a licença não estiver clara, lembre que ela pode bloquear o vídeo.

## Problemas comuns

| Mensagem | O que fazer |
| --- | --- |
| `No supported JavaScript runtime` / `n challenge solving failed` | Rode `preparar.py` e use as flags que ele indicar, ou instale o deno |
| `Sign in to confirm you're not a bot` | Espere, tente com outra rede ou, com permissão, use `--cookies-from-browser firefox` (ou outro navegador) |
| `Requested format is not available` | Veja `-F` e escolha outro, ou troque `-S` por algo menos restrito |
| `HTTP Error 403` ou download para no meio | `yt-dlp -U`. Se persistir, tente de novo mais tarde |
| `ffmpeg not found` | Instale o FFmpeg: sem ele, o yt-dlp não junta vídeo e áudio |
| `Private video` / `members-only` | Só com a conta que tem acesso (cookies, com permissão) |
