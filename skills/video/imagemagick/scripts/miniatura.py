#!/usr/bin/env python3
"""Gera a miniatura (thumbnail) de um vídeo do YouTube com o ImageMagick: 1280×720, JPG < 2 MB.

O fundo é uma imagem ou um quadro do próprio vídeo; por cima vai um degradê escuro à
esquerda, o título em letras grandes e, opcionalmente, um selo (ex.: "AULA 3").

Uso:
  python3 miniatura.py --fundo foto.jpg --titulo "Facade em 5 minutos"
  python3 miniatura.py --video bruto/aula.mp4 --tempo 01:23 --titulo "..." --selo "AULA 3"
  python3 miniatura.py ... --saida final/miniatura.jpg --cor-destaque "#38BDF8" --fonte DejaVu-Sans-Bold

Cores padrão = estilo da skill edicao-de-video (fundo #111827, texto #F9FAFB, destaque #38BDF8).
"""

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

W, H = 1280, 720
FONTES = ["Inter-Bold", "Inter-Black", "DejaVu-Sans-Bold", "Liberation-Sans-Bold", "Arial-Bold",
          "Helvetica-Bold", "Segoe-UI-Bold"]


def magick() -> list[str]:
    if shutil.which("magick"):
        return ["magick"]
    if shutil.which("convert"):  # ImageMagick 6
        return ["convert"]
    sys.exit("ImageMagick não encontrado. Windows: winget install --id ImageMagick.ImageMagick -e · "
             "Mac: brew install imagemagick · Linux: sudo apt install -y imagemagick")


def escolher_fonte(pedida: str | None) -> str:
    if pedida:
        return pedida
    lista = subprocess.run([*magick(), "-list", "font"], capture_output=True, text=True).stdout
    nomes = {l.split("Font:")[1].strip() for l in lista.splitlines() if "Font:" in l}
    return next((f for f in FONTES if f in nomes), "Helvetica-Bold")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    fonte_fundo = p.add_mutually_exclusive_group(required=True)
    fonte_fundo.add_argument("--fundo", type=Path, help="imagem de fundo")
    fonte_fundo.add_argument("--video", type=Path, help="vídeo de onde tirar o quadro de fundo")
    p.add_argument("--tempo", default="00:05", help="instante do quadro, com --video (padrão 00:05)")
    p.add_argument("--titulo", required=True, help="texto grande (curto: 3 a 6 palavras funciona melhor)")
    p.add_argument("--selo", default="", help="etiqueta pequena acima do título, ex.: 'AULA 3'")
    p.add_argument("--saida", type=Path, default=Path("miniatura.jpg"))
    p.add_argument("--fonte", default=None, help="nome da fonte (magick -list font) ou caminho de .ttf/.otf")
    p.add_argument("--cor-fundo", default="#111827")
    p.add_argument("--cor-texto", default="#F9FAFB")
    p.add_argument("--cor-destaque", default="#38BDF8")
    a = p.parse_args()

    im = magick()
    fonte = escolher_fonte(a.fonte)
    with tempfile.TemporaryDirectory() as tmp:
        fundo = a.fundo
        if a.video:
            fundo = Path(tmp) / "quadro.png"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", a.tempo, "-i", str(a.video), "-frames:v", "1",
                            str(fundo)], check=True)
        if not fundo or not Path(fundo).exists():
            sys.exit(f"Fundo não encontrado: {fundo}")

        r = "rgba({},{},{},{})"
        c = a.cor_fundo.lstrip("#")
        rgb = [int(c[i:i + 2], 16) for i in (0, 2, 4)]
        cmd = [*im, str(fundo), "-resize", f"{W}x{H}^", "-gravity", "center", "-extent", f"{W}x{H}",
               # degradê escuro da esquerda (opaco) para a direita (transparente)
               "(", "-size", f"{H}x{W}", f"gradient:{r.format(*rgb, 0.94)}-{r.format(*rgb, 0.05)}",
               "-rotate", "-90", ")", "-gravity", "center", "-compose", "over", "-composite",
               # título com quebra automática numa caixa de 760×420
               "(", "-size", "760x420", "-background", "none", "-fill", a.cor_texto, "-font", fonte,
               "-gravity", "west", f"caption:{a.titulo}", ")",
               "-gravity", "west", "-geometry", "+80+30", "-composite",
               # barra de destaque
               "-fill", a.cor_destaque, "-draw", f"rectangle 80,{H - 120} 260,{H - 108}"]
        if a.selo:
            # +size: senão o label herda a caixa 760×420 do título e vira um bloco
            cmd += ["(", "+size", "-background", a.cor_destaque, "-fill", a.cor_fundo, "-font", fonte, "-pointsize", "34",
                    f"label: {a.selo.upper()} ", "-bordercolor", a.cor_destaque, "-border", "14x6", ")",
                    "-gravity", "northwest", "-geometry", "+80+70", "-composite"]
        a.saida.parent.mkdir(parents=True, exist_ok=True)
        cmd += ["-strip", "-quality", "90", "-sampling-factor", "4:2:0", str(a.saida)]
        subprocess.run(cmd, check=True)

    tamanho = a.saida.stat().st_size
    if tamanho > 2_000_000:  # limite do YouTube
        subprocess.run([*im, str(a.saida), "-quality", "75", str(a.saida)], check=True)
        tamanho = a.saida.stat().st_size
    print(f"✓ {a.saida}  ({W}×{H}, {tamanho / 1e6:.2f} MB, fonte {fonte})")


if __name__ == "__main__":
    main()
