# Instalação, por sistema

O `preparar.py` mostra o comando certo para cada item que falta. Este arquivo cobre o que vem antes dele (quando nem o Python existe) e os problemas comuns.

Instale nesta ordem, pedindo permissão antes de cada item:

| # | Item | Para quê |
| - | --- | --- |
| 1 | gerenciador (winget ou Homebrew) | instalar os outros |
| 2 | Python 3 | rodar os scripts da skill |
| 3 | FFmpeg | ler o áudio, cortar e mixar |
| 4 | Node.js LTS | rodar o HyperFrames |
| 5 | uv | instalar o Whisper e o librosa isolados |
| 6 | Whisper (`whisper-ctranslate2`) | transcrever a fala |
| 7 | skill HyperFrames | letreiros, listas, zooms e render final |
| 8 | librosa (opcional) | escutar a música e sincronizar |

## Windows (winget)

```powershell
winget install --id Python.Python.3.12 -e
winget install --id Gyan.FFmpeg -e
winget install --id OpenJS.NodeJS.LTS -e
winget install --id astral-sh.uv -e
uv tool install --python 3.12 whisper-ctranslate2
npx -y skills add heygen-com/hyperframes
```

- Se `winget` não existir, peça para a pessoa instalar ou atualizar o app **Instalador de Aplicativo** na Microsoft Store.
- Depois de cada `winget install`, abra um terminal novo antes de checar. O PATH só é atualizado nos terminais novos.
- No Windows, o Python costuma se chamar `python` ou `py`, não `python3`. Use o que responder a `--version`.

## Mac (Homebrew)

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
brew install python ffmpeg node uv
uv tool install --python 3.12 whisper-ctranslate2
npx -y skills add heygen-com/hyperframes
```

O instalador do Homebrew pede a senha do Mac e mostra no fim dois comandos para pôr o `brew` no PATH. A pessoa precisa rodar os dois. Como pede senha, peça para a própria pessoa rodar o instalador no Terminal.

## Linux

```bash
sudo apt install -y python3 ffmpeg nodejs npm       # Debian/Ubuntu (dnf ou pacman em outras)
curl -LsSf https://astral.sh/uv/install.sh | sh
uv tool install --python 3.12 whisper-ctranslate2
npx -y skills add heygen-com/hyperframes
```

- O `sudo` pede senha, então a pessoa roda esses comandos no terminal.
- Se o `nodejs` da distribuição for anterior à versão 18, instale pelo Homebrew no Linux (`brew install node`) ou pelo site nodejs.org.

## Librosa (opcional)

```bash
python3 <skill>/scripts/preparar.py --musica
```

Não precisa de `pip install`. O `uv run --with librosa` baixa o librosa num ambiente isolado na primeira vez (cerca de 150 MB) e reaproveita esse ambiente depois. O Python do sistema não é alterado.

## Problemas comuns

- **`whisper-ctranslate2: command not found` logo depois de instalar**: rode `uv tool update-shell` e abra um terminal novo.
- **Aviso sobre `HF_TOKEN` no primeiro uso do Whisper**: pode ignorar. É só o download do modelo pelo Hugging Face.
- **Primeira transcrição muito lenta**: o modelo `medium` (cerca de 1,5 GB) está sendo baixado. Isso só acontece uma vez.
- **FFmpeg antigo (anterior à versão 7) no Linux**: o `cortar.py` se adapta sozinho. Se der erro de filtro, atualize o FFmpeg.
- **`npx skills add` pergunta onde instalar**: escolha o Claude Code e o escopo do usuário (global).
