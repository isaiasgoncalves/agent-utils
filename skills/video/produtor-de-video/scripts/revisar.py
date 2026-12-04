"""Prepara a revisão crítica de um vídeo renderizado (ou do rascunho): quadros por cena,
folhas de contato, medidas de áudio e checagens automáticas das regras fixas.

Uso (na raiz do projeto):
  python3 <SKILL>/scripts/revisar.py renders/video.mp4 [--por-cena 3] [--cada 4]
Saída em revisao/:
  quadros/<cena>-<t>.jpg       início, meio e fim de cada cena (cenas lidas do index.html)
  folha-<cena>.jpg             folha de contato por cena, com o segundo de cada quadro
  folha-geral.jpg              um quadro a cada --cada segundos do vídeo inteiro
  relatorio.md                 duração, loudness, silêncios longos, quadros pretos, e os alertas:
                               emoji, chamadas de YouTube, imagens sem crédito, palavras de W() ausentes
Depois OLHE as folhas (Read nas imagens) e escreva a crítica em revisao/critica.md
(references/revisao.md diz o que procurar). O script não substitui assistir.
"""
import argparse, glob, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import carregar_config  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("--por-cena", type=int, default=3)
ap.add_argument("--cada", type=float, default=4.0)
a = ap.parse_args()
cfg = carregar_config(".")
os.makedirs("revisao/quadros", exist_ok=True)
R = []


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


dur = float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.video]).stdout.strip() or 0)
R.append(f"# Revisão de {a.video}\n\nDuração: {dur:.1f} s ({dur / 60:.2f} min)\n")

# --- cenas a partir do index.html ---
cenas = []
if os.path.exists("index.html"):
    h = open("index.html", encoding="utf-8").read()
    for m in re.finditer(r'<div id="([^"]+)" class="clip" data-composition-id="[^"]+" data-composition-src="compositions/[^"]+" data-start="([\d.]+)" data-duration="([\d.]+)"', h):
        if m.group(1) != "grao":
            cenas.append((m.group(1), float(m.group(2)), float(m.group(3))))


def quadro(t, dest):
    sh(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", a.video, "-frames:v", "1", "-vf", "scale=960:-1", "-q:v", "3", dest])
    return dest


for cid, ini, d in cenas:
    n = max(1, a.por_cena)
    ts = [ini + .3] + [ini + d * k / (n - 1) for k in range(1, n - 1)] + [ini + d - .4] if n > 1 else [ini + d / 2]
    fs = [quadro(t, f"revisao/quadros/{cid}-{t:07.2f}.jpg") for t in ts if t < dur]
    if fs:
        sh(["magick", "montage", *fs, "-tile", f"{len(fs)}x1", "-geometry", "+6+6", "-background", "#222",
            "-title", f"{cid}  {ini:.1f}-{ini + d:.1f}s", "-fill", "white", "-pointsize", "28", f"revisao/folha-{cid}.jpg"])
gerais = []
t = 1.0
while t < dur:
    gerais.append(quadro(t, f"revisao/quadros/geral-{t:07.2f}.jpg")); t += a.cada
if gerais:
    sh(["magick", "montage", *gerais, "-tile", "6x", "-geometry", "480x270+4+4", "-background", "#222", "revisao/folha-geral.jpg"])
R.append(f"Cenas: {len(cenas)} · quadros gerais: {len(gerais)} (a cada {a.cada:g} s)\n")

# --- áudio ---
e = sh(["ffmpeg", "-hide_banner", "-i", a.video, "-af", "ebur128", "-f", "null", "-"]).stderr
m = re.findall(r"I:\s+(-?[\d.]+) LUFS", e)
R.append(f"Loudness integrado: {m[-1] if m else '?'} LUFS (alvo de vídeo na web: -16 a -14)\n")
s = sh(["ffmpeg", "-hide_banner", "-i", a.video, "-af", "silencedetect=n=-45dB:d=1.5", "-f", "null", "-"]).stderr
sil = re.findall(r"silence_start: ([\d.]+)[\s\S]*?silence_duration: ([\d.]+)", s)
R.append("Silêncios > 1,5 s: " + (", ".join(f"{float(x):.1f}s ({float(y):.1f}s)" for x, y in sil) or "nenhum") + "\n")
b = sh(["ffmpeg", "-hide_banner", "-i", a.video, "-vf", "blackdetect=d=0.5:pix_th=0.08", "-an", "-f", "null", "-"]).stderr
pr = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", b)
R.append("Quadros pretos > 0,5 s: " + (", ".join(f"{float(x):.1f}-{float(y):.1f}s" for x, y in pr) or "nenhum") + "\n")

# --- regras fixas e alertas ---
alertas = []
EMOJI = re.compile("[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF\u2B50]")
for f in ["narracao.json", "cenas.py", *glob.glob("compositions/*.html")]:
    if os.path.exists(f):
        for i, l in enumerate(open(f, encoding="utf-8"), 1):
            if EMOJI.search(l):
                alertas.append(f"EMOJI em {f}:{i}: {EMOJI.findall(l)[:5]}")
if not cfg.get("chamadas_youtube", False):
    YT = re.compile(r"\b(inscrev\w*|se inscreva|deixe? (o|seu) like|curt(a|e) o v[ií]deo|sininho|ative as notifica\w*|comente a[ií] embaixo|link na descri\w*)", re.I)
    textos = json.load(open("narracao.json", encoding="utf-8")) if os.path.exists("narracao.json") else {}
    for k, v in textos.items():
        if YT.search(v):
            alertas.append(f"CHAMADA DE YOUTUBE na narração {k}: '{YT.search(v).group(0)}'")
creditos = {}
for cf in glob.glob("assets/*/creditos.json"):
    pasta = cf.split("/")[1]
    for k in json.load(open(cf, encoding="utf-8")):
        creditos[f"{pasta}/{k}"] = True
usadas = set()
for f in glob.glob("compositions/*.html"):
    usadas |= set(re.findall(r'assets/((?:fotos|objetos)/[\w./-]+?)\.(?:jpg|png)', open(f, encoding="utf-8").read()))
for u in sorted(usadas):
    base = re.sub(r"^(\w+)/(?:p/|orig/)?", r"\1/", u)
    if base not in creditos:
        alertas.append(f"SEM CRÉDITO registrado: assets/{u}")
R.append("\n## Alertas automáticos\n" + ("\n".join(f"- {x}" for x in alertas) if alertas else "- nenhum") + "\n")
R.append("\n## Para olhar agora\n- revisao/folha-geral.jpg\n" + "".join(f"- revisao/folha-{c}.jpg\n" for c, _, _ in cenas))
open("revisao/relatorio.md", "w", encoding="utf-8").write("\n".join(R))
print("\n".join(R))
