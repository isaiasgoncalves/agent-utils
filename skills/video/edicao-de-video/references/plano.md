# Como montar o plano de edição

O plano é uma proposta para a pessoa decidir. Nada sai do papel antes de ela aprovar.

## Cortes

Cada corte tem `inicio` e `fim` em segundos do vídeo **original** e um `tipo`:

- `pausa`: vem do `pausas.py`. Mantenha as pausas que fazem sentido, como um respiro depois de uma pergunta ou antes de mostrar a tela, e diga por quê.
- `repeticao`: a mesma ideia dita duas vezes. Corte a pior versão, em geral a primeira.
- `retomada`: frase começada, abandonada e recomeçada ("para o… para usar o pacote"). Corte do início da tentativa abandonada até o início da frase boa.
- `vicio`: "éé", "tipo", "né" longos, só quando o corte não muda o sentido.

Para achar tempos exatos, use as `palavras` do JSON da transcrição. O corte começa no `fim` da última palavra mantida + ~0,1 s e termina no `inicio` da primeira palavra mantida − ~0,1 s. Nunca corte no meio de uma palavra. Se dois cortes se encostarem, junte-os em um só (o `cortar.py` também junta).

## Elementos visuais

Cada elemento tem `id`, `tipo`, `inicio`, `fim` (tempos do original), `descricao` e `conteudo`:

- `letreiro`: nome e tema no começo de cada parte, ou um termo-chave.
- `lista`: quando a fala enumera itens. `conteudo` traz os itens.
- `grafico`: diagrama ou gráfico que ajuda a entender. Diga qual e de onde vem.
- `zoom`: em código, terminal ou detalhe da tela. `conteudo` diz o alvo (ex.: "linhas 7–13 de main.py").

Siga o `ESTILO.md` (tempo na tela, frequência, cores). Não ponha elementos dentro de trechos cortados e prefira poucos elementos bem colocados.

## Sincronizar com a música

Use os dados da análise (`trabalho/<musica>.musica.json`).

- **Qual trecho toca:** escolha `inicio_na_musica` no começo de uma seção, de preferência num tempo forte. Para fala contínua, prefira seções de energia baixa ou média. Uma seção forte pode entrar na abertura ou no encerramento sem fala.
- **Onde entram os elementos:** letreiros e listas entram melhor num tempo forte. Zooms e destaques de impacto, num `acento`. O `cortar.py` puxa cada início para a batida mais próxima dentro de ±0,35 s (±0,5 s para tempo forte). Por isso, no plano basta pôr o elemento no ponto certo da fala.
- **Ritmo:** com a música, um elemento costuma durar 4 ou 8 batidas (`segundos_por_batida × 4`).
- **Fala manda:** nunca mova um corte de fala para cair na batida. Os cortes seguem a fala; só os elementos visuais seguem a música.
- A música toca sobre o vídeo **cortado**. Por isso, `inicio_no_video` está nos tempos do vídeo final (em geral 0).

## Formato de `trabalho/plano.json`

```json
{
  "video": "bruto/<arquivo>",
  "transcricao": "trabalho/<nome>.transcricao.json",
  "estilo": "estilo/ESTILO.md",
  "assunto": "uma frase sobre o que o vídeo explica",
  "status": "aguardando_aprovacao",
  "duracao_original": 183.0,
  "duracao_estimada": 161.4,
  "cortes": [
    {"id": "c1", "tipo": "pausa", "inicio": 0.0, "fim": 1.93, "motivo": "silêncio antes de começar", "trecho": ""}
  ],
  "elementos": [
    {"id": "e1", "tipo": "letreiro", "inicio": 2.1, "fim": 6.1, "descricao": "nome e tema", "conteudo": "Ana · Introdução"}
  ],
  "musica": {
    "arquivo": "musica/trilha.mp3",
    "analise": "trabalho/trilha.musica.json",
    "inicio_na_musica": 12.4,
    "inicio_no_video": 0.0,
    "volume": 0.12,
    "abaixar_na_fala": true,
    "fade_saida": 3.0,
    "alinhar_elementos": true
  },
  "observacoes": ["palavras possivelmente mal transcritas, dúvidas, trechos para regravar"]
}
```

- `duracao_estimada` é `duracao_original` menos a soma dos cortes.
- Sem música, omita o bloco `musica`.
- Se já existir um `plano.json` de outro vídeo, salve como `trabalho/<nome>.plano.json` e avise.

## Como mostrar para aprovação

1. Uma linha: assunto e duração original → estimada.
2. Tabela de cortes: `id · tipo · mm:ss.s–mm:ss.s · motivo · trecho cortado`.
3. Tabela de elementos: `id · tipo · mm:ss.s–mm:ss.s · descrição · conteúdo`.
4. Música, se houver: arquivo, BPM, trecho usado, volume, se abaixa na fala.
5. Observações.
6. A pergunta: aprova tudo, ou quais `id` mudar ou remover?
