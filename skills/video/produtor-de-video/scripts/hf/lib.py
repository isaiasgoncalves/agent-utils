"""Biblioteca de componentes de cena para o motor HyperFrames.

Cada cena é uma função Python que recebe um objeto Cena e chama componentes
(foto, moldura, copia, ficha, data, carimbo, painel, mapa, camera, contador...).
O visual de cada componente vem do CSS do estilo escolhido (classes .date,
.ficha, .frame, .print, .panel, .card, .stamp, .num, .big, .lbl, .cred), então
trocar de estilo não exige mexer nas cenas.

O tempo de cada animação vem da narração: s.W("palavra") devolve o instante
em que a palavra é falada (audio/<CENA>.words.json, gerado por narrar.py).

Rode a partir da raiz do projeto (build.py faz isso).
"""
import json, os, re, sys, unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(os.path.dirname(AQUI))
sys.path.insert(0, os.path.dirname(AQUI))
from _comum import carregar_config  # noqa: E402

RAIZ = os.path.abspath(os.environ.get("PROJETO", os.getcwd()))
CFG = carregar_config(RAIZ)
W_, H_ = CFG["video"]["largura"], CFG["video"]["altura"]


def _ler(p, padrao=None):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else padrao


NARR = _ler(os.path.join(RAIZ, "narracao.json"), {})


def pasta_estilo(nome=None):
    nome = nome or CFG.get("estilo", "documentario-historico")
    for p in (os.path.join(RAIZ, "estilo", nome), os.path.join(SKILL, "assets", "estilos", nome)):
        if os.path.isdir(p):
            return p
    raise SystemExit(f"estilo '{nome}' não encontrado (procurei em estilo/ do projeto e em assets/estilos/ da skill)")


ESTILO_DIR = pasta_estilo()
ESTILO = _ler(os.path.join(ESTILO_DIR, "estilo.json"), {})
COMMON = open(os.path.join(ESTILO_DIR, "estilo.css"), encoding="utf-8").read()
PAL = ESTILO.get("paleta", {})
SERIF = ESTILO.get("fontes", {}).get("texto", "Georgia,serif")
DISPLAY = ESTILO.get("fontes", {}).get("titulo", SERIF)


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9%]+", "", s)


# ------------------------------------------------------------------ mapas ---
MAPAS = {}


def mapa_info(nome):
    """Lê geo/mapas/<nome>.json (escrito por scripts/mapas.py)."""
    if nome not in MAPAS:
        MAPAS[nome] = json.load(open(os.path.join(RAIZ, "geo", "mapas", nome + ".json"), encoding="utf-8"))
    return MAPAS[nome]


def proj(nome, lon, lat):
    """(lon, lat) -> pixel no quadro do mapa <nome>, com a mesma projeção que o gerou."""
    p = mapa_info(nome)["proj"]
    return W_ / 2 + (lon - p["lon0"]) * p["kx"], H_ / 2 - (lat - p["lat0"]) * p["ky"]


_MUN = None


def municipio(nome, uf=None):
    """(lon, lat) do centroide de um município (geo/municipios.json, de baixar_malhas.py)."""
    global _MUN
    if _MUN is None:
        _MUN = _ler(os.path.join(RAIZ, "geo", "municipios.json"), {})
    for v in _MUN.values():
        if v["nome"] == nome and (uf is None or v["uf"] == uf):
            return v["lon"], v["lat"]
    raise KeyError(f"município não encontrado: {nome} {uf or ''}")


def legenda(*chaves):
    """[(nome, cor)] das categorias de geo/mapas.json, para s.painel(..., legenda(...)).
    Usa as mesmas cores do mapa (inclusive "series:N" da paleta do estilo)."""
    cat = _ler(os.path.join(RAIZ, "geo", "mapas.json"), {}).get("categorias", {})
    series = PAL.get("series", [])
    cor = lambda c: series[int(c[7:])] if str(c).startswith("series:") else c
    return [(cat[k]["nome"], cor(cat[k]["cor"])) for k in (chaves or cat)]


def svg(w, h, corpo, extra=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" {extra}>{corpo}</svg>'


# ------------------------------------------------------------------- cena ---
class Cena:
    def __init__(self, cid_, voz=None, lead=0.6, tail=1.0, fixo=None, words=None):
        self.id = cid_.lower()
        self.voz = voz
        self.lead, self.tail, self.fixo = lead, tail, fixo
        self.html, self.js, self.css, self.sfx = [], [], [], []
        self.musica = None          # ("nome-do-mp3-sem-extensao", segundo_de_inicio) ou None
        self.words = words or []
        self.vdur = (words[-1][2] if words else 0) if voz else 0

    @property
    def dur(self):
        if self.fixo:
            return self.fixo
        return round(self.lead + self.vdur + self.tail, 2)

    # --- tempo pela fala ---
    def W(self, palavra, n=1, fim=False, off=0.0):
        """Instante (s, relativo à cena) em que 'palavra' (ou trecho de palavras) é dita pela n-ésima vez.
        Compara pelo começo de cada palavra, sem acento e sem caixa: W("divida") acha "dívida"."""
        alvo = [norm(p) for p in palavra.split()]
        toks = [norm(w[0]) for w in self.words]
        achou = 0
        for i in range(len(toks)):
            if all(i + j < len(toks) and toks[i + j].startswith(a) for j, a in enumerate(alvo)):
                achou += 1
                if achou == n:
                    w = self.words[i + len(alvo) - 1] if fim else self.words[i]
                    return round(self.lead + (w[2] if fim else w[1]) + off, 3)
        raise KeyError(f"{self.id}: '{palavra}' #{n} não encontrada na narração")

    # --- primitivas ---
    def add(self, html):
        self.html.append(html)

    def bg(self, html):
        self.html.insert(0, html)

    def tw(self, js):
        self.js.append(js)

    def som(self, nome, t, vol=0.6):
        """Efeito assets/sfx/<nome>.mp3 no instante t da cena."""
        self.sfx.append((nome, round(t, 3), vol))

    def p(self, s):
        return f"{self.id}-{s}"

    def mostrar(self, nome, t, dur=.45, de=None, saida=None, sdur=.35, ease="power3.out", escala=None, rot=None):
        i = "#" + self.p(nome)
        f, to = {"opacity": 0}, {"opacity": 1, "duration": dur, "ease": ease}
        if de:
            f.update(x=de[0], y=de[1]); to.update(x=0, y=0)
        if escala:
            f.update(scale=escala); to.update(scale=1)
        if rot is not None:
            f.update(rotation=rot); to.update(rotation=rot)
        self.tw(f'tl.fromTo("{i}",{json.dumps(f)},{json.dumps(to)},{t});')
        if saida is not None:
            self.tw(f'tl.to("{i}",{{opacity:0,duration:{sdur}}},{saida});')

    def texto(self, nome, html, css, t, saida=None, classe="big", de=(0, 20), dur=.6):
        """Texto livre posicionado (css: left/top/font-size...)."""
        self.add(f'<div id="{self.p(nome)}" class="a {classe} h" style="{css}">{html}</div>')
        self.mostrar(nome, t, dur=dur, de=de, saida=saida)

    # --- componentes ---
    def data(self, nome, texto, t, saida=None, x=72, y=58, som=True, z=100):
        """Letreiro de data/lugar datilografado."""
        i = self.p(nome)
        self.add(f'<div id="{i}" class="date h" style="left:{x}px;top:{y}px;z-index:{z}"><span id="{i}-t" style="display:inline-block">{texto}</span></div>')
        n = max(6, len(texto) // 2)
        self.tw(f'tl.fromTo("#{i}",{{opacity:0,y:-14}},{{opacity:1,y:0,duration:.35,ease:"power2.out"}},{t});')
        self.tw(f'tl.fromTo("#{i}-t",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:{min(1.4, 0.05 * len(texto)):.2f},ease:"steps({n})"}},{t + .15});')
        if saida:
            self.tw(f'tl.to("#{i}",{{opacity:0,duration:.3}},{saida});')
        if som:
            self.som("typing", t + .15, 0.45)

    def ficha(self, nome, n, t_, d, t, hold=4.6, x=90, bottom=110, bandeira=None, z=60):
        """Ficha (lower third): nome, título, detalhe, imagem pequena opcional."""
        i = self.p(nome)
        dd = f'<div class="d">{d}</div>' if d else ""
        bf = f'<img class="bf" src="assets/{bandeira}">' if bandeira else ""
        self.add(f'<div id="{i}" class="ficha h" style="left:{x}px;bottom:{bottom}px;z-index:{z}">{bf}<div><div class="n">{n}</div><div class="t">{t_}</div>{dd}</div></div>')
        self.tw(f'tl.fromTo("#{i}",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.5,ease:"power3.out"}},{t});')
        self.tw(f'tl.to("#{i}",{{opacity:0,x:-40,duration:.35,ease:"power2.in"}},{t + hold});')
        self.som("whoosh-short", t, 0.3)

    def moldura(self, nome, img, x, y, w, h, t, saida=None, de="right", kb=1.08, extra="", z=10, pos="50% 30%"):
        """Quadro emoldurado (retrato, pintura) com zoom lento."""
        i = self.p(nome)
        self.add(f'<div id="{i}" class="frame h" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;z-index:{z}">'
                 f'<div class="in"><img id="{i}-img" src="assets/{img}" style="object-position:{pos}">{extra}<div class="glow"></div></div></div>')
        dx = {"right": 260, "left": -260, "up": 0, "down": 0}[de]
        dy = {"up": -200, "down": 200}.get(de, 0)
        self.tw(f'tl.fromTo("#{i}",{{opacity:0,x:{dx},y:{dy},rotation:{2 if de == "right" else -2}}},{{opacity:1,x:0,y:0,rotation:0,duration:.8,ease:"power3.out"}},{t});')
        fim = saida if saida else self.dur
        self.tw(f'tl.fromTo("#{i}-img",{{scale:1}},{{scale:{kb},duration:{max(.5, fim - t):.2f},ease:"none"}},{t});')
        if saida:
            self.tw(f'tl.to("#{i}",{{opacity:0,duration:.45,ease:"power2.in"}},{saida});')

    def foto(self, nome, img, t, saida=None, kb=(1.0, 1.1), pan=(0, 0), z=1, cred=None, x=0, y=0, w=None, h=None, fade=.5, pos="50% 50%"):
        """Foto de tela cheia (ou caixa) com Ken Burns e crédito."""
        w, h = w or W_, h or H_
        i = self.p(nome)
        cr = f'<div class="cred" data-layout-ignore>{cred}</div>' if cred else ""
        self.add(f'<div id="{i}" class="a h" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;overflow:hidden;z-index:{z}">'
                 f'<img id="{i}-img" src="assets/{img}" style="position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover;object-position:{pos}"><div class="vig"></div>{cr}</div>')
        self.tw(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:{fade}}},{t});')
        fim = saida if saida else self.dur
        self.tw(f'tl.fromTo("#{i}-img",{{scale:{kb[0]},x:0,y:0}},{{scale:{kb[1]},x:{pan[0]},y:{pan[1]},duration:{max(.5, fim - t):.2f},ease:"none"}},{t});')
        if saida:
            self.tw(f'tl.to("#{i}",{{opacity:0,duration:.4}},{saida});')

    def copia(self, nome, img, x, y, w, h, t, saida=None, legenda="", rot=-3, z=20, pos="50% 50%", som=True, de=(0, 40)):
        """Cópia impressa (foto com borda e legenda) que cai sobre a cena."""
        i = self.p(nome)
        lg = f'<div class="lg">{legenda}</div>' if legenda else ""
        pb = 58 if legenda else 14
        self.add(f'<div id="{i}" class="print h" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;padding-bottom:{pb}px;z-index:{z}"><div class="ph"><img src="assets/{img}" style="object-position:{pos}"></div>{lg}</div>')
        self.mostrar(nome, t, dur=.45, de=de, saida=saida, rot=rot)
        if som:
            self.som("whoosh-short", t, .25)

    def carimbo(self, nome, texto, x, y, t, tam=56, rot=-6, saida=None, z=40, cor=None):
        i = self.p(nome)
        c = f"color:{cor};border-color:{cor};" if cor else ""
        self.add(f'<div id="{i}" class="a stamp h" style="left:{x}px;top:{y}px;font-size:{tam}px;z-index:{z};{c}">{texto}</div>')
        self.tw(f'tl.fromTo("#{i}",{{opacity:0,scale:1.8,rotation:{rot}}},{{opacity:.93,scale:1,rotation:{rot},duration:.16,ease:"power4.in"}},{t});')
        if saida:
            self.tw(f'tl.to("#{i}",{{opacity:0,duration:.3}},{saida});')
        self.som("carimbo", t + .12, .7)

    def painel(self, nome, kicker, titulo, sub, legenda, t, saida=None, fonte="", z=30):
        """Painel lateral de mapa: rótulo, título, subtítulo, legenda [(nome, cor)], fonte."""
        i = self.p(nome)
        lg = "".join(f'<div><i style="background:{c}"></i>{n}</div>' for n, c in legenda)
        self.add(f'<div id="{i}" class="panel h" style="z-index:{z}"><div class="pk">{kicker}</div><div class="pt">{titulo}</div><div class="rule"></div><div class="ps">{sub}</div>'
                 f'<div class="lg">{lg}</div><div class="src">{fonte}</div></div>')
        self.tw(f'tl.fromTo("#{i}",{{opacity:0,x:-120}},{{opacity:1,x:0,duration:.6,ease:"power3.out"}},{t});')
        if saida:
            self.tw(f'tl.to("#{i}",{{opacity:0,x:-140,duration:.5,ease:"power2.in"}},{saida});')

    def mapa(self, nome, m, t=0, saida=None, z=1, rotulos=True, extra="", fade=.5):
        """Mapa gerado por scripts/mapas.py: base + camadas que se pintam (pintar) + rótulos."""
        i = self.p(nome)
        info = mapa_info(m)
        camadas = ""
        for k, cam in enumerate(info["camadas"]):
            gs = {}
            for it in cam:
                gs.setdefault(it["g"], []).append(f'<path d="{it["d"]}" fill="{it["cor"]}"/>')
            camadas += f'<svg id="{i}-c{k}" viewBox="0 0 {W_} {H_}">' + "".join(
                f'<g id="{i}-c{k}g{g}" opacity="0" stroke="{info.get("tinta", "#3b2c1c")}" stroke-opacity=".35" stroke-width=".8">{"".join(v)}</g>' for g, v in sorted(gs.items())) + "</svg>"
        rot = f'<img src="assets/mapas/{m}-rot.png">' if rotulos and os.path.exists(os.path.join(RAIZ, "assets", "mapas", m + "-rot.png")) else ""
        self.add(f'<div id="{i}" class="a h" style="inset:0;overflow:hidden;z-index:{z};background:{info.get("mar", "#b9c6bf")}"><div id="{i}-w" class="mapw">'
                 f'<img src="assets/mapas/{m}.jpg">{camadas}{extra}{rot}</div></div>')
        self.tw(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:{fade}}},{t});')
        if saida:
            self.tw(f'tl.to("#{i}",{{opacity:0,duration:.4}},{saida});')
        return info

    def pintar(self, nome, m, k, t, dur=2.0, som=True, sons=4):
        """Pinta a camada k do mapa (as áreas que mudam), em ondas a partir da origem."""
        i = self.p(nome)
        grupos = sorted({it["g"] for it in mapa_info(m)["camadas"][k]})
        n = len(grupos)
        for j, g in enumerate(grupos):
            tt = t + dur * j / max(1, n)
            self.tw(f'tl.to("#{i}-c{k}g{g}",{{opacity:1,duration:.18}},{tt:.2f});')
        if som:
            for j in range(min(sons, n)):
                self.som("carimbo", t + dur * j / max(1, sons) + .05, .55)

    @staticmethod
    def _enquadrar(cx, cy, s, centro, limitar):
        centro = centro or (W_ / 2, H_ / 2)
        x, y = centro[0] - cx * s, centro[1] - cy * s
        if limitar and s >= 1:          # nunca mostra a borda do mapa (faixa vazia no quadro)
            x = min(0, max(W_ - W_ * s, x))
            y = min(0, max(H_ - H_ * s, y))
        return x, y

    def camera(self, nome, cx, cy, s, t, dur=1.6, centro=None, ease="power2.inOut", limitar=True):
        """Move a câmera do mapa para pôr (cx, cy) em 'centro' do quadro com zoom s.
        centro=(1270, 540) quando há painel à esquerda. limitar=True segura a borda do mapa no quadro."""
        x, y = self._enquadrar(cx, cy, s, centro, limitar)
        self.tw(f'tl.to("#{self.p(nome)}-w",{{x:{x:.1f},y:{y:.1f},scale:{s},duration:{dur},ease:"{ease}"}},{t});')

    def camera_set(self, nome, cx, cy, s, centro=None, limitar=True):
        x, y = self._enquadrar(cx, cy, s, centro, limitar)
        self.tw(f'tl.set("#{self.p(nome)}-w",{{x:{x:.1f},y:{y:.1f},scale:{s}}},0);')

    def contador(self, nome, ini, fim, t, dur, fmt, css, classe="num"):
        """Número que conta de ini a fim. fmt é JS sobre v, ex.: 'Math.round(v)+" mil"'."""
        i = self.p(nome)
        self.add(f'<div id="{i}" class="a {classe} h" style="{css}"></div>')
        self.tw(f'(function(){{const el=document.querySelector("#{i}");const o={{v:{ini}}};const f=v=>{fmt};el.textContent=f({ini});'
                f'tl.fromTo(o,{{v:{ini}}},{{v:{fim},duration:{dur},ease:"power1.out",onUpdate:()=>{{el.textContent=f(o.v)}}}},{t});}})();')

    def video(self, nome, arquivo, t, dur=None, z=2, css="inset:0", fit="cover"):
        """Clipe de vídeo mudo dentro da cena (ex.: animação Manim renderizada, filmagem de arquivo).
        arquivo relativo a assets/. dur padrão: até o fim da cena. O som, se houver, vai à parte."""
        dur = dur or max(.5, self.dur - t)
        self.add(f'<video id="{self.p(nome)}" class="clip" src="assets/{arquivo}" data-start="{t:.3f}" data-duration="{dur:.3f}" '
                 f'muted playsinline style="position:absolute;{css};width:100%;height:100%;object-fit:{fit};z-index:{z}"></video>')

    def cartela(self, texto, t=None, tam=120, som="impacto"):
        """Cartela centralizada (título, 'continua…', 'fim')."""
        t = self.lead - .2 if t is None else t
        self.texto("cartela", texto, f"left:0;right:0;top:{H_ / 2 - tam * .6:.0f}px;text-align:center;font-size:{tam}px;font-style:italic;z-index:5", t, dur=1.2)
        if som:
            self.som(som, t + .1, .5)

    def montar(self):
        corpo = "\n".join(self.html)
        js = "\n".join(self.js)
        fade = ESTILO.get("fade_cena", .22)
        return f"""<template>
<style>{COMMON}
{''.join(self.css)}</style>
<div id="root" data-composition-id="{self.id}" data-width="{W_}" data-height="{H_}">
{corpo}
<div id="{self.id}-fade" class="fade"></div>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.set("#{self.id}-fade",{{opacity:1}},0);tl.to("#{self.id}-fade",{{opacity:0,duration:{fade}}},0.01);
{js}
tl.to("#{self.id}-fade",{{opacity:1,duration:.18}},{self.dur - 0.2:.2f});
window.__timelines["{self.id}"] = tl;
</script>
</template>
"""
