---
name: imagemagick
description: Cria e transforma imagens pela linha de comando com o ImageMagick - miniatura (thumbnail) de YouTube pronta com título e selo, redimensionar, cortar, converter formato (HEIC, WebP, PNG, JPG, PDF), comprimir, pôr texto, borda, sombra ou marca d'água, tirar fundo de cor sólida, juntar imagens em grade ou folha de contato, fazer GIF e processar pastas inteiras de uma vez. Também instala o ImageMagick na primeira vez. Use sempre que a pessoa pedir para mexer em imagens, fotos, prints ou capas em lote ou de forma precisa, fazer a capa ou thumbnail de um vídeo, mesmo sem citar o ImageMagick.
---

# ImageMagick

Esta skill transforma imagens por comandos que dá para repetir em uma imagem ou em mil. Na versão 7, todos os comandos começam com `magick`. A versão 6, que ainda vem em algumas distribuições Linux, usa `convert`, `mogrify` e `montage`. As opções são as mesmas nas duas.

## 0. Preparar (primeira vez)

```bash
magick -version        # v7. Se não existir, tente: convert -version (v6)
```

Se faltar, instale **com a permissão da pessoa**:

| Sistema | Comando |
| --- | --- |
| Windows | `winget install --id ImageMagick.ImageMagick -e` (depois, abra um terminal novo) |
| Mac | `brew install imagemagick` |
| Linux | `sudo apt install -y imagemagick`. Com `sudo`, peça para a pessoa rodar. A versão do apt pode ser a 6; use `convert` no lugar de `magick` |

Para converter PDF, o ImageMagick também precisa do Ghostscript: `winget install ArtifexSoftware.GhostScript`, `brew install ghostscript` ou `apt install ghostscript`. Para ver as fontes disponíveis, use `magick -list font | grep Font:`. Também dá para usar o caminho de um arquivo `.ttf`.

**Nunca sobrescreva o original sem avisar.** `mogrify` altera os arquivos no lugar. Por isso, use `-path saida/` ou trabalhe numa cópia. Antes de mudar uma pasta inteira, teste numa imagem e mostre o resultado.

## 1. Miniatura de YouTube

```bash
python3 <skill>/scripts/miniatura.py --video bruto/aula.mp4 --tempo 01:23 \
  --titulo "Padrão Facade em 5 minutos" --selo "Aula 3" --saida final/miniatura.jpg
python3 <skill>/scripts/miniatura.py --fundo foto.jpg --titulo "..."   # fundo a partir de uma imagem
```

O script gera um JPG de 1280×720 com menos de 2 MB, que é o limite do YouTube. A imagem tem um degradê escuro à esquerda, o título com quebra automática, uma barra de destaque e um selo opcional. As cores seguem o `ESTILO.md` da skill `edicao-de-video`. Para mudá-las, use `--cor-fundo`, `--cor-texto`, `--cor-destaque` e `--fonte`.

- Um título de 3 a 6 palavras fica legível no celular. Uma frase longa vira texto miúdo.
- Escolha um quadro com rosto ou com o assunto à direita, porque o texto ocupa a esquerda. Para achar um bom instante, extraia alguns quadros com `ffmpeg -ss T -i video -frames:v 1 q.png`.
- **Depois de gerar, abra a imagem (Read) e confira.** Veja se o texto não cobre o rosto e se dá para ler. Mostre o resultado à pessoa.

## 2. Receitas

| Quero | Comando |
| --- | --- |
| Redimensionar (cabe em 1920×1080, mantendo proporção) | `magick in.jpg -resize 1920x1080 out.jpg` |
| Preencher exatamente 1920×1080 (corta o excesso) | `magick in.jpg -resize 1920x1080^ -gravity center -extent 1920x1080 out.jpg` |
| Só diminuir, nunca aumentar | `-resize 1920x1080\>` |
| Cortar um retângulo | `magick in.png -crop 800x600+100+50 +repage out.png` (largura×altura+x+y) |
| Tirar a borda vazia | `magick in.png -trim +repage out.png` |
| Converter formato | `magick foto.heic foto.jpg` (vale para webp, png, jpg, tiff, avif…) |
| Comprimir JPG para a web | `magick in.jpg -strip -quality 82 -sampling-factor 4:2:0 out.jpg` |
| PDF → PNG por página | `magick -density 200 doc.pdf -alpha remove pagina-%02d.png` |
| Imagens → PDF | `magick *.png -quality 90 saida.pdf` |
| Texto sobre a imagem | `magick in.jpg -gravity south -font Inter-Bold -pointsize 60 -fill white -stroke black -strokewidth 2 -annotate +0+40 "Texto" out.jpg` |
| Marca d'água no canto | `magick in.jpg logo.png -gravity southeast -geometry +30+30 -compose dissolve -define compose:args=60 -composite out.jpg` |
| Borda | `magick in.png -bordercolor "#111827" -border 20 out.png` |
| Cantos arredondados (raio 24) | `magick in.png \( +clone -alpha off -fill black -colorize 100 -fill white -draw "roundrectangle 0,0 %[fx:w-1],%[fx:h-1] 24,24" \) -alpha off -compose CopyOpacity -composite out.png` |
| Sombra suave (precisa de PNG) | `magick in.png \( +clone -background black -shadow 60x12+0+8 \) +swap -background none -layers merge +repage out.png` |
| Tirar fundo branco (cor sólida) | `magick in.png -fuzz 8% -transparent white out.png` |
| Grade / folha de contato | `magick montage *.jpg -tile 4x -geometry 400x225+8+8 -background "#111827" folha.jpg` |
| Lado a lado / um sobre o outro | `magick a.png b.png +append lado.png` · `-append` para empilhar |
| GIF a partir de imagens | `magick -delay 8 -loop 0 quadro-*.png -layers optimize anim.gif` (delay em centésimos de segundo) |
| Pasta inteira, sem tocar nos originais | `mkdir -p web && magick mogrify -path web -resize 1600x\> -strip -quality 82 -format jpg *.png` |
| Ver tamanho e informações | `magick identify -format "%f %wx%h %b\n" *.jpg` |
| Comparar duas imagens | `magick compare -metric RMSE a.png b.png diff.png` |

No Windows (PowerShell), os parênteses vão sem barra: `(` e `)`, não `\(` e `\)`. Os sinais `^` e `>` vão entre aspas: `"1920x1080^"`.

## 3. Dicas

- As opções valem na ordem em que aparecem. Configurações como `-size`, `-font`, `-fill` e `-gravity` continuam valendo até serem trocadas, inclusive dentro de `( … )`. Se um `label:` ou `caption:` sair do tamanho errado, ponha `+size` antes dele.
- `caption:` quebra o texto para caber numa caixa definida com `-size LxA`. `label:` faz uma linha só.
- Para fundo transparente, salve em PNG ou WebP. O JPG não tem transparência.
- Recorte de pessoa ou objeto com fundo complexo é tarefa de IA, e o ImageMagick só remove cor sólida. Para isso, use a skill `media-use`, que tem recorte de fundo.
- Depois de qualquer transformação visual, abra o resultado (Read) antes de entregar.
