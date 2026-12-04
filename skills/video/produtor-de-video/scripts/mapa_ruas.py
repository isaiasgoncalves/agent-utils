"""Mapa de cidade com ruas reais (mosaico de tiles Esri), tingido no estilo do vídeo.

Uso (na raiz do projeto):
  python3 <SKILL>/scripts/mapa_ruas.py rio --centro -43.228,-22.909 --zoom 16
      [--provedor esri-ruas|esri-satelite|esri-cinza] [--escala 3]
      [--areas geo/bairros.geojson --campo nome] [--pontos '{"Maracanã": [-43.2302, -22.9121]}']
--escala: quantos pixels de tile cabem em 1 pixel do quadro (3 = enquadra 3x a largura do vídeo
em pixels de tile; maior = mais área, ruas menores). Zoom 15-17 para bairros, 13-14 para cidade inteira.

Saída: assets/mapas/<nome>.jpg (2x) e geo/mapas/<nome>.json com proj (aproximação linear no centro,
compatível com proj()/s.mapa/s.camera), "areas" [{nome, d}] em pixels do quadro e "pontos".
Tiles ficam em cache em geo/tiles/. Créditos: "Mapa base: Esri, HERE, Garmin, OpenStreetMap contributors"
(street) ou "Esri, Maxar, Earthstar Geographics" (satélite) — ponha no canto do quadro ou nos créditos.
"""
import argparse, json, math, os, subprocess, sys, time, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "hf"))
from lib import ESTILO, W_, H_, RAIZ  # noqa: E402

SERV = {"esri-ruas": "World_Street_Map", "esri-satelite": "World_Imagery", "esri-cinza": "Canvas/World_Light_Gray_Base"}
UA = {"User-Agent": "video-producao-script/1.0 (personal non-commercial project)"}
ap = argparse.ArgumentParser()
ap.add_argument("nome")
ap.add_argument("--centro", required=True)
ap.add_argument("--zoom", type=int, default=16)
ap.add_argument("--provedor", default="esri-ruas", choices=list(SERV))
ap.add_argument("--escala", type=float, default=3.0)
ap.add_argument("--areas")
ap.add_argument("--campo", default="nome")
ap.add_argument("--pontos", default="{}")
ap.add_argument("--sem-tingir", action="store_true")
a = ap.parse_args()
os.chdir(RAIZ)
lon0, lat0 = map(float, a.centro.split(","))
z = 2 ** a.zoom


def P(lon, lat):                       # pixel global no zoom
    x = (lon + 180) / 360 * z * 256
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * z * 256
    return x, y


cx, cy = P(lon0, lat0)
Wt, Ht = int(W_ * a.escala), int(H_ * a.escala)
x0, y0 = int(cx - Wt / 2), int(cy - Ht / 2)
X0, Y0, X1, Y1 = x0 // 256, y0 // 256, (x0 + Wt) // 256, (y0 + Ht) // 256
cache = f"geo/tiles/{a.provedor}/{a.zoom}"
os.makedirs(cache, exist_ok=True); os.makedirs("assets/mapas", exist_ok=True); os.makedirs("geo/mapas", exist_ok=True)
arqs = []
for Y in range(Y0, Y1 + 1):
    for X in range(X0, X1 + 1):
        f = f"{cache}/{X}_{Y}.jpg"
        if not os.path.exists(f):
            u = f"https://server.arcgisonline.com/ArcGIS/rest/services/{SERV[a.provedor]}/MapServer/tile/{a.zoom}/{Y}/{X}"
            open(f, "wb").write(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read())
            time.sleep(.05)
        arqs.append(f)
print(f"{len(arqs)} tiles ({X1 - X0 + 1}x{Y1 - Y0 + 1})", flush=True)
mos = f"geo/mapas/_{a.nome}-mosaico.jpg"
subprocess.run(["magick", "montage", *arqs, "-tile", f"{X1 - X0 + 1}x{Y1 - Y0 + 1}", "-geometry", "256x256+0+0", mos], check=True)
cmd = ["magick", mos, "-crop", f"{Wt}x{Ht}+{x0 - X0 * 256}+{y0 - Y0 * 256}", "+repage", "-resize", f"{W_ * 2}x{H_ * 2}"]
R = ESTILO.get("rua", {})
if not a.sem_tingir and R:
    cmd += ["-modulate", f"100,{R.get('saturacao', 30)}", "-fill", R.get("tingir", "#8a6a3a"), "-colorize", f"{R.get('tingir_pct', 16)}%"]
subprocess.run(cmd + ["-quality", "90", f"assets/mapas/{a.nome}.jpg"], check=True)
os.remove(mos)

Q = lambda lon, lat: ((P(lon, lat)[0] - x0) / a.escala, (P(lon, lat)[1] - y0) / a.escala)
d = 1e-3
kx = (Q(lon0 + d, lat0)[0] - Q(lon0, lat0)[0]) / d
ky = (Q(lon0, lat0)[1] - Q(lon0, lat0 + d)[1]) / d
info = {"proj": {"lon0": lon0, "lat0": lat0, "kx": kx, "ky": ky}, "camadas": [], "areas": [], "pontos": {},
        "mar": "#b9c6bf", "tinta": ESTILO.get("mapa", {}).get("tinta", "#3b2c1c"), "provedor": a.provedor}
if a.areas:
    for f in json.load(open(a.areas, encoding="utf-8"))["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        path = "".join("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in (Q(*p) for p in r)) + "Z" for poly in polys for r in poly)
        info["areas"].append({"nome": f["properties"].get(a.campo), "d": path})
for n, (lo, la) in json.loads(a.pontos).items():
    info["pontos"][n] = [round(v, 1) for v in Q(lo, la)]
json.dump(info, open(f"geo/mapas/{a.nome}.json", "w", encoding="utf-8"), ensure_ascii=False)
print(a.nome, "ok", info["pontos"])
