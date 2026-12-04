# Período de participação na célula e frequência mensal — Plano técnico

**Status:** Concluída

**Especificação:** [spec.md](./spec.md)

**Revisor e data de aprovação:** Lucas, 03/12/2026

## Abordagem e componentes

| Etapa | Mudança | Critérios |
| --- | --- | --- |
| Cadastro e consulta | Em `cell_members/forms.py` e nos templates de criação, edição, lista e detalhe, apresentar “Data de saída da célula” e exibir o período completo. Reutilizar as datas e a validação de `CellMember`, inclusive o preenchimento da saída ao desativar um vínculo. | AC-1, AC-2 |
| Histórico por mês | Em `cell_meetings/views.py`, selecionar vínculos da célula que se sobrepõem ao mês. Agrupar os períodos por membro e carregar os lançamentos das reuniões realizadas. Cada reunião conta uma vez quando sua data pertence a pelo menos um dos períodos do membro. | AC-3, AC-4 |
| Grade mensal | Em `cell_meetings/templates/monthly_attendance_grid.html`, exibir “Não se aplica” nas datas fora do vínculo. Usar o total individual de reuniões elegíveis na renderização inicial e após cada marcação. O comando de marcar a coluna inteira atua somente nas opções elegíveis. | AC-3, AC-4 |
| Gravação | Compartilhar a regra de período entre a consulta de vínculos e a validação de `MeetingAttendance` em `meeting_attendances/models.py`. Na gravação individual e em lote em `cell_meetings/views.py`, devolver erro de validação para data fora do vínculo. Manter a transação do lote e restaurar a seleção anterior na tela em caso de falha. | AC-3, AC-4 |

## Dados e casos de borda

- Usar os campos existentes. A implantação dispensa migração e atualização em massa. Os lançamentos anteriores são preservados, inclusive quando passam a cair fora do período exibido.
- Incluir as duas datas-limite. Um vínculo iniciado e encerrado no mesmo dia abrange a reunião desse dia. Um retorno à célula pode produzir vários períodos no mesmo mês.
- Com zero reuniões elegíveis, mostrar um travessão no percentual. A saída de uma célula mantém separado o cadastro geral do membro.
- Manter os formatos de requisição atuais, a validação de reunião realizada e as regras de visitantes. A mudança no cálculo se aplica à grade mensal da célula.

## Estratégia de validação

- **AC-1 e AC-2.** Testar o formulário, as consultas de vínculo aberto e encerrado, a saída anterior à entrada, a desativação sem data e a criação de vínculo na célula de destino.
- **AC-3 e AC-4.** Testar a transferência entre células, o retorno com intervalo, a consulta de meses anteriores e a inclusão de ambas as datas-limite. Verificar o caso de uma presença em duas reuniões elegíveis num mês com quatro reuniões.
- **AC-4.** Testar a gravação individual e em lote, incluindo a rejeição de uma data fora do vínculo sem gravação parcial. Conferir a marcação coletiva, o percentual após edição e o resultado após recarregar a página.
- Executar a suíte com `poetry run pytest`, o Ruff nos arquivos Python alterados e `poetry run python manage.py check`. Registrar resultados em `tasks.md` durante a implementação.

## Riscos e reversão

A grade e a validação de gravação hoje consultam a situação atual do vínculo. Testar leitura e gravação para a mesma reunião histórica evita que a tela ofereça uma marcação rejeitada pelo servidor. A reversão consiste em restaurar o código anterior, preservando os registros existentes.

## Revisão

Plano aprovado por Lucas em 03/12/2026.
