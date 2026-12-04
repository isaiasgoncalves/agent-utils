# Provedores

Os preços e modelos abaixo são de referência e mudam com frequência. Antes de gerar em quantidade, confira a página de preços do provedor.

## Gemini (Nano Banana)

- **Chave:** `GEMINI_API_KEY`, criada em aistudio.google.com. Tem uso grátis com limite por minuto e por dia. Acima disso, cobra por imagem: centavos de dólar no Flash, mais no Pro.
- **Modelos:** `gemini-2.5-flash-image` (Nano Banana, o padrão) e `gemini-3-pro-image-preview` (Nano Banana Pro, com `--qualidade alta`). Se o nome mudar, veja `--listar-modelos gemini`.
- **Proporções:** 1:1, 2:3, 3:2, 3:4, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9.
- **Tamanho:** no Pro, `--param imageSize=4K` (aceita 1K, 2K ou 4K).
- **Referências:** várias imagens com `--ref` (pessoa + roupa + cenário, por exemplo). É o melhor provedor para editar e para manter um personagem igual.
- **Marca d'água:** as imagens saem com SynthID, uma marca invisível que identifica a imagem como gerada por IA.

## OpenAI (gpt-image)

- **Chave:** `OPENAI_API_KEY`, criada em platform.openai.com. É paga desde a primeira imagem, e a organização pode precisar de verificação para usar modelos de imagem.
- **Modelo padrão:** `gpt-image-1`. Para ver os modelos atuais, use `--listar-modelos openai`.
- **Tamanhos:** 1024×1024, 1536×1024 e 1024×1536. O script escolhe pela proporção.
- **Qualidade:** `--qualidade rapida/normal/alta` vira `low/medium/high`, e o preço muda bastante entre elas.
- **Fundo transparente:** `--param background=transparent --param output_format=png`.
- **Edição:** com `--ref`, o script usa `/images/edits`.

## fal.ai (agregador)

- **Chave:** `FAL_KEY`, criada em fal.ai/dashboard/keys. É pré-paga, e cada modelo tem o próprio preço.
- **Modelo:** é o caminho do modelo no site, por exemplo:
  - `fal-ai/flux/schnell`: o padrão. Barato e rápido; com `--param num_inference_steps=4`, sai em cerca de 1 s.
  - `fal-ai/flux-pro/v1.1-ultra`: FLUX de alta qualidade.
  - `fal-ai/ideogram/v3`: tipografia e cartazes.
  - `fal-ai/recraft/v3/text-to-image`: ilustração plana; com `--param style=vector_illustration`, devolve SVG.
  - Modelos de edição costumam ter `/edit` no nome e recebem a imagem de `--ref` como `image_url`.
- **Parâmetros:** cada modelo tem os seus, e a página dele no fal mostra quais são. Passe-os com `--param`. O script envia `image_size` aos modelos FLUX e `aspect_ratio` aos demais.

## Replicate (agregador)

- **Chave:** `REPLICATE_API_TOKEN`, criada em replicate.com/account/api-tokens. Cobra por segundo de GPU ou por imagem.
- **Modelo:** `dono/nome`, por exemplo `black-forest-labs/flux-schnell` (o padrão), `ideogram-ai/ideogram-v3-turbo` ou `recraft-ai/recraft-v3-svg`. Também aceita `dono/nome:versão`.
- **Entrada:** o script envia `prompt`, `aspect_ratio` e `num_outputs`. Com `--ref`, manda também `image_input`. Se o modelo usar outro nome para a imagem, passe `--param image=@ref.png`.

## Midjourney

Não tem API oficial, então não dá para automatizar por aqui.
