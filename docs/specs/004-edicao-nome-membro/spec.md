# Edição do nome em Membros

**Status:** Concluída

**Revisor e data de aprovação:** Lucas, 04/12/2026

## Problema e escopo

Ao editar um membro, a equipe encontra um seletor que oferece apenas pessoas que ainda não são membros. A pessoa vinculada fica fora da lista e a tela exige uma seleção para salvar. A mudança abrange a tela Membros → Editar e a atualização do nome da pessoa vinculada. A criação de membros e as demais telas de edição ficam fora do escopo.

## Requisitos e critérios de aceitação

- **AC-1.** Ao abrir a edição, o campo de texto exibe o nome completo atual e permite digitá-lo livremente, sem listar outras pessoas.
- **AC-2.** Ao corrigir o nome e salvar, a consulta do membro e a da pessoa mostram o nome corrigido. O membro continua vinculado ao mesmo cadastro, inclusive quando outra pessoa tem o nome digitado.
- **AC-3.** É possível alterar apenas os dados do membro e salvar com o nome que já veio preenchido, sem selecionar uma pessoa.
- **AC-4.** Ao enviar o nome vazio ou outro campo inválido, a tela indica o erro e preserva os dados já gravados do membro e da pessoa.

## Revisão

Critérios aprovados por Lucas em 04/12/2026.
