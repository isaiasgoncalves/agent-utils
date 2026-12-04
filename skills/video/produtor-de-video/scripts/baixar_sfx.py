"""Busca efeitos sonoros do Freesound via Openverse (sem chave) e grava assets/sfx/<nome>.mp3.

prompts/sfx.json: {"carimbo": ["rubber stamp", 0.4, 3], "sirene": ["police siren", 2, 15], ...}
(termo em inglês, duração mínima e máxima em segundos; a API mede em ms, o script converte). Sem manifesto, usa os nomes que os
componentes da biblioteca tocam (typing, whoosh-short, carimbo, impacto...) com termos do estilo.
Créditos em assets/sfx/fontes.json. Ouça cada um: o primeiro resultado nem sempre é o som certo.
O clipe é cortado em --max segundos, com fade de saída e volume normalizado (ffmpeg).

Uso: python3 <SKILL>/scripts/baixar_sfx.py [prompts/sfx.json] [--max 6]
"""
import json, os, subprocess, sys, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "hf"))
from lib import ESTILO  # noqa: E402

UA = {"User-Agent": "video-producao-script/1.0 (personal non-commercial project)"}
args = [x for x in sys.argv[1:] if not x.startswith("--")]
MAX = float(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 6.0
if args and not args[0].replace(".", "").isdigit():
    Q = json.load(open(args[0], encoding="utf-8"))
else:
    s = ESTILO.get("som", {})
    Q = {"typing": [s.get("typing", "typewriter typing"), 1.5, 12], "whoosh-short": [s.get("whoosh-short", "swoosh fast"), .2, 1.5],
         "carimbo": [s.get("carimbo", "rubber stamp"), .3, 3], "impacto": [s.get("impacto", "cinematic boom impact"), .8, 6],
         "whoosh-cinematic": ["cinematic whoosh", .8, 5]}
os.makedirs("assets/sfx/orig", exist_ok=True)
ff = "assets/sfx/fontes.json"
res = json.load(open(ff, encoding="utf-8")) if os.path.exists(ff) else {}
for k, (q, dmin, dmax) in Q.items():
    if k in res and os.path.exists(f"assets/sfx/{k}.mp3"):
        continue
    url = "https://api.openverse.org/v1/audio/?" + urllib.parse.urlencode({"q": q, "page_size": 20, "source": "freesound", "license": "cc0,pdm,by,by-sa"})
    try:
        d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
    except Exception as e:
        print(k, "erro", e); time.sleep(5); continue
    cand = [r for r in d.get("results", []) if r.get("duration") and dmin * 1000 <= r["duration"] <= dmax * 1000 and r["url"].endswith(".mp3")]
    if not cand:
        print(k, "NADA para", q); continue
    r = cand[0]
    orig = f"assets/sfx/orig/{k}.mp3"
    open(orig, "wb").write(urllib.request.urlopen(urllib.request.Request(r["url"], headers=UA), timeout=60).read())
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", orig],
                               capture_output=True, text=True).stdout.strip() or MAX)
    fim = min(dur, MAX)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", orig, "-t", f"{fim:.2f}", "-af",
                    f"afade=t=out:st={max(0.0, fim - 0.4):.2f}:d=0.40,loudnorm=I=-18:TP=-2", "-ar", "44100", f"assets/sfx/{k}.mp3"], check=True)
    res[k] = {"termo": q, "titulo": r["title"], "autor": r.get("creator"), "licenca": r.get("license"), "pagina": r.get("foreign_landing_url")}
    json.dump(res, open(ff, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(k, "<-", r["title"][:50], r.get("license"), flush=True)
    time.sleep(1.2)
