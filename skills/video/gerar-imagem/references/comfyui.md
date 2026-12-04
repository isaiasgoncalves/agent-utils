# ComfyUI

O ComfyUI roda modelos abertos (FLUX, SDXL, SD 3.5, Qwen-Image…) num editor de nós, com controle total da geração:

- **LoRA**: um estilo ou rosto treinado;
- **ControlNet**: a imagem segue uma pose, um esboço ou um mapa de profundidade;
- **inpainting**: refaz só uma parte da imagem;
- **seed fixa**: gerar de novo dá a mesma imagem;
- **lotes** grandes.

É grátis e as imagens ficam no seu computador.

**Quando vale a pena:** quando o estilo precisa ser sempre idêntico (uma LoRA treinada), quando a pose ou a composição são exatas (ControlNet), quando há centenas de imagens, ou quando a imagem não pode sair do computador.
**Quando não vale:** para pedidos avulsos. O Nano Banana resolve em segundos, sem nada para instalar.

## O que precisa

- **GPU NVIDIA com 8 a 12 GB de VRAM** (FLUX quantizado ou SDXL) ou **Mac com chip M e 16 GB ou mais**. Só com CPU, cada imagem leva muitos minutos, o que não é prático.
- Sem GPU, use uma remota: ComfyUI numa máquina alugada (RunPod, Vast.ai) ou um serviço de ComfyUI na nuvem. O script fala com qualquer endereço por `--comfy-url` ou `COMFYUI_URL`. Se a pessoa usar uma URL pública, avise que ela precisa de autenticação ou de um túnel, para estranhos não usarem a GPU dela.

## Instalar (com a permissão da pessoa)

- **Mais fácil:** o ComfyUI Desktop, em comfy.org/download (Windows e Mac).
- **Manual (Linux):**
  ```bash
  git clone https://github.com/comfyanonymous/ComfyUI && cd ComfyUI
  uv venv && uv pip install -r requirements.txt   # mais a versão do PyTorch para a GPU, conforme o README
  uv run python main.py                            # abre em http://127.0.0.1:8188
  ```
- Os modelos ficam em `ComfyUI/models/checkpoints/` (ou em `unet/` e `clip/` no caso do FLUX). Baixe-os da página oficial de cada modelo e respeite a licença: alguns não permitem uso comercial.

## Usar pelo script

1. Monte e teste o fluxo no ComfyUI.
2. Exporte o fluxo em **formato API**: menu Workflow → **Export (API)**. O formato normal da interface não serve.
3. No JSON exportado, troque os valores fixos por marcadores:

| Marcador | Preenchido com |
| --- | --- |
| `{{prompt}}` | o prompt |
| `{{negativo}}` | `--param negativo="…"`, ou um negativo padrão |
| `{{seed}}` | `--seed`, ou um valor aleatório (`+1` por variação) |
| `{{largura}}`, `{{altura}}` | calculados pela `--proporcao`, com o lado maior de 1024 (mude com `--param lado=1536`) |
| `{{passos}}`, `{{cfg}}` | 25 e 7.0, ou o valor de `--param` |
| qualquer outro, ex. `{{checkpoint}}`, `{{lora}}` | `--param nome=valor` |

4. Rode:
   ```bash
   python3 <skill>/scripts/gerar.py "PROMPT" --provedor comfyui --workflow meu_fluxo.json \
     --param checkpoint=sd_xl_base_1.0.safetensors --proporcao 16:9 --seed 42
   ```

`assets/comfyui-basico.json` é o fluxo padrão de texto para imagem (checkpoint → KSampler → salvar), já com marcadores. Serve para SDXL e SD 1.5. Para FLUX, exporte o fluxo-modelo de FLUX do próprio ComfyUI e marque os campos do mesmo jeito.

Para ver os checkpoints instalados: `curl -s http://127.0.0.1:8188/object_info/CheckpointLoaderSimple`.
