# Edição do nome em Membros — Tarefas

- [x] Exibir campo editável preenchido no formulário de edição (AC-1, AC-3).
- [x] Validar e salvar membro e pessoa vinculada em conjunto (AC-2, AC-4).
- [x] Executar testes da rota, suíte, Ruff e checagem do Django (AC-1 a AC-4).

## Resultados

Antes da correção, dois dos três testes da rota falharam com SQLite. Depois da correção, os três passaram e a suíte completa passou com 23 testes. O Ruff passou em members/forms.py, members/views.py e tests/test_member_edit.py. O comando manage.py check concluiu sem problemas. A primeira tentativa com PostgreSQL falhou na conexão ao banco de testes.
