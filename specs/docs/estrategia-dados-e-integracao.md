# Estratégia de dados e integração: EduTrilha Tutor

> Proposta de 08/12/2026. Aprovado até aqui: o login pelo EduTrilha.

## Princípios

1. O EduTrilha é o dono dos dados escolares. O Tutor só lê.
2. O Tutor guarda o que nasce nele, no formato do upstream, para continuar recebendo atualizações.
3. Um Postgres só: o que a integração criar vai para o esquema `tutor` do banco do EduTrilha.
4. Nome de estudante não vai para a IA. Laudo e dado de saúde não saem do EduTrilha.

## Onde cada dado vive

| Dado | Onde | Quando |
|---|---|---|
| Pessoas e senhas dos professores | Postgres do EduTrilha | sempre lá |
| Conta do Tutor (identificador, nome, papel; senha só a do administrador) | `data/system/auth/users.json` (volume) | agora |
| Conversas, memória, bases de conhecimento, configurações | volume `deeptutor-data` (arquivos e SQLite) | agora |
| Vínculo entre a conta do Tutor e a pessoa no EduTrilha | na própria conta do Tutor | agora |
| Códigos que substituem nomes, cópia do diagnóstico | Postgres, `tutor.*` | prova de conceito |
| Escolas, turmas, estudantes, avaliações, grupos | Postgres, esquemas do EduTrilha | sempre lá |

O Tutor não tem suporte a Postgres para contas e conversas. Migrá-las exigiria
mudar o núcleo do upstream, e o volume atende um piloto (um processo só).
O volume precisa de cópia de segurança agendada.

## Integração em etapas

| Etapa | Login do professor | Dados do EduTrilha |
|---|---|---|
| 1. Login | CPF e senha, conferidos pelo EduTrilha | nenhum |
| 2. Prova de conceito | o mesmo | serviços REST ou *views* de leitura, a decidir |
| 3. Produto | sessão única (sem redigitar a senha) | o que a etapa 2 confirmar |

**Identidade.** O EduTrilha identifica a pessoa pelo CPF; o Tutor, por um
identificador próprio (`u_...`). A conta guarda o identificador interno do
EduTrilha, e o CPF não é copiado para o Tutor.

**Quem pode ver o quê** é decidido pelo servidor do Tutor, a partir do vínculo
do professor logado, e nunca pelo que o modelo pedir.

## Decisão proposta em 10/12/2026: acesso direto ao Postgres

> Proposta para aprovação. Substitui "API" nas specs da ficha e da cota assim que aprovada. Conferido no banco real em 10/12/2026.

O Thiago inclinou-se por ler e escrever **direto no banco do EduTrilha** (mais
simples, e "a integração sempre vai existir"). Isso já era a etapa 2 deste
documento ("serviços REST ou *views* de leitura"). A avaliação:

**Por que é bom:** um caminho só e sem servidor novo para manter; a cota fica
**central** (lista da equipe, zerar e extra viram uma consulta, sem varrer um
arquivo de uso por professor), correta com mais de um processo, e o registro de
uso aparece no mesmo banco que a rede já audita (`ia.execucoes_ia`).

**Riscos reais e como se tratam:**

| Risco | Tratamento |
|---|---|
| A credencial do `.env` hoje é **superusuário** do banco inteiro | O Tutor **não** a usa em produção. Criar um papel próprio `tutor_app` (ver abaixo); o `.env` de superusuário fica só para quem administra |
| Acoplar o Tutor às tabelas internas do EduTrilha (renomear coluna quebra o Tutor) | O Tutor lê **só views de contrato** no esquema `tutor_leitura`, mantidas pela equipe do EduTrilha; as tabelas podem mudar por trás |
| Escrever em tabelas do EduTrilha pode violar regras deles | O Tutor **não** faz `INSERT` nas tabelas `ia.*`. Escreve em `tutor.*` (dele) e registra execução por uma **função** do EduTrilha (`ia.registrar_execucao_tutor(...)`, `SECURITY DEFINER`), que aplica as regras deles |
| O Tutor lê mais do que precisa (nomes, laudos, saúde) | O papel não tem acesso às tabelas cruas: só às views, que já nascem sem laudo, saúde, CPF e telefone; nomes de aluno só na view usada pela máscara |
| Migrações do EduTrilha (Alembic) apagarem ou alterarem o esquema `tutor` | As migrações do EduTrilha **ignoram** `tutor`; as do Tutor ficam no repositório do Tutor, com tabela de versão própria |
| Banco fora do ar | O Tutor continua com a última cópia em JSON (ficha) e a cota **falha aberta** (registra e deixa passar) |
| Duas fontes de verdade para o mesmo dado | Regra: dado escolar **só** lido das views; dado do Tutor (cota, uso, ficha em cache) **só** em `tutor.*` |

**Desenho mínimo:**

```
EduTrilha (donos: equipe EduTrilha)            Tutor (dono: este repositório)
  identidade.*  pedagogico.*  trilhas.*          schema tutor
        │                                         tutor.cota_config, tutor.cota_estado,
        ▼ views de contrato (somente leitura)     tutor.cota_zeragens, tutor.uso_resumo,
  tutor_leitura.professor_ficha(prof_id)          tutor.ficha_cache, tutor.auditoria
  tutor_leitura.turma_faixas(prof_id)
  tutor_leitura.alunos_da_turma(prof_id) ← só máscara/tela
        ▲                          papel tutor_app:
        └──────────── SELECT em tutor_leitura; ALL em tutor; EXECUTE em ia.registrar_execucao_tutor
```

**Limites no Tutor, como pedido:** a cota (janela de horas, semana, extra,
zeragem) nasce no esquema `tutor`, que o Tutor controla; o que o `ia.cotas_ia`
faz hoje (dia, semana ou mês) não cobre a janela de horas. O Tutor pode ler
`ia.cotas_ia` como piso ou teto institucional, se a rede quiser impor um limite
acima do dele.

**O que continua no volume:** conversas, memória e configurações do upstream
(o Tutor não suporta Postgres para isso). Só o que é **nosso** vai para
`tutor.*`.

**Pré-requisitos (pedir a quem mantém o banco):** criar o esquema `tutor` e o
papel `tutor_app` sem superusuário; criar as views `tutor_leitura`; criar a
função de registro; confirmar TLS e quem faz cópia de segurança; garantir que o
Alembic do EduTrilha ignore `tutor`.

## Pontos em aberto

- Quem mantém o servidor do banco e se podemos criar usuário, esquema e ligar TLS. (Hoje a credencial do `.env` é de superusuário; ver a decisão acima.)
- O banco remoto ainda está na spec 054, sem a régua do Saeb.
- As migrations do EduTrilha precisam ignorar o esquema `tutor`.
- Conversas com nomes de estudantes ficariam no volume. Definir se o histórico
  é guardado com códigos e os nomes são repostos só na tela.
