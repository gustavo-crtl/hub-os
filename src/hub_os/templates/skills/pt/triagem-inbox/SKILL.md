---
name: triagem-inbox
description: Decide o destino de cada item da inbox do Hub OS, na pasta 00-inbox e na etapa Entrada das tarefas (tarefa com data, projeto, área, referência, arquivo ou descarte), e aplica depois da confirmação. Use quando a pessoa pedir para organizar, limpar ou fazer a triagem da inbox. Não use para guardar uma ideia nova.
---

# Triagem da inbox

1. Leia o `AGENTS.md`, incluindo a seção "Notion", para saber onde ficam as tarefas e os projetos.
2. Leia os itens dos dois lugares: os arquivos de `00-inbox/`, menos o `README.md`, e as tarefas na etapa Entrada. Se não houver nenhum, diga isso e pare.
3. Veja os projetos e as outras tarefas abertas, para não criar repetidos.
4. Escolha um destino para cada item:

| Pergunta | Destino |
|---|---|
| É uma ação única, com dia para fazer? | Tarefa Planejada |
| É uma ação única, sem data? | Tarefa na Entrada |
| Precisa de várias etapas e tem fim? | Projeto novo (skill `planejar-projeto`) |
| Faz parte de um projeto que já existe? | Esse projeto |
| É um assunto contínuo? | `02-areas/` |
| Só serve para consulta? | `03-referencias/` |
| Já passou ou perdeu o sentido? | Arquivo: `04-arquivo/`. Tarefa: descartar |

5. Mostre a proposta numa tabela: item, destino, motivo em poucas palavras. Para cada tarefa, inclua a data e o projeto. Sugira a data só com base no que o item diz; se não disser, pergunte. Marque com "?" o que estiver em dúvida.
6. **Pare e espere a confirmação.** Não mova, altere nem apague nada antes dela.
7. Aplique só o que foi confirmado, um item por vez, como descrito abaixo.

## Aplicar: arquivo de `00-inbox/`

1. Se o destino for uma pasta, mova o próprio arquivo para lá, com `hub-os inbox move ARQUIVO --to PASTA`, sem criar cópia.
2. Nos outros casos, primeiro mova o arquivo, depois grave a tarefa (`hub-os task add`, com o Notion desligado) ou a nota (`hub-os note add`). Se o item virou tarefa ou entrou em algo que já existe, mova o original para `04-arquivo/inbox/`, com `hub-os inbox move ARQUIVO`, para não se perder o texto.
3. Se o movimento falhar ou for negado, não grave nada desse item: avise e pare. Assim ele não fica duplicado.
4. Se já existir um arquivo com o mesmo nome no destino, não sobrescreva: avise e pergunte.
5. Só apague se a pessoa pedir.

## Aplicar: tarefa na Entrada

- **Planejada:** na mesma tarefa, preencha `quando` e o projeto e mude a etapa. Não crie outra. Em `tarefas.md`, use `hub-os task plan`, com `--rename` se o título repetir a data.
- **Área ou referência:** grave o texto na pasta, com `hub-os note add`, leia a resposta e só então descarte a tarefa.
- **Descartar:** no Notion, mova a tarefa para a lixeira; em `tarefas.md`, use `hub-os task discard`. Se não conseguir, avise e deixe como está. Nunca marque como Feita algo que não foi feito.

## Conferir

Antes de responder, leia de novo `00-inbox/` (`hub-os inbox list`) e as tarefas (`hub-os task list` ou o Notion). Cada item confirmado deve estar só no destino, e cada original movido deve existir em `04-arquivo/inbox/`. Corrija o que faltar e conte só o que você viu.

Termine com a contagem: quantos itens saíram, para onde foram e quantos ficaram.
