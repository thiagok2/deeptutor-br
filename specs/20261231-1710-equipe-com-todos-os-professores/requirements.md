# Requisitos: Equipe e cota com todos os professores do EduTrilha

Status: aprovado pelo Thiago em 31/12/2026 ("ok"), com as propostas: P1 só DOCENTE e GESTOR_ESCOLAR; P2 pelo último
uso; P3 fica como hoje (só admin e gestor da rede abrem a tela).

## Problema

Pedido do Thiago em 31/12 (com captura): a tela **Equipe e cota** (`/professores`) mostra só quem já tem conta no
Tutor. Na rede de Maceió são 4 pessoas, enquanto o EduTrilha tem 33 docentes e 17 gestores escolares ativos lá
(contagem no banco de produção, 31/12, só leitura, sem nomes). Quem gere a rede não vê quem **ainda não entrou**,
e isso é o que mais importa para acompanhar a adoção.

Hoje (leitura do código, 31/12):

- a lista vem das contas do Tutor ligadas ao EduTrilha (`deeptutor/edutrilha/ficha/api.py`, `GET /usuarios`);
  escola e rede são buscadas no EduTrilha só para essas contas;
- o Tutor já lê a view `tutor_leitura.professor_escolas` (mantida pelo EduTrilha, sem CPF, telefone nem e-mail), que
  traz **todas** as pessoas com vínculo ativo em escola, com função, escola e rede. Não é preciso pedir view nova:
  basta ler a mesma view filtrando pela rede, em vez de filtrar pela conta;
- o Tutor sabe quando cada conta entrou pela primeira vez (`created_at` da conta) e quando conversou pela última vez
  (`_ultimo_uso`, em `painel/numeros.py`).

Funções com vínculo ativo em Maceió (produção, 31/12): DOCENTE 33, ASSISTENTE_DE_ALUNO 25, GESTOR_ESCOLAR 17,
RESPONSAVEL 2, ASSISTENTE_ESCOLAR 1, ESTUDANTE 1.

## Glossário

- **Pessoa da equipe:** quem tem vínculo ativo numa escola da rede com função DOCENTE ou GESTOR_ESCOLAR (ver P1).
- **Acessou o Tutor:** tem conta no Tutor ligada ao EduTrilha (a conta nasce na primeira entrada).
- **Último uso:** a última conversa da conta no Tutor.
- **Alcance:** o administrador vê todas as redes; o gestor da rede, só a própria (regra que já existe).

## Requisitos

### R1. A lista traz todas as pessoas da equipe

1. A tela lista todas as pessoas da equipe do alcance, tenham ou não conta no Tutor.
2. A busca e os filtros que já existem (nome, escola, rede) valem para a lista inteira.
3. Os dados vêm do banco do EduTrilha pela view `tutor_leitura.professor_escolas`, só leitura, sem CPF, telefone
   nem e-mail. Nenhum dado de aluno entra.
4. Se o EduTrilha não responder, a tela mostra as contas do Tutor como hoje, com o aviso que já existe.

### R2. Quem acessou aparece primeiro, em ordem

1. Primeiro quem acessou o Tutor, do uso mais recente para o mais antigo (quem tem conta e nunca conversou vem
   depois de quem conversou).
2. Depois quem ainda não entrou, em ordem alfabética.
3. Cada linha mostra de forma clara a situação: "Usou há N dias" (ou "hoje"), "Entrou, ainda sem conversa" ou
   "Ainda não entrou". Quem acessou ganha destaque visual; quem não entrou fica mais discreto.
4. Um filtro rápido: Todos · Acessaram · Ainda não entraram.

### R3. Números do topo

1. No alto da tela: "N de M acessaram o Tutor" e quantos usaram nos últimos 7 dias, no alcance e com os filtros
   aplicados.

### R4. Ações só para quem tem conta

1. "Ver como" (admin), "Zerar uso", uso da cota e o link para a Ficha continuam só nas linhas de quem tem conta.
2. Quem ainda não entrou não tem ação nenhuma nesta entrega.

### R5. Sem custo novo e sem lentidão

1. A consulta ao EduTrilha é uma por abertura da tela (não uma por pessoa) e fica guardada por alguns minutos.
2. A tela abre em menos de 2 s para uma rede do tamanho de Maceió.
3. Nenhuma chamada de IA.

### R6. Padrão de tela e celular

1. A tela usa o padrão da spec 20261231-1253 (`CabecalhoDaPagina`, folha, números no topo).
2. No celular a tabela vira lista de cartões, sem rolagem lateral.

## Fora desta entrega

- Convidar ou avisar quem não entrou (e-mail, WhatsApp): fica para depois, se o Thiago quiser.
- Assistentes de aluno, responsáveis e estudantes (ver P1).
- Mudar o painel do gestor (o "3 professores com conta" pode passar a "N de M" numa próxima).

## Perguntas

- **P1.** Quem entra na lista: só DOCENTE e GESTOR_ESCOLAR (proposta: são os perfis que usam o Tutor)? Ou também
  ASSISTENTE_DE_ALUNO (25 em Maceió)?
- **P2.** Ordem de quem acessou: pelo **último uso** (proposta: mostra quem está usando agora) ou pela **data da
  primeira entrada**?
- **P3.** O gestor escolar também deve abrir esta tela, vendo só a própria escola? Hoje só o admin e o gestor da rede
  abrem.
