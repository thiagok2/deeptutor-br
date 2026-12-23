# Tasks: rodapé, entrada automática no EduTrilha e página Sobre

- [x] 1. Link do Observatório no rodapé
- [x] 2. EduTrilha: porta `POST /api/auth/entrada-pelo-tutor` + testes (bilhete bom, vencido, repetido, assinatura
      errada, pessoa inativa, troca de senha pendente, segredo vazio = 404, login de hoje intacto). A rota entrou
      como pública, com motivo, nos inventários de rotas (`test_autorizacao`, `test_lista_de_permissao`) e como ato
      em `tests/verificacao/padroes.py`. Suíte inteira: só as 6 falhas que já existiam antes.
- [x] 3. EduTrilha: tela `/entrar-pelo-tutor` + teste
- [x] 4. Tutor: `POST /api/edutrilha/entrada` + testes (vinculada, não vinculada, sem segredo; bilhete sem CPF)
- [x] 5. Tutor: clique do rodapé abrindo a aba já logada
- [x] 6. Teste de ponta a ponta local (23/12): Tutor local ligado ao EduTrilha de demonstração; a professora entra no
      Tutor, abre o EduTrilha e cai logada no painel; o mesmo bilhete de novo é recusado e vai para o login.
- [x] 7. Prints (Observatório público, EduTrilha local com demonstração, Tutor local) e página Sobre
      (`web/public/sobre/*.webp`). De quebra: o cabeçalho de identidade corta antes do logo central (com duas
      escolas de nome longo ele passava por cima do logo em 1280px).
- [x] 7b. 23/12: bloco "Em destaque" no Sobre (EduTrilha Diagnóstico e Tutor gestor, só texto) + teste (requisito 4)
- [x] 7c. 23/12: Sobre por sistema, pública em /sobre (/about redireciona), SEO, robots e sitemap + testes (requisito 5)
- [x] 7d. 23/12: prints novos (diagnostico, tutor-gestor, 5 do Observatório público) e galeria + teste (requisito 6)
- [x] 7e. 23/12: carrosséis em todas as funções (17 telas novas), seção de IA, números do Observatório + teste (requisito 7)
- [ ] 8. Commits separados (Tutor no develop; EduTrilha num ramo próprio), só com ok
- [ ] 9. Produção: segredo nos dois servidores no Coolify, só com ok
