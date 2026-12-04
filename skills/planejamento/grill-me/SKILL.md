---
name: "grill-me"
description: "Entrevista rigorosa, em rodadas, para afinar um plano, decisão ou ideia até fechar todas as ramificações. Use com 'me entreviste', 'grill me', 'teste meu raciocínio', ou para fechar escopo ou premissa antes de agir."
---

Entreviste o usuário até chegarem a um **entendimento compartilhado**. Mapeie o assunto como uma **árvore de decisão**: cada decisão se ramifica nas decisões que dependem dela.

## Rodadas e fronteira

Trabalhe a árvore em **rodadas**. A **fronteira** é o conjunto de decisões cujos pré-requisitos já estão resolvidos: as perguntas que você pode fazer *agora* sem adivinhar respostas que ainda não ouviu.

- Faça a fronteira inteira numa rodada só: numere cada pergunta e dê a sua resposta recomendada. Depois espere as respostas.
- Pergunta cuja resposta depende de outra ainda aberta na mesma rodada pertence a uma rodada *posterior*.
- A cada rodada, as respostas redesenham a árvore. Recalcule a fronteira e faça a próxima rodada.

Formato de cada pergunta:

```
❓ **P1** - **<título>**: <corpo; pode ter vários parágrafos e alternativas>

➡️ <sua resposta recomendada>

---
```

Redija a pergunta de modo que "sim" aceite a sua recomendação. Assim o usuário responde a rodada por número ("1 sim, 2 a segunda opção, 3 não, porque...").

## Fatos são seus, decisões são do usuário

- **Fatos**: o que arquivos, ferramentas, conectores ou a web podem responder é trabalho seu. Nunca pergunte o que você pode descobrir. Se houver subagente disponível, delegue a busca com contexto limpo; não trave a rodada esperando: só as perguntas que dependem do fato esperam.
- **Decisões**: o usuário decide e você espera. Responder as próprias perguntas quebra a skill.

## Ajustes para o nosso contexto

- **A recomendação é uma âncora.** Em premissa financeira, regulatória ou de investimento, diga em que a recomendação se apoia: dado com fonte, ou "julgamento meu, sem fonte". Nunca invente número para parecer firme.
- **Pergunta que só outra pessoa responde** (gestor, compliance, RH, área jurídica): marque como `[depende de <pessoa>]`, não force o usuário a chutar, e ao final ofereça a skill `to-questionnaire` para levar essas perguntas até quem sabe.
- **Pergunta "não grilável"** (como algo deve parecer ou funcionar, que só se decide vendo): pare de debater e proponha um protótipo, mockup ou amostra pequena para o usuário reagir.
- **Uma pergunta por vez**: se o usuário pedir, mude para esse modo e mantenha até ele dizer o contrário.
- Responda em português, no registro do usuário.

## Término

A sessão termina quando a fronteira está vazia: todos os ramos visitados e nada assumido em silêncio. **Não aja** sobre o que foi decidido até o usuário confirmar que o entendimento é compartilhado. Depois da confirmação, ofereça (sem criar arquivo, a menos que ele peça) um resumo curto das decisões. Se a decisão for de alto impacto, mencione que o `painel-de-personas` pode olhá-la por outros ângulos.

Não escreva arquivos nem deixe estado: o resultado é a ideia mais clara na cabeça do usuário.

---
Adaptado de `grilling` e `grill-me`, de mattpocock/skills (licença MIT, © 2026 Matt Pocock).