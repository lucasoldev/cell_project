# Endereço residencial opcional — Especificação

**Status:** Concluída

**Revisor/aprovador:** Usuário solicitante

**Data da revisão:** 10/12/2026

## Problema e contexto

O cadastro da pessoa exige um endereço em texto livre. Quem registra um visitante pode desconhecer esse dado e preencher o campo com texto fictício para conseguir salvar.

## Usuário e resultado esperado

Quem cadastra pessoas e registra vínculos consegue concluir essas ações mesmo quando desconhece o endereço residencial.

## Objetivos

- Permitir que o cadastro reflita o que a pessoa informou, inclusive quando deixou o endereço em branco.

## Escopo

### Incluído

- Endereço residencial no cadastro e na edição da pessoa, inclusive nos fluxos de visitante, membro da igreja e membro da célula.

### Fora de escopo

- Validação do conteúdo do endereço, saneamento de dados antigos e alterações nos endereços de anfitriões ou locais de reunião.

## Requisitos funcionais

- **RF-1:** O preenchimento do endereço residencial é facultativo na criação e na edição da pessoa.
- **RF-2:** A ausência do endereço é uma condição válida em qualquer vínculo e não gera pendência cadastral.

## Critérios de aceitação

- **AC-1:** Com os demais dados obrigatórios válidos, é possível cadastrar uma pessoa como visitante deixando o endereço residencial em branco.
- **AC-2:** Com os demais requisitos do vínculo atendidos, uma pessoa sem endereço pode ser registrada como membro da igreja e vinculada como membro de uma célula.
- **AC-3:** Na edição do cadastro, é possível informar o endereço posteriormente, alterá-lo ou deixá-lo em branco e salvar. Ao reabrir o cadastro, o campo reflete a última edição.
- **AC-4:** O cadastro de uma pessoa sem endereço não exibe pendência por esse motivo.

## Restrições e requisitos não funcionais

- Preservar endereços já informados nos cadastros existentes.

## Premissas

- O usuário confirmou que nenhuma atividade exige o endereço residencial.

## Perguntas em aberto

Nenhuma.

## Revisão

- **Decisão:** Aprovada pelo usuário na conversa.
- **Comentários e ajustes solicitados:** Nenhum.
