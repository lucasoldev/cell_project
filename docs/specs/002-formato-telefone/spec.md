# Formato de telefone nos cadastros

**Status:** Concluída

**Revisor e data de aprovação:** Lucas, 03/12/2026

## Problema e objetivo

A equipe vê o mesmo tipo de telefone com pontuações diferentes. Na consulta ao cadastro, os 12 registros continham 11 dígitos e oito já usavam o padrão solicitado. O objetivo é exibir DDD entre parênteses, seguido de cinco dígitos, hífen e quatro dígitos, sem espaço.

## Escopo e critérios de aceitação

- **AC-1.** Um telefone como `11912345678` aparece como `(11)91234-5678` nas telas que exibem o contato de pessoas, membros, visitantes, anfitriões e lideranças, inclusive no Django Admin.
- **AC-2.** O cadastro e a edição aceitam os 11 dígitos com ou sem a pontuação usual. Ao consultar ou reabrir o cadastro, o usuário vê o padrão solicitado.
- **AC-3.** A apresentação dos telefones existentes preserva todos os dígitos e a ordem. Reabrir e salvar um telefone já formatado mantém a mesma apresentação.
- **AC-4.** Para números com outra quantidade de dígitos, preservar o valor informado, inclusive para telefones fixos.

## Revisão

Lucas aprovou o escopo e os critérios AC-1 a AC-4 em 03/12/2026.
