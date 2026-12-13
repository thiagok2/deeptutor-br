# Requirements: PEI do aluno citado pelo nome

> Versão 0.1 (13/12/2026), implementada em desenvolvimento. Relacionada: pedido 12 (`specs/docs/pedido-ao-edutrilha-acesso-do-tutor.md`), `20261210-1700-especialistas` (adaptação) e `20261211-1000-contexto-da-conversa`.

## Introdução
O PEI do aluno vive no EduTrilha (`pedagogico.peis_do_estudante`: um texto em Markdown com as seções *Na aula de…*, *Pontos fortes*, *Necessidades*, *Objetivos do bimestre*, *Estratégias na sala de aula*, *Na avaliação*, *Como acompanhar*). Quando a professora cita um aluno pelo nome, o especialista deve adaptar a atividade individual ao plano dele.

## Decisões (Thiago, 13/12/2026)
1. A seção **Necessidades fica de fora** (é onde mais se cita condição). Vão as demais seções pedagógicas.
2. **O Tutor lê o texto e filtra as seções** (em vez de a view do EduTrilha entregar só o pedagógico). A view é fina (`views_pei.sql`); a fronteira de proteção é o filtro do Tutor, com lista permitida.

## Requisitos
1. **Citação:** com uma turma selecionada, o nome (completo, os primeiros nomes seguidos ou o primeiro nome, sem diferenciar acento ou caixa) de um aluno **dessa turma** na mensagem dispara a leitura do PEI dele. Até 3 alunos por mensagem. Primeiro nome que serve a mais de um aluno é ambíguo: o especialista pergunta qual.
2. **Escopo:** só alunos da turma selecionada, que precisa ser da Ficha do próprio professor. Sem turma, ninguém é consultado.
3. **Filtro:** só as seções *Na aula*, *Pontos fortes*, *Objetivos*, *Estratégias*, *Na avaliação* e *Como acompanhar*. Qualquer outra seção, texto solto e o título geral ficam de fora. Linhas com laudo, CID ou diagnóstico são descartadas; nomes de condição (TEA, TDAH, dislexia…) são cobertos por "(condição omitida)". Limite de 2.500 caracteres por PEI.
4. **Uso:** o bloco "PEI de <nome>" entra no contexto da conversa e segue ao especialista. O especialista monta a atividade individual com as estratégias do plano, diz o que adaptou, entrega as duas folhas (a do aluno sem o nome) e nunca repete condição ou laudo. Não guarda o PEI na memória.
5. **Sem PEI / PEI vazio / banco fora:** o bloco diz "não há PEI" ou "sem estratégias registradas" (o especialista usa o cardápio e pergunta à professora); falha de leitura não derruba o chat.
6. **Sem cache, sem escrita:** o texto do PEI não é guardado em cache nem gravado com o turno; o Tutor não escreve no PEI.

## Pendências e riscos
- **Produção:** o papel `tutor_app` precisa da view `tutor_leitura.pei_pedagogico` (`views_pei.sql`, a pedir ao EduTrilha: pedido 12). Até lá, em produção, o PEI não é lido (a leitura falha aberta). Em desenvolvimento, `EDUTRILHA_FICHA_RELACOES=cru` lê a tabela direto.
- **Banco local:** não tem a tabela de PEI; o teste com PEI real foi só por unidade. Só há 1 PEI no banco de desenvolvimento.
- **Histórico do parceiro:** o bloco com o PEI fica no histórico da sessão do especialista. **Revisar a retenção** antes de ampliar o piloto.
- **Filtro de condições é de melhor esforço** (lista de termos). A segunda barreira é a alma, que manda ignorar e não repetir dado clínico. Pedir ao EduTrilha, no futuro, seções estruturadas.
- **Nome do aluno no contexto:** o bloco da turma usa códigos (ALUNO_…); o bloco do PEI usa o nome que a professora citou, para o especialista ligar o plano ao aluno.
