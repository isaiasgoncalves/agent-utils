#!/usr/bin/env python3
"""Aplica um plano de edição APROVADO: corta o vídeo, recalcula os tempos e mixa a música.

Uso:
  python3 cortar.py                         # usa trabalho/plano.json
  python3 cortar.py trabalho/aula.plano.json
  python3 cortar.py --so-mapa               # só recalcula os tempos, sem gerar vídeo

Recusa planos com status diferente de "aprovado" — quem aprova é a pessoa, na conversa.

Grava em trabalho/:
  <nome>.cortado.mp4      o vídeo sem os trechos cortados
  <nome>.com-musica.mp4   o mesmo com a trilha (só se o plano tiver "musica")
  <nome>.montagem.json    duração final e elementos com tempos do vídeo CORTADO
                          (alinhados às batidas, se o plano pedir), prontos para o HyperFrames
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PASTA_PADRAO = Path(os.environ.get("EDICAO_DIR", Path.home() / "Videos" / "edicao"))


def r2(x: float) -> float:
    return round(float(x), 2)


def trechos_mantidos(cortes: list[dict], duracao: float) -> list[tuple[float, float]]:
    """Junta cortes sobrepostos e devolve os intervalos que ficam no vídeo."""
    cortes = sorted((max(0.0, c["inicio"]), min(duracao, c["fim"])) for c in cortes if c["fim"] > c["inicio"])
    juntos: list[list[float]] = []
    for ini, fim in cortes:
        if juntos and ini <= juntos[-1][1] + 0.01:
            juntos[-1][1] = max(juntos[-1][1], fim)
        else:
            juntos.append([ini, fim])
    manter, cursor = [], 0.0
    for ini, fim in juntos:
        if ini - cursor > 0.04:
            manter.append((cursor, ini))
        cursor = fim
    if duracao - cursor > 0.04:
        manter.append((cursor, duracao))
    return manter


def para_editado(t: float, manter: list[tuple[float, float]]) -> float | None:
    """Converte um tempo do vídeo original para o vídeo cortado (None se caiu num corte)."""
    acumulado = 0.0
    for ini, fim in manter:
        if t < ini:
            return None
        if t <= fim:
            return acumulado + (t - ini)
        acumulado += fim - ini
    return None


def mapear_elemento(e: dict, manter: list[tuple[float, float]]) -> dict | None:
    ini = para_editado(e["inicio"], manter)
    if ini is None:  # começa dentro de um corte: entra logo depois dele
        depois = [a for a, _ in manter if a > e["inicio"]]
        ini = para_editado(depois[0], manter) if depois and depois[0] < e["fim"] else None
    if ini is None:
        return None
    fim = para_editado(e["fim"], manter)
    if fim is None:
        antes = [b for _, b in manter if b < e["fim"]]
        fim = para_editado(antes[-1], manter) if antes else ini
    if fim - ini < 0.3:
        return None
    return {**e, "inicio": r2(ini), "fim": r2(fim), "inicio_original": e["inicio"], "fim_original": e["fim"]}


def alinhar(elementos: list[dict], musica: dict, analise: dict) -> None:
    """Puxa o início de cada elemento para a batida mais próxima (tempo forte, se perto)."""
    desloc = musica.get("inicio_no_video", 0.0) - musica.get("inicio_na_musica", 0.0)
    tol = musica.get("tolerancia", 0.35)
    batidas = [b + desloc for b in analise.get("batidas", [])]
    fortes = [b + desloc for b in analise.get("tempos_fortes", [])]
    for e in elementos:
        alvo = None
        for grade, limite in ((fortes, tol * 1.5), (batidas, tol)):
            perto = min(grade, key=lambda b: abs(b - e["inicio"]), default=None)
            if perto is not None and abs(perto - e["inicio"]) <= limite and perto >= 0:
                alvo = perto
                break
        if alvo is not None:
            dur = e["fim"] - e["inicio"]
            e["inicio"], e["fim"], e["na_batida"] = r2(alvo), r2(alvo + dur), True


def ffmpeg_major() -> int:
    v = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout
    m = re.search(r"ffmpeg version n?(\d+)", v)
    return int(m.group(1)) if m else 7


def tem_audio(video: Path) -> bool:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                        "-of", "csv=p=0", str(video)], capture_output=True, text=True)
    return bool(r.stdout.strip())


def rodar_filtro(entradas: list[str], filtro: str, saida_args: list[str]) -> None:
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write(filtro)
    try:
        opcao = ["-/filter_complex", f.name] if ffmpeg_major() >= 7 else ["-filter_complex_script", f.name]
        subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", *entradas, *opcao, *saida_args], check=True)
    finally:
        os.unlink(f.name)


def cortar_video(video: Path, manter: list[tuple[float, float]], saida: Path) -> None:
    audio = tem_audio(video)
    partes, rotulos = [], []
    for i, (ini, fim) in enumerate(manter):
        partes.append(f"[0:v]trim=start={ini:.3f}:end={fim:.3f},setpts=PTS-STARTPTS[v{i}];")
        rotulos.append(f"[v{i}]")
        if audio:
            # fades de 10 ms evitam estalos na emenda
            d = fim - ini
            partes.append(f"[0:a]atrim=start={ini:.3f}:end={fim:.3f},asetpts=PTS-STARTPTS,"
                          f"afade=t=in:d=0.01,afade=t=out:st={max(0, d - 0.01):.3f}:d=0.01[a{i}];")
            rotulos.append(f"[a{i}]")
    n = len(manter)
    filtro = "".join(partes) + "".join(rotulos) + f"concat=n={n}:v=1:a={1 if audio else 0}[v]" + ("[a]" if audio else "")
    mapa = ["-map", "[v]"] + (["-map", "[a]", "-c:a", "aac", "-b:a", "192k"] if audio else [])
    rodar_filtro(["-i", str(video)], filtro,
                 mapa + ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                         "-movflags", "+faststart", str(saida)])


def mixar_musica(video: Path, musica: dict, arquivo_musica: Path, duracao: float, saida: Path) -> None:
    ini_v = float(musica.get("inicio_no_video", 0.0))
    ini_m = float(musica.get("inicio_na_musica", 0.0))
    vol = float(musica.get("volume", 0.15))
    fade = float(musica.get("fade_saida", 3.0))
    dur = max(0.1, duracao - ini_v)
    atraso = int(ini_v * 1000)
    trilha = (f"[1:a]atrim=start={ini_m:.3f},asetpts=PTS-STARTPTS,atrim=duration={dur:.3f},"
              f"volume={vol},afade=t=in:d=0.5,afade=t=out:st={max(0, dur - fade):.3f}:d={fade},"
              f"adelay={atraso}|{atraso},aformat=channel_layouts=stereo[m];")
    if tem_audio(video):
        if musica.get("abaixar_na_fala", True):
            filtro = (trilha + "[0:a]aformat=channel_layouts=stereo,asplit=2[voz][chave];"
                      "[m][chave]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[mabaixada];"
                      "[voz][mabaixada]amix=inputs=2:duration=first:normalize=0[a]")
        else:
            filtro = trilha + "[0:a][m]amix=inputs=2:duration=first:normalize=0[a]"
    else:
        filtro = trilha + "[m]anull[a]"
    rodar_filtro(["-i", str(video), "-stream_loop", "-1", "-i", str(arquivo_musica)], filtro,
                 ["-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                  "-t", f"{duracao:.3f}", "-movflags", "+faststart", str(saida)])


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("plano", nargs="?", type=Path, default=None)
    p.add_argument("--pasta", type=Path, default=PASTA_PADRAO)
    p.add_argument("--so-mapa", action="store_true", help="só grava o montagem.json")
    a = p.parse_args()
    pasta = a.pasta.expanduser().resolve()

    caminho = a.plano or pasta / "trabalho" / "plano.json"
    if not caminho.is_absolute() and not caminho.exists():
        caminho = pasta / caminho
    plano = json.loads(caminho.read_text(encoding="utf-8"))
    if plano.get("status") != "aprovado":
        sys.exit(f"O plano está com status '{plano.get('status')}'. Mostre o plano e espere a aprovação; "
                 "só então mude o status para \"aprovado\".")
    if not shutil.which("ffmpeg"):
        sys.exit("FFmpeg não encontrado. Rode preparar.py.")

    video = Path(plano["video"])
    video = video if video.is_absolute() else pasta / video
    nome = video.stem
    duracao = float(plano.get("duracao_original") or subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
        capture_output=True, text=True, check=True).stdout)

    manter = trechos_mantidos(plano.get("cortes", []), duracao)
    duracao_final = sum(f - i for i, f in manter)
    elementos, fora = [], []
    for e in plano.get("elementos", []):
        m = mapear_elemento(e, manter)
        (elementos if m else fora).append(m or e["id"])

    musica = plano.get("musica")
    analise = None
    if musica:
        caminho_analise = musica.get("analise")
        if caminho_analise and (pasta / caminho_analise).exists():
            analise = json.loads((pasta / caminho_analise).read_text(encoding="utf-8"))
        if analise and musica.get("alinhar_elementos", True):
            alinhar(elementos, musica, analise)

    trabalho = pasta / "trabalho"
    montagem = {
        "video_cortado": f"trabalho/{nome}.cortado.mp4",
        "video_com_musica": f"trabalho/{nome}.com-musica.mp4" if musica else None,
        "duracao_original": r2(duracao),
        "duracao_final": r2(duracao_final),
        "trechos_mantidos": [[r2(i), r2(f)] for i, f in manter],
        "elementos": elementos,
        "elementos_descartados": fora,
        "musica": musica,
        "batidas_no_video": [r2(b + musica.get("inicio_no_video", 0) - musica.get("inicio_na_musica", 0))
                             for b in (analise or {}).get("tempos_fortes", [])
                             if 0 <= b + musica.get("inicio_no_video", 0) - musica.get("inicio_na_musica", 0)
                             <= duracao_final] if musica else [],
    }
    destino_mapa = trabalho / f"{nome}.montagem.json"
    destino_mapa.write_text(json.dumps(montagem, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✓ {destino_mapa}  ({len(manter)} trechos, {duracao:.1f} s → {duracao_final:.1f} s)")
    if fora:
        print(f"  elementos que caíram dentro de cortes e saíram: {', '.join(fora)}")
    alinhados = [e["id"] for e in elementos if e.get("na_batida")]
    if alinhados:
        print(f"  alinhados à batida: {', '.join(alinhados)}")
    if a.so_mapa:
        return

    cortado = trabalho / f"{nome}.cortado.mp4"
    print(f"→ Cortando {video.name}…", flush=True)
    cortar_video(video, manter, cortado)
    print(f"✓ {cortado}")

    if musica:
        arq = Path(musica["arquivo"])
        arq = arq if arq.is_absolute() else pasta / arq
        com_musica = trabalho / f"{nome}.com-musica.mp4"
        print(f"→ Mixando a música {arq.name}…", flush=True)
        mixar_musica(cortado, musica, arq, duracao_final, com_musica)
        print(f"✓ {com_musica}")


if __name__ == "__main__":
    main()
