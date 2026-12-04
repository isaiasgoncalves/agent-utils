# Motor Manim e motor misto

## Manim puro
Para temas de matemática, física, algoritmos, mecanismos que se constroem
passo a passo. A skill `manim-explainer-video` já tem o pipeline completo
(cenas Manim, narração trocável com tempo por palavra, `self.go("frase")`,
pós-produção). Use-a assim:
1. Faça a sabatina **desta** skill e escreva o briefing.
2. Carregue a skill `manim-explainer-video` e pule a entrevista dela: entregue
   o briefing e a config (`tts`, voz, estilo de leitura); a paleta e a fonte
   vêm do estilo escolhido (`estilo.json → paleta`, `fontes`).
3. As duas regras fixas continuam: nada de desenho tosco nem emoji (formas do
   Manim são diagramas, não ilustração de objeto: para mostrar uma pessoa ou
   lugar, use foto/ilustração com `ImageMobject`) e revisão crítica final com
   `revisar.py` (aponte para o MP4 dela; sem `index.html`, ele faz só a folha geral
   e as medidas de áudio).

## Misto (Manim dentro do HyperFrames)
Quando um documentário precisa de uma ou duas explicações animadas (um
gráfico que se deforma, uma conta, um mecanismo):
1. Narre a cena normalmente com `narrar.py` (é a mesma narração do vídeo).
2. Renderize a animação no Manim na duração da fala daquela cena, usando o
   `.words.json` para os tempos (`manim-explainer-video` explica `self.go`),
   fundo transparente ou da cor do estilo, 1920×1080, 30 fps, sem áudio.
3. Copie para `assets/manim/<cena>.mp4` e, na cena do HyperFrames:
   ```python
   def c09(s):
       s.video("anim", "manim/c09.mp4", s.lead)        # mudo; a voz já vem do build
       s.data("d", "Como a dívida cresce", .4)
   ```
4. `check` + `snapshot` para conferir que o clipe aparece e termina junto da fala.
