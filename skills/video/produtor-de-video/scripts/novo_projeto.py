"""Prepara a pasta de um vídeo novo para o motor HyperFrames desta skill.

Uso:
  node <SKILLS>/hyperframes/scripts/plugin-cli.mjs init <pasta> --skip-skills --skill=hyperframes   # 1º: projeto HyperFrames
  python3 <SKILL>/scripts/novo_projeto.py <pasta> [--estilo documentario-historico] [--motor hyperframes]
Cria (sem sobrescrever nada que já exista): cenas.py, narracao.json, video.config.json,
prompts/{imagens,fotos,sfx}.json, geo/, audio/, assets/{fotos,gerado,mapas,sfx,trilha,personagens}/,
roteiro/ e .gitignore (ignora .env, audio/, renders/, geo/tiles/).
A chave de API NÃO é criada nem copiada: o .env do projeto é responsabilidade do usuário.
"""
import argparse, json, os, shutil

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("--estilo", default="documentario-historico")
ap.add_argument("--motor", default="hyperframes")
a = ap.parse_args()
os.makedirs(a.pasta, exist_ok=True)
os.chdir(a.pasta)
for d in ("audio", "geo", "prompts", "roteiro", "renders", "assets/fotos", "assets/gerado", "assets/mapas",
          "assets/sfx", "assets/trilha", "assets/personagens", "assets/objetos"):
    os.makedirs(d, exist_ok=True)


def novo(caminho, conteudo):
    if os.path.exists(caminho):
        print("mantido", caminho); return
    if isinstance(conteudo, (dict, list)):
        conteudo = json.dumps(conteudo, ensure_ascii=False, indent=1) + "\n"
    open(caminho, "w", encoding="utf-8").write(conteudo)
    print("criado ", caminho)


M = os.path.join(SKILL, "assets", "modelo")
novo("cenas.py", open(os.path.join(M, "cenas.py"), encoding="utf-8").read())
novo("narracao.json", open(os.path.join(M, "narracao.json"), encoding="utf-8").read())
novo("video.config.json", {"motor": a.motor, "estilo": a.estilo})
novo("prompts/imagens.json", {})
novo("prompts/fotos.json", {})
novo("prompts/sfx.json", {})
gi = "\n.env\naudio/\nrenders/\ngeo/tiles/\nassets/vo/\n__pycache__/\n"
if os.path.exists(".gitignore"):
    atual = open(".gitignore").read()
    if ".env" not in atual:
        open(".gitignore", "a").write(gi)
else:
    novo(".gitignore", gi.lstrip())
print("\nPróximos passos: sabatina -> roteiro/ -> narracao.json -> narrar.py -> recursos -> cenas.py -> build.py")
