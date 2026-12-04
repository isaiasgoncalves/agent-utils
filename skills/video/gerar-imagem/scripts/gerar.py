#!/usr/bin/env python3
"""Gera imagens por IA com vários provedores, numa interface só. Só biblioteca padrão.

Provedores (--provedor):
  gemini     Nano Banana (padrão). Edita com imagens de referência.      GEMINI_API_KEY ou GOOGLE_API_KEY
  openai     gpt-image. Texto na imagem e instruções longas; edita.       OPENAI_API_KEY
  fal        FLUX, Ideogram, Recraft (SVG) e centenas de outros modelos.  FAL_KEY
  replicate  idem, outro catálogo.                                        REPLICATE_API_TOKEN
  comfyui    seu servidor ComfyUI (local ou GPU alugada), com workflow.   (sem chave; --comfy-url)

Exemplos:
  gerar.py "um farol ao entardecer, aquarela" --proporcao 16:9
  gerar.py "mesma pessoa, agora sorrindo" --ref rosto.png
  gerar.py "logo minimalista de uma coruja" --provedor fal --modelo fal-ai/recraft/v3/text-to-image \
           --param style=vector_illustration
  gerar.py "retrato" --provedor comfyui --workflow meu_fluxo_api.json --param checkpoint=sdxl.safetensors
  gerar.py --listar-modelos gemini

--param chave=valor vai direto para o provedor (números e true/false viram tipos; @arquivo vira data URI).
Saída: <pasta>/<nome>.<ext> + <nome>.json com prompt, provedor, modelo e parâmetros (para refazer).
Chaves vêm do ambiente, de ./.env ou de ~/.config/gerar-imagem/.env. Nunca são impressas.
"""

import argparse
import base64
import datetime as dt
import json
import mimetypes
import os
import random
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

MODELOS_PADRAO = {
    "gemini": "gemini-2.5-flash-image",        # Nano Banana
    "gemini-alta": "gemini-3-pro-image-preview",  # Nano Banana Pro (--qualidade alta)
    "openai": "gpt-image-1",
    "fal": "fal-ai/flux/schnell",
    "replicate": "black-forest-labs/flux-schnell",
}
CHAVES = {"gemini": ("GEMINI_API_KEY", "GOOGLE_API_KEY"), "openai": ("OPENAI_API_KEY",),
          "fal": ("FAL_KEY",), "replicate": ("REPLICATE_API_TOKEN",)}
SEGREDOS: list[str] = []


class Erro(Exception):
    pass


# ---------- utilidades ----------

def carregar_env() -> None:
    for arq in (Path.cwd() / ".env", Path.home() / ".config" / "gerar-imagem" / ".env"):
        if not arq.exists():
            continue
        for linha in arq.read_text(encoding="utf-8").splitlines():
            m = re.match(r"\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)\s*$", linha)
            if m and m.group(1) not in os.environ:
                os.environ[m.group(1)] = m.group(2).strip().strip("'\"")


def chave(provedor: str) -> str:
    for nome in CHAVES[provedor]:
        if os.environ.get(nome):
            SEGREDOS.append(os.environ[nome])
            return os.environ[nome]
    raise Erro(f"falta a chave {CHAVES[provedor][0]} (no ambiente, num .env da pasta atual ou em "
               "~/.config/gerar-imagem/.env). Peça para a pessoa criar; nunca escreva a chave você mesmo.")


def limpar(texto: str) -> str:
    for s in SEGREDOS:
        texto = texto.replace(s, "[chave]")
    return texto


def http(url: str, corpo=None, cabecalhos=None, metodo=None, timeout=300, bruto=False):
    dados = None
    cab = dict(cabecalhos or {})
    if isinstance(corpo, (dict, list)):
        dados = json.dumps(corpo).encode()
        cab.setdefault("Content-Type", "application/json")
    elif isinstance(corpo, bytes):
        dados = corpo
    req = urllib.request.Request(url, data=dados, headers=cab, method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            conteudo = r.read()
            return conteudo if bruto else json.loads(conteudo or b"{}")
    except urllib.error.HTTPError as e:
        raise Erro(f"HTTP {e.code} em {url.split('?')[0]}: {limpar(e.read().decode(errors='replace'))[:600]}")
    except urllib.error.URLError as e:
        raise Erro(f"sem conexão com {url.split('?')[0]}: {e.reason}")


def data_uri(caminho: Path) -> str:
    mime = mimetypes.guess_type(str(caminho))[0] or "image/png"
    return f"data:{mime};base64,{base64.b64encode(caminho.read_bytes()).decode()}"


def valor(v: str):
    if v.startswith("@") and Path(v[1:]).exists():
        return data_uri(Path(v[1:]))
    if v.lower() in ("true", "false"):
        return v.lower() == "true"
    try:
        return int(v)
    except ValueError:
        pass
    try:
        return float(v)
    except ValueError:
        return v


def baixar(url: str) -> tuple[bytes, str]:
    if url.startswith("data:"):
        cab, b64 = url.split(",", 1)
        return base64.b64decode(b64), cab[5:].split(";")[0]
    req = urllib.request.Request(url, headers={"User-Agent": "gerar-imagem/1.0"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read(), r.headers.get_content_type()


def extensao(mime: str, dados: bytes) -> str:
    if dados[:4] == b"\x89PNG":
        return "png"
    if dados[:3] == b"\xff\xd8\xff":
        return "jpg"
    if dados[:4] == b"RIFF" and dados[8:12] == b"WEBP":
        return "webp"
    if b"<svg" in dados[:400]:
        return "svg"
    return (mimetypes.guess_extension(mime or "") or ".png").lstrip(".").replace("jpeg", "jpg")


def tamanho_openai(proporcao: str) -> str:
    a, b = (float(x) for x in proporcao.split(":"))
    return "1024x1024" if abs(a - b) < 0.01 else "1536x1024" if a > b else "1024x1536"


def image_size_fal(proporcao: str) -> str:
    return {"1:1": "square_hd", "16:9": "landscape_16_9", "9:16": "portrait_16_9",
            "4:3": "landscape_4_3", "3:4": "portrait_4_3"}.get(proporcao, "landscape_16_9")


def dimensoes(proporcao: str, lado: int = 1024) -> tuple[int, int]:
    a, b = (float(x) for x in proporcao.split(":"))
    w, h = (lado, lado * b / a) if a >= b else (lado * a / b, lado)
    return int(round(w / 64) * 64), int(round(h / 64) * 64)


# ---------- provedores: cada um devolve [(bytes, mime)] ----------

def gemini(prompt, a, params):
    k = chave("gemini")
    modelo = a.modelo or MODELOS_PADRAO["gemini-alta" if a.qualidade == "alta" else "gemini"]
    partes = [{"inline_data": {"mime_type": mimetypes.guess_type(str(r))[0] or "image/png",
                               "data": base64.b64encode(r.read_bytes()).decode()}} for r in a.ref]
    partes.append({"text": prompt})
    img_cfg = {"aspectRatio": a.proporcao}
    if "imageSize" in params:  # "1K", "2K", "4K" (só nos modelos Pro)
        img_cfg["imageSize"] = params.pop("imageSize")
    elif a.qualidade == "alta" and "pro" in modelo:
        img_cfg["imageSize"] = "2K"
    corpo = {"contents": [{"parts": partes}],
             "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": img_cfg, **params}}
    saida = []
    for _ in range(a.n):
        d = http(f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
                 corpo, {"x-goog-api-key": k})
        imgs = [p["inlineData"] for c in d.get("candidates", []) for p in c.get("content", {}).get("parts", [])
                if "inlineData" in p]
        if not imgs:
            motivo = d.get("promptFeedback") or [c.get("finishReason") for c in d.get("candidates", [])]
            raise Erro(f"o Gemini não devolveu imagem ({motivo}). Reescreva o prompt ou tente de novo.")
        saida += [(base64.b64decode(i["data"]), i.get("mimeType", "image/png")) for i in imgs[:1]]
    return modelo, saida


def multipart(campos: list[tuple[str, object]]) -> tuple[bytes, str]:
    fronteira = uuid.uuid4().hex
    partes = []
    for nome, v in campos:
        if isinstance(v, Path):
            mime = mimetypes.guess_type(str(v))[0] or "image/png"
            partes.append(f'--{fronteira}\r\nContent-Disposition: form-data; name="{nome}"; filename="{v.name}"\r\n'
                          f"Content-Type: {mime}\r\n\r\n".encode() + v.read_bytes() + b"\r\n")
        else:
            partes.append(f'--{fronteira}\r\nContent-Disposition: form-data; name="{nome}"\r\n\r\n{v}\r\n'.encode())
    return b"".join(partes) + f"--{fronteira}--\r\n".encode(), f"multipart/form-data; boundary={fronteira}"


def openai(prompt, a, params):
    k = chave("openai")
    modelo = a.modelo or MODELOS_PADRAO["openai"]
    base = {"model": modelo, "prompt": prompt, "n": a.n, "size": params.pop("size", tamanho_openai(a.proporcao)),
            "quality": params.pop("quality", {"rapida": "low", "alta": "high"}.get(a.qualidade, "medium")), **params}
    cab = {"Authorization": f"Bearer {k}"}
    if a.ref:
        campos = [(n, v) for n, v in base.items()] + [("image[]", r) for r in a.ref]
        corpo, tipo = multipart(campos)
        d = http("https://api.openai.com/v1/images/edits", corpo, {**cab, "Content-Type": tipo})
    else:
        d = http("https://api.openai.com/v1/images/generations", base, cab)
    saida = []
    for item in d.get("data", []):
        if item.get("b64_json"):
            saida.append((base64.b64decode(item["b64_json"]), "image/png"))
        elif item.get("url"):
            saida.append(baixar(item["url"]))
    return modelo, saida


def fal(prompt, a, params):
    k = chave("fal")
    modelo = a.modelo or MODELOS_PADRAO["fal"]
    corpo = {"prompt": prompt, "num_images": a.n}
    if "flux" in modelo:
        corpo["image_size"] = image_size_fal(a.proporcao)
    else:
        corpo["aspect_ratio"] = a.proporcao
    if a.ref and "image_url" not in params and "image_urls" not in params:
        corpo["image_urls" if len(a.ref) > 1 else "image_url"] = (
            [data_uri(r) for r in a.ref] if len(a.ref) > 1 else data_uri(a.ref[0]))
    corpo.update(params)
    d = http(f"https://fal.run/{modelo}", corpo, {"Authorization": f"Key {k}"})
    imgs = d.get("images") or ([d["image"]] if d.get("image") else [])
    if not imgs:
        raise Erro(f"o fal não devolveu imagens: {json.dumps(d)[:300]}")
    return modelo, [baixar(i["url"] if isinstance(i, dict) else i) for i in imgs]


def replicate(prompt, a, params):
    k = chave("replicate")
    modelo = a.modelo or MODELOS_PADRAO["replicate"]
    cab = {"Authorization": f"Bearer {k}", "Prefer": "wait"}
    entrada = {"prompt": prompt, "aspect_ratio": a.proporcao, "num_outputs": a.n, **params}
    if a.ref and not any(x in params for x in ("image", "input_image", "image_input")):
        entrada["image_input"] = [data_uri(r) for r in a.ref]
    if ":" in modelo:  # owner/name:versão
        d = http("https://api.replicate.com/v1/predictions", {"version": modelo.split(":")[1], "input": entrada}, cab)
    else:
        d = http(f"https://api.replicate.com/v1/models/{modelo}/predictions", {"input": entrada}, cab)
    inicio = time.time()
    while d.get("status") not in ("succeeded", "failed", "canceled"):
        if time.time() - inicio > 600:
            raise Erro("o Replicate demorou mais de 10 min")
        time.sleep(2)
        d = http(d["urls"]["get"], None, {"Authorization": f"Bearer {k}"})
    if d["status"] != "succeeded":
        raise Erro(f"o Replicate falhou: {limpar(str(d.get('error')))[:400]}")
    saida = d.get("output")
    urls = saida if isinstance(saida, list) else [saida]
    return modelo, [baixar(u) for u in urls if isinstance(u, str)]


def comfyui(prompt, a, params):
    if not a.workflow:
        raise Erro("o ComfyUI precisa de --workflow: um JSON exportado com 'Export (API)' e marcadores "
                   "{{prompt}}, {{negativo}}, {{seed}}, {{largura}}, {{altura}} (veja assets/comfyui-basico.json)")
    url = a.comfy_url.rstrip("/")
    largura, altura = dimensoes(a.proporcao, int(params.pop("lado", 1024)))
    texto = Path(a.workflow).read_text(encoding="utf-8")
    valores = {"prompt": prompt, "negativo": params.pop("negativo", "blurry, low quality, watermark, text artifacts"),
               "largura": largura, "altura": altura, "passos": 25, "cfg": 7.0, **params}
    saida = []
    for i in range(a.n):
        valores["seed"] = a.seed + i if a.seed is not None else random.randint(0, 2**31 - 1)
        t = texto
        for nome, v in valores.items():  # "{{x}}" inteiro vira número; dentro de texto, vira texto
            t = t.replace(f'"{{{{{nome}}}}}"', json.dumps(v))
            t = t.replace(f"{{{{{nome}}}}}", json.dumps(v)[1:-1] if isinstance(v, str) else str(v))
        faltando = sorted(set(re.findall(r"\{\{(\w+)\}\}", t)))
        if faltando:
            raise Erro(f"o workflow tem marcadores sem valor: {', '.join(faltando)} (passe com --param nome=valor)")
        fluxo = json.loads(t)
        cliente = uuid.uuid4().hex
        r = http(f"{url}/prompt", {"prompt": fluxo, "client_id": cliente}, timeout=30)
        if r.get("node_errors"):
            raise Erro(f"o ComfyUI recusou o workflow: {json.dumps(r['node_errors'])[:600]}")
        pid = r["prompt_id"]
        inicio = time.time()
        while True:
            h = http(f"{url}/history/{pid}", timeout=30)
            if pid in h:
                break
            if time.time() - inicio > 1800:
                raise Erro("o ComfyUI demorou mais de 30 min")
            time.sleep(1.5)
        hist = h[pid]
        if hist.get("status", {}).get("status_str") == "error":
            raise Erro(f"o ComfyUI deu erro: {json.dumps(hist['status'].get('messages', []))[-600:]}")
        for no in hist.get("outputs", {}).values():
            for img in no.get("images", []):
                if img.get("type") != "output":
                    continue
                q = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img.get("subfolder", ""),
                                            "type": img["type"]})
                dados = http(f"{url}/view?{q}", bruto=True, timeout=120)
                saida.append((dados, mimetypes.guess_type(img["filename"])[0] or "image/png"))
    return f"comfyui:{Path(a.workflow).name}", saida


PROVEDORES = {"gemini": gemini, "openai": openai, "fal": fal, "replicate": replicate, "comfyui": comfyui}


def listar_modelos(provedor: str) -> None:
    if provedor == "gemini":
        d = http("https://generativelanguage.googleapis.com/v1beta/models?pageSize=1000", None,
                 {"x-goog-api-key": chave("gemini")})
        for m in d.get("models", []):
            if "image" in m["name"]:
                print(m["name"].split("/")[-1], "·", m.get("displayName", ""))
    elif provedor == "openai":
        d = http("https://api.openai.com/v1/models", None, {"Authorization": f"Bearer {chave('openai')}"})
        for m in sorted(d.get("data", []), key=lambda x: x["id"]):
            if "image" in m["id"] or "dall" in m["id"]:
                print(m["id"])
    elif provedor == "comfyui":
        print("Modelos instalados no ComfyUI: GET <url>/object_info/CheckpointLoaderSimple")
    else:
        print({"fal": "Catálogo: https://fal.ai/models?categories=text-to-image",
               "replicate": "Catálogo: https://replicate.com/collections/text-to-image"}[provedor])


def nome_arquivo(prompt: str) -> str:
    s = unicodedata.normalize("NFKD", prompt).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:40].rstrip("-") or "imagem"
    return f"{dt.datetime.now():%Y%m%d-%H%M%S}-{s}"


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("prompt", nargs="?", help="descrição da imagem (ou --prompt-arquivo)")
    p.add_argument("--prompt-arquivo", type=Path, help="lê o prompt de um arquivo de texto")
    p.add_argument("--provedor", choices=list(PROVEDORES), default=os.environ.get("GERAR_IMAGEM_PROVEDOR", "gemini"))
    p.add_argument("--modelo", help="modelo do provedor (padrões no topo do arquivo)")
    p.add_argument("--proporcao", default="1:1", help="1:1, 16:9, 9:16, 4:3, 3:4, 3:2, 2:3, 21:9…")
    p.add_argument("--qualidade", choices=["rapida", "normal", "alta"], default="normal")
    p.add_argument("--ref", type=Path, action="append", default=[], help="imagem de referência (repita para várias)")
    p.add_argument("-n", type=int, default=1, help="quantas variações")
    p.add_argument("--seed", type=int, help="semente (ComfyUI; outros via --param seed=…)")
    p.add_argument("--param", action="append", default=[], help="chave=valor extra para o provedor")
    p.add_argument("--pasta", type=Path, default=Path("imagens"), help="onde salvar (padrão ./imagens)")
    p.add_argument("--nome", help="nome do arquivo sem extensão")
    p.add_argument("--workflow", help="ComfyUI: workflow em formato API com marcadores {{…}}")
    p.add_argument("--comfy-url", default=os.environ.get("COMFYUI_URL", "http://127.0.0.1:8188"))
    p.add_argument("--listar-modelos", metavar="PROVEDOR", choices=list(PROVEDORES))
    a = p.parse_args()

    carregar_env()
    try:
        if a.listar_modelos:
            listar_modelos(a.listar_modelos)
            return
        prompt = a.prompt_arquivo.read_text(encoding="utf-8").strip() if a.prompt_arquivo else a.prompt
        if not prompt:
            p.error("falta o prompt")
        for r in a.ref:
            if not r.exists():
                raise Erro(f"referência não encontrada: {r}")
        params = dict(kv.split("=", 1) for kv in a.param)
        params = {k: valor(v) for k, v in params.items()}
        params_log = {k: (v[:40] + "…" if isinstance(v, str) and v.startswith("data:") else v)
                      for k, v in params.items()}

        print(f"→ {a.provedor}: gerando {a.n} imagem(ns)…", flush=True)
        inicio = time.time()
        modelo, imagens = PROVEDORES[a.provedor](prompt, a, dict(params))
        if not imagens:
            raise Erro("o provedor não devolveu nenhuma imagem")

        a.pasta.mkdir(parents=True, exist_ok=True)
        base = a.nome or nome_arquivo(prompt)
        for i, (dados, mime) in enumerate(imagens, 1):
            nome = base if len(imagens) == 1 else f"{base}-{i}"
            arq = a.pasta / f"{nome}.{extensao(mime, dados)}"
            arq.write_bytes(dados)
            meta = {"arquivo": arq.name, "prompt": prompt, "provedor": a.provedor, "modelo": modelo,
                    "proporcao": a.proporcao, "qualidade": a.qualidade, "referencias": [str(r) for r in a.ref],
                    "parametros": params_log, "seed": a.seed, "criado_em": dt.datetime.now().isoformat(timespec="seconds")}
            (a.pasta / f"{nome}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"✓ {arq}  ({len(dados) / 1e3:.0f} KB)")
        print(f"  {modelo} · {time.time() - inicio:.1f} s")
    except Erro as e:
        sys.exit(f"✗ {limpar(str(e))}")


if __name__ == "__main__":
    main()
