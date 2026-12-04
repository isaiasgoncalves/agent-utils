#!/usr/bin/env python3
"""Escuta uma música com o librosa e salva o mapa de batidas para sincronizar a edição.

Roda sem instalar nada no sistema, com o uv:
  uv run --python 3.12 --with librosa python musica.py musica/trilha.mp3

Grava em <pasta>/trabalho/<nome>.musica.json:
  bpm, duracao, batidas[] (segundos), tempos_fortes[] (1º tempo de cada compasso, estimado),
  acentos[] (ataques mais fortes: bons pontos para entrar um letreiro ou zoom),
  secoes[] (partes da música, com energia média: intro, refrão, ponte…),
  energia[] (volume relativo por segundo, 0–1: mostra onde a música cresce ou some)

Opções:
  --secoes 6        quantas partes procurar (padrão: automático, ~1 a cada 30 s)
  --compasso 4      tempos por compasso (padrão 4)
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

PASTA_PADRAO = Path(os.environ.get("EDICAO_DIR", Path.home() / "Videos" / "edicao"))

try:
    import librosa
    import numpy as np
except ImportError:
    sys.exit("librosa não encontrado. Rode com: uv run --python 3.12 --with librosa python musica.py <arquivo>")


def r2(x) -> float:
    return round(float(x), 2)


def carregar(arquivo: Path, sr: int = 22050):
    # Converte com o FFmpeg primeiro: aceita qualquer formato (mp3, m4a, o áudio de um vídeo…).
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "musica.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(arquivo), "-vn", "-ac", "1", "-ar", str(sr),
                        str(wav)], check=True)
        return librosa.load(str(wav), sr=sr, mono=True)


def analisar(arquivo: Path, n_secoes: int | None, compasso: int) -> dict:
    y, sr = carregar(arquivo)
    duracao = librosa.get_duration(y=y, sr=sr)
    hop = 512

    onset_env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    tempo, beat_frames = librosa.beat.beat_track(onset_envelope=onset_env, sr=sr, hop_length=hop)
    bpm = float(np.atleast_1d(tempo)[0])
    batidas = librosa.frames_to_time(beat_frames, sr=sr, hop_length=hop)

    # Tempo forte: escolhe a fase do compasso cujas batidas têm mais ataque em média.
    fortes = []
    if len(beat_frames) >= compasso:
        forca = onset_env[beat_frames]
        fase = int(np.argmax([forca[i::compasso].mean() for i in range(compasso)]))
        fortes = batidas[fase::compasso]

    # Acentos: ataques bem acima da média, separados por pelo menos ~1 s.
    picos = librosa.util.peak_pick(onset_env, pre_max=20, post_max=20, pre_avg=40, post_avg=40,
                                   delta=float(np.std(onset_env)), wait=int(sr / hop))
    acentos = sorted(zip(librosa.frames_to_time(picos, sr=sr, hop_length=hop), onset_env[picos]),
                     key=lambda t: -t[1])[: max(8, int(duracao / 10))]
    max_acento = max((f for _, f in acentos), default=1.0) or 1.0

    # Seções: agrupa trechos parecidos em timbre e harmonia.
    if n_secoes is None:
        n_secoes = int(min(10, max(2, round(duracao / 30))))
    feats = np.vstack([librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=hop),
                       librosa.feature.mfcc(y=y, sr=sr, hop_length=hop, n_mfcc=13)])
    feats = librosa.util.sync(feats, beat_frames) if len(beat_frames) > n_secoes else feats
    limites = librosa.segment.agglomerative(feats, n_secoes)
    if len(beat_frames) > n_secoes:
        marcos = [0.0] + [float(batidas[min(b - 1, len(batidas) - 1)]) if b > 0 else 0.0 for b in limites[1:]]
    else:
        marcos = list(librosa.frames_to_time(limites, sr=sr, hop_length=hop))
    marcos = sorted(set(r2(m) for m in marcos)) + [r2(duracao)]

    rms = librosa.feature.rms(y=y, hop_length=hop)[0]
    t_rms = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop)
    topo = float(rms.max()) or 1.0
    energia = [r2(rms[(t_rms >= s) & (t_rms < s + 1)].mean() / topo) if ((t_rms >= s) & (t_rms < s + 1)).any() else 0.0
               for s in range(int(np.ceil(duracao)))]

    secoes = []
    for i, (ini, fim) in enumerate(zip(marcos, marcos[1:]), 1):
        if fim - ini < 1:
            continue
        trecho = energia[int(ini):max(int(ini) + 1, int(fim))]
        secoes.append({"id": f"s{i}", "inicio": ini, "fim": fim, "energia": r2(sum(trecho) / len(trecho))})

    return {
        "arquivo": str(arquivo),
        "duracao": r2(duracao),
        "bpm": round(bpm, 1),
        "segundos_por_batida": r2(60 / bpm) if bpm else None,
        "compasso": compasso,
        "batidas": [r2(t) for t in batidas],
        "tempos_fortes": [r2(t) for t in fortes],
        "acentos": sorted(({"t": r2(t), "forca": r2(f / max_acento)} for t, f in acentos), key=lambda a: a["t"]),
        "secoes": secoes,
        "energia": energia,
    }


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("musica", type=Path)
    p.add_argument("--pasta", type=Path, default=PASTA_PADRAO)
    p.add_argument("--secoes", type=int, default=None)
    p.add_argument("--compasso", type=int, default=4)
    a = p.parse_args()

    arquivo = next((c for c in (a.musica, a.pasta / a.musica, a.pasta / "musica" / a.musica) if c.exists()), None)
    if not arquivo:
        sys.exit(f"Arquivo não encontrado: {a.musica}")

    print(f"→ Escutando {arquivo.name} com o librosa…", flush=True)
    dados = analisar(arquivo.resolve(), a.secoes, a.compasso)
    saida = a.pasta / "trabalho" / f"{arquivo.stem}.musica.json"
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"✓ {saida}")
    print(f"  {dados['bpm']} BPM · {len(dados['batidas'])} batidas · duração {dados['duracao']} s")
    for s in dados["secoes"]:
        barra = "█" * int(s["energia"] * 20)
        print(f"  {s['id']:>3}  {s['inicio']:7.2f}–{s['fim']:7.2f} s  energia {s['energia']:.2f} {barra}")


if __name__ == "__main__":
    main()
