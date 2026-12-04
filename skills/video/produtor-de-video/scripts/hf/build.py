"""Monta index.html + compositions/*.html a partir de cenas.py do projeto e da narração em audio/.

Uso (na raiz do projeto):  python3 <SKILL>/scripts/hf/build.py
- cenas.py do projeto define CENAS = [("C01", funcao, {opções}), ...]
- narração: audio/<CENA>.mp3 + audio/<CENA>.words.json (narrar.py). Sem narração ainda,
  usa tempo estimado (2,3 palavras/s) e avisa.
- efeitos: assets/sfx/<nome>.mp3 · trilha: <audio.trilha_pasta>/<nome>.mp3 (s.musica)
"""
import json, os, shutil, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import Cena, NARR, RAIZ, CFG, ESTILO, ESTILO_DIR, W_, H_  # noqa: E402

os.chdir(RAIZ)
sys.path.insert(0, RAIZ)
from cenas import CENAS  # noqa: E402  (cenas.py do projeto)

os.makedirs("compositions", exist_ok=True)
os.makedirs("assets/vo", exist_ok=True)


def palavras(cid):
    f = f"audio/{cid}.words.json"
    if os.path.exists(f):
        d = json.load(open(f, encoding="utf-8"))
        ws = d["words"]
        if ws:
            ws[-1][2] = max(ws[-1][2], d["dur"] - 0.05)
        return ws, True
    texto = NARR.get(cid)
    if not texto:
        return [], False
    toks = texto.split()
    dur = len(toks) / 2.3
    peso = [len(t) + 3 for t in toks]
    tot, t, out = sum(peso), 0.0, []
    for tk, p in zip(toks, peso):
        d = dur * p / tot
        out.append([tk, round(t, 3), round(t + d * .9, 3)])
        t += d
    return out, False


_dur = {}


def dur_arq(f):
    if f not in _dur:
        _dur[f] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                       capture_output=True, text=True).stdout.strip())
    return _dur[f]


pistas = []  # fim de cada pista de sfx (reaproveita pistas livres)


def pista(ini, fim):
    for k, f in enumerate(pistas):
        if f <= ini:
            pistas[k] = fim
            return 4 + k
    pistas.append(fim)
    return 4 + len(pistas) - 1


hosts, audios, mus, estimado, faltam_sfx, sfx_pend = [], [], [], [], set(), []
t = 0.0
for cid, fn, kw in CENAS:
    ws, real = palavras(cid)
    if NARR.get(cid) and not real:
        estimado.append(cid)
    s = Cena(cid, voz=cid if NARR.get(cid) else None, words=ws, **kw)
    fn(s)
    open(f"compositions/{s.id}.html", "w", encoding="utf-8").write(s.montar())
    hosts.append(f'<div id="{s.id}" class="clip" data-composition-id="{s.id}" data-composition-src="compositions/{s.id}.html" '
                 f'data-start="{t:.3f}" data-duration="{s.dur:.3f}" data-track-index="1" data-track-kind="graphics" data-width="{W_}" data-height="{H_}" style="position:absolute;inset:0;z-index:1"></div>')
    if real:
        shutil.copy(f"audio/{cid}.mp3", f"assets/vo/{cid}.mp3")
        audios.append(f'<audio id="vo-{s.id}" class="clip" src="assets/vo/{cid}.mp3" data-start="{t + s.lead:.3f}" data-duration="{dur_arq(f"assets/vo/{cid}.mp3"):.3f}" data-track-index="2" data-volume="1"></audio>')
    for k, (nome, ts, vol) in enumerate(s.sfx):
        f = f"assets/sfx/{nome}.mp3"
        if not os.path.exists(f):
            faltam_sfx.add(nome)
            continue
        if 0 <= ts < s.dur:
            d = dur_arq(f)
            ini = t + ts
            sfx_pend.append((f'sfx-{s.id}-{k}', f, ini, d, vol))
    mus.append((s.musica, t, s.dur))
    t += s.dur

# trilha: cenas seguidas com a mesma música viram um bloco contínuo
TRILHA = CFG["audio"].get("trilha_pasta", "assets/trilha")
VOL = CFG["audio"].get("trilha_volume", 0.2)
blocos = []
for tema, ini, d in mus:
    chave = tema[0] if tema else None
    if blocos and blocos[-1][0] == chave:
        blocos[-1][3] += d
    else:
        blocos.append([chave, tema[1] if tema else 0, ini, d])
for k, (chave, off, ini, d) in enumerate(blocos):
    f = f"{TRILHA}/{chave}.mp3"
    if chave and os.path.exists(f):
        audios.append(f'<audio id="mus-{k}" class="clip" src="{f}" data-start="{ini:.3f}" data-duration="{d:.3f}" data-media-start="{off}" '
                      f'data-track-index="3" data-volume="{VOL}" data-fade-in="0.8" data-fade-out="1.5"></audio>')
    elif chave:
        print(f"AVISO trilha não encontrada: {f}")

total = round(t, 3)
for sid, f, ini, d, vol in sfx_pend:          # efeito que passaria do fim do vídeo é encurtado
    d = min(d, total - ini - 0.02)
    if d > 0.05:
        audios.append(f'<audio id="{sid}" class="clip" src="{f}" data-start="{ini:.3f}" data-duration="{d:.3f}" data-track-index="{pista(ini, ini + d)}" data-volume="{vol}"></audio>')

# grão de filme do estilo (opcional)
grao = ESTILO.get("grao")
if grao and os.path.exists(os.path.join(ESTILO_DIR, grao["arquivo"])):
    shutil.copy(os.path.join(ESTILO_DIR, grao["arquivo"]), "assets/grao.png")
    op = grao.get("opacidade", .10)
    open("compositions/grao.html", "w").write(f"""<template>
<style>#root{{position:absolute;inset:0;pointer-events:none}} #grao-img{{position:absolute;left:-60px;top:-60px;width:{W_ + 120}px;height:{H_ + 120}px;opacity:{op};mix-blend-mode:overlay}} #grao-vig{{position:absolute;inset:0;background:radial-gradient(ellipse at center,transparent 60%,rgba(25,12,0,.35) 100%)}}</style>
<div id="root" data-composition-id="grao" data-width="{W_}" data-height="{H_}"><img id="grao-img" src="assets/grao.png"><div id="grao-vig"></div></div>
<script>const tl=gsap.timeline({{paused:true}});const r=[[0,0],[-31,17],[22,-40],[-50,-9],[40,33],[-12,48],[27,-21],[-44,30]];
for(let i=0;i<{int(total * 12)};i++){{const q=r[i%8];tl.set("#grao-img",{{x:q[0],y:q[1]}},i/12);}}
window.__timelines["grao"]=tl;</script></template>""")
    hosts.append(f'<div id="grao" class="clip" data-composition-id="grao" data-composition-src="compositions/grao.html" data-start="0" data-duration="{total:.3f}" '
                 f'data-track-index="9" data-track-kind="graphics" data-width="{W_}" data-height="{H_}" style="position:absolute;inset:0;z-index:50;pointer-events:none"></div>')

idx = f"""<!doctype html>
<html lang="{CFG.get('idioma', 'pt-BR')}">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W_}, height={H_}" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:{W_}px; height:{H_}px; overflow:hidden; background:#000; }}
#root {{ position:relative; width:100%; height:100%; background:#000; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="{W_}" data-height="{H_}">
{chr(10).join(hosts)}
{chr(10).join(audios)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = gsap.timeline({{ paused: true }});
</script>
</body>
</html>
"""
open("index.html", "w", encoding="utf-8").write(idx)
print(f"total {total:.1f}s ({total / 60:.2f} min) · {len(CENAS)} cenas · {len(audios)} áudios")
if estimado:
    print("tempos ESTIMADOS (sem narração ainda):", " ".join(estimado))
if faltam_sfx:
    print("efeitos ausentes em assets/sfx (ignorados):", " ".join(sorted(faltam_sfx)))
