# Requirements Document: identidade visual do EduTrilha Tutor

> Status: aprovado em 08/12/2026. O design espera a consolidação de dados e deploy.

## Introduction

O fork passa a se apresentar como **EduTrilha Tutor**, com a mesma cara do
EduTrilha. Hoje a tela mistura duas marcas: "DeepTutor" (do upstream) e "Meu
Tutor EPT" com o logotipo do Observatório (customização anterior do fork).

A referência é o frontend do EduTrilha (`sis2tea-frontend`):

| Elemento | Valor |
|---|---|
| Símbolo | "E" em degraus, branco, num quadrado arredondado com degradê `#1E40AF` → `#3B82F6` (`public/favicon.svg`) |
| Logotipo | símbolo + "EduTrilha", peso 900, `#0F172A` (`public/logo.svg`) |
| Cor principal | azul `#2563EB`, com escala de `#EFF6FF` a `#1E3A8A` (`src/index.css`) |
| Neutros | escala slate; fundo `#F8FAFC`, texto `#0F172A` |
| Estados | sucesso `#10B981`, atenção `#F59E0B`, erro `#EF4444` |
| Login | fundo escuro azul e índigo com ondas (`public/login-bg.svg`), cartão branco |

**Incluído:** nome, logotipo, ícones, cores, tela de login e de cadastro,
rodapé e página "Sobre".

**Excluído:** reorganizar menus ou telas, mudar a fonte, esconder
funcionalidades, habilitar o login (spec própria) e renomear pacotes, comandos
ou variáveis (`deeptutor`).

## Glossary

- **Tutor**: a interface web do fork.
- **Marca**: o nome "EduTrilha Tutor", o símbolo e o logotipo.
- **Tema_Padrao**: o tema claro que a pessoa vê sem ter escolhido outro.
- **Upstream**: o projeto original HKUDS/DeepTutor.

## Requirements

### Requisito 1: Um nome só

**User Story:** Como professor, quero ver sempre o mesmo nome, para saber que estou no EduTrilha.

#### Critérios de Aceitação

1. THE Tutor SHALL exibir "EduTrilha Tutor" no título da aba, na barra lateral, no login, no cadastro, no rodapé e na página "Sobre".
2. WHILE o idioma for português, THE Tutor SHALL não exibir "DeepTutor" nem "Meu Tutor EPT" nos textos da interface, exceto no crédito do Requisito 5.

### Requisito 2: Símbolo e ícones

**User Story:** Como professor, quero reconhecer o símbolo do EduTrilha.

#### Critérios de Aceitação

1. THE Tutor SHALL usar o símbolo do EduTrilha no favicon, no ícone de atalho do celular, na barra lateral, na tela de carregamento e na tela inicial do chat.
2. THE Tutor SHALL deixar o logotipo legível nos temas claros e escuros.
3. THE Tutor SHALL não exibir o logotipo nem a marca-d'água do Observatório.

### Requisito 3: Cores

**User Story:** Como professor, quero que o Tutor e o EduTrilha pareçam o mesmo produto.

#### Critérios de Aceitação

1. THE Tema_Padrao SHALL usar o azul `#2563EB` como cor principal e os neutros do EduTrilha.
2. WHERE a pessoa escolher outro tema, THE Tutor SHALL usar o azul no lugar do terracota como cor principal.
3. THE Tutor SHALL manter contraste de pelo menos 4,5:1 entre texto e fundo em botões e links.

### Requisito 4: Entrada

**User Story:** Como professor, quero que a tela de entrada seja familiar.

#### Critérios de Aceitação

1. THE telas de login e cadastro SHALL usar o fundo e o cartão do login do EduTrilha.
2. THE rodapé SHALL não exibir links de redes sociais sem destino.

### Requisito 5: Crédito e manutenção

**User Story:** Como mantenedor, quero a marca nova sem perder o upstream.

#### Critérios de Aceitação

1. THE página "Sobre" SHALL informar que o Tutor é baseado no DeepTutor, e o arquivo `LICENSE` (Apache 2.0) SHALL permanecer.
2. THE customização SHALL concentrar nome, cores e imagens em arquivos do fork, editando o mínimo de arquivos do Upstream.
3. WHEN os testes e o build do frontend forem executados THEN THE Tutor SHALL passar sem falhas novas.

## Decisões a confirmar

1. **Nome:** "EduTrilha Tutor" por inteiro, com "Tutor" em azul para distinguir do EduTrilha.
2. **"Meu Tutor EPT" e o Observatório saem por completo.** Se o Observatório precisar aparecer como instituição, entra só na página "Sobre".
3. **Os temas "dark" e "glass" continuam disponíveis**; só a cor principal do escuro muda.
