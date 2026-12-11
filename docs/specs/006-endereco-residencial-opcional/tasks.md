# Endereço residencial opcional — Tarefas

**Status:** Concluída

[Especificação](./spec.md) e [plano aprovado](./plan.md).

- [x] T1 (AC-1, AC-3, AC-4) — Aceitar endereço vazio no modelo e no formulário. Verificar o HTML, a criação, a edição e o detalhe em `tests/test_people.py`.
- [x] T2 (AC-1, AC-2) — Verificar o registro de visita e os vínculos de membro e célula pelos formulários.
- [x] T3 (AC-1 a AC-4) — Executar a suíte, as verificações do Django, a conferência de migrações e o Ruff.

## Execução e validação

| Verificação | Resultado |
| --- | --- |
| `poetry run pytest -q tests/test_people.py -k address` | O PostgreSQL configurado estava inacessível durante a preparação do banco de testes. |
| `DB_ENGINE=sqlite poetry run pytest -q tests/test_people.py -k address --tb=line` | Antes da mudança, os dois testes falharam. O rótulo indicava obrigatoriedade e o cadastro rejeitava endereço vazio. |
| `DB_ENGINE=sqlite poetry run python manage.py makemigrations person` | Gerou a migração 0002 com uma operação AlterField. |
| `DB_ENGINE=sqlite poetry run pytest -q --tb=line` | 30 testes passaram, incluindo os cenários de AC-1 a AC-4. |
| `DB_ENGINE=sqlite poetry run python manage.py makemigrations --check --dry-run` | Nenhuma alteração de modelo sem migração. |
| `poetry run python manage.py check` | Nenhum problema. |
| `poetry run ruff check --output-format concise` | 39 ocorrências em arquivos fora desta mudança. |
| `poetry run ruff check person/models.py tests/test_people.py` | Passou. |
| `git diff --check` | Passou. |

## Encerramento

Critérios AC-1 a AC-4 atendidos em 10/12/2026. A suíte foi validada com SQLite. A migração foi exercitada no banco de testes.
