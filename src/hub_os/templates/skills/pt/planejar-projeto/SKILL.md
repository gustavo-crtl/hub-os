---
name: planejar-projeto
description: Transforma um objetivo em um projeto do Hub OS, com critério de conclusão, etapas, prazos e primeiras tarefas. Use quando a pessoa quiser planejar algo com várias etapas e um fim. Não use para uma tarefa única nem para a revisão da semana.
---

# Planejar projeto

1. Leia o `AGENTS.md`, incluindo a seção "Notion", para saber onde ficam os projetos e as tarefas.
2. Confira se já existe um projeto parecido em `01-projetos/` ou, com o Notion ligado, no banco Projetos. Se existir, mostre e pergunte se é o mesmo.
3. Se faltar algum destes dados, pergunte tudo em uma única mensagem:
   - prazo final ou data desejada;
   - tempo disponível por semana;
   - limites: dinheiro, ferramentas, pessoas;
   - como saber que terminou.
4. Mostre o plano antes de gravar. Use de 3 a 7 etapas, cada uma com um resultado que dá para conferir. Se o prazo não couber no tempo disponível, diga isso e proponha um corte.
5. Depois da confirmação, grave o projeto em um lugar só:
   - **Notion desligado:** crie `01-projetos/nome-do-projeto.md` com o modelo abaixo. Se o arquivo já existir, não sobrescreva: avise e pergunte.
   - **Notion ligado:** crie uma página no banco Projetos, com a Situação em Ativo e o critério de conclusão em Resultado esperado. Dentro da página, use o modelo do Notion. Só crie `01-projetos/nome-do-projeto/` se houver arquivos para guardar, e anote o caminho na página.

Modelo do arquivo:

```markdown
# Nome do projeto

## Estado atual

- Atualizado em: AAAA-MM-DD
- Situação: Ativo
- Feito: plano criado
- Pendências: nenhuma
- Próximo passo: ...

## Objetivo

- Objetivo: ...
- Terminou quando: ...
- Prazo final: AAAA-MM-DD

## Etapas

| # | Etapa | Prazo | Status |
|---|---|---|---|
| 1 | ... | AAAA-MM-DD | pendente |

## Riscos e dúvidas

- ...
```

Modelo do Notion: as mesmas seções, sem o título, mas com o "Estado atual" só com estas três linhas. Situação e Próximo passo já são campos do banco; não os repita no texto.

```markdown
## Estado atual

- Atualizado em: AAAA-MM-DD
- Feito: plano criado
- Pendências: nenhuma
```

6. Crie como tarefas só os próximos passos desta semana, no máximo 3, ligadas ao projeto. Com data, a etapa é Planejada; sem data, Entrada. As outras etapas ficam no plano do projeto.

Se uma gravação falhar, diga o que foi criado e o que faltou. Termine com o caminho ou o link do projeto e o próximo passo.
