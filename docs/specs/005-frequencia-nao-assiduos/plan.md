# Frequência de membros não assíduos — Plano técnico

**Status:** Concluída

**Especificação aprovada:** [spec.md](./spec.md)

## Vínculo e histórico mensal (AC-1, AC-5)

Em cell_members/models.py, permitir salvar o vínculo de um membro não assíduo. Conservar as regras de datas, encerramento e unicidade do vínculo ativo na célula.

Em members/, acrescentar um histórico com mês de vigência e situação de assiduidade por membro. Na criação e na mudança de situação pelo painel ou Admin, gravar o cadastro e a situação mensal na mesma transação. Usar o mês local da alteração e uma entrada única por membro e mês. Mudanças repetidas dentro do mês atualizam essa entrada. Para consultar um relatório, usar a última situação em vigor no mês consultado.

O cadastro atual guarda apenas a situação mais recente. Proponho uma migração que registre essa situação a partir do mês da implantação. Para meses anteriores ao primeiro registro, conservar o comportamento histórico da grade, que exibe quem tinha vínculo no período. Assim, a migração preserva as presenças existentes e dispensa inferir datas passadas de alteração a partir da última edição do cadastro.

## Frequência e apresentação (AC-2 a AC-5)

Na consulta da grade em cell_meetings/views.py, calcular primeiro a frequência individual de todos os membros que tinham vínculo no mês. Usar CellMember.during e as datas de cada período para identificar as reuniões realizadas durante o vínculo, contando cada reunião uma vez. As faltas correspondem à quantidade dessas reuniões menos as presenças registradas, inclusive quando o total de presenças é zero. Esse cálculo dispensa criar registros individuais de falta. Em monthly_attendances/models.py, o cálculo individual também usa as reuniões realizadas durante o vínculo como denominador, permitindo obter a frequência inclusive em meses com a linha oculta.

Aplicar o filtro de exibição depois do cálculo. Para membro não assíduo naquele mês, mostrar a linha quando houver pelo menos uma presença elegível, inclusive se já gravada antes da mudança de situação. A linha deve mostrar todas as reuniões elegíveis. Ao corrigir a última presença para falta, voltar a ocultar a linha e manter a contagem de faltas. Preservar a apresentação dos meses com zero reuniões elegíveis e o tratamento de visitantes.

## Lançamento pela grade (AC-1 a AC-3, AC-5)

Em cell_meetings/templates/monthly_attendance_grid.html, incluir a ação “Adicionar presença avulsa” mesmo quando a grade estiver vazia. Oferecer reuniões realizadas da célula no mês aberto e membros não assíduos naquele mês com vínculo na data selecionada. Reutilizar a rota de gravação da presença individual e atualizar a grade do mesmo mês após confirmação do servidor.

Em meeting_attendances/models.py, validar a reunião realizada e o vínculo na data, permitindo a gravação independentemente da assiduidade atual. Reutilizar a chave única membro/reunião e a transação da rota para que o reenvio conte apenas uma presença. A marcação em lote atua nas linhas exibidas. Tratar falhas sem antecipar a inclusão ou a remoção da linha.

## Preenchimento temporário de janeiro a dezembro (AC-6)

Controlar a exceção com uma configuração de exibição habilitada na implantação. Nas planilhas do ano em preenchimento anteriores ao mês da implantação, usar a situação atual do membro para decidir tanto a visibilidade da linha quanto sua disponibilidade para presença avulsa. Para o mês da implantação e os posteriores, consultar o histórico mensal conforme AC-5. Selecionar as reuniões pelas datas reais do vínculo em ambos os casos.

Quando Lucas solicitar a retirada, desabilitar a configuração. O histórico mensal continua a partir do mês original da implantação. A retirada altera a exibição e dispensa regravar situações, presenças ou faltas.

## Verificação e reversão

- AC-1 e AC-5. Testar migração com cadastros preexistentes, edição pelo painel e Admin, mudança de mês, reativação e consulta a relatórios anteriores.
- AC-6. Testar os dois estados da configuração sobre os mesmos dados: mês anterior com e sem presença, lançamento avulso, mês da implantação e mês posterior. Conferir a linha, as reuniões elegíveis, os totais individuais e a preservação dos lançamentos após a retirada.
- AC-2 e AC-5. Exercitar o lançamento individual pela grade vazia, a repetição do envio, a correção da última presença, a marcação em lote e a rejeição de reunião cancelada ou fora do vínculo.
- AC-3 e AC-4. Com quatro reuniões elegíveis em cada mês e uma presença em março e maio, verificar respectivamente três, quatro e três faltas. Conferir abril no cálculo individual e a ausência da linha na grade de abril. Repetir com entrada ou saída no meio do mês.
- Executar a suíte pytest, o Ruff nos arquivos Python alterados, manage.py check e makemigrations --check --dry-run. Validar a migração em banco de teste.
- Em caso de reversão, restaurar a aplicação anterior e conservar a tabela de histórico para preservar as mudanças de situação já registradas.

## Revisão

Lucas aprovou o plano referente a AC-1 a AC-5 em 04/12/2026. Lucas também aprovou o adendo técnico referente a AC-6.
