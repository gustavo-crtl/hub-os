---
name: capturar-ideia
description: Guarda uma ideia, um lembrete ou um link na inbox do Hub OS, sem interromper o trabalho. Use quando a pessoa disser "anota", "captura", "lembra disso" ou mandar algo solto para guardar. Não use para planejar um projeto nem para organizar a inbox.
---

# Capturar ideia

Guarde rápido. Não planeje, não pesquise e não faça a triagem agora.

1. Se a pessoa não disse o que guardar, pergunte. Fora isso, não faça perguntas.
2. Veja o estado do Notion no `AGENTS.md`.
3. Separe os itens: cada ideia é guardada sozinha.
4. Mantenha prazos, nomes, valores e links exatamente como foram ditos. Não complete o que a pessoa não disse.
5. Se o item tiver senha, chave ou número de documento, não grave essa parte e avise.
6. Guarde no lugar certo:

| Notion | Item | Onde guardar |
|---|---|---|
| Desligado | Qualquer um | Arquivo em `00-inbox/` |
| Ligado | Ideia, lembrete ou link | Tarefa nova no banco Tarefas |
| Ligado | Arquivo ou texto com mais de um parágrafo | Arquivo em `00-inbox/` |

## Arquivo

Crie `00-inbox/AAAA-MM-DD-assunto.md`, com a data de hoje e o assunto em poucas palavras. Se o nome já existir, acrescente `-2`, `-3` e assim por diante. Nunca sobrescreva.

```markdown
# Assunto em uma linha

- Capturado em: AAAA-MM-DD
- Origem: conversa, link ou arquivo

O texto da pessoa, com as palavras dela.
```

## Tarefa no Notion

- Use o assunto como título e a etapa Entrada, mesmo que o item tenha data.
- Preencha Quando só se a pessoa disse o dia.
- Ponha o texto da pessoa dentro da página, com as palavras dela.
- Se a conexão falhar, avise e ofereça guardar em `00-inbox/`.

Responda em uma linha, com o caminho do arquivo ou o link da tarefa. Se o item tiver prazo nos próximos 7 dias, diga isso na mesma resposta.
