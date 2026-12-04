---
name: "writing-for-agents"
description: "Revisa e escreve documentos que agentes leem: skills, prompts de sistema, CLAUDE.md, manuais editoriais, specs. Use ao criar ou editar skill ou prompt, ou quando um doc de agente estiver longo, repetitivo ou instável."
---

Referência para escrever qualquer documento que um agente consome. O formato muda, a escrita não: as mesmas alavancas tornam cada um previsível, porque o agente segue o mesmo *processo* a cada execução (não necessariamente chega ao mesmo texto).

Você escreve para um leitor que já leu tudo. Explicar o que o modelo já sabe é desperdício; a precisão é o trabalho. **A correção padrão é apagar, não explicar.**

## As duas cargas

Todo documento ou ponteiro gasta um de dois orçamentos:

- **Carga de contexto**: custo, na janela do agente, do que fica sempre carregado (uma linha de CLAUDE.md, a descrição de uma skill). Gasta atenção a cada turno, dispare ou não.
- **Carga cognitiva**: custo para o humano de lembrar quais documentos existem e quando usar cada um. O humano é o índice. Não tente zerar: é o preço de ele decidir. Gaste onde o julgamento humano importa.

Material alcançado só por ponteiro escapa da carga de contexto ao preço da linha do ponteiro. Material sem ponteiro depende só da carga cognitiva.

## Ponteiros de contexto

Um **ponteiro** é a referência mantida no contexto que nomeia material fora dele e codifica a condição de alcançá-lo. A `description` de uma skill é um ponteiro; uma linha do CLAUDE.md que cita um arquivo é o mesmo objeto. **A redação do ponteiro, não o destino, decide quando e com que confiabilidade o agente chega ao material.** Material indispensável atrás de ponteiro fraco é um bug de variância: afie a redação primeiro; só embuta o material se isso falhar.

- Ponha a **palavra-guia** no começo.
- **Um gatilho por ramo.** Sinônimos que renomeiam o mesmo ramo são um ramo escrito duas vezes: colapse.
- Corte a identidade que o corpo já carrega.
- Ponteiro sempre carregado merece poda ainda mais dura que o corpo.

## Hierarquia de informação

Um documento tem **passos** (ações em ordem) e **referência** (definições, regras, fatos consultados sob demanda). A decisão central é onde cada trecho fica na escada:

1. **Passo no arquivo**: o que o agente faz, em ordem.
2. **Referência no arquivo**: consultada sob demanda; pode ser um conjunto plano de regras sem problema.
3. **Referência separada**: em outro arquivo, alcançada por ponteiro, carregada só quando o ponteiro dispara.

**Divulgação progressiva** é descer material na escada para o topo continuar legível. Teste de ramo: embuta o que todo ramo precisa; empurre para trás de um ponteiro o que só alguns ramos usam. Referência que deveria estar separada, misturada a passos, enterra os passos e transforma a atenção a eles em cara ou coroa.

**Co-localização**: mantenha a definição, as regras e as ressalvas de um conceito sob o mesmo título, não espalhadas.

**Sprawl** (documento simplesmente longo demais, mesmo com cada linha viva e única) dilui a atenção. A cura é a escada: separar por ramo ou sequência para cada caminho carregar só o necessário.

## Passos e critério de conclusão

Todo passo termina num **critério de conclusão**. Duas propriedades:

- **Clareza**: o agente distingue pronto de não pronto? Limite vago ("entendimento alcançado") convida **conclusão prematura**. Defenda nesta ordem: afie o critério; só se for irredutivelmente vago *e* você observar a pressa, esconda os passos seguintes dividindo a sequência (só funciona numa fronteira real de contexto, como subagente).
- **Exigência**: o quanto pede. "Toda matéria selecionada com fonte conferida" força mais trabalho que "produza uma lista". Os melhores critérios são verificáveis e exaustivos.

## Palavras-guia

Uma **palavra-guia** é um conceito compacto que já vive no pré-treino do modelo e com o qual o agente pensa ao executar ("tight", "red", "fronteira"). Repita como símbolo, nunca como frase. No corpo, guia a execução; no ponteiro, dispara a invocação. Procure trechos que repetem uma tríade ou gastam uma frase para apontar uma ideia: cada um pede para virar uma palavra só.

**Negação é o modo de falha vizinho:** instruir por proibição traz o comportamento proibido para o contexto e o torna *mais* disponível. Descreva o comportamento desejado.

## Poda

- **Fonte única de verdade**: cada significado em um só lugar. Duplicação custa manutenção e tokens e infla a importância do trecho.
- O **ambiente** também é fonte de verdade (scripts, configs, estrutura de pastas). Documento que o repete é um cache: só vale se a consulta for cara.
- **Relevância**: cada linha ainda pesa no que o documento faz? Linha perde relevância por nunca pesar na tarefa ou por ficar velha. **Sedimento** é o que sobrou de versões anteriores.
- **Teste do no-op**, frase por frase: o modelo já obedece a isso por padrão? Apague a linha e pergunte se o comportamento mudaria. Frase que falha, apague a frase inteira, não aparos de palavras. Desacordo sobre uma frase se resolve *rodando* o documento, não discutindo.

## Como revisar um documento existente

1. Diga o que o documento deve fazer o agente fazer e quais são os ramos.
2. Procure, nesta ordem: **no-ops**, **duplicação**, **sedimento**, **negações**, **ponteiros fracos ou com sinônimos**, **critérios de conclusão vagos**, **referência misturada aos passos**.
3. Proponha cortes e mudanças como lista. Para cada item, nomeie o modo de falha antes da correção.
4. Não corte funcionalidade: o teste é de comportamento, não de estilo. Na dúvida, rode o documento e compare.
5. Pronto quando não restar duplicação, sedimento nem no-op que você consiga apontar.

## Quando o documento é uma skill

- A `description` é o ponteiro de topo e fica sempre carregada: custo permanente em troca de descoberta. Escreva-a para o modelo, com os gatilhos de cada ramo e o que *não* é caso de uso.
- Para criar, rodar testes e medir uma skill, use `skill-creator`. Para decidir se o texto está enxuto e confiável, use esta.
- Nesta conta, o campo de invocação só pelo usuário (`disable-model-invocation`) do Claude Code pode não se aplicar. A descrição é o único controle de quando a skill dispara; mantenha-a específica para não disparar à toa.
- Skill criada a partir de uma execução única costuma ficar específica demais. Guarde a execução como evidência e generalize de propósito para a *classe* de tarefa.

---
Adaptado de `writing-for-agents`, de mattpocock/skills (licença MIT, © 2026 Matt Pocock).