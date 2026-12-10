# Implementation Plan: identidade, boas-vindas e escola do professor

> Status em 10/12/2026: **rascunho para aprovação**. Nada implementado.
> Dependência: Ficha do professor (escola, rede, turmas, estação) para os itens marcados com (F).

## Tasks

- [ ] 1. Cabeçalho sutil (nome · perfil; escola quando houver (F))
  - [ ] 1.1 `useIdentidade`: status de login + Ficha, com queda graciosa
  - [ ] 1.2 `CabecalhoIdentidade` + uma linha no cabeçalho; menu com Sair e a nota da integração
  - [ ] 1.3 Testes: sem escola, nome longo, menu recolhido, sem CPF/e-mail na tela
- [ ] 2. Saudação
  - [ ] 2.1 Saudação com o primeiro nome (não depende da Ficha)
  - [ ] 2.2 (F) Turma sorteada + banco de conteúdos por etapa; "Outra ideia"; botões que preenchem o compositor
  - [ ] 2.3 Testes: sorteio estável, queda sem Ficha, nenhum dado de estudante, nenhuma chamada ao modelo
- [ ] 3. Rodapé
  - [ ] 3.1 Link do EduTrilha com tooltip (lista em overlay); teclado
  - [ ] 3.2 Confirmar a lista de recursos com o Thiago
- [ ] 4. Entrada única
  - [ ] 4.1 Pedido ao EduTrilha (troca de código de uso único) em `pedido-ao-edutrilha-acesso-do-tutor.md`
  - [ ] 4.2 Quando existir: botão que pede o código e abre o EduTrilha
- [ ] 5. (F) Tela de usuários do admin
  - [ ] 5.1 `GET /api/edutrilha/usuarios` paginada, com busca e filtros de escola e rede, permissões no servidor
  - [ ] 5.2 Tela com aviso da integração, filtros e paginação; "—" quando faltar dado
  - [ ] 5.3 Testes: paginação, busca, filtros, permissão (gestor escolar só a própria escola), nenhum dado de estudante
- [ ] 6. Metáfora das estações
  - [ ] 6.1 Revisar tokens e textos para "estação atual → próxima estação"; sem linha contínua
  - [ ] 6.2 Aplicar no selo da turma e na saudação quando houver estação (F)
- [ ] 7. Conferência
  - [ ] 7.1 Testes da web, `tsc`, `architecture:check`, `i18n:check`
  - [ ] 7.2 Registrar as ligações no `como-estender-o-fork.md`; publicar só com confirmação

## Ordem sugerida
Sem a Ficha: 1 (nome e perfil), 2.1, 3 e 6.1. Com a Ficha: 1 (escola), 2.2, 5 e 6.2. 4 depende do EduTrilha.
