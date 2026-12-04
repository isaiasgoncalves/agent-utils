# agent-utils
Utilitários para agentes de IA

## Skills

Organizadas por área em `skills/<área>/<skill>`. Para instalar uma skill no Claude Code, copie a pasta dela (a que tem o `SKILL.md`) para `~/.claude/skills/`.

### Vídeo e imagem — edição e criação

| Skill | Para quê |
|---|---|
| [edicao-de-video](skills/video/edicao-de-video) | Edita um vídeo gravado de ponta a ponta: prepara o computador na primeira vez, transcreve com Whisper, planeja cortes e elementos para aprovação, sincroniza com a música (librosa), corta, mixa e monta com HyperFrames |
| [produtor-de-video](skills/video/produtor-de-video) | Vídeo narrado de qualquer tema: sabatina, roteiro, voz, fotos, ilustrações, mapas, montagem e revisão crítica |
| [manim-explainer-video](skills/video/manim-explainer-video) | Vídeo didático estilo 3Blue1Brown com Manim e narração |
| [yt-dlp](skills/video/yt-dlp) | Baixa vídeo, trecho, áudio, legendas, capítulos e miniatura de links (YouTube e outros), com preparo do runtime JS que o YouTube exige |
| [imagemagick](skills/video/imagemagick) | Miniatura de YouTube pronta e receitas de imagem: redimensionar, converter, comprimir, texto, grade, GIF e lotes |
| [gerar-imagem](skills/video/gerar-imagem) | Gera e edita imagens por IA: Nano Banana (Gemini) por padrão, ou OpenAI, FLUX, Ideogram, Recraft (SVG) via fal/Replicate e ComfyUI próprio |

### Engenharia de software

| Skill | Para quê |
|---|---|
| [tech-lead](skills/engenharia-de-software/tech-lead) | Revisão de código, arquitetura e design OO |
| [product-owner](skills/engenharia-de-software/product-owner) | Visão, requisitos, testes de uso e backlog de um produto |
| [ui-ux-designer](skills/engenharia-de-software/ui-ux-designer) | Crítica e redesign de interfaces |

### Aprendizado

| Skill | Para quê |
|---|---|
| [mestre](skills/aprendizado/mestre) | Aula completa até um objetivo, com repositório `conhecimento/` em Obsidian |
| [obsidian-course-builder](skills/aprendizado/obsidian-course-builder) | Curso de vários meses montado como vault do Obsidian |
| [pdf-aula-para-vault](skills/aprendizado/pdf-aula-para-vault) | PDFs de aula convertidos em markdown fiel no vault |
