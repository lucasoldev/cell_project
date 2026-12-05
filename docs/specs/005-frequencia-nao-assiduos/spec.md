# Frequência de membros não assíduos na célula

**Status:** Concluída

**Revisor e data de aprovação:** Lucas, 04/12/2026

## Objetivo e escopo

A equipe precisa manter o vínculo de quem frequenta a célula ocasionalmente e registrar as reuniões a que essa pessoa compareceu. Hoje o status inativo impede salvar o vínculo e a presença. Esta mudança abrange o cadastro do vínculo e o relatório mensal de presença por reunião da célula. Visitantes ficam fora do escopo.

## Critérios de aceitação

- **AC-1.** A equipe consegue vincular um membro não assíduo à célula e manter ou atualizar esse vínculo durante meses sem comparecimento. A saída corresponde à transferência para outra célula ou ao desligamento da igreja.
- **AC-2.** No relatório mensal, a equipe pode adicionar uma presença avulsa selecionando o membro não assíduo e uma reunião realizada durante seu vínculo com aquela célula, inclusive ao preencher um mês anterior. O lançamento conserva a situação do membro e as datas do vínculo.
- **AC-3.** Cada presença avulsa conta na reunião e no mês correspondentes. Em todos os meses do vínculo, cada reunião realizada naquela célula sem presença registrada conta como uma falta do membro, inclusive nos meses inteiros sem comparecimento. Um lançamento posterior para uma dessas reuniões converte a falta em presença.
- **AC-4.** Com quatro reuniões realizadas em cada mês do vínculo, uma presença em março, nenhuma em abril e uma em maio, o resultado individual é de três faltas em março (25% de frequência), quatro em abril (0%) e três em maio (25%). Reuniões canceladas e datas fora do vínculo ficam fora do cálculo.

- **AC-5.** A regra de exibição vale a partir do mês em que o membro é marcado como não assíduo. Nesse mês e nos seguintes, enquanto estiver nessa condição, sua linha aparece somente nos meses em que houver presença registrada. Adicionar uma presença avulsa exibe a linha no mês da reunião. Nos meses sem presença, a grade oculta a linha e a frequência individual contabiliza as faltas conforme AC-3. A mudança de situação preserva a exibição dos meses anteriores.

- **AC-6.** Durante o preenchimento de janeiro a dezembro, a grade também oculta os não assíduos nos meses anteriores à implantação. A equipe pode selecionar um membro vinculado à célula na data da reunião e registrar sua presença avulsa. Sua linha aparece no mês com presença e as faltas continuam a ser computadas nos demais meses do vínculo. A exceção permanece até Lucas solicitar sua retirada. Depois disso, a grade anterior à implantação volta a exibir os membros vinculados no período. A regra definitiva usa o mês original da implantação e preserva todos os lançamentos.

## Revisão

Lucas aprovou AC-1 a AC-5 e confirmou a opção 2 para a exceção temporária descrita em AC-6.

### Nota de mudança — lançamento pela linha do membro (05/12/2026)

Lucas confirmou a troca do seletor de reunião e membro pela escolha do membro uma única vez. Em **Adicionar presença avulsa**, selecionar a pessoa abre sua linha na grade do mês. A seleção apenas abre a linha. Cada checkbox salva a presença da reunião correspondente. Ao reabrir o relatório, o membro não assíduo aparece se houver presença registrada. A marcação em lote alcança somente linhas abertas com reunião elegível.

O ajuste é localizado na consulta e no template da grade. A rota de gravação, as regras de vínculo, a exceção de 2026 e o cálculo de frequência continuam os mesmos. O teste de regressão cobre a opção única por pessoa, a linha inicialmente oculta e a persistência da frequência.
