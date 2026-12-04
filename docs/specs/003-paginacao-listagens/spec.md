# Paginação nas listagens do painel

**Status:** Rascunho

**Revisor e data de aprovação:** Pendentes

## Problema e objetivo

A equipe precisa alcançar todos os registros de uma busca. A tela de eventos limita a consulta a 15 por página, mas o rodapé exibe sempre a primeira página e desabilita os links. Outras dez listagens carregam a consulta inteira e também exibem controles fixos. Uma base pequena mascara os dois problemas.

## Escopo

As 14 listagens de registros do painel Django: áreas, pessoas, membros, anfitriões, visitantes, células, locais de célula, membros de célula, lideranças, ministérios de membros, eventos do calendário, reuniões, presenças em reuniões e frequências mensais. O escopo se limita às listas, excluindo o Django Admin, os seletores e a grade mensal de frequência.

## Critérios de aceitação

- **AC-1.** A listagem usa 15 registros por página, preservando os 20 da frequência mensal. Com 38 eventos, os intervalos do calendário são 1 a 15, 16 a 30 e 31 a 38, todos com total 38.
- **AC-2.** Cada rodapé informa o intervalo de registros e a página atual. Primeira, anterior, próxima e última página levam aos destinos indicados, mantendo os filtros, inclusive valores com espaços e caracteres como &. O total corresponde à consulta filtrada.
- **AC-3.** Em buscas vazias, a contagem é zero. Em uma única página, o intervalo cobre os resultados disponíveis. Nos limites da paginação, apenas os destinos disponíveis podem ser acionados. Ao percorrer uma consulta estável, cada registro aparece uma vez, inclusive quando há empate na ordenação.
- **AC-4.** A suíte automatizada identifica as listagens publicadas no painel e verifica a paginação com dados de teste suficientes para exceder o limite, independentemente da quantidade cadastrada no ambiente de uso. Uma listagem nova sem paginação deve ser sinalizada.

## Revisão

Aguardando aprovação dos critérios para elaboração do plano técnico.
