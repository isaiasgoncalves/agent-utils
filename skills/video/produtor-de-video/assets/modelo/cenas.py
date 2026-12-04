"""Cenas do vídeo. Cada função recebe s (Cena) e monta a cena com os componentes de lib.py.
O tempo vem da fala: s.W("palavra") é o instante em que a palavra é dita (sem acento, pelo começo).
Rode build.py depois de cada mudança. Referência dos componentes: references/motores/hyperframes.md.
"""
from lib import Cena, PAL, proj, municipio, legenda, svg, W_, H_  # noqa: F401


def c01(s):
    """Abertura: título em cartela."""
    s.musica = None                     # ("nome-do-mp3-em-assets/trilha", segundo_inicial)
    s.bg('<div class="wall"></div><div class="spot"></div>')
    s.texto("tit", "TÍTULO DO VÍDEO", "left:0;right:0;top:380px;text-align:center;font-size:130px;z-index:2", .4, classe="big dsp")
    s.texto("sub", "subtítulo", "left:0;right:0;top:560px;text-align:center;font-size:56px;font-style:italic;z-index:2", 1.4, classe="big")
    s.som("impacto", .45, .6)


def c02(s):
    """Exemplo de cena narrada: data, número que conta, carimbo — tudo no tempo da fala."""
    s.bg('<div class="paper" style="position:absolute;inset:0"></div>')
    s.data("d", "Lugar · data", .4)
    # s.foto("f", "fotos/exemplo.jpg", 0, cred="Autor, licença")      # foto de fundo com crédito
    t = s.W("numero")
    s.contador("n", 0, 214, t, 1.4, 'Math.round(v)+" milhões"', "left:700px;top:460px;font-size:96px;z-index:3")
    s.mostrar("n", t - .1, dur=.3)
    s.carimbo("c", "CARIMBO", 1200, 700, s.W("final"), tam=60)


def c03(s):
    """Fecho (defina final.tipo na sabatina: fim, continua, creditos)."""
    s.cartela("fim")


CENAS = [("C01", c01, {"fixo": 5.0}), ("C02", c02, {}), ("C03", c03, {"lead": 1.0, "tail": 3.0})]
