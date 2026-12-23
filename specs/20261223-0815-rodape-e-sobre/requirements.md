# Requirements: rodapé com EduTrilha e Observatório, entrada automática no EduTrilha e página Sobre (23/12/2026)

## Introduction
O rodapé do Tutor tem um link "EduTrilha ↗" que abre a tela de login do EduTrilha, mesmo para quem acabou de entrar
no Tutor com a conta do EduTrilha. Thiago quer que, logado no Tutor, a pessoa caia no EduTrilha já logada; que o
rodapé tenha também o link do Observatório; e que a página Sobre apresente as outras soluções (EduTrilha e
Observatório) com texto e imagens.

Hoje não existe entrada sem senha no EduTrilha (`sis2tea-backend/app/api/auth.py` só tem `POST /api/auth/login`
com CPF e senha), e o Tutor não guarda o token do EduTrilha (regra da spec 20261208-2340-login). A entrada
automática exige uma porta nova **no EduTrilha** e um segredo combinado entre os dois servidores.

## Glossary
- **Bilhete de entrada:** texto assinado pelo Tutor com o segredo combinado, dizendo "esta pessoa do EduTrilha está
  logada no Tutor agora". Vale por 60 segundos e uma vez só.
- **Segredo combinado:** chave guardada só na configuração dos dois servidores (Coolify), nunca no código nem no
  navegador.

## Requirements

### Requisito 1: link do Observatório no rodapé
1. O rodapé do Tutor SHALL ter o link "Observatório ↗" para https://edutrilha.com.br/observatorio, abrindo em outra
   aba, ao lado do link do EduTrilha.
2. No celular o rodapé continua escondido (spec 20261222-2346, requisito 7).

### Requisito 2: entrar no EduTrilha já logado
**User Story:** Como professor logado no Tutor, eu quero abrir o EduTrilha sem digitar CPF e senha de novo.
1. QUANDO uma pessoa com conta vinculada ao EduTrilha clicar em "EduTrilha ↗", ENTÃO o Tutor SHALL gerar um bilhete
   de entrada e abrir o EduTrilha numa aba nova já logado com a mesma pessoa.
2. O bilhete SHALL valer por no máximo 60 segundos e uma vez só; usado ou vencido, o EduTrilha SHALL mostrar a tela
   de login normal.
3. O bilhete SHALL ir no fragmento do endereço (`#bilhete=…`), que o navegador não manda ao servidor nem grava em
   log de acesso; o EduTrilha lê o fragmento, troca pelo token dele e limpa o endereço.
4. O EduTrilha SHALL recusar o bilhete se a assinatura não conferir, se a pessoa estiver inativa ou se a pessoa
   precisar trocar a senha (aí vai para o login normal).
5. QUANDO a conta não for vinculada (administrador local, conta de teste), ENTÃO o link SHALL abrir o EduTrilha
   como hoje, na tela de login.
6. QUANDO o segredo combinado não estiver configurado em algum dos dois servidores, ENTÃO o link SHALL abrir como
   hoje, sem erro na tela.
7. O EduTrilha SHALL registrar na auditoria dele cada entrada pelo Tutor (quem e quando).
8. CPF, senha e token do EduTrilha SHALL continuar fora do bilhete: ele leva só o identificador da pessoa no
   EduTrilha, a validade e um número único.

### Requisito 3: página Sobre com as outras soluções
**User Story:** Como professor ou gestor, eu quero entender o que é o EduTrilha, o Observatório e o Tutor e como
eles se ligam.
1. A página Sobre SHALL ter uma seção para cada solução: **EduTrilha** (a plataforma da rede: Trilha do Saber,
   turmas, escola, rede, portal da família), **Observatório** (dados públicos de cada rede de Alagoas: Ideb, Saeb,
   financiamento, plano de ganho) e **EduTrilha Tutor** (o que já existe hoje), cada uma com texto curto, imagem e
   link.
2. As imagens SHALL vir de telas reais, sem nenhum dado pessoal: Observatório (dado público) e EduTrilha com dados
   de demonstração, nunca de uma rede real com nomes de alunos ou professores.
3. A página SHALL funcionar no celular (uma coluna) e no computador.
4. A página SHALL dizer como as três se ligam: o EduTrilha guarda as pessoas e as turmas; o Observatório mostra os
   números públicos; o Tutor conversa com o professor e o gestor a partir dos dois.
5. A página SHALL usar só os nomes públicos (EduTrilha, Observatório, EduTrilha Tutor); nenhum nome interno de
   sistema ou repositório (como `sis2tea`) SHALL aparecer.

### Requisito 4: duas funções em destaque (pedido de 23/12/2026)
**User Story:** Como visitante da página Sobre, eu quero conhecer duas funções importantes das soluções: o
EduTrilha Diagnóstico e o Tutor gestor.
1. A página Sobre SHALL ter um bloco "Em destaque", depois das três soluções, com duas seções só de texto (sem tela,
   por decisão do Thiago): **EduTrilha Diagnóstico** (a Trilha do Saber: avaliação diagnóstica no papel, na escala
   do Saeb, cartão-resposta lido por foto, conferência das questões pela rede, estação-alvo) e **Tutor gestor** (o
   parceiro da rede do gestor: Maceió, Murici, Palmeira dos Índios ou Alagoas; base revisada e Observatório, sem
   internet; alterna "Como gestor" e "Como professor").
2. O texto SHALL citar só o que já existe; o co-writer do gestor (adiado) não entra.

### Requisito 5: Sobre por sistema, pública e indexável (pedido de 23/12/2026, tarde)
1. A página SHALL ter uma caixa por sistema: **EduTrilha** (Gestão escolar e EduTrilha Diagnóstico lado a lado),
   **EduTrilha Tutor** (Tutor professor e Tutor gestor lado a lado) e **Observatório da Educação** (caixa própria).
   Substitui o bloco "Em destaque" do requisito 4.
2. A página SHALL abrir sem login, em `/sobre`, renderizada no servidor; `/about` SHALL redirecionar (308) para lá e o
   rodapé SHALL apontar para `/sobre`. Só `/sobre`, `/robots.txt` e `/sitemap.xml` saem da trava de login.
3. SEO: título e descrição próprios, palavras-chave, URL canônica, Open Graph, dados estruturados (schema.org:
   Organization, WebPage e as três soluções), `robots.txt` liberando só `/sobre` e `sitemap.xml` com ela.

### Requisito 6: imagens de cada função e galeria do Observatório (23/12/2026)
1. EduTrilha Diagnóstico e Tutor gestor SHALL ter a sua tela, da base de demonstração (Resultado da escola na Trilha
   do Saber, sem nome de estudante; a tela inicial do gestor com o Parceiro do Gestor de Maceió).
2. O Observatório SHALL mostrar várias telas numa galeria: uma grande e as miniaturas numa fileira embaixo (rolando de
   lado no celular), clicáveis: Início, Resultados (Ideb de Maceió), Rede e profissionais, Demografia e Financiamento.
   O Plano de ganho fica de fora (é prévia, para o gestor).

### Requisito 7: carrossel em todas as funções, IA em destaque e números do Observatório (23/12/2026)
1. Cada função SHALL ter um carrossel de telas (setas, miniaturas e "N de M"): Gestão escolar (painel da escola, da
   rede, do professor, turmas, frequência), EduTrilha Diagnóstico (resultado da escola, painel da avaliação, acerto
   por descritor, avaliações da rede, banco de itens), Tutor professor (tela inicial, folha do aluno, folha do
   professor) e Tutor gestor. Com uma tela só, sem miniaturas.
2. A página SHALL apresentar a inteligência artificial com força (título, chamada e abertura) e ter a seção "Como a
   inteligência artificial do Tutor funciona": LLM, RAG, engenharia de contexto, prompts de especialista, trabalho em
   segundo plano e dados só de leitura. Sem nome de modelo ou fornecedor (podem mudar).
3. O Observatório SHALL citar cerca de 20 fontes públicas e centenas de gigabytes de dados processados, todos abertos.

## Fora do escopo
- Entrada automática no sentido contrário (do EduTrilha para o Tutor).
- Login automático no Observatório, que é público.
