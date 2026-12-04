#!/usr/bin/env python3
"""Transcreve vídeos em português com o Whisper (whisper-ctranslate2), localmente.

Para cada vídeo, grava em <pasta>/trabalho/:
  <nome>.transcricao.md  texto legível, uma frase por linha, com início e fim
  <nome>.transcricao.json  frases e palavras com tempos em segundos (para o plano de edição)

Uso:
  python3 transcrever.py                       # todos os vídeos de ~/Videos/edicao/bruto
  python3 transcrever.py bruto/meu_video.mp4   # só um vídeo
  python3 transcrever.py --modelo small        # mais rápido, menos preciso
  python3 transcrever.py --contexto "Facade, pipeline, código Python"  # ajuda com termos técnicos
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EXTENSOES = {".mp4", ".mov", ".mkv", ".webm", ".m4a", ".mp3", ".wav", ".ogg", ".opus", ".m4v"}
PASTA_PADRAO = Path(os.environ.get("EDICAO_DIR", Path.home() / "Videos" / "edicao"))


def tempo(s: float) -> str:
    m, s = divmod(s, 60)
    h, m = divmod(int(m), 60)
    return f"{h:02d}:{m:02d}:{s:04.1f}" if h else f"{m:02d}:{s:04.1f}"


def achar_whisper() -> str:
    exe = shutil.which("whisper-ctranslate2")
    if not exe:
        for nome in ("whisper-ctranslate2", "whisper-ctranslate2.exe"):
            candidato = Path.home() / ".local" / "bin" / nome
            if candidato.exists():
                exe = str(candidato)
    if not exe:
        sys.exit("whisper-ctranslate2 não encontrado. Instale com: uv tool install --python 3.12 whisper-ctranslate2")
    return exe


def transcrever(video: Path, saida: Path, modelo: str, contexto: str = "") -> None:
    nome = video.stem
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / f"{nome}.wav"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", str(wav)],
            check=True,
        )
        print(f"→ Transcrevendo {video.name} (modelo {modelo}; na CPU leva ~1–2× a duração do vídeo)…", flush=True)
        subprocess.run(
            [achar_whisper(), str(wav), "--model", modelo, "--language", "pt",
             "--word_timestamps", "True", "--output_format", "json", "--output_dir", tmp, "--verbose", "False"]
            + (["--initial_prompt", contexto] if contexto else []),
            check=True,
        )
        bruto = json.loads((Path(tmp) / f"{nome}.json").read_text(encoding="utf-8"))

    frases = []
    for i, seg in enumerate(bruto.get("segments", []), 1):
        palavras = [
            {"inicio": round(w["start"], 2), "fim": round(w["end"], 2), "palavra": w["word"].strip()}
            for w in seg.get("words") or []
        ]
        frases.append({
            "id": i,
            "inicio": round(palavras[0]["inicio"] if palavras else seg["start"], 2),
            "fim": round(palavras[-1]["fim"] if palavras else seg["end"], 2),
            "texto": seg["text"].strip(),
            "palavras": palavras,
        })
    for anterior, atual in zip(frases, frases[1:]):
        atual["pausa_antes"] = round(max(0.0, atual["inicio"] - anterior["fim"]), 2)
    if frases:
        frases[0]["pausa_antes"] = frases[0]["inicio"]

    duracao = float(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
        capture_output=True, text=True, check=True,
    ).stdout.strip() or 0)

    saida.mkdir(parents=True, exist_ok=True)
    dados = {"video": str(video), "duracao": round(duracao, 2), "idioma": "pt", "modelo": modelo, "frases": frases}
    (saida / f"{nome}.transcricao.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")

    linhas = [f"# Transcrição — {video.name}", "", f"Duração: {tempo(duracao)} · modelo Whisper `{modelo}`", ""]
    for f in frases:
        pausa = f" _(pausa de {f['pausa_antes']:.1f} s antes)_" if f.get("pausa_antes", 0) >= 1.0 else ""
        linhas.append(f"- **[{tempo(f['inicio'])} → {tempo(f['fim'])}]** {f['texto']}{pausa}")
    (saida / f"{nome}.transcricao.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"✓ {saida / (nome + '.transcricao.md')}  ({len(frases)} frases)")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("videos", nargs="*", help="arquivos de vídeo (padrão: tudo em <pasta>/bruto)")
    p.add_argument("--pasta", type=Path, default=PASTA_PADRAO, help="pasta do projeto de edição")
    p.add_argument("--modelo", default="medium", help="tiny, base, small, medium, large-v3 (padrão: medium)")
    p.add_argument("--contexto", default="", help="frase com termos do assunto, ex.: 'código, Facade, pipeline, Python'")
    a = p.parse_args()

    def resolver(v: str) -> Path:
        for c in (Path(v), Path.cwd() / v, a.pasta / v, a.pasta / "bruto" / v):
            if c.exists():
                return c.resolve()
        return Path(v)

    videos = [resolver(v) for v in a.videos]
    if not videos:
        videos = sorted(v for v in (a.pasta / "bruto").glob("*") if v.suffix.lower() in EXTENSOES)
    if not videos:
        sys.exit(f"Nenhum vídeo em {a.pasta / 'bruto'}.")
    for v in videos:
        if not v.exists():
            sys.exit(f"Arquivo não encontrado: {v}")
        transcrever(v, a.pasta / "trabalho", a.modelo, a.contexto)


if __name__ == "__main__":
    main()
