# Requirements Document: identidade, boas-vindas e escola do professor

> Versão 1 (10/12/2026), rascunho para aprovação. **Nada foi alterado no código.**
> Depende da spec `20261210-1200-ficha-do-professor` (escola, rede e turmas vêm da Ficha).

## Introduction

Quatro pedidos do Thiago, que juntos dão **pertencimento** ao professor:
(1) o nome, o perfil e a escola aparecem de forma sutil no cabeçalho, sem
depender do menu lateral; (2) a mensagem de abertura chama o professor pelo
nome e já sugere uma atividade para uma das turmas dele; (3) um link para o
EduTrilha no rodapé, com tooltip dos recursos que ele encontra lá; (4) a tela
de usuários do administrador mostra escola e rede, com busca e paginação, e diz
que a informação vem da integração com o EduTrilha.

A **metáfora visual** é a das **estações**: os estudantes estão em uma estação,
preparando-se e melhorando para o próximo nível, que é a **próxima estação**.
(Descartada a ideia de "fio" ou linha contínua: ela apaga a ideia de parada,
de chegada e de próximo passo.)

**Incluído:** cabeçalho, saudação, rodapé, tela de usuários do admin, metáfora das estações.
**Excluído:** o conteúdo pedagógico das estações; a edição dos dados da escola; gravar algo no EduTrilha.

## Glossary

- **Cabecalho_Identidade**: texto pequeno e discreto no canto do cabeçalho com nome, perfil e escola.
- **Saudacao**: a mensagem de abertura da Home guiada.
- **Turma_Sorteada**: uma das turmas do professor, escolhida ao acaso a cada abertura da Home.
- **Sugestao_de_Conteudo**: um tema a trabalhar naquela turma e etapa, tirado das estações e habilidades daquela etapa.
- **Ficha_do_Professor**: cópia de leitura dos dados do EduTrilha (spec da Ficha).
- **Rede**: o conjunto de escolas a que a escola do professor pertence.
- **Entrada_Unica**: abrir o EduTrilha já autenticado, sem pedir a senha de novo.

## Requirements

### Requirement 1: Identidade sutil no cabeçalho
**User Story:** Como professor, quero ver que estou logado e como me chamo, sem ocupar espaço nem depender do menu.

1. THE Cabecalho_Identidade SHALL aparecer no cabeçalho da Home e da conversa, **também com o menu lateral recolhido**.
2. THE Cabecalho_Identidade SHALL mostrar o nome, o perfil por extenso ("Docente", "Gestor escolar", "Gestor de rede") e a escola, em texto pequeno e discreto.
3. WHEN a escola não estiver disponível, THE Cabecalho_Identidade SHALL mostrar só nome e perfil, sem erro.
4. WHEN o nome for longo, THE Cabecalho_Identidade SHALL abreviar com reticências e mostrar o texto completo no tooltip.
5. WHEN o professor clicar, THE sistema SHALL abrir um menu com "Sair" e a informação "Dados vindos da integração com o EduTrilha".
6. THE Cabecalho_Identidade SHALL ser só front, usando o status de login que já existe e a Ficha; nenhum bloqueio novo no servidor.
7. THE Cabecalho_Identidade SHALL não mostrar CPF, e-mail nem data de nascimento.

### Requirement 2: Saudação com nome, turma e sugestão
**User Story:** Como professor, quero ser chamado pelo nome e receber logo uma ideia de atividade para uma das minhas turmas.

1. THE Saudacao SHALL usar o primeiro nome do professor ("Olá, Maria").
2. WHEN houver turmas na Ficha, THE Saudacao SHALL escolher uma Turma_Sorteada ao acaso e sugerir um conteúdo a trabalhar naquela turma e etapa de ensino.
3. THE Sugestao_de_Conteudo SHALL vir das estações e habilidades da etapa da turma, não de texto livre inventado pelo modelo.
4. THE Saudacao SHALL dar ao professor ao menos um atalho que já abre uma conversa com a turma e a sugestão preenchidas.
5. THE Saudacao SHALL poder ser trocada por outra sugestão ("Outra ideia") sem recarregar a página.
6. WHEN a Ficha não estiver disponível ou não houver turmas, THE Saudacao SHALL cair para "Olá, <nome>" com os atalhos gerais atuais, sem erro e sem espera visível.
7. THE Saudacao SHALL usar só o nome da turma, a etapa e o conteúdo; nenhum dado de estudante.
8. THE Saudacao SHALL **não chamar o modelo**: é montada no navegador a partir de dados locais (custo zero).
9. THE Saudacao SHALL ser estável durante a visita (a turma sorteada não muda a cada renderização).

### Requirement 3: Link do EduTrilha no rodapé
**User Story:** Como professor, quero chegar ao EduTrilha de um clique e saber o que encontro lá.

1. THE rodapé SHALL ter um link "EduTrilha" que abre o EduTrilha em nova aba.
2. THE link SHALL ter um tooltip com a lista dos recursos do EduTrilha (conteúdo editável em overlay, sem código).
3. THE lista SHALL vir de um arquivo de textos, para o Thiago ou a equipe atualizarem quando o EduTrilha lançar recursos novos.
4. THE link SHALL funcionar também no teclado (foco mostra o tooltip).

### Requirement 4: Entrada única no EduTrilha
**User Story:** Como professor, quero abrir o EduTrilha já logado.

1. WHEN o EduTrilha oferecer uma **troca de código de uso único por sessão**, THE link SHALL pedir ao Tutor um código curto e abrir o EduTrilha com ele.
2. THE código SHALL valer poucos segundos, uma só vez, e nunca ser guardado nem registrado em log.
3. WHILE o EduTrilha não oferecer essa troca, THE link SHALL abrir a página comum (sem pedir senha se o professor já estiver logado lá no mesmo navegador).
4. THE Tutor SHALL não guardar nem repetir a senha do professor em nenhum caso.
5. A solicitação ao EduTrilha SHALL seguir no documento de pedidos à equipe (`pedido-ao-edutrilha-acesso-do-tutor.md`).

### Requirement 5: Escola e rede na tela de usuários do administrador
**User Story:** Como administrador, quero ver e buscar os professores por escola e por rede.

1. THE tela de usuários SHALL mostrar, para cada conta vinculada, a **escola** e a **rede**.
2. THE tela SHALL informar, de forma visível e curta, "Dados da integração com o EduTrilha".
3. THE lista SHALL ser **paginada no servidor** (tamanho padrão 25, máximo 100), com a contagem total.
4. THE tela SHALL ter **busca** por nome e filtros por **escola** e por **rede**, aplicados no servidor e combináveis.
5. WHEN a escola ou a rede de uma conta não estiver disponível, THE tela SHALL mostrar "—" e não bloquear a lista.
6. THE lista SHALL mostrar só nome, função, escola e rede (nunca CPF, e-mail ou dado de estudante).
7. A permissão SHALL ser conferida no servidor: administrador e gestor de rede veem tudo; gestor escolar só a própria escola (quando a Ficha existir); professor não acessa.
8. THE nova rota SHALL ficar no módulo do fork; a tela de usuários do upstream SHALL receber, no máximo, uma ligação de uma linha, registrada em `como-estender-o-fork.md`.

### Requirement 6: Metáfora das estações (identidade visual)
**User Story:** Como professor, quero sentir que estou numa estação, preparando o próximo nível.

1. THE identidade SHALL usar a imagem de **estações**: uma estação atual e a próxima, não uma linha contínua.
2. THE saudação, o selo da turma e o rodapé SHALL poder mostrar "Estação atual → próxima estação" quando houver dado de estação.
3. THE visual SHALL usar os tokens de tema do fork (`theme.css`) e o overlay; nenhuma cor nova fora dos tokens.
4. THE tom SHALL ser acolhedor, em primeira pessoa e sem jargão de IA.

### Requirement 7: Privacidade, custo e evolução
1. Nenhum dado pessoal de estudante SHALL aparecer em qualquer dessas telas.
2. Nenhuma dessas partes SHALL chamar o modelo (custo zero) nem criar bloqueio novo no servidor.
3. Cada ligação no upstream SHALL ser mínima, registrada em `como-estender-o-fork.md` e coberta por teste.
4. Se a Ficha falhar, tudo SHALL degradar para o comportamento atual, nunca para erro.
