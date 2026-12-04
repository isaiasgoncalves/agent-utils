"""Junta os créditos de tudo o que entrou no vídeo em renders/CREDITOS.md.
Lê assets/*/creditos.json (fotos e objetos do Wikimedia), assets/sfx/fontes.json (Openverse/Freesound),
assets/gerado/prompts.log (ilustrações geradas), geo/mapas/*.json (malhas e tiles) e a pasta da trilha.
Uso: python3 <SKILL>/scripts/creditos.py ["Título do vídeo"]"""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import carregar_config  # noqa: E402

cfg = carregar_config(".")
tit = sys.argv[1] if len(sys.argv) > 1 else os.path.basename(os.getcwd())
L = [f"Créditos — {tit}", ""]
for cf in sorted(glob.glob("assets/*/creditos.json")):
    pasta = cf.split("/")[1]
    L.append(f"Imagens ({pasta}, Wikimedia Commons):")
    for k, v in json.load(open(cf, encoding="utf-8")).items():
        L.append(f"- {v['arquivo'].replace('File:', '')} — {v.get('autor') or 'autor não informado'} — {v.get('licenca')} — {v.get('pagina')}")
    L.append("")
if os.path.exists("assets/gerado/prompts.log"):
    nomes = sorted({l.split("\t")[0] for l in open("assets/gerado/prompts.log", encoding="utf-8")})
    L += [f"Ilustrações geradas com Gemini ({cfg['imagens'].get('modelo_gemini')}): " + ", ".join(nomes), ""]
if os.path.exists("assets/sfx/fontes.json"):
    L.append("Efeitos sonoros (Freesound, via Openverse):")
    for k, v in json.load(open("assets/sfx/fontes.json", encoding="utf-8")).items():
        L.append(f"- {v['titulo']} — {v.get('autor')} — {v.get('licenca')} — {v.get('pagina')}")
    L.append("")
mapas = [json.load(open(f, encoding="utf-8")) for f in glob.glob("geo/mapas/*.json")]
if any("provedor" not in m for m in mapas):
    L += ["Mapas: malha municipal e estadual do IBGE; países e rios de Natural Earth.", ""]
if any(m.get("provedor") == "esri-satelite" for m in mapas):
    L += ["Imagem de satélite: Esri, Maxar, Earthstar Geographics.", ""]
if any(m.get("provedor") in ("esri-ruas", "esri-cinza") for m in mapas):
    L += ["Mapa de ruas: Esri, HERE, Garmin, © OpenStreetMap contributors.", ""]
tr = cfg["audio"].get("trilha_pasta", "assets/trilha")
if os.path.isdir(tr) and os.listdir(tr):
    L += ["Trilha: " + ", ".join(sorted(os.path.splitext(f)[0] for f in os.listdir(tr))) + " (arquivos fornecidos pelo autor)", ""]
prov = cfg["tts"].get("provedor")
L += [f"Narração: voz sintética ({prov}, {cfg['tts'].get(prov, {}).get('voz', '')}).".replace(", )", ")")]
os.makedirs("renders", exist_ok=True)
open("renders/CREDITOS.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
