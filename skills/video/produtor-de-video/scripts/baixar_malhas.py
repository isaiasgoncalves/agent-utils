"""Baixa as malhas geográficas usadas por mapas.py para geo/ do projeto.

  geo/mun-min.json   municípios do Brasil, IBGE, qualidade mínima (mapas do país inteiro)
  geo/mun-int.json   municípios, IBGE, qualidade intermediária (mapas regionais e de metrópole)
  geo/uf.json        estados, IBGE
  geo/municipios.json  código -> {nome, uf, lon, lat} (centroide), para achar cidades pelo nome
  geo/paises.json    países do mundo (Natural Earth 1:50m), para vizinhos e contorno
  geo/rios.json      rios (Natural Earth 1:50m)

Uso: python3 <SKILL>/scripts/baixar_malhas.py [--so-ibge] [--forcar]
Fontes públicas: IBGE (servicodados.ibge.gov.br, uso livre com citação) e Natural Earth (domínio público).
Cite "Malha municipal IBGE" no painel do mapa ou nos créditos.
"""
import json, os, sys, urllib.request

UA = {"User-Agent": "video-producao-script/1.0 (personal non-commercial project)"}
IBGE = "https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?formato=application/vnd.geo%2Bjson&qualidade={q}&intrarregiao={i}"
NE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/{n}.geojson"
os.makedirs("geo", exist_ok=True)
forcar = "--forcar" in sys.argv


def baixa(url, dest):
    if os.path.exists(dest) and not forcar:
        print("já existe", dest); return
    data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300).read()
    open(dest, "wb").write(data)
    print(dest, len(data) // 1024, "KB", flush=True)


baixa(IBGE.format(q="minima", i="municipio"), "geo/mun-min.json")
baixa(IBGE.format(q="intermediaria", i="municipio"), "geo/mun-int.json")
baixa(IBGE.format(q="intermediaria", i="UF"), "geo/uf.json")
baixa("https://servicodados.ibge.gov.br/api/v1/localidades/municipios", "geo/_nomes.json")
if "--so-ibge" not in sys.argv:
    baixa(NE.format(n="ne_50m_admin_0_countries"), "geo/paises.json")
    baixa(NE.format(n="ne_50m_rivers_lake_centerlines"), "geo/rios.json")


def centroide(geom):
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    best = None
    for p in polys:
        r = p[0]
        A = cx = cy = 0.0
        for (x0, y0), (x1, y1) in zip(r[:-1], r[1:]):
            a = x0 * y1 - x1 * y0
            A += a; cx += (x0 + x1) * a; cy += (y0 + y1) * a
        if A and (best is None or abs(A) > best[0]):
            best = (abs(A), cx / (3 * A), cy / (3 * A))
    return best[1], best[2]


if not os.path.exists("geo/municipios.json") or forcar:
    nomes = {}
    for m in json.load(open("geo/_nomes.json", encoding="utf-8")):
        uf = ((m.get("microrregiao") or {}).get("mesorregiao") or {}).get("UF") or \
             ((m.get("regiao-imediata") or {}).get("regiao-intermediaria") or {}).get("UF") or {}
        nomes[str(m["id"])] = (m["nome"], uf.get("sigla", "?"))
    out = {}
    for f in json.load(open("geo/mun-int.json"))["features"]:
        c = f["properties"]["codarea"]
        lon, lat = centroide(f["geometry"])
        n, uf = nomes.get(c, ("?", "?"))
        out[c] = {"nome": n, "uf": uf, "lon": round(lon, 4), "lat": round(lat, 4)}
    json.dump(out, open("geo/municipios.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("geo/municipios.json", len(out), "municípios")
