# Narração (Etapa 3)

`narrar.py` grava `audio/<CENA>.mp3` e `audio/<CENA>.words.json`
(`{"dur", "origem", "words": [[palavra, início, fim], ...]}`). `s.W("palavra")`
nas cenas lê esse arquivo, então a montagem segue a voz.

## Provedores (`tts.provedor`)
| provedor | quando | chave |
|---|---|---|
| `gemini` (padrão) | barato, voz dirigível por uma frase de estilo; Iapetus = masculina clara | `GEMINI_API_KEY` |
| `elevenlabs` | melhor pt-BR, tempo por caractere nativo | `ELEVENLABS_API_KEY` |
| `openai` | barato, voz dirigível | `OPENAI_API_KEY` |
| `edge` | grátis, sem chave (pip install edge-tts) | — |
| `comando` | TTS local (Piper, XTTS...) | — |
`narrar.py --vozes` lista as vozes do provedor. Gemini e OpenAI não devolvem
tempo de palavra: o Whisper local (`whisper-ctranslate2`) alinha. Rode o
script com o Python do whisper-ctranslate2
(`~/.local/share/uv/tools/whisper-ctranslate2/bin/python`) se faltar algum
módulo. Sem Whisper o tempo vira proporcional (aproximado): o build avisa.

## Direção de leitura
`tts.gemini.estilo` é uma frase em português dizendo sotaque, papel, ritmo e
humor. Exemplo testado: "Narre em português do Brasil, com sotaque brasileiro
natural, como o narrador de um canal de documentários de geopolítica: voz firme
e séria, ritmo ágil e claro, humor seco, com uma pausa curta antes de cada
piada para deixar a ironia aparecer."

## Conferir
- Duração por cena (o script imprime). Muito acima do previsto = texto longo.
- Ouça a primeira cena inteira e trechos das outras (ou transcreva e compare).
- Pronúncia errada de nome: `tts.pronuncia` `{"Siará": "Siarrá"}` e refaça só
  aquela cena (`narrar.py C07`). O texto exibido na tela não muda.
- Palavra que `s.W()` não acha: o Whisper ouviu diferente. Abra o
  `.words.json`, use a grafia dele ou outra palavra vizinha.
- Refazer uma cena muda os tempos dela: rode `build.py` de novo (as animações
  acompanham sozinhas).
