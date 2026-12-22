# Requisitos: co-writer do gestor (PME e relatórios)

Pedido do Thiago em 22/12/2026: "dado um município, o gestor desse município deve usar o parceiro para construir o seu PME... acho que devemos usar o recurso de co-writer para tal... quero usá-lo para tal, seja PME ou relatórios."

## Introdução

O parceiro do gestor responde perguntas no chat, mas um plano municipal de educação (PME) é um documento longo: tem metas, estratégias, custo e prazo, e é escrito e corrigido aos poucos, por várias pessoas. O chat não guarda isso como documento.

O DeepTutor já tem o **co-writer**, um editor de documentos com IA. O usuário escreve em markdown, seleciona um trecho e pede à IA para reescrever, encurtar ou ampliar. A IA pode consultar uma base de conhecimento ou a internet, e o documento sai em Word.

Como está hoje, o co-writer não serve ao gestor:
- **Está escondido para a conta do gestor.** A política do perfil (`deeptutor/edutrilha/politica_docente.py`) libera só a superfície `chat`.
- **A IA do co-writer não é o parceiro.** Ela não lê a alma, consulta uma base por vez e pode buscar na internet.
- **Não há modelo de PME nem de relatório.** O único modelo é um exemplo de markdown do DeepTutor.

Esta spec faz do co-writer o lugar onde o gestor escreve o PME e os relatórios da sua rede, com o parceiro como coautor.

## Glossário

- **Gestor da rede:** conta do EduTrilha com perfil `GESTOR_REDE`, ligada a uma rede (município ou Estado).
- **Parceiro do gestor:** agente da rede (Maceió, Murici, Palmeira dos Índios, Alagoas), com alma e bases próprias.
- **Co-writer:** editor de documentos do DeepTutor (`/co-writer`).
- **PME / PEE:** Plano Municipal (ou Estadual) de Educação. O novo plano deve seguir o PNE 2026–2036 (Lei 15.388/2026, art. 34).
- **Ficha da meta:** texto, indicador oficial, fonte, valor-base com ano, alvo, prazo, responsável e periodicidade (roteiro do novo plano, base comum).
- **Modelo:** documento inicial com títulos e espaços a preencher.

## Requisitos

### Requisito 1: o gestor abre o co-writer

**User Story:** Como gestor da rede, quero abrir o co-writer na minha conta, para escrever documentos da minha rede.

#### Critérios de aceitação
1. WHERE a conta tem perfil `GESTOR_REDE`, THE menu SHALL mostrar o co-writer.
2. WHERE a conta tem perfil `DOCENTE` ou `GESTOR_ESCOLAR`, THE menu SHALL continuar sem o co-writer (fora do escopo desta spec).
3. THE documentos de um gestor SHALL ser vistos só por ele e pelo administrador.

### Requisito 2: a IA do co-writer é o parceiro da rede

**User Story:** Como gestor, quero que a IA do editor seja o parceiro da minha rede, para receber as mesmas respostas e alertas do chat.

#### Critérios de aceitação
1. WHEN o gestor pede uma edição, THE co-writer SHALL usar a alma e as bases do parceiro da rede da conta (a da rede, a comum e a dos municípios de Alagoas), sem o gestor escolher a base.
2. WHERE a conta é de gestor, THE co-writer SHALL não oferecer busca na internet.
3. IF a conta não tem parceiro ligado, THEN THE co-writer SHALL dizer isso e editar sem base, sem inventar dado.
4. THE resposta SHALL seguir as regras da alma: número com ano e fonte, resultado a conferir com aviso, "não se sabe" diferente de "não", sem afirmar causa.

### Requisito 3: modelo do novo PME

**User Story:** Como gestor de um município, quero começar o novo PME de um modelo já preenchido com os dados da minha rede, para não partir de uma página em branco.

#### Critérios de aceitação
1. WHEN o gestor cria um documento a partir do modelo "Novo PME", THE co-writer SHALL abrir as nove etapas do roteiro (organizar, balanço, diagnóstico, metas, estratégias, custo, consulta, projeto de lei, monitoramento) e uma ficha de meta para cada meta do PNE que cabe ao município.
2. WHERE a rede tem o plano anterior lido (Maceió, Murici, Palmeira dos Índios; o PEE no Estado), THE balanço SHALL vir preenchido com o placar meta a meta (alcançada, parcial, não alcançada, sem dado).
3. WHERE a rede não tem o plano anterior lido, THE balanço SHALL dizer isso e deixar o espaço a preencher.
4. THE valor-base de cada meta SHALL vir da ficha da rede, com ano e fonte. Resultado a conferir SHALL entrar com o aviso, nunca como linha de base pronta.
5. THE modelo SHALL trazer os prazos do art. 34 (município cerca de 15/07/2027; Estado cerca de 15/04/2027) e do plano de ações (seis meses depois).

### Requisito 4: modelo de relatório

**User Story:** Como gestor, quero um relatório da minha rede pronto para apresentar (prefeito, câmara, conselho), para não montar os números à mão.

#### Critérios de aceitação
1. WHEN o gestor cria um documento a partir do modelo "Relatório da rede", THE co-writer SHALL preencher as seções da ficha da rede: quem é, resultado, dinheiro (com o que depende de resultado primeiro), oferta, oportunidades e com quem aprender.
2. THE números SHALL ser os mesmos do Observatório na data da ficha, cada um com ano e fonte.
3. THE relatório SHALL indicar a tela do Observatório de cada seção.

### Requisito 5: ações de escrita do plano

**User Story:** Como gestor, quero pedidos prontos ao selecionar um trecho, para escrever metas e estratégias sem saber redigir pedido para IA.

#### Critérios de aceitação
1. WHEN o gestor seleciona uma meta, THE co-writer SHALL oferecer "Completar a ficha da meta", "Revisar a redação" (sem "garantir" ou "promover" sem entrega verificável) e "Calcular custo e receita".
2. WHEN o gestor pede "Revisar a redação", THE resposta SHALL apontar as armadilhas do repertório de 2015 que o trecho repete.
3. THE texto proposto SHALL ser marcado como proposta para a comissão decidir.

### Requisito 6: exportar e guardar

**User Story:** Como gestor, quero levar o documento para a comissão e a câmara, para seguir o rito do plano.

#### Critérios de aceitação
1. THE documento SHALL sair em Word, como o co-writer já faz.
2. THE documento SHALL não levar nome de aluno ou professor à IA.

## Fora do escopo

- Escrita colaborativa por várias contas no mesmo documento.
- Co-writer para professor e gestor escolar.
- Publicação do plano em diário oficial.

## Perguntas em aberto

1. O gestor também quer pedir ao parceiro, no chat, "monte o rascunho da meta 1 no meu PME" e ver o texto cair no documento? Isso é maior: liga o chat ao editor.
2. O modelo do PME deve ter todas as metas do PNE ou só as que a comissão escolher no início?
3. Quem mais precisa ver o documento (técnico da Secretaria, conselho)? Hoje cada conta vê só os seus.
