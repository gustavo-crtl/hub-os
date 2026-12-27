# Use o Notion para as suas tarefas e projetos

[English](README.md)

Com esta configuração, a sua IA lê e grava as tarefas e os projetos no Notion. As pastas guardam só arquivos e textos longos.

> Quer começar com tudo pronto? Duplique o [template gratuito do Hub OS](https://silent-numeric-5d1.notion.site/Hub-OS-4423b74b380981d4b1e9e68375e3fc21): ele já traz os bancos Tarefas e Projetos. Ou crie os dois bancos abaixo.

## 1. Crie os bancos

Crie uma página com dois bancos, com estes nomes e opções.

**Projetos**

| Propriedade | Tipo | Opções |
|---|---|---|
| Projeto | Título | |
| Situação | Status | Ativo, Pausado, Encerrado |
| Resultado esperado | Texto | |
| Última edição | Última edição | |

**Tarefas**

| Propriedade | Tipo | Opções |
|---|---|---|
| Tarefa | Título | |
| Etapa | Status | Entrada, Planejada, Fazendo, Feita |
| Quando | Data | |
| Prazo fixo | Caixa de seleção | |
| Foco | Caixa de seleção | |
| Projeto | Relação | Projetos |
| Última edição | Última edição | |

Crie também, em Tarefas, uma vista de tabela sem filtro chamada "Todas". Em alguns planos, o Notion limita as consultas feitas pela IA; quando o limite acaba, ela ainda consegue ler por essa vista.

A revisão semanal usa Última edição para achar o que foi feito e o que parou. O Notion preenche esse campo sozinho.

## 2. Conecte a sua IA

O servidor MCP (Model Context Protocol) oficial do Notion é `https://mcp.notion.com/mcp`.

- **Claude Code:** rode o comando abaixo e depois `/mcp`, dentro do Claude Code, para entrar na conta.

  ```bash
  claude mcp add --transport http notion https://mcp.notion.com/mcp
  ```

- **Codex:** acrescente isto ao `~/.codex/config.toml` e depois rode `codex mcp login notion`.

  ```toml
  [mcp_servers.notion]
  url = "https://mcp.notion.com/mcp"
  ```

- **Outras ferramentas:** veja o [guia do Notion](https://developers.notion.com/guides/mcp/get-started-with-mcp).

A conexão pode ler e alterar tudo o que você acessa nesse workspace do Notion. A regra que limita a IA aos bancos que você indicar é uma instrução do `AGENTS.md`, não uma trava técnica.

## 3. Ligue

No `AGENTS.md`, preencha a seção "Notion":

```markdown
- Estado: ligado
- Banco Tarefas: <link de Tarefas>
- Banco Projetos: <link de Projetos>
- Banco Metas (opcional): <link de Metas>
- Banco Lançamentos (opcional): <link de Lançamentos>
```

Os dois últimos são opcionais. Com eles, a revisão semanal também mostra as metas ativas e as contas a pagar.

Se já houver tarefas em `tarefas.md` ou projetos em `01-projetos/`, peça para a IA levá-los e mostrar a lista antes.

## 4. Teste

1. Peça: "crie uma tarefa de teste no Notion".
2. Abra uma conversa nova e pergunte: "o que ainda está aberto?".
3. Peça para finalizar a tarefa de teste e confira a etapa no Notion.
