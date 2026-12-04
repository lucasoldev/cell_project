# Formato de telefone — Tarefas

**Status:** Concluída

[Especificação](./spec.md) · [Plano aprovado](./plan.md)

- [x] T1 (AC-1, AC-3, AC-4). Formatar a apresentação em todas as telas que exibem o contato e testar os formatos previstos.
- [x] T2 (AC-2, AC-3, AC-4). Conferir criação, edição e preservação do valor armazenado no painel e no Admin.
- [x] T3 (AC-1 a AC-4). Verificar a busca administrativa, a suíte, o Ruff e o Django.

## Verificações executadas

- A suíte `poetry run pytest -q` passou com 20 testes. Os testes de telefone cobrem apresentação, criação e edição pelas duas interfaces, entrada inválida em outro campo, preservação do valor anterior e consulta administrativa.
- A checagem do Django e o Ruff nos arquivos Python alterados passaram.
- Foram carregados 25 templates das áreas afetadas. A consulta de leitura ao banco confirmou que os 12 telefones existentes são apresentados no formato solicitado.
- Critérios AC-1 a AC-4 concluídos. A inspeção visual manual das telas não foi executada.

## Arquivos alterados

- `person/models.py`, `person/forms.py`, `person/admin.py` e `tests/test_phone_display.py`.
- Templates de lista, detalhe, edição e exclusão em pessoas, membros, anfitriões e visitantes, além de criação de pessoa e detalhe de liderança.
- Especificação, plano e registro de tarefas desta funcionalidade.
