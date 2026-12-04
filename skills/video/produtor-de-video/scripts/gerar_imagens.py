"""Gera ilustrações com Gemini (imagem) a partir de prompts/imagens.json do projeto.

prompts/imagens.json:
{
  "retrato-general": {"tipo": "retrato", "prompt": "Three-quarter portrait of ... Vertical 3:4."},
  "cedula":          {"tipo": "cedula", "prompt": "Text exactly: 'DEZ JANGADAS' ..."},
  "corpo-inteiro":   {"tipo": "retrato", "prompt": "Full-body ... keep the face as in the reference", "ref": "assets/personagens/x.png"},
  "livre":           {"prompt": "prompt completo sem prefixo"}
}
"tipo" puxa o prefixo de estilo de estilo.json -> ilustracao.<tipo>; "ref" manda uma imagem de referência
(personagem recorrente mantém o rosto). Saída: assets/gerado/<nome>.png|jpg + assets/gerado/prompts.log.

Uso: python3 <SKILL>/scripts/gerar_imagens.py [nome ...] [--force]
Chave: GEMINI_API_KEY (ou GOOGLE_API_KEY) no ambiente ou no .env do projeto. Nunca é impressa.
"""
import base64, json, os, sys, urllib.error, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import carregar_config  # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "hf"))

cfg = carregar_config(".")
K = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
if not K:
    sys.exit("defina GEMINI_API_KEY no ambiente ou no .env do projeto")
from lib import ESTILO  # noqa: E402
PREF = ESTILO.get("ilustracao", {})
MODELO = cfg["imagens"].get("modelo_gemini", "gemini-3-pro-image")
P = json.load(open("prompts/imagens.json", encoding="utf-8"))
os.makedirs("assets/gerado", exist_ok=True)


def gerar(nome):
    it = P[nome]
    prompt = (PREF.get(it.get("tipo"), "") + " " + it["prompt"]).strip()
    prompt += " No emoji, no cartoon clip-art, no watermark."
    partes = [{"text": prompt}]
    if it.get("ref"):
        mime = "image/png" if it["ref"].endswith(".png") else "image/jpeg"
        partes.insert(0, {"inline_data": {"mime_type": mime, "data": base64.b64encode(open(it["ref"], "rb").read()).decode()}})
    corpo = {"contents": [{"parts": partes}], "generationConfig": {"responseModalities": ["IMAGE"]}}
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO}:generateContent",
                                 data=json.dumps(corpo).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": K})
    try:
        d = json.load(urllib.request.urlopen(req, timeout=300))
    except urllib.error.HTTPError as e:
        print(nome, "ERRO", e.code, e.read().decode()[:300].replace(K, "[redacted]")); return
    for c in d.get("candidates", []):
        for p in c.get("content", {}).get("parts", []):
            if "inlineData" in p:
                ext = "png" if "png" in p["inlineData"].get("mimeType", "") else "jpg"
                open(f"assets/gerado/{nome}.{ext}", "wb").write(base64.b64decode(p["inlineData"]["data"]))
                open("assets/gerado/prompts.log", "a", encoding="utf-8").write(f"{nome}\t{MODELO}\t{prompt}\n")
                print(nome, "ok", ext, flush=True); return
    print(nome, "sem imagem", json.dumps(d)[:300])


alvo = [a for a in sys.argv[1:] if not a.startswith("--")] or list(P)
for n in alvo:
    if any(os.path.exists(f"assets/gerado/{n}.{e}") for e in ("png", "jpg")) and "--force" not in sys.argv and n not in sys.argv[1:]:
        continue
    gerar(n)
