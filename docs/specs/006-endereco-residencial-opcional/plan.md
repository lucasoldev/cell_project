# Endereço residencial opcional — Plano técnico

**Status:** Concluída

**Spec:** [spec.md](./spec.md)

**Revisor/aprovador:** Usuário solicitante

**Data da revisão:** 10/12/2026

## Abordagem e decisões técnicas

| Componente | Mudança prevista | Critérios |
| --- | --- | --- |
| `person/models.py` e `person/migrations/` | Definir `blank=True` em `Person.address` e gerar a migração `AlterField`. O formulário de cadastro e edição herda a regra do modelo. | AC-1, AC-3 |
| `person/templates/person_create.html` | Retirar o asterisco do rótulo de endereço e o atributo HTML `required` do campo. O formulário de edição já permite o envio em branco no navegador. | AC-1, AC-3, AC-4 |
| Formulários de visitante, membro e membro da célula | Exercitar os vínculos existentes pelos fluxos de cadastro. Eles selecionam a pessoa ou o membro já cadastrado. | AC-1, AC-2 |

## Dados, interfaces e casos de borda

O Django continuará armazenando texto, com string vazia para endereço em branco. A migração registra a mudança de validação e preserva os valores existentes. No cadastro e na edição, omitir o endereço ou enviá-lo vazio deve permitir salvar quando os demais dados forem válidos. Os detalhes de pessoa e membro já apresentam um travessão para endereço vazio.

## Estratégia de validação

- Em `tests/test_people.py`, cadastrar uma pessoa sem endereço pelo formulário e registrar sua visita, seu vínculo de membro e sua participação na célula (AC-1, AC-2).
- Testar preenchimento posterior, alteração e remoção do endereço pela edição, relendo o registro após cada gravação (AC-3).
- Conferir nas respostas HTML que o endereço é opcional e que o detalhe da pessoa com endereço vazio apresenta o travessão previsto (AC-4).
- Executar `poetry run pytest`, `poetry run python manage.py makemigrations --check --dry-run`, `poetry run python manage.py check` e `poetry run ruff check`. Registrar os resultados em `tasks.md`.

## Riscos e reversão

Reverter a alteração do modelo, da migração e do formulário volta a exigir endereço nas próximas edições. Pessoas salvas com endereço vazio continuam cadastradas.

## Revisão

Plano aprovado pelo usuário na conversa.
