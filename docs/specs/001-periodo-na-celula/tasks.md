# Período de participação na célula — Tarefas

**Status:** Concluída

[Especificação](./spec.md) · [Plano aprovado](./plan.md)

- [x] T1 (AC-1, AC-2). Exibir e validar os períodos no cadastro, edição, lista e detalhe. Testar saída e transferência pelo formulário.
- [x] T2 (AC-3, AC-4). Consultar as reuniões elegíveis por membro e apresentar histórico e percentual na grade. Testar limites inclusivos, retorno com intervalo e mês sem reunião elegível.
- [x] T3 (AC-3, AC-4). Validar marcações individuais e coletivas pelo mesmo período. Testar recarga e reversão do lote inválido.

## Execução e validação

| Tarefa | Verificação executada | Resultado |
| --- | --- | --- |
| T1, T2, T3 | `poetry run pytest -q` | 10 testes passaram. Os testes novos exercitam saída, transferência, limites inclusivos, retorno à célula, preservação de lançamento anterior, percentual e gravação individual e em lote. |
| T2, T3 | Cenário temporário em Chromium com servidor Django e banco SQLite de teste | Passou. A marcação individual exibiu 50% após salvar e recarregar. A falha simulada de um lote preservou a seleção. O lote válido exibiu 100% após salvar e recarregar. |
| T1, T2, T3 | Ruff nos arquivos Python alterados, `manage.py check` e `git diff --check` | Passaram. |
| T1, T2, T3 | `manage.py makemigrations --check --dry-run cell_members meeting_attendances cell_meetings` | Nenhuma alteração de esquema detectada. |

## Arquivos de implementação

- `cell_members/forms.py`, `cell_members/models.py` e os templates `cell_member_create.html`, `cell_member_update.html`, `cell_member_list.html` e `cell_member_detail.html` em `cell_members/templates/`.
- `cell_meetings/views.py`, `cell_meetings/templates/monthly_attendance_grid.html` e `meeting_attendances/models.py`.
- `tests/test_membership_period.py`.

## Encerramento

Critérios AC-1 a AC-4 verificados em 03/12/2026. Nenhuma verificação prevista ficou pendente.
