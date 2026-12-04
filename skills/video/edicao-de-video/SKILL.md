---
name: edicao-de-video
description: Coordena a edição de vídeos (YouTube, aulas, apresentações) de ponta a ponta, em português - prepara o computador na primeira vez (FFmpeg, Node.js, Python, Whisper, HyperFrames, librosa, pedindo permissão a cada instalação), transcreve a fala localmente, monta um plano de cortes e elementos visuais para aprovação, escuta a trilha sonora para sincronizar letreiros e zooms com as batidas, corta, mixa e entrega o vídeo final. Use sempre que a pessoa quiser editar, cortar, "limpar", legendar, transcrever, pôr música ou montar um vídeo gravado, perguntar o que dá para melhorar num vídeo, ou pedir para configurar o computador para editar vídeos - mesmo que não fale em "skill" nem cite ferramentas.
---

# Edição de vídeo, do zero ao final

Esta skill conduz a pessoa por seis etapas. Muitas vezes é alguém que nunca editou com o Claude e não tem nada instalado. Fale em linguagem simples e diga em uma frase o que vai fazer antes de cada etapa. Se a pessoa já estiver no meio do processo, comece pela etapa em que ela parou: a etapa 0 mostra isso.

```
0 Preparar → 1 Transcrever → 2 Escutar a música (opcional) → 3 Planejar → [APROVAÇÃO] → 4 Cortar e mixar → 5 Montar e entregar
```

Os scripts ficam em `scripts/`, ao lado deste arquivo. Nos comandos abaixo, `<skill>` é a pasta desta skill. A pasta do projeto é `~/Videos/edicao` (ou a que estiver em `EDICAO_DIR`, ou a que for passada com `--pasta`):

| Pasta | O que guarda |
| --- | --- |
| `bruto/` | vídeos originais, que nunca são alterados |
| `estilo/ESTILO.md` | gosto da pessoa: cortes, letreiros, cores, música |
| `musica/` | trilhas sonoras (opcional) |
| `trabalho/` | transcrições, análises, plano e versões intermediárias |
| `final/` | vídeo pronto |

Duas regras valem em todas as etapas:

- **Nada é instalado sem um "sim".** Antes de cada instalação, diga o que vai instalar, para que serve e o comando. Depois, espere a resposta. Uma permissão vale só para aquele item.
- **Nada é cortado nem renderizado antes de a pessoa aprovar o plano** nesta conversa. Um corte errado estraga a gravação e custa tempo para refazer.

## 0. Preparar o computador

1. Confira o Python primeiro, porque os scripts dependem dele: `python3 --version` (no Windows, `python --version` ou `py --version`). Se faltar, siga o roteiro de `references/instalacao.md`.
2. Rode a checagem:
   ```bash
   python3 <skill>/scripts/preparar.py
   ```
   A checagem mostra ✓ ou ✗ para o gerenciador de pacotes, Python, FFmpeg, Node.js, uv, Whisper, a skill HyperFrames e as pastas. Para cada ✗, ela também mostra o comando de instalação certo para o sistema (winget, Homebrew, apt, dnf ou pacman). Com `--json`, a saída fica fácil de ler por script.
3. Instale os itens com ✗ **na ordem em que aparecem**, um de cada vez e com permissão para cada um. Depois de cada instalação, rode a checagem de novo. No Windows, um programa recém-instalado pode só aparecer num terminal novo. No Linux, `sudo` pede a senha da pessoa: peça que ela mesma rode o comando no terminal. Para problemas, consulte `references/instalacao.md`.
4. Se faltarem pastas: `python3 <skill>/scripts/preparar.py --criar-pastas`. Esse comando também cria um `ESTILO.md` padrão. Diga à pessoa que ela pode editar esse arquivo.
5. Na primeira vez, teste o Whisper: `python3 <skill>/scripts/preparar.py --testar`. O teste baixa o modelo `tiny`, de cerca de 75 MB.
6. Só se a pessoa quiser música: `python3 <skill>/scripts/preparar.py --musica`. Esse comando baixa o librosa (cerca de 150 MB) num ambiente isolado do uv.
7. Se `bruto/` estiver vazio, peça para a pessoa colocar o vídeo lá ou dizer onde ele está.

Na primeira vez, termine esta etapa com um resumo em linguagem simples: o que foi instalado, para que serve cada coisa e onde ficam as pastas.

## 1. Transcrever

```bash
python3 <skill>/scripts/transcrever.py [vídeo] [--modelo medium] [--contexto "termos do assunto"]
```

- Sem argumentos, o script transcreve todos os vídeos de `bruto/`. Se a pessoa quer só um vídeo, passe o nome dele.
- Avise quanto tempo vai levar. Na CPU, o modelo `medium` leva de 0,6 a 1× a duração do vídeo. Na primeira vez, ele também baixa cerca de 1,5 GB. Se for passar de 2 minutos, rode em segundo plano. Com pressa ou pouca memória (menos de 3 GB livres), use `--modelo small`.
- Com `--contexto`, passe nomes próprios e termos técnicos do assunto. Isso ajuda o Whisper a acertar a grafia.
- O script grava `trabalho/<nome>.transcricao.md`, para a pessoa ler, e `trabalho/<nome>.transcricao.json`, com frases, palavras e tempos em segundos do vídeo original. Não edite o JSON à mão.
- Depois, mostre a duração, o número de frases e as 3 maiores pausas. Aponte também palavras que parecem mal transcritas, sem corrigir o arquivo.

## 2. Escutar a música (opcional)

Faça esta etapa se a pessoa quiser trilha sonora ou se houver arquivo em `musica/`. Se ela quiser música e não tiver nenhuma, lembre que a trilha precisa ser livre de direitos autorais, como a Biblioteca de Áudio do YouTube, para o vídeo não ser bloqueado. Para isso, a skill `media-use` do HyperFrames também ajuda.

```bash
uv run --python 3.12 --with librosa python <skill>/scripts/musica.py musica/<arquivo>
```

O librosa escuta a música e grava `trabalho/<arquivo>.musica.json` com estas informações:

- `bpm` e `batidas` (segundos): a pulsação da música;
- `tempos_fortes`: o primeiro tempo de cada compasso, os melhores pontos de entrada;
- `acentos`: ataques fortes, como um prato ou uma virada, bons para um zoom ou um letreiro de impacto;
- `secoes` com `energia`: partes calmas e fortes, úteis para escolher o trecho que toca sob a fala;
- `energia` por segundo.

Mostre o BPM e as seções em uma tabela curta. Depois, sugira de que ponto da música começar (`inicio_na_musica`). Para uma fala, em geral, convém uma seção de energia baixa ou média.

## 3. Planejar e pedir aprovação

Leia `references/plano.md` antes de começar. Ele traz as regras de corte, os tipos de elemento, como sincronizar com a música e o formato do `trabalho/plano.json`. Resumo:

1. Reúna o material: a transcrição, o `estilo/ESTILO.md` (se não existir, use `assets/ESTILO-modelo.md`), as pausas e a análise da música, se houver.
   ```bash
   python3 <skill>/scripts/pausas.py trabalho/<nome>.transcricao.json --limiar 0.8
   ```
2. Leia a transcrição inteira e entenda o assunto e a estrutura do vídeo.
3. Decida os cortes (`pausa`, `repeticao`, `retomada`, `vicio`) e os elementos (`letreiro`, `lista`, `grafico`, `zoom`). Use tempos do vídeo **original**.
4. Se houver música, preencha o bloco `musica` e posicione os elementos importantes perto dos tempos fortes. O `cortar.py` faz o ajuste fino.
5. Salve `trabalho/plano.json` com `"status": "aguardando_aprovacao"`.
6. **Mostre o plano na conversa.** Inclua o assunto, a duração original e a estimada, uma tabela de cortes, uma tabela de elementos, o bloco da música (trecho, volume, se abaixa na fala) e as observações. Termine perguntando se a pessoa aprova tudo ou quais `id` quer mudar.
7. Se ela pedir mudanças, atualize o plano, mostre só o que mudou e pergunte de novo. Quando ela aprovar, mude `status` para `"aprovado"`.

## 4. Cortar e mixar

Esta etapa só roda depois da aprovação. O script recusa um plano com outro status.

```bash
python3 <skill>/scripts/cortar.py [trabalho/plano.json]
```

- Gera `trabalho/<nome>.cortado.mp4`, com emendas suaves de 10 ms no áudio para não estalar.
- Se o plano tiver `musica`, gera também `trabalho/<nome>.com-musica.mp4`. Nesse arquivo, a trilha fica no volume pedido e abaixa sozinha quando há fala (ducking), com fade no fim.
- Gera `trabalho/<nome>.montagem.json`, com os elementos já nos tempos do vídeo **cortado**. Com música, o início de cada elemento é puxado para a batida mais próxima, dando preferência ao tempo forte (`na_batida: true`). O arquivo também traz `batidas_no_video` para animações.
- Informe os elementos que caíram dentro de um corte e foram descartados.
- Para recalcular só os tempos, sem gerar vídeo, use `--so-mapa`.

Mostre o tamanho final (duração original → final). Se der, sugira que a pessoa assista ao vídeo cortado antes de seguir.

## 5. Montar e entregar

- **Sem elementos visuais:** copie o vídeo cortado (ou o que tem música) para `final/<nome>.mp4`. Está pronto.
- **Com elementos:** carregue a skill `hyperframes` e siga as regras dela. Use o vídeo de `montagem.json` (`video_com_musica`, se existir, senão `video_cortado`) como `<video data-has-audio="true">` de fundo. Monte cada elemento como um clipe com `data-start` igual a `inicio` e `data-duration` igual a `fim − inicio`, seguindo as cores, fontes e posições do `ESTILO.md`. Antes de criar algo à mão, procure blocos prontos na `hyperframes-registry` (letreiros, listas, zooms). Para animações no ritmo da música, use `batidas_no_video`. Valide com `check`, mostre um preview e renderize para `final/<nome>.mp4` só depois de a pessoa aprovar o preview.
- No fim, diga onde está o arquivo, a duração e o que foi feito, em três ou quatro linhas.

## Quando algo dá errado

- Um comando sumiu logo depois de ser instalado: abra um terminal novo (no Windows, também reinicie o app). No Linux e no Mac, confira se `~/.local/bin` está no PATH (`uv tool update-shell`).
- O Whisper está lento ou sem memória: use `--modelo small`.
- O librosa errou o BPM pela metade ou pelo dobro, o que é comum em músicas lentas: diga isso à pessoa e, no plano, use só os `tempos_fortes` ou os `acentos`.
- A música está alta demais sob a fala: baixe `volume`, normalmente entre 0,08 e 0,2, e rode `cortar.py` de novo.
- Mais detalhes por sistema estão em `references/instalacao.md`.
