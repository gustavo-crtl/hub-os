---
name: revisao-semanal
description: Faz a revisão semanal do Hub OS, com tarefas atrasadas, projetos parados, inbox acumulada e as 3 prioridades da próxima semana. Use quando a pessoa pedir a revisão da semana, perguntar o que está atrasado ou o que priorizar. Não use para planejar um projeto novo.
---

# Revisão semanal

A primeira parte só lê. Nada muda antes da confirmação.

## 1. Levantar

1. Leia o `AGENTS.md`, incluindo a seção "Notion". Leia as tarefas e os projetos no lugar indicado ali.
2. Confirme a data de hoje. Se não tiver certeza, pergunte.
3. Leia a seção "Estado atual" de cada projeto Ativo.
4. Conte os itens de `00-inbox/`, sem o `README.md`, e as tarefas na etapa Entrada.
5. Se o `AGENTS.md` tiver o link do banco Metas ou do banco Lançamentos, leia as metas ativas e as contas a pagar, que são os lançamentos com uma tarefa ligada ainda aberta. Sem o link, pule essa parte e não a mencione.

## 2. Mostrar

Use esta ordem e omita a seção que estiver vazia:

- **Feito na semana:** tarefas na etapa Feita, concluídas nos últimos 7 dias. No Notion, use o campo Última edição e avise que a data é aproximada.
- **Atrasado:** tarefas abertas com `quando` antes de hoje, da mais antiga para a mais nova, com os dias de atraso. Destaque as de prazo fixo.
- **Próximos 7 dias:** tarefas abertas com `quando` de hoje até daqui a 7 dias.
- **Projetos parados:** projetos Ativos sem atualização há mais de 14 dias, ou sem próximo passo. No Notion, conte a última edição do projeto e das tarefas dele, a mais recente. O próximo passo é a tarefa aberta do projeto com a data mais próxima.
- **Inbox:** quantidade de itens em `00-inbox/` e na Entrada, e a data do mais antigo.
- **Soltos:** com o Notion desligado, tarefas que citam um projeto que não existe em `01-projetos/`. Com o Notion ligado, pastas de `01-projetos/` sem projeto no banco.
- **Metas:** progresso de cada meta ativa: tarefas feitas sobre o total de tarefas ligadas.
- **Contas a pagar:** nome, valor e data.

Cite o nome exato de cada tarefa e projeto. Não invente data nem motivo do atraso.

## 3. Propor

- Sugira exatamente 3 prioridades para a próxima semana, com o motivo e um dia para cada uma. Se houver menos de 3 tarefas abertas, sugira só as que existem.
- Para cada item atrasado, proponha uma saída: fazer agora, mudar a data, voltar para Entrada sem data ou descartar. Não mude a data de uma tarefa de prazo fixo sem perguntar.
- Pergunte o que a pessoa quer mudar e **espere a resposta**.

## 4. Aplicar

Depois da confirmação, atualize só as tarefas e os projetos combinados. Grave o dia de cada prioridade em `quando` e mude a etapa para Planejada, se ela ainda estiver na Entrada. Não marque o campo Foco: ele é uma escolha diária da pessoa. Para descartar, siga a skill `triagem-inbox`. Se a inbox tiver itens, ofereça a skill `triagem-inbox`. Termine com as 3 prioridades em uma lista curta.
