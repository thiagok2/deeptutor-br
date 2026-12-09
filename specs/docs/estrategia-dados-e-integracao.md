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

## Pontos em aberto

- Quem mantém o servidor do banco e se podemos criar usuário, esquema e ligar TLS.
- O banco remoto ainda está na spec 054, sem a régua do Saeb.
- As migrations do EduTrilha precisam ignorar o esquema `tutor`.
- Conversas com nomes de estudantes ficariam no volume. Definir se o histórico
  é guardado com códigos e os nomes são repostos só na tela.
