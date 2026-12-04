#!/usr/bin/env python3
"""Lista as pausas longas de uma transcrição (gerada por transcrever.py).

Mede o silêncio entre palavras consecutivas, inclusive no começo e no fim do vídeo.
Saída: JSON com candidatos a corte do tipo "pausa", já com margem para não comer
o fim de uma palavra nem o começo da próxima.

Uso: python3 pausas.py trabalho/video.transcricao.json [--limiar 0.8] [--margem 0.15]
"""

import argparse
import json
from pathlib import Path


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("transcricao", type=Path)
    p.add_argument("--limiar", type=float, default=0.8, help="pausa mínima, em segundos (padrão 0.8)")
    p.add_argument("--margem", type=float, default=0.15, help="silêncio mantido de cada lado (padrão 0.15)")
    a = p.parse_args()

    dados = json.loads(a.transcricao.read_text(encoding="utf-8"))
    palavras = [w for f in dados["frases"] for w in (f.get("palavras") or [{"inicio": f["inicio"], "fim": f["fim"]}])]
    duracao = dados.get("duracao") or (palavras[-1]["fim"] if palavras else 0)

    # Pontos de fala: (fim da anterior, início da próxima). Bordas do vídeo contam.
    limites = [(0.0, palavras[0]["inicio"])] if palavras else []
    limites += [(x["fim"], y["inicio"]) for x, y in zip(palavras, palavras[1:])]
    if palavras:
        limites.append((palavras[-1]["fim"], duracao))

    pausas = []
    for i, (fim_fala, volta_fala) in enumerate(limites):
        if volta_fala - fim_fala < a.limiar:
            continue
        borda_ini = i == 0
        borda_fim = palavras and i == len(limites) - 1
        inicio = fim_fala if borda_ini else fim_fala + a.margem
        fim = volta_fala if borda_fim else volta_fala - a.margem
        if fim - inicio > 0.05:
            pausas.append({
                "inicio": round(inicio, 2),
                "fim": round(fim, 2),
                "duracao": round(fim - inicio, 2),
                "onde": "início do vídeo" if borda_ini else "fim do vídeo" if borda_fim else "entre falas",
            })

    total = sum(x["duracao"] for x in pausas)
    print(json.dumps({"limiar": a.limiar, "margem": a.margem, "duracao_video": duracao,
                      "total_pausas": round(total, 2), "pausas": pausas}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
