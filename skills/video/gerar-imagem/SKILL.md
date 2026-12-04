---
name: gerar-imagem
description: Gera e edita imagens por IA com o Nano Banana (Gemini) por padrão e, quando faz mais sentido, com OpenAI gpt-image, FLUX, Ideogram e Recraft (via fal ou Replicate) ou um servidor ComfyUI próprio - ilustração, foto realista, capa, personagem recorrente com imagem de referência, logo e ícone em SVG, imagem com texto, variações. Salva cada imagem com o prompt e os parâmetros para refazer. Use sempre que a pessoa pedir para gerar, criar, desenhar, ilustrar ou editar uma imagem com IA, trocar algo numa foto por descrição, ou fazer arte para post, capa, slide ou vídeo, mesmo sem citar provedor.
---

# Gerar imagem

Esta skill usa um script único com vários provedores: `scripts/gerar.py`. O padrão é o **Nano Banana** (Gemini), que é barato e rápido, bom em edição e em manter o mesmo personagem entre imagens. Troque de provedor só quando o pedido pedir outra coisa.

| Pedido | Provedor | Como |
| --- | --- | --- |
| Quase tudo: ilustração, cena, foto, edição de foto | `gemini` (Nano Banana) | padrão |
| Detalhe fino, texto longo correto, 2K ou 4K | `gemini --qualidade alta` (Nano Banana Pro) | mais caro e mais lento |
| Instruções muito longas, texto exato na imagem | `openai` (gpt-image) | `--provedor openai` |
| Cartaz ou letreiro com tipografia forte | Ideogram via `fal` | `--provedor fal --modelo fal-ai/ideogram/v3` |
| Logo, ícone ou ilustração plana em **SVG** | Recraft via `fal` | `--provedor fal --modelo fal-ai/recraft/v3/text-to-image --param style=vector_illustration` |
| Fotorrealismo, muitas variações baratas | FLUX via `fal` ou `replicate` | `--provedor fal` (padrão: FLUX schnell) |
| LoRA, ControlNet, estilo treinado, controle total | `comfyui` | veja `references/comfyui.md` |

Os nomes de modelo mudam com frequência. Se um modelo der erro 404, rode `--listar-modelos gemini` ou `--listar-modelos openai` e escolha o atual. Para fal e Replicate, consulte o catálogo do site. Detalhes, chaves e preços de cada provedor estão em `references/provedores.md`.

## 0. Primeira vez: a chave

Cada provedor precisa de uma chave: `GEMINI_API_KEY`, `OPENAI_API_KEY`, `FAL_KEY` ou `REPLICATE_API_TOKEN`. O script procura a chave no ambiente, num `.env` da pasta atual e em `~/.config/gerar-imagem/.env`.

- **Nunca escreva, leia em voz alta, copie nem mostre uma chave.** Se faltar a chave, explique onde ela se cria (por exemplo, a do Gemini é grátis para começar em aistudio.google.com) e peça para a pessoa colar a chave ela mesma no arquivo `~/.config/gerar-imagem/.env`, numa linha `GEMINI_API_KEY=...`. Não peça para ela colar a chave no chat.
- Gerar imagem custa dinheiro na maioria dos provedores. Antes de gerar muitas (com `-n` alto ou em lote), diga quantas são e o custo aproximado.

## 1. Escrever o prompt

Um bom prompt descreve a cena como uma frase, não como uma lista de palavras-chave. Ele diz, nesta ordem:

1. **Assunto e ação**: quem ou o quê, fazendo o quê.
2. **Ambiente**: lugar, época, clima.
3. **Composição**: plano (close, meio corpo, geral), ângulo e onde fica o espaço vazio. Se vai entrar título por cima, deixe o espaço livre.
4. **Luz e cor**: hora do dia, paleta (use as cores do `ESTILO.md` se houver).
5. **Estilo**: foto com lente de 35 mm, aquarela, gravura, 3D, ilustração plana…
6. **Texto na imagem**, se houver, **entre aspas e curto**, ex.: `o letreiro diz "PADARIA"`.
7. **O que evitar**, dito pelo positivo: "fundo limpo e liso" funciona melhor que "sem bagunça".

Escrever em inglês costuma dar um resultado um pouco melhor nos modelos abertos (FLUX, ComfyUI). Gemini e OpenAI entendem bem o português. O texto que deve aparecer na imagem fica no idioma final.

## 2. Gerar

```bash
python3 <skill>/scripts/gerar.py "PROMPT" --proporcao 16:9 [--provedor …] [--modelo …] [-n 3] [--pasta imagens] [--nome capa]
```

| Opção | Para quê |
| --- | --- |
| `--proporcao` | `1:1`, `16:9` (vídeo, slide), `9:16` (story, short), `4:3`, `3:4`, `3:2`… |
| `--ref img.png` (repetível) | editar uma foto ou manter um rosto, personagem ou produto. No Gemini e no OpenAI, a edição é direta |
| `-n 3` | três variações para a pessoa escolher |
| `--qualidade rapida/normal/alta` | troca de modelo ou de qualidade conforme o provedor |
| `--param chave=valor` | qualquer parâmetro do provedor. `@arquivo.png` vira imagem embutida |
| `--prompt-arquivo p.txt` | para prompts longos |

O script salva `imagens/<data>-<nome>.png` (ou `.jpg`, `.webp`, `.svg`) e, ao lado, um `.json` com o prompt, o provedor, o modelo e os parâmetros. Com esse JSON, dá para refazer ou variar depois.

**Para editar**, passe a imagem em `--ref` e descreva **só a mudança** e o que deve continuar igual. Exemplo: `"troque o fundo por uma biblioteca; mantenha o rosto, a roupa e a luz"`. Para manter um **personagem recorrente**, sempre passe a mesma imagem de referência e repita a descrição física dele.

## 3. Conferir e entregar

1. **Abra cada imagem (Read) antes de mostrar.** Confira mãos, rostos, texto escrito, bandeiras, logotipos e o número de objetos pedido. Esses são os erros mais comuns dos geradores.
2. Se errou, ajuste o prompt e gere de novo, dizendo à pessoa o que mudou. Duas ou três tentativas costumam bastar. Se continuar errando, troque de provedor (veja a tabela).
3. Para acabamento, use a skill `imagemagick`: recortar no tamanho exato, converter, comprimir, pôr título ou montar uma grade com as variações para a pessoa escolher.
4. Diga onde ficaram os arquivos. Se for usar comercialmente, lembre que cada provedor tem termos próprios, e que não se deve gerar a imagem de uma pessoa real nem marcas de terceiros como se fossem autênticas.

## Problemas comuns

| Mensagem | O que fazer |
| --- | --- |
| `falta a chave …` | Seção 0 |
| `HTTP 404` / modelo não encontrado | `--listar-modelos <provedor>` e `--modelo` com o nome atual |
| `HTTP 429` / quota | Espere ou use outro provedor. No Gemini grátis, o limite por minuto é baixo |
| `o Gemini não devolveu imagem (SAFETY…)` | O filtro de segurança bloqueou. Reescreva sem o termo sensível e explique isso à pessoa |
| Texto na imagem saiu errado | Texto mais curto e entre aspas. Use `--qualidade alta`, `openai` ou Ideogram |
| `sem conexão com 127.0.0.1:8188` | O ComfyUI não está rodando. Veja `references/comfyui.md` |
