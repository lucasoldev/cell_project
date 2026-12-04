# Edição do nome em Membros — Plano técnico

**Especificação aprovada:** [spec.md](./spec.md)

## Formulário e gravação

Para AC-1 e AC-3, usar um formulário próprio na MemberUpdateView, com os campos do membro e um campo de texto derivado de Person.full_name. Exibir o nome da pessoa vinculada como valor inicial em member_update.html. O formulário de criação continua responsável pela seleção inicial da pessoa.

Para AC-2 e AC-4, obter a pessoa pelo vínculo do membro carregado pela rota. Validar o formulário inteiro antes de salvar e gravar membro e nome na mesma transação. Atualizar somente o nome e a data de atualização da pessoa quando o nome mudar. A solução usa as tabelas existentes e dispensa migração.

## Verificação

Exercitar a rota de edição com nome inicial, homônimo, edição apenas de observações e dados inválidos. Verificar a identidade dos registros após salvar. Executar pytest, Ruff nos arquivos Python alterados e a checagem do Django.

## Revisão

Lucas aprovou a especificação e autorizou preparar o plano e implementar em 04/12/2026.
