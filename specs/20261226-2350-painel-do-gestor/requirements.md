# Requirements: Painel do gestor e acesso ao parceiro de normas

Status: aprovado em 26/12/2026 (com as respostas assumidas).

## Introdução

O parceiro de normas (spec 20261226-2234) já existe para Maceió e Alagoas, e o catálogo (`parceiros_normas.json`) libera para
docente, gestor escolar e gestor da rede. Falta o professor achá-lo fácil e o gestor ter uma tela inicial própria, como o
administrador ganhou na spec 20261226-2200 (`/painel`).

O que já existe e é reaproveitado:
- Botão "Normas e regras da rede" (`LinkDasNormas`), hoje uma pílula pequena embaixo da caixa da turma, só quando a rede tem
  parceiro de normas (não aparecia porque o catálogo estava vazio até 26/12).
- Uso por conta: tokens de cada resposta em `usage.sqlite3` (tabela `llm_calls`, desde 11/12); conversas e mensagens em
  `chat_history.db` (tabelas `sessions` e `messages`).
- Alcance: quais contas são da rede do gestor (`na_rede_do_ator`, a mesma regra da Ficha e da cota).

## Glossário

- **Painel do gestor**: a página inicial do gestor (da rede ou da escola), com números e botões de ação.
- **Alcance**: gestor da rede → professores e gestores das escolas da sua rede; gestor escolar → os da sua escola.
- **Conversa**: uma sessão de chat. **Resposta**: uma mensagem do Tutor. **Tokens**: soma de entrada e saída das chamadas ao modelo.
- **No geral**: o total de todo o EduTrilha Tutor, só como número de comparação.

## Requisitos

### R1. Botão do parceiro de normas na tela da turma

**User story:** como professor, quero um botão claro para falar com o parceiro de normas, na mesma tela onde escolho a turma.

1. QUANDO a rede do professor tem parceiro de normas, a tela de escolher turma DEVE mostrar um botão "Normas e regras da rede",
   visível sem rolar, ao lado ou logo abaixo da escolha de turma (não mais só a pílula pequena no fim da caixa).
2. O clique DEVE abrir a conversa com o parceiro de normas, como o link de hoje (`edutrilha_modo=normas`), sem turma.
3. QUANDO a rede não tem parceiro de normas, o botão NÃO DEVE aparecer.
4. O mesmo vale para o gestor no modo professor.

### R2. O gestor entra no seu painel

**User story:** como gestor da rede ou da escola, quero cair num painel ao entrar, para ver como minha equipe usa o Tutor e
escolher o que fazer.

1. QUANDO um gestor (da rede ou escolar) faz login ou clica em "Início", o sistema DEVE mostrar o Painel do gestor.
   "Nova conversa" continua abrindo a conversa com o parceiro do gestor, como hoje.
2. QUANDO o administrador está "como gestor da rede", DEVE ver o Painel daquela rede.
3. Professor continua como hoje (tela da turma).

### R3. Números do painel (últimos 7 dias)

**User story:** como gestor, quero ver em números o uso do Tutor na minha rede (ou escola) e no geral.

1. O Painel DEVE mostrar, para o alcance do gestor e para o geral, nos últimos 7 dias:
   - usuários ativos (com ao menos uma resposta) e cadastrados;
   - conversas;
   - respostas;
   - tokens.
2. O Painel DEVE mostrar a quantidade de professores do alcance e de turmas alcançadas (as mesmas da Ficha).
3. QUANDO um número não puder ser lido, o widget DEVE mostrar "—" e o resto carregar normalmente.
4. O Painel NÃO DEVE mostrar nome de pessoa nem uso de uma pessoa: só totais.
5. Os números DEVEM vir de uma vez, com cache curto (o mesmo cuidado do painel do admin).

### R4. Ações do painel

1. O Painel DEVE ter botões grandes para:
   - conversar com o parceiro do gestor (o de hoje);
   - normas e regras da rede (quando houver parceiro de normas);
   - modo professor (quando o gestor alcança turmas);
   - equipe e cota (a tela que já existe, quando o perfil tem acesso).
2. Ação indisponível para o perfil NÃO DEVE aparecer.

### R5. Separação e manutenção

1. Tudo no fork (`deeptutor/edutrilha/`, `web/features/edutrilha/`). Se precisar mexer em arquivo do upstream (ex.: destino do
   login), parar e pedir ok.
2. Reaproveitar a lista de widgets e a rota do painel do admin onde der (uma função por número).
3. Testes: alcance (gestor escolar só vê a escola; gestor da rede só a rede; nada de nome na resposta) e números com contas de teste.

## Perguntas (com a resposta que assumo se não houver outra)

1. Gestor escolar: só a escola dele? **Assumo que sim.** (Hoje a Ficha e a cota deixam o gestor escolar ver a rede toda;
   aqui eu restrinjo só no painel e não mexo nas outras telas.)
2. "No geral" = todo o Tutor (todas as redes)? **Assumo que sim**, só totais.
3. Tokens aparecem como número (ex.: "1,2 milhão")? **Assumo que sim**, sem valor em reais.
4. As conversas com parceiros (gestor, normas) entram na conta da pessoa que conversou? **Assumo que sim**, quando o dado já
   estiver na base dela. Se não estiver, deixo de fora e digo no painel.
