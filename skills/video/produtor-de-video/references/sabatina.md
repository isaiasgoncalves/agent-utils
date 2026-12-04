# Sabatina (Etapa 1)

A sabatina fecha as decisões que mudam o vídeo inteiro antes de qualquer
produção. Ela existe porque refazer custa caro: trocar o tom depois da narração
pronta joga fora a voz; trocar o estilo depois da montagem joga fora as cenas.

## Como conduzir
- Leia o pedido e o que já existe (Parte I, roteiro colado, pasta de trilha,
  memória do projeto). **Pule o que já está respondido** e diga o que assumiu.
- Use a ferramenta de perguntas de múltipla escolha quando houver (até 4
  perguntas por rodada, sua recomendação como primeira opção, "Outro" livre).
  Sem ela (por exemplo, numa conversa de projeto), mande uma mensagem curta e
  numerada, cada item com o padrão entre parênteses, para o usuário responder
  só o que quer mudar.
- No máximo **3 rodadas**: história, forma, produção. Se o usuário disser
  "decide você" ou "sem perguntas", não pergunte: aplique os padrões e anote.
- Toda pergunta tem um padrão. Para uma continuação (Parte II), o padrão é
  repetir as escolhas da parte anterior.

## Rodada 1: a história
1. **Tema e recorte**: o que entra e o que fica de fora; um vídeo ou série
   (padrão: um vídeo; para tema grande, proponha as partes).
2. **Gênero e tom**: documentário sóbrio · documentário com humor seco ·
   explicativo didático · ensaio pessoal · ficção apresentada como documentário
   (mockumentary) · notícia/reportagem. Padrão: o que o pedido sugere.
3. **Público**: leigo curioso · interessado no assunto · especialista. Padrão:
   leigo curioso.
4. **Duração**: 1–3 min · 5–8 min · 10–15 min. Padrão: 6 min (≈ 850 palavras de
   narração a ~2,4 palavras/s).

## Rodada 2: a forma
5. **Estilo visual**: `documentario-historico` (serifas, papel, molduras,
   mapas de atlas) · `moderno-limpo` (sem serifa, cartões, fundo escuro) · um
   estilo novo descrito pelo usuário (crie em `estilo/<nome>/`). Mostre uma
   frase sobre cada um.
6. **Motor**: HyperFrames (fotos, mapas, tipografia) · Manim (matemática,
   mecanismos, gráficos que se constroem) · misto. Padrão: HyperFrames; Manim
   só se o tema pede derivação ou mecanismo animado.
7. **Mapas**: nenhum · quando a história muda de lugar · um mapa por cena,
   focado no essencial · mapa de cidade com ruas reais nos momentos locais.
   Padrão: quando muda de lugar.
8. **Imagens**: fotos reais · ilustrações geradas (retratos a óleo, foto de
   arquivo, documentos, cédulas, bandeiras) · as duas. Personagens fictícios
   recorrentes? Se sim, gere o retrato de referência primeiro e reuse-o (`ref`).

## Rodada 3: a produção
9. **Voz**: provedor e voz (padrão: Gemini, Iapetus, masculina, clara) e
   direção de leitura em uma frase (ex.: "narrador de documentário de
   geopolítica, firme, ritmo ágil, humor seco com pausa antes da piada").
10. **Trilha**: quais MP3s do usuário (liste o que achou em `assets/trilha` ou
    na pasta que ele indicar) e onde cada um entra; sem trilha; ou só efeitos.
11. **Abertura e final**: título em cartela · abertura fria (cena antes do
    título) · final "fim" · "continua…" (sem chamada) · créditos na tela ·
    nenhum. **Chamadas de YouTube** (inscreva-se, like, "na Parte II"): padrão
    **não**.
12. **Aprovações**: roteiro (sempre) · rascunho de algumas cenas antes do
    render final (padrão para vídeos acima de 5 min) · só o vídeo pronto.

## Saídas
`roteiro/briefing.md`, curto:
```
# Briefing — <título provisório>
Tema e recorte: ...
Gênero e tom: ...            Público: ...            Duração alvo: ...
Estilo: ...                  Motor: ...              Mapas: ...
Imagens: ...                 Personagens recorrentes: ...
Voz: <provedor>/<voz> — "<direção de leitura>"
Trilha: <arquivo> em <cenas> ...
Abertura: ...                Final: ...              Chamadas de YouTube: não
Aprovações: roteiro, rascunho
Suposições feitas sem perguntar: ...
Regras fixas: sem desenho "feito no paint" e sem emoji; revisão crítica antes de entregar.
```
`video.config.json` só com o que difere do padrão, por exemplo:
```json
{"motor": "hyperframes", "estilo": "documentario-historico",
 "video": {"duracao_alvo_min": 8},
 "final": {"tipo": "continua"},
 "mapas": {"um_por_cena": true},
 "tts": {"provedor": "gemini", "gemini": {"voz": "Iapetus", "estilo": "Narre em português do Brasil ... humor seco, pausa curta antes de cada piada."}}}
```
Salve na memória do projeto as escolhas que valem para as próximas partes.
