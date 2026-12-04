# Período de participação na célula e frequência mensal

**Status:** Concluída  
**Revisor/aprovador:** Lucas  
**Data da revisão:** 03/12/2026

## Problema e contexto

O vínculo entre membro e célula já registra início, término opcional e situação. A grade mensal seleciona quem está ativo hoje. Assim, uma saída pode ocultar a participação em meses anteriores, e reuniões anteriores à entrada podem reduzir o percentual do membro.

## Usuário e resultado esperado

A equipe que acompanha as células precisa registrar saídas e transferências após uma multiplicação e consultar a frequência de cada pessoa durante sua participação em cada célula.

## Objetivos e escopo

A mudança abrange o cadastro e a consulta do vínculo e a grade mensal de frequência por célula. Transferências usam o cadastro existente do membro e um vínculo para cada período. Transferência automática, mudanças nas regras de visitantes e revisão de outros indicadores ficam fora desta proposta.

## Requisitos e critérios de aceitação

- **AC-1 — Vínculo em andamento.** O formulário apresenta “Data de saída da célula” como campo opcional. Para um vínculo ativo sem saída, a consulta mostra, por exemplo, “31/01/2026 até o momento”.
- **AC-2 — Saída e transferência.** Ao encerrar o vínculo com uma data de saída, a consulta mostra as datas de entrada e saída. Ao registrar a entrada na célula de destino, a equipe consegue consultar os dois períodos para a mesma pessoa. A saída deve ser igual ou posterior à entrada. Ao desativar o vínculo sem informar a saída, vale a regra atual de usar a data do encerramento.
- **AC-3 — Histórico.** Ao consultar um mês anterior à transferência, a grade da célula de origem mostra o membro e as presenças correspondentes à sua participação naquele período, mesmo que o vínculo esteja encerrado.
- **AC-4 — Percentual individual.** A grade conta as reuniões realizadas durante a participação do membro naquela célula. Se houve quatro reuniões no mês, duas durante o vínculo e uma presença nessas duas, a grade mostra 50%. Datas fora do período ficam identificadas como não aplicáveis, inclusive ao marcar presenças em grupo.

## Restrições

Preservar os vínculos e os lançamentos históricos já cadastrados.

## Limites do período

A data de entrada é o primeiro dia de participação e a data de saída é o último. Reuniões realizadas em qualquer um desses dias entram no cálculo.

## Revisão

Lucas aprovou os critérios e a inclusão das duas datas no período em 03/12/2026.
