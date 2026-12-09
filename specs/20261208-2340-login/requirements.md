# Requirements Document: login do EduTrilha Tutor pelo EduTrilha

> Versão 5, aprovada em 08/12/2026. A versão 1 usava contas próprias do Tutor.

## Introduction

Professores, gestores (da escola e da rede) e administradores entram no Tutor com o **mesmo CPF e senha do EduTrilha**
(`https://edutrilha.com.br`). O EduTrilha confere a senha; o Tutor não a
guarda. O administrador do Tutor continua com uma conta local.

O Tutor publicado funcionava sem login, e qualquer visitante era
administrador. O serviço fica parado até esta spec ser entregue.

Esta etapa usa o login que o EduTrilha já oferece (`POST /api/auth/login`) e
**não pede mudança nem deploy no EduTrilha**.

**Incluído:** login obrigatório, entrada pelo EduTrilha, administrador local e
publicação segura.

**Excluído:** leitura de turmas e avaliações, permissões de modelos e
ferramentas por professor, entrada sem redigitar a senha (sessão única) e
entrada de assistentes, estudantes e famílias.

## Glossary

- **Tutor**: o sistema (interface e servidor).
- **Servidor_EduTrilha**: o sistema que confere o CPF e a senha.
- **Pessoa_Autorizada**: quem tem no EduTrilha a função de docente, gestão escolar, gestão da rede ou Administrador.
- **Professor**: Pessoa_Autorizada que não é Administrador do EduTrilha (inclui os gestores).
- **Administrador**: conta local do Tutor, que configura o sistema.
- **Conta_Vinculada**: o registro da Pessoa_Autorizada no Tutor, ligado ao identificador interno dela no EduTrilha.
- **Instalacao_Publicada**: o Tutor acessível pela internet.

## Requirements

### Requisito 1: Só entra quem se identifica

**User Story:** Como administrador, quero que ninguém use o Tutor sem entrar, para proteger os dados e o custo de IA.

#### Critérios de Aceitação

1. WHILE o login estiver ligado, THE Tutor SHALL recusar telas e chamadas sem sessão válida, exceto as necessárias para entrar.
2. THE Tutor SHALL não permitir cadastro pela própria pessoa.
3. THE Professor SHALL ver somente as próprias conversas e não acessar a administração.

### Requisito 2: Entrada com a conta do EduTrilha

**User Story:** Como professor ou gestor, quero usar a senha que já tenho.

#### Critérios de Aceitação

1. WHEN a pessoa informar CPF e senha THEN THE Tutor SHALL conferi-los no Servidor_EduTrilha, por HTTPS.
2. IF o CPF ou a senha estiverem errados THEN THE Tutor SHALL mostrar a mesma mensagem nos dois casos.
3. IF a pessoa não for uma Pessoa_Autorizada THEN THE Tutor SHALL recusar a entrada e explicar quem tem acesso.
4. IF o EduTrilha exigir troca de senha THEN THE Tutor SHALL recusar a entrada e orientar a troca em `edutrilha.com.br`.
5. IF o Servidor_EduTrilha não responder em 10 segundos THEN THE Tutor SHALL informar que o acesso está indisponível, sem tratar como senha errada.
6. IF o Servidor_EduTrilha recusar por excesso de tentativas THEN THE Tutor SHALL pedir que a pessoa aguarde.

### Requisito 3: A conta vinculada

**User Story:** Como professor, quero reencontrar as minhas conversas a cada entrada.

#### Critérios de Aceitação

1. WHEN uma Pessoa_Autorizada entrar pela primeira vez THEN THE Tutor SHALL criar a Conta_Vinculada com o identificador do EduTrilha e o nome de exibição.
2. THE Tutor SHALL dar o papel de administrador a quem for Administrador do EduTrilha, e o de usuário comum aos demais.
3. WHEN a pessoa entrar de novo THEN THE Tutor SHALL usar a mesma Conta_Vinculada e atualizar o papel.
4. THE Tutor SHALL não gravar nem registrar em log o CPF, a senha ou o token do EduTrilha.
5. THE Conta_Vinculada SHALL não permitir entrada por senha local.
6. WHEN o Administrador desativar uma Conta_Vinculada THEN THE Tutor SHALL encerrar as sessões dela e recusar novas entradas.
7. THE sessão SHALL durar 7 dias.

### Requisito 4: O administrador local

**User Story:** Como administrador, quero entrar mesmo com o EduTrilha fora do ar.

#### Critérios de Aceitação

1. THE Instalacao_Publicada SHALL ter o login ligado e o Administrador definido antes de aceitar a primeira visita.
2. THE Administrador SHALL entrar com e-mail e senha local, na mesma tela.
3. WHEN o login for ligado numa instalação que já tem dados THEN o Administrador SHALL continuar vendo conversas, bases e configurações.
4. IF o Administrador errar a senha 5 vezes em 15 minutos THEN THE Tutor SHALL recusar novas tentativas por 15 minutos.

### Requisito 5: Publicação segura

**User Story:** Como professor, quero que a minha senha não trafegue aberta.

#### Critérios de Aceitação

1. THE Instalacao_Publicada SHALL ter certificado HTTPS válido e enviar o cookie de sessão só por HTTPS.
2. THE endereço do Servidor_EduTrilha SHALL ser configurável, e a Instalacao_Publicada SHALL aceitar apenas HTTPS.
3. THE volume de dados SHALL ter cópia de segurança antes de o login ser ligado.

## Decisões tomadas

1. **Vale a senha que o EduTrilha aceitar**, mesmo igual ao CPF. Risco aceito: se o EduTrilha publicado estiver em modo de demonstração, as contas listadas no README dele entram no Tutor.
2. **Administrador do EduTrilha é administrador do Tutor.** Os administradores compartilham o mesmo espaço (configurações, bases e conversas).
3. **Sessão de 7 dias.**
4. **As contas locais que já existem continuam.**
