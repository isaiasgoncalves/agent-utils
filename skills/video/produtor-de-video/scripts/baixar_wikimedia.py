"""Baixa fotos e objetos do Wikimedia Commons com crédito e licença.

prompts/fotos.json:  {"nome": "File:Nome_exato.jpg"  |  "search:termo de busca", ...}
Saída: assets/<pasta>/orig/<nome>.jpg|png e assets/<pasta>/creditos.json
       (arquivo, autor, licença, página). Recusa licenças fora de imagens.licencas_aceitas.

Uso: python3 <SKILL>/scripts/baixar_wikimedia.py [prompts/fotos.json] [--pasta fotos] [--largura 1920]
Depois trate as imagens (recorte, grade de cor) com magick ou `hyperframes media-treatment`, e
grave a versão final em assets/<pasta>/<nome>.jpg. Confira cada foto: a busca às vezes acerta o
termo e erra o assunto.
"""
import argparse, json, os, re, time, urllib.error, urllib.parse, urllib.request, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import carregar_config  # noqa: E402

UA = {"User-Agent": "video-producao-script/1.0 (personal non-commercial project)"}
ap = argparse.ArgumentParser()
ap.add_argument("manifesto", nargs="?", default="prompts/fotos.json")
ap.add_argument("--pasta", default="fotos")
ap.add_argument("--largura", type=int, default=1920)
a = ap.parse_args()
cfg = carregar_config(".")
ACEITA = [l.lower() for l in cfg["imagens"].get("licencas_aceitas", [])]


def api(p):
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({**p, "format": "json"})
    for _ in range(5):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(20); continue
            raise
    raise RuntimeError("Wikimedia recusou repetidamente (429)")


def licenca_ok(lic):
    l = lic.lower()
    return any(x in l for x in ACEITA) and "nc" not in l.split() and "nd" not in l.split()


limpa = lambda h: re.sub(r"<[^>]+>", "", h or "").strip()
base = f"assets/{a.pasta}"
os.makedirs(f"{base}/orig", exist_ok=True)
cf = f"{base}/creditos.json"
cred = json.load(open(cf, encoding="utf-8")) if os.path.exists(cf) else {}
for k, q in json.load(open(a.manifesto, encoding="utf-8")).items():
    if k in cred:
        continue
    time.sleep(3)
    if q.startswith("search:"):
        r = api({"action": "query", "list": "search", "srsearch": q[7:] + " filetype:bitmap", "srnamespace": 6, "srlimit": 5})
        cands = [h["title"] for h in r["query"]["search"]]
    else:
        cands = [q if q.startswith("File:") else "File:" + q]
    ok = False
    for titulo in cands:
        d = api({"action": "query", "titles": titulo, "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": a.largura})
        p = next(iter(d["query"]["pages"].values()))
        if "imageinfo" not in p:
            continue
        ii = p["imageinfo"][0]; m = ii.get("extmetadata", {})
        lic = limpa(m.get("LicenseShortName", {}).get("value"))
        if not licenca_ok(lic):
            print("  pula", titulo[:60], "licença", lic); continue
        u = ii.get("thumburl") or ii["url"]
        ext = ".png" if ".png" in u.lower() or ".svg" in u.lower() else ".jpg"
        open(f"{base}/orig/{k}{ext}", "wb").write(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read())
        cred[k] = {"arquivo": titulo, "autor": limpa(m.get("Artist", {}).get("value")), "licenca": lic, "pagina": ii.get("descriptionurl")}
        json.dump(cred, open(cf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(k, "<-", titulo[:60], "|", lic, "|", cred[k]["autor"][:40], flush=True)
        ok = True
        break
    if not ok:
        print("FALTA", k, q)
