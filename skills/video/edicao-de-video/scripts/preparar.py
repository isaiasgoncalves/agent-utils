#!/usr/bin/env python3
"""Confere se este computador está pronto para editar vídeos e prepara a pasta do projeto.

Não instala nada sozinho: para cada item que falta, mostra o comando certo para o
sistema (winget no Windows, Homebrew no Mac, apt/dnf/pacman no Linux). Quem instala
é o Claude, pedindo permissão antes de cada comando.

Uso:
  python3 preparar.py                 # confere tudo e mostra o que falta
  python3 preparar.py --json          # o mesmo, em JSON
  python3 preparar.py --criar-pastas  # cria bruto/ estilo/ trabalho/ final/ e o ESTILO.md
  python3 preparar.py --testar        # roda o Whisper num áudio curto de teste
  python3 preparar.py --musica        # baixa e testa o librosa (opcional, ~150 MB)
  python3 preparar.py --pasta D:/Videos/canal   # outra pasta de projeto
"""

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PASTA_PADRAO = Path(os.environ.get("EDICAO_DIR", Path.home() / "Videos" / "edicao"))
SUBPASTAS = ("bruto", "estilo", "trabalho", "final")
OPCIONAIS = ("musica",)  # trilhas para sincronizar com o librosa
LIBROSA = ["uv", "run", "--python", "3.12", "--with", "librosa", "python"]
NODE_MINIMO = 18


def sistema() -> str:
    s = platform.system()
    if s == "Windows":
        return "windows"
    if s == "Darwin":
        return "mac"
    for gerenciador in ("apt", "dnf", "pacman"):
        if shutil.which(gerenciador):
            return f"linux-{gerenciador}"
    return "linux"


def rodar(cmd: list[str]) -> str:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return (r.stdout or r.stderr).strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def achar(nome: str) -> str | None:
    exe = shutil.which(nome)
    if exe:
        return exe
    for candidato in (Path.home() / ".local" / "bin" / nome, Path.home() / ".local" / "bin" / f"{nome}.exe",
                      Path.home() / ".cargo" / "bin" / nome):
        if candidato.exists():
            return str(candidato)
    return None


def versao(texto: str) -> str:
    m = re.search(r"(\d+\.\d+(?:\.\d+)?)", texto)
    return m.group(1) if m else (texto.splitlines()[0] if texto else "")


# Comandos de instalação, por item e por sistema. "linux" vale para qualquer distro.
INSTALAR = {
    "gerenciador": {
        "windows": "winget já vem no Windows 10/11 (app 'Instalador de Aplicativo' da Microsoft Store)",
        "mac": '/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"',
    },
    "python": {
        "windows": "winget install --id Python.Python.3.12 -e",
        "mac": "brew install python",
        "linux-apt": "sudo apt install -y python3",
        "linux-dnf": "sudo dnf install -y python3",
        "linux-pacman": "sudo pacman -S --noconfirm python",
    },
    "ffmpeg": {
        "windows": "winget install --id Gyan.FFmpeg -e",
        "mac": "brew install ffmpeg",
        "linux-apt": "sudo apt install -y ffmpeg",
        "linux-dnf": "sudo dnf install -y ffmpeg",
        "linux-pacman": "sudo pacman -S --noconfirm ffmpeg",
    },
    "node": {
        "windows": "winget install --id OpenJS.NodeJS.LTS -e",
        "mac": "brew install node",
        "linux-apt": "sudo apt install -y nodejs npm",
        "linux-dnf": "sudo dnf install -y nodejs npm",
        "linux-pacman": "sudo pacman -S --noconfirm nodejs npm",
    },
    "uv": {
        "windows": "winget install --id astral-sh.uv -e",
        "mac": "brew install uv",
        "linux": "curl -LsSf https://astral.sh/uv/install.sh | sh",
    },
    "whisper": {"todos": "uv tool install --python 3.12 whisper-ctranslate2"},
    "hyperframes": {"todos": "npx -y skills add heygen-com/hyperframes"},
    "librosa": {"todos": "python3 preparar.py --musica   (usa o uv; não mexe no Python do sistema)"},
}


def comando(item: str, so: str) -> str:
    opcoes = INSTALAR[item]
    return opcoes.get(so) or opcoes.get(so.split("-")[0]) or opcoes.get("todos") or ""


def skill_hyperframes() -> str | None:
    bases = [Path.home() / ".claude" / "skills", Path.home() / ".agents" / "skills",
             Path.home() / ".codex" / "skills", AQUI.parent.parent]
    for base in bases:
        if (base / "hyperframes" / "SKILL.md").exists():
            return str(base / "hyperframes")
    plugins = Path.home() / ".claude" / "plugins"
    if plugins.exists():
        for skill in plugins.rglob("hyperframes/SKILL.md"):
            return str(skill.parent)
    return None


def conferir(pasta: Path) -> dict:
    so = sistema()
    itens, itens_opcionais = [], []

    def item(chave, nome, ok, detalhe, para_que):
        itens.append({"item": chave, "nome": nome, "ok": bool(ok), "detalhe": detalhe,
                      "para_que": para_que, "instalar": "" if ok else comando(chave, so)})

    if so == "windows":
        w = shutil.which("winget")
        item("gerenciador", "winget", w, w or "não encontrado", "instalar os outros programas")
    elif so == "mac":
        b = shutil.which("brew")
        item("gerenciador", "Homebrew", b, b or "não encontrado", "instalar os outros programas")

    item("python", "Python 3", sys.version_info >= (3, 9), platform.python_version(),
         "rodar os scripts desta skill")

    ff, fp = shutil.which("ffmpeg"), shutil.which("ffprobe")
    item("ffmpeg", "FFmpeg", ff and fp, versao(rodar(["ffmpeg", "-version"])) if ff else "não encontrado",
         "ler o áudio, medir a duração e cortar o vídeo")

    node = shutil.which("node")
    v_node = rodar(["node", "--version"]) if node else ""
    maior = int(re.search(r"v?(\d+)", v_node).group(1)) if re.search(r"v?(\d+)", v_node) else 0
    item("node", "Node.js (LTS)", node and maior >= NODE_MINIMO,
         (v_node + ("" if maior >= NODE_MINIMO else f" (precisa ≥ {NODE_MINIMO})")) if node else "não encontrado",
         "rodar o HyperFrames (letreiros, listas, zooms)")

    uv = achar("uv")
    item("uv", "uv", uv, versao(rodar([uv, "--version"])) if uv else "não encontrado",
         "instalar o Whisper isolado, sem bagunçar o Python do sistema")

    wh = achar("whisper-ctranslate2")
    item("whisper", "Whisper (whisper-ctranslate2)", wh, versao(rodar([wh, "--version"])) if wh else "não encontrado",
         "transcrever a fala, de graça e sem internet")

    librosa_ok = bool(uv) and librosa_em_cache()
    itens_opcionais.append({"item": "librosa", "nome": "librosa (opcional)", "ok": librosa_ok,
                            "detalhe": "pronto" if librosa_ok else "ainda não baixado",
                            "para_que": "escutar a música e sincronizar a edição com as batidas",
                            "instalar": "" if librosa_ok else comando("librosa", so)})

    hf = skill_hyperframes()
    item("hyperframes", "Skill HyperFrames", hf, hf or "não encontrada",
         "montar os elementos visuais e renderizar o vídeo final")

    cache = Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface")) / "hub"
    modelos = sorted(p.name.split("faster-whisper-")[-1] for p in cache.glob("models--Systran--faster-whisper-*")) \
        if cache.exists() else []

    faltando_pastas = [s for s in SUBPASTAS if not (pasta / s).is_dir()]
    return {
        "sistema": so,
        "pasta": str(pasta),
        "pastas_faltando": faltando_pastas,
        "estilo_existe": (pasta / "estilo" / "ESTILO.md").exists(),
        "videos_em_bruto": sorted(p.name for p in (pasta / "bruto").glob("*") if p.is_file())
        if (pasta / "bruto").is_dir() else [],
        "modelos_whisper_baixados": modelos,
        "itens": itens,
        "opcionais": itens_opcionais,
        "pronto": all(i["ok"] for i in itens) and not faltando_pastas,
    }


def criar_pastas(pasta: Path) -> None:
    for s in SUBPASTAS + OPCIONAIS:
        (pasta / s).mkdir(parents=True, exist_ok=True)
    estilo = pasta / "estilo" / "ESTILO.md"
    if not estilo.exists():
        shutil.copy(AQUI.parent / "assets" / "ESTILO-modelo.md", estilo)
        print(f"✓ criei {estilo} (estilo padrão, pode editar)")
    print(f"✓ pastas prontas em {pasta}: " + ", ".join(f"{s}/" for s in SUBPASTAS + OPCIONAIS))


def librosa_em_cache() -> bool:
    """Confere sem baixar nada (--offline): o librosa já está no cache do uv?"""
    uv = achar("uv")
    if not uv:
        return False
    r = subprocess.run([uv, "run", "--offline", *LIBROSA[2:], "-c", "import librosa"],
                       capture_output=True, text=True)
    return r.returncode == 0


def preparar_musica() -> bool:
    uv = achar("uv")
    if not uv:
        print("✗ precisa do uv instalado antes (veja a lista do preparar.py)")
        return False
    print("→ baixando o librosa e as bibliotecas dele (~150 MB na primeira vez)…", flush=True)
    r = subprocess.run([uv, *LIBROSA[1:], "-c", "import librosa; print(librosa.__version__)"],
                       capture_output=True, text=True)
    print(f"✓ librosa {r.stdout.strip()} pronto" if r.returncode == 0 else f"✗ falhou:\n{r.stderr[-800:]}")
    return r.returncode == 0


def testar_whisper() -> bool:
    wh = achar("whisper-ctranslate2")
    if not wh or not shutil.which("ffmpeg"):
        print("✗ precisa do FFmpeg e do Whisper instalados antes do teste")
        return False
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "teste.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=3",
                        "-ac", "1", "-ar", "16000", str(wav)], check=True)
        print("→ testando o Whisper (modelo tiny, ~75 MB na primeira vez)…", flush=True)
        r = subprocess.run([wh, str(wav), "--model", "tiny", "--language", "pt", "--output_format", "json",
                            "--output_dir", tmp, "--verbose", "False"], capture_output=True, text=True)
        ok = r.returncode == 0 and (Path(tmp) / "teste.json").exists()
    print("✓ Whisper funcionando" if ok else f"✗ Whisper falhou:\n{(r.stderr or r.stdout)[-800:]}")
    return ok


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pasta", type=Path, default=PASTA_PADRAO, help="pasta do projeto de edição")
    p.add_argument("--json", action="store_true", help="saída em JSON")
    p.add_argument("--criar-pastas", action="store_true", help="cria as subpastas e o ESTILO.md padrão")
    p.add_argument("--testar", action="store_true", help="testa o Whisper com um áudio curto")
    p.add_argument("--musica", action="store_true", help="baixa e testa o librosa (opcional)")
    a = p.parse_args()
    pasta = a.pasta.expanduser().resolve()

    if a.criar_pastas:
        criar_pastas(pasta)
    if a.testar or a.musica:
        ok = (testar_whisper() if a.testar else True) and (preparar_musica() if a.musica else True)
        sys.exit(0 if ok else 1)

    r = conferir(pasta)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return

    print(f"Sistema: {r['sistema']} · pasta do projeto: {r['pasta']}\n")
    for i in r["itens"]:
        print(f"{'✓' if i['ok'] else '✗'} {i['nome']:<30} {i['detalhe']}")
    print(f"{'✓' if not r['pastas_faltando'] else '✗'} {'Pastas do projeto':<30} "
          + ("ok" if not r["pastas_faltando"] else "faltam: " + ", ".join(r["pastas_faltando"])))
    for i in r["opcionais"]:
        print(f"{'✓' if i['ok'] else '·'} {i['nome']:<30} {i['detalhe']}")
    if r["modelos_whisper_baixados"]:
        print(f"  modelos do Whisper já baixados: {', '.join(r['modelos_whisper_baixados'])}")

    faltando = [i for i in r["itens"] if not i["ok"]]
    if faltando:
        print("\nPara instalar (nesta ordem, pedindo permissão antes de cada um):")
        for i in faltando:
            print(f"  • {i['nome']} — {i['para_que']}\n      {i['instalar']}")
    if r["pastas_faltando"]:
        print(f"\nPara criar as pastas: python3 {Path(__file__).name} --criar-pastas")
    for i in r["opcionais"]:
        if not i["ok"]:
            print(f"\nOpcional — {i['nome']}: {i['para_que']}\n      {i['instalar']}")
    print("\nTudo pronto." if r["pronto"] else "")


if __name__ == "__main__":
    main()
