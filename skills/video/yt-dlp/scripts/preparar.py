#!/usr/bin/env python3
"""Confere se o yt-dlp está pronto para baixar do YouTube e diz o que falta.

Desde o fim de 2025, o YouTube exige que o yt-dlp resolva um desafio em JavaScript.
Para isso ele precisa de (1) um runtime JS (deno, node, quickjs ou bun) e (2) o
pacote de scripts "EJS" — que já vem nos executáveis oficiais e no pacote
"yt-dlp[default]", mas falta em versões de distribuição (apt, dnf…).

Não instala nada. Uso:
  python3 preparar.py          # diagnóstico + flags que faltam
  python3 preparar.py --testar # tenta ler os formatos de um vídeo público (sem baixar)
"""

import argparse
import platform
import re
import shutil
import subprocess
import sys

VIDEO_TESTE = "https://www.youtube.com/watch?v=aqz-KE-bpKQ"  # Big Buck Bunny, Creative Commons


def rodar(cmd: list[str], timeout: int = 90) -> tuple[int, str]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout + r.stderr)
    except (OSError, subprocess.SubprocessError) as e:
        return 1, str(e)


def instalar(item: str) -> str:
    so = platform.system()
    tabela = {
        "yt-dlp": {"Windows": "winget install --id yt-dlp.yt-dlp -e",
                   "Darwin": "brew install yt-dlp",
                   "Linux": 'uv tool install "yt-dlp[default]"   (ou: brew install yt-dlp)'},
        "ffmpeg": {"Windows": "winget install --id Gyan.FFmpeg -e", "Darwin": "brew install ffmpeg",
                   "Linux": "sudo apt install -y ffmpeg   (dnf/pacman em outras distros)"},
        "deno": {"Windows": "winget install --id DenoLand.Deno -e", "Darwin": "brew install deno",
                 "Linux": "curl -fsSL https://deno.land/install.sh | sh   (ou: brew install deno)"},
    }
    return tabela[item].get(so, tabela[item]["Linux"])


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--testar", action="store_true", help="testa com um vídeo público, sem baixar")
    a = p.parse_args()

    yt = shutil.which("yt-dlp")
    ff = shutil.which("ffmpeg")
    runtimes = {r: shutil.which(r) for r in ("deno", "node", "bun", "qjs")}
    versao = rodar([yt, "--version"])[1].strip() if yt else ""
    origem = ""
    if yt:
        origem = ("distribuição (apt/dnf)" if yt.startswith("/usr/bin") else
                  "uv/pip" if ".local" in yt else "brew" if "brew" in yt else "executável/instalador")

    print(f"{'✓' if yt else '✗'} yt-dlp   {versao or 'não encontrado'} {f'· {origem}' if origem else ''}")
    print(f"{'✓' if ff else '✗'} ffmpeg   {'ok' if ff else 'não encontrado (precisa para juntar vídeo+áudio e extrair áudio)'}")
    achados = [r for r, c in runtimes.items() if c]
    print(f"{'✓' if achados else '✗'} runtime JS  {', '.join(achados) or 'nenhum'}")

    faltas = []
    if not yt:
        faltas.append(("yt-dlp", instalar("yt-dlp")))
    if not ff:
        faltas.append(("ffmpeg", instalar("ffmpeg")))
    if not achados:
        faltas.append(("deno (runtime JS recomendado)", instalar("deno")))
    if versao:
        m = re.match(r"(\d{4})\.(\d{2})", versao)
        if m and (int(m.group(1)), int(m.group(2))) < (2025, 11):
            faltas.append(("yt-dlp novo (o seu é anterior a 2025.11, sem suporte a EJS)",
                           "yt-dlp -U   (se instalou pelo sistema, use o gerenciador dele)"))

    flags = []
    if achados and "deno" not in achados:
        flags.append(f"--js-runtimes {achados[0] if achados[0] != 'qjs' else 'quickjs'}")
    if origem == "distribuição (apt/dnf)":
        flags.append("--remote-components ejs:github")

    if faltas:
        print("\nFalta instalar (peça permissão antes de cada um):")
        for nome, cmd in faltas:
            print(f"  • {nome}\n      {cmd}")
    if flags:
        print("\nUse estas flags em todo comando para o YouTube:\n  " + " ".join(flags))
        print("Para não repetir, elas podem ir no arquivo de configuração do yt-dlp "
              "(~/.config/yt-dlp/config no Linux/Mac, %APPDATA%\\yt-dlp\\config.txt no Windows) — "
              "pergunte antes de criar.")
    if not faltas and not flags:
        print("\nTudo pronto.")

    if a.testar and yt:
        print(f"\n→ lendo formatos de um vídeo público de teste (nada é baixado)…", flush=True)
        cod, saida = rodar([yt, *" ".join(flags).split(), "--simulate", "-O", "%(title)s · %(duration_string)s",
                            VIDEO_TESTE])
        avisos = [l for l in saida.splitlines() if "challenge solving failed" in l or "JavaScript runtime" in l]
        linhas = [l for l in saida.splitlines() if l.strip() and not l.startswith(("WARNING", "ERROR"))]
        print(linhas[-1] if linhas else "(sem título)")
        print("✓ funcionando" if cod == 0 and not avisos else
              "⚠ funcionou com avisos: alguns formatos podem faltar — veja as flags acima" if cod == 0 else
              "✗ falhou")
        sys.exit(0 if cod == 0 else 1)


if __name__ == "__main__":
    main()
