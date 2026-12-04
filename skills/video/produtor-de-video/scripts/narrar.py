"""Narra cada cena de narracao.json e grava audio/<CENA>.mp3 + audio/<CENA>.words.json
(tempo de cada palavra, usado por s.W("palavra") nas cenas).

Uso (na raiz do projeto):
  python3 <SKILL>/scripts/narrar.py            # só as cenas que ainda não têm áudio
  python3 <SKILL>/scripts/narrar.py C03 C07    # refaz estas
  python3 <SKILL>/scripts/narrar.py --force    # refaz todas
  python3 <SKILL>/scripts/narrar.py --vozes    # lista vozes do provedor
Provedor e voz: tts.* em video.config.json. Chaves: ambiente ou .env do projeto (nunca impressas).
Se o alinhamento por Whisper reclamar de módulos (av, faster_whisper), rode com o Python do
whisper-ctranslate2: ~/.local/share/uv/tools/whisper-ctranslate2/bin/python
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import carregar_config, duracao  # noqa: E402
import tts_provedores as tts  # noqa: E402

cfg = carregar_config(".")
nome = tts.escolher(cfg["tts"])
if "--vozes" in sys.argv:
    tts.listar_vozes(nome, cfg["tts"], cfg.get("idioma", "pt-BR")); sys.exit()
print("provedor:", nome, "· voz:", cfg["tts"].get(nome, {}).get("voz") or cfg["tts"].get(nome, {}).get("voz_id"), flush=True)
textos = json.load(open("narracao.json", encoding="utf-8"))
pron = cfg["tts"].get("pronuncia", {})
args = [a for a in sys.argv[1:] if not a.startswith("--")]
alvo = args or list(textos)
os.makedirs("audio", exist_ok=True)
for cena in alvo:
    mp3 = f"audio/{cena}.mp3"
    if os.path.exists(mp3) and "--force" not in sys.argv and not args:
        continue
    texto = textos[cena]
    falado = texto
    for k, v in pron.items():                 # "Lulatron": "Lulatrôn" — só para a voz
        falado = re.sub(rf"\b{re.escape(k)}\b", v, falado)
    pal, origem = tts.sintetizar(falado, cfg["tts"], nome, mp3, idioma=cfg.get("idioma", "pt-BR"))
    json.dump({"dur": duracao(mp3), "origem": origem,
               "words": [[w.strip(), round(a, 3), round(b, 3)] for w, a, b in pal]},
              open(f"audio/{cena}.words.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(cena, round(duracao(mp3), 2), "s", origem, flush=True)
