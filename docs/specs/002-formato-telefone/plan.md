# Formato de telefone nos cadastros — Plano técnico

**Status:** Concluída

**Especificação:** [spec.md](./spec.md)

**Revisor e data de aprovação:** Lucas, 03/12/2026

## Abordagem

Usar uma única função de apresentação no domínio de pessoas. Para entradas contendo dígitos e separadores usuais (espaços, parênteses, pontos ou hífens), contar os dígitos. Quando houver 11, agrupar em DDD, cinco dígitos e quatro dígitos. Para os demais valores, devolver o texto recebido.

## Componentes e critérios

| Área | Mudança | Critérios |
| --- | --- | --- |
| Pessoa | Expor o telefone formatado para leitura em `person/models.py`. Usar esse valor nos templates de pessoas, membros, visitantes, anfitriões e lideranças, inclusive nas opções de seleção e confirmações de exclusão que exibem telefone. | AC-1, AC-3, AC-4 |
| Cadastro e edição | Em `person/forms.py`, usar o formatador na apresentação inicial do campo. Alinhar o exemplo nos templates de criação e edição. Preservar a entrada ao reapresentar um formulário inválido. | AC-2, AC-3, AC-4 |
| Django Admin | Em `person/admin.py`, usar a apresentação formatada na coluna Telefone e no campo de edição. Manter a ordenação da coluna pelo campo de origem e a pesquisa existente por nome e telefone. | AC-1, AC-2 |

## Dados e compatibilidade

O campo `Person.phone` continua sendo a origem dos dados. A formatação acontece na exibição, sem migração ou atualização em massa. Ao salvar outro campo da pessoa, conservar o telefone original se o usuário apenas reenviar sua representação formatada. Assim, pesquisar pelo valor armazenado continua funcionando após essa edição. Os números fixos e internacionais conservam os dígitos e a representação informada.

## Verificação

- Testar com dados fictícios: 11 dígitos puros, separadores usuais, zero inicial, número já formatado, fixo de dez dígitos e número com código de país.
- Testar criação, reabertura e edição no painel e no Admin. Conferir o telefone de um registro anterior à mudança ao salvar apenas outro campo.
- Verificar as telas que exibem o contato e a pesquisa atual do Admin. Rodar a suíte com `poetry run pytest`, o Ruff nos arquivos Python alterados e `poetry run python manage.py check`.

## Reversão e revisão

A reversão consiste em restaurar a apresentação anterior. Plano aprovado por Lucas em 03/12/2026.
