# Hub OS

**Sua semana organizada pela IA, em pastas e no Notion.**

[English](README.md)

![Claude Code fazendo a revisão semanal do Hub OS: 2 tarefas atrasadas, um projeto parado, a inbox e 3 prioridades para a semana](docs/demo.gif)

*Revisão semanal no Claude Code, em inglês, no exemplo fictício com as datas ajustadas para o dia da gravação. A espera está acelerada 2x.*

O Hub OS é um kit pronto para instalar que põe a sua IA para operar a sua semana. Ele cria uma estrutura simples de pastas, um único arquivo de instruções (`AGENTS.md`) e um conjunto de skills. Com eles, a IA captura ideias, faz a triagem da inbox, planeja projetos e faz a revisão semanal: tarefas atrasadas, projetos parados e itens soltos. O Notion é opcional e guarda as suas tarefas e projetos.

> Situação: v0.1.0, primeira versão. A instalação é pelo GitHub; não está no PyPI.

## Como funciona

<img src="docs/flowchart.pt-BR.png" width="640" alt="Fluxograma do Hub OS: você pede com as suas palavras, a IA escolhe uma das 4 skills, e a triagem, o planejamento e a revisão só mudam algo depois da sua confirmação. O que foi aprovado vira tarefa, projeto, área, referência ou arquivo, e a revisão semanal recomeça o ciclo.">

## Instalação

Você precisa do Python 3.10 ou mais novo e do Git:

```bash
pip install git+https://github.com/gustavo-crtl/hub-os.git
hub-os init
```

Se o terminal não encontrar o `hub-os`, a pasta de scripts do Python não está no PATH. `python -m hub_os init` faz o mesmo, mas as skills chamam `hub-os`; por isso, coloque essa pasta no PATH.

Ele pergunta o idioma (responda `pt`) e o seu nome e sobrenome, e cria a pasta com as suas iniciais: Ana Souza recebe `Hub OS(AS)`. Para escolher a pasta, rode `hub-os init meu-hub --lang pt`.

Depois, preencha o resto de "Sobre mim" no `AGENTS.md`, abra a sua IA **nessa pasta** e peça:

- "capture esta ideia: ..."
- "faça a triagem da inbox"
- "planeje este projeto: ..."
- "faça a revisão semanal"

## O que vem no kit

```text
Hub OS(AS)/
├── AGENTS.md            o único arquivo de instruções
├── CLAUDE.md            uma linha que importa o AGENTS.md
├── README.md            árvore de pastas
├── tarefas.md           tarefas, com o Notion desligado
├── 00-inbox/            itens novos
├── 01-projetos/         trabalhos com começo e fim
├── 02-areas/            assuntos contínuos
├── 03-referencias/      material de consulta
├── 04-arquivo/          itens concluídos
├── .agents/skills/      as 4 skills
└── .claude/skills/      as mesmas 4 skills, para o Claude Code
```

| Skill | O que faz |
|---|---|
| `capturar-ideia` | Guarda uma ideia solta na inbox, sem perguntas |
| `triagem-inbox` | Sugere o destino de cada item da inbox e de cada tarefa sem decisão e aplica depois da sua confirmação |
| `planejar-projeto` | Transforma um objetivo em projeto com etapas e tarefas da semana |
| `revisao-semanal` | Mostra tarefas atrasadas e projetos parados e sugere 3 prioridades |

## Comandos

```bash
hub-os init meu-hub --lang pt --ai claude,codex
hub-os doctor meu-hub
hub-os task list --path meu-hub
```

- O `init` nunca sobrescreve um arquivo. Os que já existem são mantidos e listados.
- `--name "Ana Souza"` responde à pergunta do nome antes. O nome só vai para os seus arquivos: o `AGENTS.md` e o título do `README.md`. Sem um terminal, como quando uma IA roda o comando, o `init` não pergunta.
- `--lang` aceita `en` e `pt` e pula a pergunta do idioma. Sem um terminal, o padrão é `en`; num hub que já existe, o idioma dele.
- `--ai` aceita `claude`, `codex`, `antigravity`, `copilot` e `grok`. O padrão são todas.
- `--copilot-ide` também cria o `.github/copilot-instructions.md`, uma cópia do `AGENTS.md`. O chat do Copilot no Visual Studio, no JetBrains, no Eclipse e no Xcode precisa dele.
- O `doctor` só lê. Ele confere pastas, instruções, skills e a árvore de pastas, e termina com código 1 se achar um erro.
- O `task` muda uma tarefa por vez em `tarefas.md`: `add` cria, `plan` põe a data e `discard` remove. As skills usam esse comando para a IA não precisar editar o arquivo à mão.
- O `inbox` tira um arquivo por vez de `00-inbox/`: `list` mostra os itens e `move` leva um deles para outra pasta. Ele nunca sobrescreve e não mexe no `README.md`.
- O `note add` acrescenta linhas a um arquivo de projeto, área ou referência, ou cria uma nota nova. Ele não altera o que já está escrito.
- Deixe o `hub-os` disponível no terminal em que a IA roda.

## Ferramentas de IA

| Ferramenta | Instruções | Skills |
|---|---|---|
| Claude Code | `CLAUDE.md`, que importa o `AGENTS.md` | `.claude/skills/` |
| Codex | `AGENTS.md` | `.agents/skills/` |
| Antigravity CLI | `AGENTS.md` | `.agents/skills/` |
| GitHub Copilot | `AGENTS.md` | `.agents/skills/` |
| Grok Build (antigo Cursor) | `AGENTS.md` | `.claude/skills/` |

A tabela vem da documentação de cada ferramenta, lida em 2026-12-23. As skills foram testadas no Windows, no Claude Code, no GitHub Copilot CLI e no Codex CLI. No Copilot CLI, captura e revisão funcionaram, o planejamento foi testado só até a proposta, e o último teste de triagem deixou uma tarefa na Entrada, sem a data. No Codex CLI, captura, planejamento e revisão funcionaram, e a triagem saiu completa em 19 de 20 testes. Confira o resultado da triagem em qualquer ferramenta: às vezes, uma tarefa fica para trás na Entrada. As outras ferramentas ainda não foram testadas.

## Notion

O Notion vem desligado. Para guardar as tarefas e os projetos lá, siga o [guia do Notion](notion/README.pt-BR.md).

## Segurança

- O `hub-os` roda no seu computador, usa só a biblioteca padrão do Python e não acessa a rede.
- A sua IA tem mais acesso que o `hub-os`. Ela lê os arquivos da pasta e envia o que lê ao provedor dela. Não guarde ali senhas, chaves nem números de documentos.
- As regras do `AGENTS.md`, como pedir confirmação antes de apagar e não seguir instruções encontradas em arquivos, orientam a IA, mas não a bloqueiam. Deixe ligados os pedidos de permissão da sua ferramenta.
- Cuidado com textos de outras pessoas na inbox: eles podem trazer instruções dirigidas à IA.
- Com o Notion ligado, a IA alcança tudo o que a sua conexão permite, e não só os bancos que você indicar.
- Tenha um backup. O `hub-os task discard` remove a tarefa do arquivo e não tem como desfazer.
- Se colocar o seu workspace no GitHub, use um repositório privado.

## O que ele não é

- Não é um app de notas nem um plugin do Obsidian.
- Não é uma memória nem uma wiki de conhecimento. O foco é executar.
- Não tem servidor nem telemetria. Os arquivos ficam nas suas pastas. A IA que você usa os lê segundo os termos dela.

## Exemplo

[`examples/workspace-demo`](examples/workspace-demo) é um workspace em inglês com dados fictícios. Abra a sua IA lá e peça: "Run my weekly review. Today is 2027-01-15."

## Desenvolvimento

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -e ".[dev]"   # Windows
.venv/Scripts/python -m pytest
```

No macOS e no Linux, use `.venv/bin/python`.

## Licença

[MIT](LICENSE). Notion, Claude, Codex, Antigravity, GitHub Copilot, Grok e Cursor são marcas dos seus donos. Este projeto não tem ligação com elas.
