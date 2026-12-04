"""Confere ferramentas e chaves (só diz se existem; nunca mostra o valor).
Uso (na raiz do projeto): python3 <SKILL>/scripts/check_env.py"""
import os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import carregar_config  # noqa: E402

cfg = carregar_config(".")
ok = lambda b: "ok " if b else "-- "
print("== Ferramentas")
for nome in ("ffmpeg", "ffprobe", "magick", "node", "npx", "google-chrome", "chromium", "whisper-ctranslate2"):
    print(" ", ok(shutil.which(nome)), nome)
wp = os.path.expanduser("~/.local/share/uv/tools/whisper-ctranslate2/bin/python")
print(" ", ok(os.path.exists(wp)), "python do whisper-ctranslate2 (para narrar.py)")
hf = os.path.expanduser("~/.claude/skills/hyperframes/scripts/plugin-cli.mjs")
print(" ", ok(os.path.exists(hf)), "skill hyperframes (plugin-cli.mjs)")
try:
    import manim  # noqa: F401
    print("  ok  manim (motor manim)")
except ImportError:
    print("  --  manim (só necessário para o motor manim)")
print("== Chaves (ambiente ou .env do projeto)")
for k in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "ELEVENLABS_API_KEY", "OPENAI_API_KEY"):
    print(" ", ok(os.environ.get(k)), k)
print("== Projeto")
for f in ("video.config.json", "narracao.json", "cenas.py", "index.html", ".env"):
    print(" ", ok(os.path.exists(f)), f)
tr = cfg["audio"].get("trilha_pasta", "assets/trilha")
mp3 = [f for f in os.listdir(tr)] if os.path.isdir(tr) else []
print(f"  trilha em {tr}: {len(mp3)} arquivo(s)", ", ".join(sorted(mp3))[:200])
print(f"  motor={cfg.get('motor')} estilo={cfg.get('estilo')} voz={cfg['tts'].get('provedor')}/{cfg['tts'].get('gemini', {}).get('voz')}")
