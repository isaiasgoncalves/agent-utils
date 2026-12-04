"""Gera mapas de cena (atlas) a partir de malhas GeoJSON, com áreas que se pintam no vídeo.

Spec em geo/mapas.json do projeto (exemplo completo em references/mapas.md):
{
 "categorias": {"br": {"nome": "Brasil", "cor": "series:0"}, "cv": {"nome": "Comando", "cor": "#a3392c"}},
 ("series:N" usa a N-ésima cor da paleta do estilo; assim o mapa muda de cor junto com o estilo)
 "estados": {
   "inicio": {"padrao": "br"},
   "queda":  {"herda": "inicio", "uf": {"RJ": "cv"}, "municipios": {"Fortaleza/CE": "cv", "2304400": "cv"}}
 },
 "mapas": {
   "rj": {"centro": [-43.25, -22.78], "largura_graus": 1.55, "malha": "int", "estado": "inicio",
          "transicoes": [{"para": "queda", "origem": "Rio de Janeiro/RJ", "grupos": 20}],
          "cidades": [["Rio de Janeiro/RJ", 34, "e"], ["Marco zero", -43.18, -22.90, 26, "d"]],
          "regioes": [["COMANDO", -43.4, -22.6, 40]], "mares": [["OCEANO ATLÂNTICO", -43.1, -23.12, 30]],
          "rios": false, "escurecer": false}
 }
}
Sem "categorias"/"estado", o mapa é só de localização (terra lisa).
"malha": "min" | "int" (IBGE de baixar_malhas.py) ou caminho de um GeoJSON qualquer com
"campo_id" (padrão codarea) — serve para outros países.

Saída por mapa: assets/mapas/<nome>.jpg (base, 2x), assets/mapas/<nome>-rot.png (rótulos, transparente),
geo/mapas/<nome>.json (projeção, camadas a pintar em grupos pela distância da origem, pontos das cidades).
Na cena: s.mapa("m", "<nome>"), s.pintar("m", "<nome>", 0, t), s.camera(...), proj("<nome>", lon, lat).

Uso: python3 <SKILL>/scripts/mapas.py [nome ...]
Precisa de google-chrome/chromium (renderiza o SVG) e ImageMagick (magick).
"""
import json, math, os, shutil, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "hf"))
from lib import ESTILO, W_, H_, RAIZ  # noqa: E402

os.chdir(RAIZ)
os.makedirs("assets/mapas", exist_ok=True); os.makedirs("geo/mapas", exist_ok=True)
SPEC = json.load(open("geo/mapas.json", encoding="utf-8"))
EM = ESTILO.get("mapa", {})
MAR, TERRA, TINTA = EM.get("mar", "#b9c6bf"), EM.get("terra", "#e6d8b6"), EM.get("tinta", "#3b2c1c")
CAT = SPEC.get("categorias", {})
SERIES = ESTILO.get("paleta", {}).get("series", [])
COR = {k: (SERIES[int(v["cor"][7:])] if str(v["cor"]).startswith("series:") else v["cor"]) for k, v in CAT.items()}
MUNI = json.load(open("geo/municipios.json", encoding="utf-8")) if os.path.exists("geo/municipios.json") else {}
_malhas = {}


def malha(q):
    if q not in _malhas:
        p = {"min": "geo/mun-min.json", "int": "geo/mun-int.json"}.get(q, q)
        _malhas[q] = json.load(open(p, encoding="utf-8"))
    return _malhas[q]


def cod_de(chave):
    """'Fortaleza/CE' ou '2304400' -> código."""
    if chave in MUNI:
        return chave
    nome, _, uf = chave.partition("/")
    for c, v in MUNI.items():
        if v["nome"] == nome and (not uf or v["uf"] == uf):
            return c
    raise KeyError(f"município não encontrado: {chave}")


def lonlat(x):
    return tuple(x) if isinstance(x, (list, tuple)) else (MUNI[cod_de(x)]["lon"], MUNI[cod_de(x)]["lat"])


_est = {}


def estado(nome):
    """nome -> função código -> categoria."""
    if nome is None:
        return lambda c: None
    if nome not in _est:
        e = SPEC["estados"][nome]
        pai = estado(e["herda"]) if e.get("herda") else (lambda c: e.get("padrao"))
        uf = e.get("uf", {})
        mun = {cod_de(k): v for k, v in e.get("municipios", {}).items()}
        padrao = e.get("padrao")

        def f(c, pai=pai, uf=uf, mun=mun, padrao=padrao, herda=bool(e.get("herda"))):
            if c in mun:
                return mun[c]
            u = MUNI.get(c, {}).get("uf")
            if u in uf:
                return uf[u]
            return pai(c) if herda else padrao
        _est[nome] = f
    return _est[nome]


class Proj:
    def __init__(s, lon0, lat0, largura):
        s.lon0, s.lat0 = lon0, lat0
        s.kx = W_ / largura
        s.ky = s.kx / math.cos(math.radians(lat0))

    def __call__(s, lon, lat):
        return W_ / 2 + (lon - s.lon0) * s.kx, H_ / 2 - (lat - s.lat0) * s.ky

    def dados(s):
        return {"lon0": s.lon0, "lat0": s.lat0, "kx": s.kx, "ky": s.ky}


def aneis(geom):
    if not geom:
        return []
    t = geom["type"]
    if t == "Polygon":
        return geom["coordinates"]
    if t == "MultiPolygon":
        return [r for p in geom["coordinates"] for r in p]
    return []


def caminho(geom, P, margem=200):
    partes, fora = [], True
    for r in aneis(geom):
        pts = [P(x, y) for x, y in r]
        if any(-margem < x < W_ + margem and -margem < y < H_ + margem for x, y in pts):
            fora = False
        out, ult = [], None
        for x, y in pts:
            if ult is None or abs(x - ult[0]) + abs(y - ult[1]) > .8:
                out.append((x, y)); ult = (x, y)
        if len(out) > 2:
            partes.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in out) + "Z")
    return None if fora else "".join(partes)


def svg_mapa(P, st, m, campo):
    largo = P.kx < W_ / 10
    defs = f'''<defs>
  <filter id="papel"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="3" seed="4"/><feColorMatrix values="0 0 0 0 .3  0 0 0 0 .22  0 0 0 0 .12  0 0 0 .28 0"/><feComposite in2="SourceGraphic" operator="in"/></filter>
  <pattern id="ondas" width="14" height="14" patternUnits="userSpaceOnUse"><path d="M0 7 Q3.5 4 7 7 T14 7" fill="none" stroke="#8d9e98" stroke-width=".7" opacity=".55"/></pattern>
  <radialGradient id="vinheta" cx="50%" cy="50%" r="75%"><stop offset="60%" stop-color="#000" stop-opacity="0"/><stop offset="100%" stop-color="#2a1a08" stop-opacity=".45"/></radialGradient>
</defs>'''
    corpo = [f'<rect width="{W_}" height="{H_}" fill="{MAR}"/>']
    if EM.get("ondas", True):
        corpo.append(f'<rect width="{W_}" height="{H_}" fill="url(#ondas)"/>')
    paises = json.load(open("geo/paises.json", encoding="utf-8"))["features"] if m.get("paises", largo) and os.path.exists("geo/paises.json") else []
    for f in paises:
        if f["properties"].get("ADM0_A3") == m.get("pais", "BRA"):
            continue
        d = caminho(f["geometry"], P)
        if d:
            corpo.append(f'<path d="{d}" fill="{TERRA}" stroke="{TINTA}" stroke-width="1.2" stroke-opacity=".7"/>')
    mun = []
    for f in malha(m.get("malha", "int"))["features"]:
        c = str(f["properties"].get(campo))
        d = caminho(f["geometry"], P)
        if d:
            mun.append(f'<path d="{d}" fill="{COR.get(st(c), TERRA)}"/>')
    corpo.append(f'<g stroke="{TINTA}" stroke-opacity="{.22 if largo else .45}" stroke-width="{.6 if largo else 1.1}" stroke-linejoin="round">{"".join(mun)}</g>')
    if os.path.exists("geo/uf.json") and m.get("malha", "int") in ("min", "int"):
        ufs = [f'<path d="{d}"/>' for f in json.load(open("geo/uf.json"))["features"] if (d := caminho(f["geometry"], P))]
        corpo.append(f'<g fill="none" stroke="{TINTA}" stroke-opacity=".75" stroke-width="1.6" stroke-dasharray="7 3 2 3">{"".join(ufs)}</g>')
    for f in paises:
        if f["properties"].get("ADM0_A3") == m.get("pais", "BRA"):
            d = caminho(f["geometry"], P)
            if d:
                corpo.append(f'<path d="{d}" fill="none" stroke="{TINTA}" stroke-width="2.6"/>')
    if m.get("rios") and os.path.exists("geo/rios.json"):
        for f in json.load(open("geo/rios.json", encoding="utf-8"))["features"]:
            g = f["geometry"]
            if not g or f["properties"].get("scalerank", 9) > m.get("rios_escala", 6):
                continue
            for l in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                corpo.append('<path d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y in (P(*p) for p in l)) + '" fill="none" stroke="#5f7f8c" stroke-width="1.3" stroke-opacity=".7"/>')
    if EM.get("papel", True):
        corpo.append(f'<rect width="{W_}" height="{H_}" fill="#fff" filter="url(#papel)" opacity=".9"/>')
    if EM.get("vinheta", True):
        corpo.append(f'<rect width="{W_}" height="{H_}" fill="url(#vinheta)"/>')
    if m.get("escurecer"):
        corpo.append(f'<rect width="{W_}" height="{H_}" fill="#120c06" opacity=".72"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_}" height="{H_}" viewBox="0 0 {W_} {H_}">{defs}{"".join(corpo)}</svg>'


def fontes_css():
    fc, fr = EM.get("fonte_cidade", "EB Garamond"), EM.get("fonte_regiao", "Playfair Display")
    fam = "&amp;".join("family=" + f.replace(" ", "+") + ":ital,wght@0,500;0,700;0,900;1,500" for f in {fc, fr})
    ital = "italic" if "Garamond" in fc else "normal"
    return f"""<style>
@import url('https://fonts.googleapis.com/css2?{fam}&amp;display=swap');
.c{{font-family:'{fc}',serif;font-style:{ital};font-weight:500;fill:#24180c;paint-order:stroke;stroke:#efe4c8;stroke-width:5px;stroke-linejoin:round}}
.f{{font-family:'{fr}',serif;font-weight:900;letter-spacing:.18em;fill:#2a1a0c;fill-opacity:.82;paint-order:stroke;stroke:#efe4c8;stroke-opacity:.6;stroke-width:4px}}
.m{{font-family:'{fc}',serif;font-style:{ital};fill:#4e6670;letter-spacing:.3em}}
</style>"""


def svg_rotulos(P, m, pontos):
    out = []
    for item in m.get("cidades", []):
        if len(item) == 3:
            chave, tam, lado = item; lon, lat = lonlat(chave); nome = chave.split("/")[0]
        else:
            nome, lon, lat, tam, lado = item
        x, y = P(lon, lat)
        pontos[nome] = [round(x, 1), round(y, 1)]
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{max(4, tam / 7):.1f}" fill="#24180c" stroke="#efe4c8" stroke-width="2.5"/>')
        dx = {"d": 14, "e": -14, "c": 0}[lado]
        anc = {"d": "start", "e": "end", "c": "middle"}[lado]
        dy = -18 if lado == "c" else tam * .45
        out.append(f'<text class="c" x="{x + dx:.1f}" y="{y + dy:.1f}" font-size="{tam * 1.4:.0f}" text-anchor="{anc}">{nome}</text>')
    for txt, lon, lat, tam in m.get("regioes", []):
        x, y = P(lon, lat)
        out.append(f'<text class="f" x="{x:.1f}" y="{y:.1f}" font-size="{tam}" text-anchor="middle">{txt}</text>')
    for txt, lon, lat, tam in m.get("mares", []):
        x, y = P(lon, lat)
        out.append(f'<text class="m" x="{x:.1f}" y="{y:.1f}" font-size="{tam}" text-anchor="middle">{txt}</text>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_}" height="{H_}" viewBox="0 0 {W_} {H_}">{fontes_css()}{"".join(out)}</svg>'


def chrome():
    for c in ("google-chrome", "chromium", "chromium-browser", "/opt/pw-browsers/chromium"):
        if shutil.which(c) or os.path.exists(c):
            return c
    sys.exit("preciso de google-chrome ou chromium para renderizar os mapas")


def png(svg, destino, transparente=False):
    tmp = os.path.abspath("geo/mapas/_tmp.svg")
    open(tmp, "w", encoding="utf-8").write(svg)
    cmd = [chrome(), "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars", f"--window-size={W_},{H_}",
           "--force-device-scale-factor=2", f"--screenshot={os.path.abspath(destino)}", "--virtual-time-budget=4000", f"file://{tmp}"]
    if transparente:
        cmd.insert(5, "--default-background-color=00000000")
    subprocess.run(cmd, capture_output=True)
    if not os.path.exists(destino):
        sys.exit(f"o navegador não gerou {destino}")
    if not transparente:
        subprocess.run(["magick", destino, "-resize", f"{W_ * 3 // 2}x{H_ * 3 // 2}", "-quality", "88", destino[:-4] + ".jpg"], check=True)
        os.remove(destino)


def mudancas(P, m, A, B, origem, grupos, campo):
    ox, oy = P(*lonlat(origem))
    itens = []
    for f in malha(m.get("malha", "int"))["features"]:
        c = str(f["properties"].get(campo))
        a, b = A(c), B(c)
        if a == b or b is None:
            continue
        d = caminho(f["geometry"], P)
        if not d:
            continue
        if c in MUNI:
            x, y = P(MUNI[c]["lon"], MUNI[c]["lat"])
        else:
            r = aneis(f["geometry"])[0]; x, y = P(sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r))
        itens.append((math.hypot(x - ox, y - oy), d, COR.get(b, TERRA), c))
    itens.sort()
    n = len(itens)
    return [{"g": min(grupos - 1, int(i * grupos / n)), "d": d, "cor": cor, "cod": c} for i, (_, d, cor, c) in enumerate(itens)]


if __name__ == "__main__":
    alvo = sys.argv[1:] or list(SPEC["mapas"])
    for nome in alvo:
        m = SPEC["mapas"][nome]
        campo = m.get("campo_id", "codarea")
        P = Proj(*lonlat(m["centro"]), m["largura_graus"])
        base = m.get("estado")
        info = {"proj": P.dados(), "camadas": [], "mar": MAR, "tinta": TINTA, "pontos": {}}
        png(svg_mapa(P, estado(base), m, campo), f"assets/mapas/{nome}.png")
        atual = base
        for tr in m.get("transicoes", []):
            info["camadas"].append(mudancas(P, m, estado(atual), estado(tr["para"]), tr.get("origem", m["centro"]), tr.get("grupos", 24), campo))
            atual = tr["para"]
        png(svg_rotulos(P, m, info["pontos"]), f"assets/mapas/{nome}-rot.png", transparente=True)
        json.dump(info, open(f"geo/mapas/{nome}.json", "w", encoding="utf-8"), ensure_ascii=False)
        print(nome, "ok · camadas:", [len(c) for c in info["camadas"]], flush=True)
