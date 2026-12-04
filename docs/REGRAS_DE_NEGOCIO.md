# Regras de negócio do Cell Project

Referência para quem cadastra pessoas, acompanha as células e preenche as reuniões. Revisão de 4 de dezembro de 2026, com base nas regras do sistema e nas especificações aprovadas.

## Pessoa, membro e vínculo com a célula

| Conceito | O que representa | Exemplo |
| --- | --- | --- |
| Pessoa | Cadastro que identifica o indivíduo e reúne seus dados pessoais. | Corrigir o nome de Ana atualiza o nome usado nos cadastros vinculados a ela. |
| Membro | Perfil da pessoa na igreja, com data de entrada e situação de assiduidade. Cada pessoa pode ter um perfil de membro. | Ana pode estar marcada como inativa por frequentar as reuniões ocasionalmente. |
| Vínculo com a célula | Período em que o membro pertence a determinada célula, com início, eventual saída e função opcional. | Ana pode continuar vinculada à mesma célula mesmo depois de um mês inteiro sem comparecer. |
| Presença | Comparecimento de um membro a uma reunião específica. | Lançar a presença de Ana em 12 de maio conta para aquela reunião e conserva sua situação e seu vínculo. |

### Cadastro e edição

- O cadastro de pessoa pede nome completo, endereço, gênero, estado civil, nascimento e telefone. As observações são opcionais. Pessoas com o mesmo nome podem ter registros distintos.
- Na criação de membro, a equipe escolhe uma pessoa que ainda não tenha esse perfil. Em **Membros → Editar**, o nome abre preenchido e pode ser corrigido. O sistema salva a correção na mesma pessoa, inclusive quando existe um homônimo. Se houver erro de validação, os dados anteriores são preservados.
- Um telefone de 11 dígitos, como `11912345678`, aparece como `(11)91234-5678`. O cadastro aceita os separadores usuais. Telefones com outras quantidades de dígitos conservam a representação informada. Salvar outro campo preserva o telefone já armazenado. [Cadastro de pessoas](../person/models.py) · [Edição de membro](specs/004-edicao-nome-membro/spec.md) · [Formato de telefone](specs/002-formato-telefone/spec.md)

## Estrutura da igreja e locais

| Cadastro | Regras |
| --- | --- |
| Área | As cores disponíveis são vermelha, amarela, azul, verde e branca. Cada cor identifica uma única área. Marcar uma área como MAG define sua cor como vermelha. |
| Célula | Pertence a uma área. Na área MAG, a ramificação é obrigatória e pode ser MAG, OW ou A2. Nas demais áreas, o cadastro rejeita uma ramificação MAG. O campo CGSBC é opcional. |
| Anfitrião | Associa uma pessoa a um endereço completo. Uma pessoa pode ter mais de um endereço de anfitrião. |
| Local de célula | Pertence a uma célula, tem endereço e situação ativa ou inativa. O anfitrião é opcional. A tela de criação oferece anfitriões que ainda não tenham um local cadastrado naquela célula. |
| Consulta da área | O total de membros soma os vínculos ativos das células da área. O total de reuniões do mês considera as reuniões realizadas nessas células. |

Fontes da estrutura e das contagens. [Áreas](../areas/models.py) · [Ramificações](../mag_branches/models.py) · [Células](../cells/models.py) · [Anfitriões](../hosts/models.py) · [Locais](../cell_locations/models.py) · [Seleção de anfitrião](../cell_locations/templates/cell_location_create.html) · [Consulta da área](../areas/views.py)

## Participação e transferência entre células

- Membros assíduos e não assíduos podem pertencer à célula. A equipe informa a data de início e pode atribuir uma função. O sistema permite um vínculo ativo por combinação de membro e célula.
- A data de saída pode coincidir com a de entrada ou ser posterior. Ao encerrar um vínculo sem informar a saída, o sistema preenche a data do dia. As duas datas contam para a frequência.
- O vínculo termina quando o membro se transfere para outra célula ou se desliga da igreja. Na transferência, a equipe encerra o período na origem e registra a entrada no destino, usando o mesmo membro. O histórico continua consultável na célula de origem.
- Meses de ausência mantêm o vínculo aberto. Se houver uma saída efetiva e um retorno posterior à mesma célula, registra-se um novo período. As reuniões do intervalo entre os dois períodos ficam fora da frequência individual. [Período na célula](specs/001-periodo-na-celula/spec.md) · [Regras do vínculo](../cell_members/models.py)

## Calendário e reuniões

- O calendário admite um evento por data, com um dos tipos cadastrados: Célula, Livre ou MAG. Cada tipo é único. Já a reunião é identificada pela **célula e pela data**. Assim, duas células podem se reunir no mesmo dia.
- Uma reunião exige um local ativo da própria célula. A associação com um evento do calendário é opcional. Quando houver associação, as datas da reunião e do evento devem coincidir.
- Uma reunião só pode ser marcada como realizada em data igual ou anterior à atual. O relatório de frequência considera apenas reuniões realizadas. [Tipos de evento](../event_types/models.py) · [Calendário](../calendar_events/models.py) · [Reuniões](../cell_meetings/models.py)

## Presença, faltas e frequência mensal

1. **Quais reuniões contam?** Cada reunião realizada naquela célula em uma data abrangida pelo vínculo do membro conta uma vez. A grade indica “Não se aplica” para datas fora do período, inclusive em transferências no meio do mês.
2. **Como lançar?** A equipe pode marcar ou desmarcar uma presença na grade. O botão **Todos** marca os membros exibidos e elegíveis para aquela reunião. Há um único lançamento por membro e reunião. Repetir a marcação conserva o total de presentes.
3. **Como contar as faltas?** Cada reunião elegível sem presença registrada conta como uma falta individual. É possível corrigir a frequência depois. O motivo de falta é opcional e um lançamento de presença deve ter esse campo vazio.
4. **Como calcular o percentual?** Dividem-se as presenças pelas reuniões elegíveis do membro e multiplica-se por 100. Se ocorreram quatro reuniões, mas apenas duas durante o vínculo, uma presença dá **50%**. Se nenhuma reunião for elegível, a grade apresenta um travessão.
5. **O que significa “Fiel”?** No resumo mensal por membro, célula, ano e mês, essa classificação exige pelo menos uma reunião elegível e frequência igual ou superior a **75%**. Com zero reuniões, o resumo registra 0% e deixa a classificação desmarcada. A classificação mensal é calculada. A situação de assiduidade no cadastro é definida pela equipe.

A grade recalcula o mês a partir das reuniões e dos vínculos. A listagem **Frequências Mensais** consulta os resumos já gravados. O salvamento de uma presença na grade atualiza o lançamento e o total da reunião. [Grade e gravação](../cell_meetings/views.py) · [Validação de presença](../meeting_attendances/models.py) · [Cálculo mensal](../monthly_attendances/models.py) · [Consulta de resumos](../monthly_attendances/views.py)

### Membros não assíduos e presença avulsa

A partir do mês em que o membro é marcado como não assíduo, sua linha fica oculta nos meses em que ele não tem presença, enquanto estiver nessa condição. **Adicionar presença avulsa** permite escolher a reunião e o membro que pertencia àquela célula na data. A linha passa a aparecer naquele mês, com todas as reuniões elegíveis. Se a equipe corrigir a última presença para falta, a linha volta a ficar oculta. As faltas continuam contando, inclusive nos meses inteiros sem comparecimento.

Exemplo de um membro não assíduo com vínculo contínuo e quatro reuniões elegíveis por mês:

| Mês | Presenças | Faltas | Frequência | Linha na grade |
| --- | ---: | ---: | ---: | --- |
| Março | 1 | 3 | 25% | Visível |
| Abril | 0 | 4 | 0% | Oculta |
| Maio | 1 | 3 | 25% | Visível |

A situação é registrada por mês. Alterações no mesmo mês atualizam a situação daquele mês. Uma mudança em um mês posterior preserva o histórico anterior. No formulário separado de **Presenças em Reuniões**, o seletor oferece membros ativos. Para lançar a presença de um não assíduo, use a opção avulsa na grade mensal. [Regra aprovada](specs/005-frequencia-nao-assiduos/spec.md) · [Histórico mensal](../members/models.py) · [Formulário de presenças](../meeting_attendances/forms.py)

### Exceção temporária para preencher as planilhas de 2026

O histórico mensal começou em **dezembro de 2026** na implantação local. Enquanto a exceção estiver ligada, as planilhas de **janeiro a novembro de 2026** usam a situação **atual** do cadastro para ocultar os não assíduos e oferecê-los para presença avulsa. Dezembro de 2026 e os meses posteriores usam a situação registrada no histórico mensal.

Quando Lucas solicitar a retirada da exceção, os meses anteriores à implantação voltarão a mostrar quem tinha vínculo no período. As presenças lançadas, as datas dos vínculos e a contagem das faltas serão preservadas. [Plano aprovado](specs/005-frequencia-nao-assiduos/plan.md) · [Registro da implantação](specs/005-frequencia-nao-assiduos/tasks.md)

## Visitantes

Cada visita registra uma pessoa, uma célula e uma data. A mesma pessoa pode ter várias visitas. O campo **Tornou-se membro** registra essa informação na visita. A criação do perfil de membro é feita no cadastro de membros.

A grade inclui as visitas da célula ocorridas no mês consultado. As linhas dos visitantes servem para consulta. As marcações, os totais de presença por reunião e os percentuais individuais da grade consideram os membros. [Cadastro de visitas](../visitors/models.py) · [Operações de visitantes](../visitors/views.py) · [Grade mensal](../cell_meetings/views.py)

## Lideranças e ministérios

Uma liderança vincula uma **pessoa** a um cargo e a um período. O cargo define o nível de hierarquia e quais vínculos organizacionais são obrigatórios.

| Nível | Cargo | Vínculo exigido |
| ---: | --- | --- |
| 1 | Pastor | Área e célula opcionais |
| 2 | Supervisor de Área | Área |
| 3 | Supervisor de Célula | Pelo menos uma área ou uma célula |
| 4 | Facilitador | Célula |
| 5 | Auxiliar | Célula |

Cada cargo tem título único. O término de uma liderança pode coincidir com o início ou ser posterior. Ao desativá-la sem data de término, o sistema registra a data do dia. [Cargos e níveis](../leadership_roles/models.py) · [Regras de liderança](../leaderships/models.py)

Cada ministério tem nome único. Para salvar uma participação em ministério, o membro precisa estar ativo no cadastro geral. Essa exigência também é verificada ao editar a participação. Pode haver um vínculo ativo por membro e ministério. O término deve ser igual ou posterior ao início. Ao desativar a participação sem uma data de término, o sistema usa a data do dia. [Ministérios](../ministries/models.py) · [Participação em ministério](../member_ministries/models.py)

## Leitura dos indicadores do painel

O projeto define “célula ativa” como uma célula com pelo menos um local ativo. O indicador de membros ativos conta cadastros de membros marcados como ativos. A contagem por célula usa os vínculos ativos e, portanto, pode incluir membros não assíduos. Para conversão de visitantes, a rotina divide os registros de visita marcados como “Tornou-se membro” pelo total de registros de visita desde o início do mês. Uma pessoa com mais de uma visita pode contribuir mais de uma vez.

Há uma limitação na página inicial: a rota principal renderiza o painel diretamente, sem chamar a rotina que calcula esses indicadores. Por isso, a definição de um indicador no código, por si só, não garante que seu valor esteja preenchido na página inicial. [Cálculos do painel](../app/views.py) · [Rota da página inicial](../app/urls.py)
