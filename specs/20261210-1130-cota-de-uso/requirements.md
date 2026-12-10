# Requirements Document: cota de uso do professor

> Versão 3 (10/12/2026), rascunho para aprovação. Nada foi alterado no código.

## Introduction

A home guiada controla o custo **escondendo** recursos. Isso protege, mas
limita demais: recursos úteis (criar diagramas, ideias do modelo, voz para quem
precisa) ficam fora só porque poderiam ser usados em excesso.

A cota inverte a lógica: em vez de proibir o recurso, **limita-se o total
usado**. Dentro do limite, o professor usa à vontade; ao chegar nele, espera a
renovação. O modelo é o do Claude Code, pedido pelo Thiago em 10/12/2026:

1. **Limite por janela de horas** (renova várias vezes ao dia).
2. **Limite total semanal** (teto de fôlego, renova toda semana).

Vale o que chegar primeiro. Com a cota no lugar, os recursos guardados podem
voltar aos poucos (ver Requisito 7).

**Incluído:** medir o uso por professor, aplicar os dois limites, avisar com
linguagem simples, painel e ajuste para o Administrador.

**Excluído:** cobrança, planos pagos, e qualquer mudança nos dados do EduTrilha.

## Glossary

- **Professor**: pessoa autorizada que não é Administrador (inclui gestores).
- **Administrador**: quem configura o Tutor; sem limite.
- **Gestor_Escolar**: gestor de uma escola; também usa a experiência guiada, mas ganha a tela de acompanhamento dos professores da própria escola.
- **Uso**: tokens consumidos, medidos pelo registro de uso que já existe por conta.
- **Janela**: período de horas (padrão 5) que começa na primeira mensagem do Professor e termina após o tempo configurado.
- **Semana**: período de 7 dias com renovação em dia fixo (padrão: segunda-feira, 00:00, horário de Maceió).
- **Cota**: o par de limites (Janela, Semana) de um Professor.
- **Ficha_do_Professor**: dados do professor trazidos do EduTrilha (escola, formação, turmas, estações), guardados como cópia de leitura. É uma dependência desta spec e das estações da home guiada; ver "Dependência".
- **Perfil_de_Cota**: um conjunto de valores de Cota (hoje um só para todos).

## Requirements

### Requisito 1: Os dois limites

**User Story:** Como responsável pelo custo, quero um limite curto e um semanal, para evitar tanto rajadas quanto abuso ao longo da semana.

#### Critérios de Aceitação

1. THE Tutor SHALL medir o Uso de cada Professor e comparar com o limite da Janela e com o limite da Semana.
2. WHEN o Professor enviar a primeira mensagem sem Janela ativa THEN THE Tutor SHALL abrir uma Janela com a duração configurada.
3. IF qualquer um dos limites for atingido THEN THE Tutor SHALL recusar novas mensagens do Professor até a renovação mais próxima daquele limite.
4. WHEN a Janela terminar THEN THE Tutor SHALL zerar o Uso da Janela; WHEN a Semana terminar THEN THE Tutor SHALL zerar o Uso da Semana.
5. THE Tutor SHALL guardar os valores (horas da Janela, limite da Janela, limite da Semana, dia da renovação) em um único arquivo de configuração, com valores iniciais de exemplo fáceis de mudar.

### Requisito 2: Medida justa e simples

**User Story:** Como responsável, quero que a medida acompanhe o custo real, sem o professor precisar entender tokens.

#### Critérios de Aceitação

1. THE Tutor SHALL usar o registro de uso por conta que já existe, sem novo sistema de medição.
2. THE Tutor SHALL contar entrada e saída, pesando a parte reaproveitada do cache como mais barata.
3. THE Tutor SHALL contar o gasto de **todas** as origens (chat, painéis do Edu, criar, capacidades), para a cota não ter atalhos.
4. IF o registro de uso de uma chamada estiver ausente THEN THE Tutor SHALL usar a estimativa por caracteres, nunca contar zero.

### Requisito 3: Quando a cota acaba, no meio de uma resposta

**User Story:** Como professor, não quero perder uma resposta pela metade.

#### Critérios de Aceitação

1. THE Tutor SHALL verificar a cota **antes** de começar uma mensagem.
2. WHILE uma resposta estiver em andamento, THE Tutor SHALL deixá-la terminar mesmo que o limite seja ultrapassado por ela.
3. THE Tutor SHALL limitar o gasto de uma única mensagem (anexo gigante, conversa enorme), recusando com orientação antes de enviar ao modelo.

### Requisito 4: O professor sempre vê o limite e o consumo

**User Story:** Como professor, quero saber a qualquer momento quanto já usei e quanto ainda posso usar, para me organizar sem surpresa.

#### Critérios de Aceitação

1. THE Tutor SHALL mostrar ao Professor, **sempre** (não só perto do fim), um medidor perto da caixa de mensagem com os dois limites: **Janela** e **Semana**.
2. THE medidor SHALL mostrar, para cada limite: a porcentagem usada, o quanto resta em linguagem simples (por exemplo, "dá para umas 40 perguntas") e quando renova ("renova às 15h20", "renova segunda, 0h").
3. THE Tutor SHALL mostrar o consumo da última resposta ("esta resposta usou 2% da janela"), para o professor aprender o que pesa (anexo grande, conversa longa).
4. WHEN o Professor abrir o medidor THEN THE Tutor SHALL explicar em duas frases como a cota funciona e o que pesa mais.
5. THE Tutor SHALL NOT mostrar tokens, custos em dinheiro ou nomes de modelo ao Professor; a unidade visível é **porcentagem** e **perguntas estimadas**.
6. WHEN o uso passar de 80% de um limite THEN THE medidor SHALL mudar de cor e avisar com texto amigável, uma única vez por período.
7. IF um limite for atingido THEN THE Tutor SHALL dizer qual limite (janela ou semana), quando renova, e o que ainda funciona (ler o histórico, copiar respostas, baixar diagramas), com a caixa de mensagem desativada e a razão escrita ao lado dela.
8. THE medidor SHALL atualizar ao fim de cada resposta, sem recarregar a página.
9. THE aviso de 80% e a tela de limite atingido SHALL oferecer "Como usar melhor", que abre um **modal de boas práticas** para gastar menos (ver design §8), em linguagem de professor, com exemplos.
10. THE modal SHALL também abrir a partir do medidor e do consumo da última resposta, e SHALL destacar a dica mais relevante para o que pesou naquela resposta (por exemplo, anexo grande).

### Requisito 5: Bloqueio também no servidor

**User Story:** Como responsável, quero que o limite valha mesmo para quem chamar a API direto.

#### Critérios de Aceitação

1. THE Tutor SHALL aplicar a cota no servidor, no mesmo ponto onde a política do Professor já é aplicada.
2. IF o limite for atingido THEN THE Tutor SHALL responder com recusa clara e o horário da renovação, e não com erro.
3. THE Tutor SHALL ter teste que falhe se uma rota que gasta IA ficar fora da verificação.

### Requisito 6: Quem acompanha e zera o consumo

**User Story:** Como administrador ou gestor escolar, quero ver quem está usando e zerar o consumo de um professor, para ajudar quem precisa (oficina, prova, imprevisto).

#### Critérios de Aceitação

1. THE Administrador SHALL ficar sem limite.
2. THE Tutor SHALL oferecer ao Administrador e ao Gestor_Escolar uma tela com a lista de Professores, mostrando para cada um o uso da Janela e da Semana (em porcentagem), a última atividade e se o limite foi atingido.
3. THE Administrador e o Gestor de Rede SHALL ver todos os Professores; THE Gestor_Escolar SHALL ver somente os Professores da própria escola.
   - O Gestor de Rede ver tudo é proposta; confirmar (Pergunta 4).
4. WHEN o Administrador ou o Gestor_Escolar escolher "Zerar consumo" para um Professor THEN THE Tutor SHALL pedir confirmação, zerar a Janela e a Semana dele, e voltar a permitir mensagens na hora.
5. THE Tutor SHALL poder zerar só a Janela, só a Semana ou as duas.
6. THE Tutor SHALL registrar cada zeragem (quem zerou, de quem, quando, o que zerou) e mostrar esse histórico ao Administrador.
7. THE Administrador SHALL poder aumentar a cota de um Professor por um período (por exemplo, um dia de oficina) sem mudar o código.
8. THE Tutor SHALL aplicar essas permissões no servidor: um Professor não vê a lista nem zera nada, e o Gestor_Escolar não alcança Professores de outra escola.
9. WHERE a prévia "Ver como professor" estiver ligada, THE Tutor SHALL mostrar a barra de cota como o Professor a vê, sem aplicar o limite.

### Requisito 7: Recursos voltam sob a cota

**User Story:** Como responsável, quero liberar recursos úteis agora que há proteção.

#### Critérios de Aceitação

1. THE Tutor SHALL permitir liberar, um de cada vez e pela Lista_de_Liberação, os recursos guardados por custo: **Criar** (diagramas), ideias geradas pelo modelo, voz para quem precisar.
2. THE Tutor SHALL liberar um recurso somente depois de a cota estar ativa.
3. THE Tutor SHALL manter o professor sem acesso aos recursos que não fazem sentido numa experiência guiada, mesmo com cota sobrando.

### Requisito 8: Perfis diferentes no futuro

**User Story:** Como responsável, quero poder dar cotas diferentes a perfis diferentes depois.

#### Critérios de Aceitação

1. THE Tutor SHALL partir com um Perfil_de_Cota único para docente, gestor escolar e gestor de rede.
2. THE Tutor SHALL permitir trocar o Perfil_de_Cota por perfil do EduTrilha, só alterando a configuração.

## Dependência: Ficha_do_Professor

Em 10/12/2026 o Thiago informou que o perfil do professor terá mais dados,
buscados no EduTrilha por **API ou direto no banco do EduTrilha**: em especial
**escola, formação, turmas e estações**.

Isso serve a três frentes ao mesmo tempo, e por isso deve ser **uma peça só**,
não três integrações:

1. **Cota**: a escola define quais professores um Gestor_Escolar enxerga (Requisito 6).
2. **Home guiada**: turmas e estações substituem os exemplos dos atalhos (Planejar, Explicar, Praticar).
3. **Tutor**: formação e estações orientam o tom e o conteúdo das respostas.

Decisões a tomar na spec da Ficha (fora desta spec):
- API ou banco direto (a estratégia em `specs/docs/estrategia-dados-e-integracao.md` prefere um caminho só, sem duplicar dados).
- Quando buscar (a cada login, com cópia guardada por algumas horas) e o que fazer se o EduTrilha estiver fora do ar (usar a última cópia).
- Quais campos guardar: o mínimo necessário, sem dados de alunos (LGPD).

Esta spec **não espera** a Ficha para começar: a cota por professor funciona só
com a conta. O que depende da Ficha é a visão do Gestor_Escolar (por escola);
até lá, só o Administrador acompanha.

## Decisões (10/12/2026)

1. A Janela começa na primeira mensagem do Professor.
2. A Semana renova na segunda-feira, 00:00, horário de Maceió.
3. Valores iniciais largos, de exemplo; fixados depois de uma semana de uso medido.
4. O Gestor de Rede vê todas as escolas e pode zerar.
5. A escola do Gestor_Escolar virá da Ficha_do_Professor (spec `20261210-1200-ficha-do-professor`); a API do EduTrilha será criada. Até lá, só o Administrador acompanha.

## Perguntas em aberto

1. **Resolvida em 10/12/2026:** limites e uso ficam no esquema `tutor`; o Tutor não depende de `ia.*` (design §12).
2. Aviso aos gestores quando um professor bater o limite repetidamente?
3. O modal de boas práticas precisa de texto revisado por alguém da pedagogia antes de publicar?
