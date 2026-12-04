# Frequência de não assíduos — Tarefas

- [x] AC-1 e AC-5. Registrar a situação mensal e permitir o vínculo. Verificar migração e alterações no cadastro.
- [x] AC-2 a AC-6. Calcular frequência, selecionar os membros por reunião e salvar a presença avulsa. Verificar exceção ligada e desligada.
- [x] AC-1 a AC-6. Executar suíte, Ruff, checagens do Django e de migrações.

## Resultados

- Suíte completa com SQLite: 26 testes passaram. Os testes de período e frequência cobrem criação do vínculo, histórico pelo painel e Admin, retorno à assiduidade, lançamento repetido, cancelamento, datas-limite, lote, correção da última presença e os dois estados da exceção de 2026.
- Em SQLite isolado, a migração 0003 foi aplicada sobre a versão 0002 com dois membros preexistentes. O histórico inicial preservou as duas situações e registrou o mês de implantação.
- Ruff nos arquivos Python alterados, manage.py check, makemigrations --check --dry-run, node --check no script da grade e git diff --check passaram.
- A migração foi validada em teste. Sua aplicação no banco de uso integra a implantação. A exceção está habilitada por padrão com ATTENDANCE_BACKFILL e será retirada a pedido de Lucas.

## Arquivos alterados

- app/settings.py, members/models.py e members/migrations/0003_monthly_attendance_status.py.
- cell_members/models.py e cell_members/templates/cell_member_create.html.
- cell_meetings/views.py e cell_meetings/templates/monthly_attendance_grid.html.
- meeting_attendances/models.py e monthly_attendances/models.py.
- tests/test_membership_period.py e os documentos spec.md, plan.md e tasks.md desta funcionalidade.

## Implantação local em 04/12/2026

Aplicada a migração members.0003_monthly_attendance_status no PostgreSQL da aplicação. A conferência após a implantação validou o histórico inicial de dezembro de 2026 para os 18 membros, com a situação correspondente ao cadastro. A exceção estava habilitada e o Django não indicou migrações pendentes. A grade de uma célula foi renderizada para janeiro e dezembro de 2026 e a aplicação em localhost:8000 respondeu com HTTP 200.
