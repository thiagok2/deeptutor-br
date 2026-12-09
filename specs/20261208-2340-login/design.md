# Design Document: login pelo EduTrilha

> Status: aprovado em 08/12/2026.

## Overview

A tela e a rota de login do Tutor continuam as mesmas. O que muda é **quem
confere a senha**: para CPF, o EduTrilha; para e-mail ou nome de usuário, o
Tutor, como hoje. A sessão continua sendo a do Tutor.

```mermaid
sequenceDiagram
    participant P as Pessoa
    participant T as Tutor
    participant E as EduTrilha
    P->>T: identificador e senha
    alt identificador é um CPF (11 dígitos, com ou sem pontuação)
        T->>E: POST /api/auth/login (HTTPS, 10 s)
        E-->>T: token com sub, nome, funcoes, needsPasswordChange
        T->>T: confere a função e cria ou atualiza a conta vinculada
    else e-mail ou nome de usuário
        T->>T: confere a senha local, com limite de tentativas
    end
    T-->>P: cookie de sessão do Tutor (7 dias)
```

O token do EduTrilha é lido só para esses quatro campos e descartado. Ele não é
validado por assinatura porque chega direto do EduTrilha, na resposta HTTPS.

## Componentes

| Arquivo | Mudança |
|---|---|
| `deeptutor/edutrilha/auth.py` (novo) | chama o EduTrilha e traduz a resposta em pessoa autorizada ou motivo de recusa |
| `deeptutor/edutrilha/throttle.py` (novo) | limite de tentativas das contas locais |
| `deeptutor/edutrilha/login.py` (novo) | escolhe entre CPF e conta local |
| `deeptutor/edutrilha/session.py` (novo) | diz se a conta da sessão ainda vale e qual o papel |
| `deeptutor/api/routers/auth.py` | `/login` chama o módulo; rota nova para desativar e reativar; nome no status da sessão |
| `deeptutor/services/auth.py` | confere a conta ao ler a sessão |
| `deeptutor/multi_user/identity.py` | campo `edutrilha_id`, preservado nas duas funções que regravam o registro |
| `deeptutor/services/config/runtime_settings.py` | opção `edutrilha_url` (variável `EDUTRILHA_URL`) |
| `web/app/(auth)/login/page.tsx` | campo "CPF ou e-mail"; sem o link de cadastro |
| tela de usuários do administrador | ação desativar e reativar; mostrar o nome da pessoa |
| barra lateral e perfil | mostrar o nome, e não o identificador; sem troca de senha para conta vinculada |

Segue [Como estender o fork](../docs/como-estender-o-fork.md): a lógica nova
fica em `deeptutor/edutrilha/` e `web/features/edutrilha/`, e nos arquivos do
upstream entram só as chamadas, cada uma registrada na lista de lá.

## Data Models

Registro em `data/system/auth/users.json` para quem vem do EduTrilha:

| Campo | Valor |
|---|---|
| chave (usuário) | `edu_` + identificador do EduTrilha |
| `edutrilha_id` | identificador interno do EduTrilha (UUID) |
| `full_name` | nome de exibição vindo do EduTrilha |
| `role` | `admin` se `funcoes` tiver `ADMINISTRADOR`; senão `user` |
| `hash` | resumo de um segredo aleatório descartado (o formato exige o campo) |
| `disabled` | falso até o administrador desativar |

Entra quem tiver em `funcoes`: `ADMINISTRADOR`, `GESTOR_REDE`, `GESTOR_ESCOLAR`
ou `DOCENTE`.

## Sessão

A cada pedido autenticado, o Tutor confere no cadastro (já lido hoje a cada
pedido) se a conta existe, não está desativada e qual é o papel atual. O papel
do cadastro vale mais que o do token.

A conferência é feita na leitura do token, então vale para pedidos HTTP e para a
abertura de WebSocket. Uma conexão WebSocket que já estava aberta não é cortada
ao desativar a conta; ela cai na reconexão.

Na tela de usuários, o papel de uma conta vinculada não pode ser alterado: ele
vem do EduTrilha e é regravado a cada login. Para tirar o acesso de alguém,
desativa-se a conta; apagar não basta, porque o próximo login a recria.

## Error Handling

| Situação | Resposta | Mensagem |
|---|---|---|
| CPF ou senha errados | 401 | "CPF ou senha inválidos" |
| Função sem acesso | 403 | "O Tutor é para professores e gestores" |
| Troca de senha pendente | 403 | "Troque a sua senha em edutrilha.com.br e volte" |
| Conta desativada no Tutor | 403 | "Conta desativada. Procure o administrador" |
| Excesso de tentativas | 429 | "Muitas tentativas. Aguarde alguns minutos" |
| EduTrilha fora do ar, lento ou resposta inesperada | 503 | "Não foi possível falar com o EduTrilha. Tente mais tarde" |
| `edutrilha_url` vazia | 401 | o CPF não é aceito; só contas locais |

## Segurança

- `edutrilha_url` precisa começar com `https://`, salvo `localhost` no desenvolvimento. Redirecionamentos não são seguidos.
- CPF, senha e token do EduTrilha não vão para log nem para disco.
- O Tutor envia o endereço da pessoa em `X-Forwarded-For`, para o limite por origem do EduTrilha não somar todos os professores.
- Limite local: 5 erros em 15 minutos, por conta e por origem, em memória (um processo). A origem só conta quando o endereço real da pessoa é conhecido, para não somar todos atrás do mesmo proxy.

## Publicação

Variáveis no serviço do Coolify, definidas antes do primeiro deploy:

| Variável | Valor |
|---|---|
| `AUTH_ENABLED` | `true` |
| `AUTH_USERNAME` e `AUTH_PASSWORD_HASH` | administrador local (o hash tem `$`; conferir se o Coolify o preserva) |
| `AUTH_TOKEN_EXPIRE_HOURS` | `168` |
| `AUTH_COOKIE_SECURE` | `true` |
| `EDUTRILHA_URL` | `https://edutrilha.com.br` |
| `SITE_URL` | endereço do Tutor, para a prévia do link (identidade visual); opcional |

Antes: copiar o volume `deeptutor-data`, anotar a imagem atual e corrigir o
certificado HTTPS. A publicação é um passo à parte, com a sua confirmação.

## Correctness Properties

### Property 1: Sem identificação, sem acesso
Para qualquer rota protegida e qualquer pedido sem sessão válida, a resposta é 401.
**Validates: 1.1**

### Property 2: Só funções autorizadas criam conta
Para qualquer conjunto de funções sem as quatro autorizadas, o login falha e nenhuma conta é criada.
**Validates: 2.3**

### Property 3: Uma pessoa, uma conta
Para qualquer sequência de logins da mesma pessoa, existe exatamente uma conta com o `edutrilha_id` dela.
**Validates: 3.1, 3.3**

### Property 4: Nada sensível fica
Depois de qualquer login por CPF, o CPF, a senha e o token não aparecem no cadastro nem nos logs.
**Validates: 3.4**

### Property 5: Conta vinculada não usa senha local
Para qualquer senha, o login pelo nome `edu_...` falha.
**Validates: 3.5**

### Property 6: Desativar vale na hora
Depois de desativada, todo pedido com sessão antiga da conta é recusado.
**Validates: 3.6**

## Testing Strategy

- Testes do backend com um EduTrilha falso: cada linha da tabela de erros e as seis propriedades.
- Testes da tela de login.
- Ensaio manual local contra o EduTrilha publicado: um professor, um gestor escolar, um gestor da rede e o administrador, digitando as senhas na própria tela.
- Suíte existente de autenticação e multiusuário sem falhas novas.

## Riscos

- O `edutrilha.com.br` está atrás da Cloudflare, que pode barrar chamadas de servidor. Testar cedo.
- O Tutor depende do formato do token do EduTrilha. Mudança lá nos quatro campos quebra o login, e a equipe de lá precisa saber disso.
- A senha do professor passa pelo servidor do Tutor. Isso termina quando houver sessão única.
