# Roteiro e storyboard (Etapa 2)

## Roteiro (`roteiro/roteiro.md` e `narracao.json`)
- Divida em **cenas de 15–45 s**, cada uma com uma ideia e um lugar/tempo.
  Cena sem narração (título, cartela) não entra em `narracao.json`; ganha
  duração fixa no `cenas.py`.
- `narracao.json` é `{"C01": "texto falado", ...}`. Os ids das cenas são os
  mesmos em todo lugar (áudio, cenas.py, storyboard).
- Escreva para o ouvido: frases curtas, um número por frase, datas por
  extenso quando importam ("onze de março de 2067" lê melhor que "11/03/2067").
  Evite parênteses, siglas não ditas e listas longas.
- Uma abertura que prende (abertura fria, pergunta, imagem forte) vale mais que
  contexto. Feche cada cena puxando a próxima.
- Humor seco funciona com pausa: ponha a piada no fim da frase, depois de um
  ponto. A direção de leitura da voz (`tts.gemini.estilo`) diz para pausar.
- Fatos reais: confira e cite a fonte no roteiro. Ficção: deixe claro no
  briefing o que é inventado; o vídeo pode tratar tudo com seriedade
  documental, mas os mapas e créditos dizem "cenário fictício".
- Ritmo: ~2,3–2,5 palavras/s para Gemini Iapetus em ritmo ágil. 6 min ≈ 850
  palavras. Conte as palavras antes de narrar.
- Sem chamadas de YouTube, salvo se a sabatina pediu.

## Storyboard (`roteiro/storyboard.md`)
Uma tabela por cena. Cada linha é um trecho da fala e o que se vê nele:

```
## C05 — A batalha da Bezerra de Menezes (≈ 32 s)  · música: crusade (96 s) · mapa: gfor
| Fala (gatilho)               | Imagem                                     | Recurso (origem)                    | Som        |
|------------------------------|--------------------------------------------|-------------------------------------|------------|
| "Três dias depois"           | letreiro de data "14 de março de 2067"     | componente data                     | typing     |
| "milícias ... Comando"       | mapa da RMF, Comando pinta pelo sul        | mapas.py gfor, transição 1a         | carimbo x4 |
| "Bezerra de Menezes"         | mapa de ruas de Fortaleza, avenida marcada | mapa_ruas.py fortaleza z16          | sirene     |
| "47 ministérios"             | contador 0 → 47 + carimbo "GRUPO DE TRABALHO" | contador + carimbo               | carimbo    |
```
O gatilho é a palavra que dispara a animação (`s.W("bezerra")`). A coluna
Recurso é a lista de compras da Etapa 4: cada linha diz de onde vem (Wikimedia
`File:` exato ou busca, prompt Gemini, mapa, componente). Uma linha sem recurso
possível é sinal para mudar a imagem, não para desenhar à mão.

Mostre roteiro + storyboard ao usuário e espere o ok.
