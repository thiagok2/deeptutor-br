# Bugfix Requirements Document: fallback de modelo removido

> Spec **retroativa**, escrita depois da implementação (commit `d21b4eb3f`,
> branch `custom/modelo-fallback`). Status: aguardando validação.

## Introduction

Uma conversa guarda o par `profile_id`/`model_id` do modelo usado nela. Quando
o administrador remove ou recria o modelo em Configurações, esse par deixa de
existir e **todo turno seguinte da conversa falha** com
`Invalid LLM selection: selected profile/model was not found`. O problema
apareceu em produção após a migração para a versão nova do upstream, que recriou
a configuração de modelos. O aluno não tem como saber que a saída é abrir outra
conversa ou limpar os dados do navegador.

**Incluído:** turnos do chat (WebSocket, CLI e SDK, que passam pelo preparo de
turno).

**Excluído:** as validações próprias de co-writer, parceiros (partners) e bases
de conhecimento; a atualização imediata do seletor de modelo na tela.

## Glossary

- **Servidor_de_Turnos**: parte do backend que prepara e executa cada mensagem do chat.
- **Catalogo**: lista de conexões e modelos configurados, incluindo os modelos pessoais do usuário.
- **Perfil**: uma conexão com um provedor (ex.: OpenAI), que contém um ou mais modelos.
- **Selecao**: o par `profile_id` + `model_id` enviado com a mensagem ou guardado na conversa.
- **Selecao_Guardada**: a Selecao registrada nas preferências da conversa.
- **Selecao_Orfa**: Selecao que não existe no Catalogo e (a) cujo Perfil também não existe, ou (b) que é igual à Selecao_Guardada.
- **Modelo_Ativo**: o modelo marcado como padrão no Catalogo.
- **Aluno**: usuário autenticado sem papel de administrador.

## Bug Analysis

### Current Behavior (Defect)

1.1 WHEN uma mensagem é enviada numa conversa cujo modelo foi removido THEN o turno é recusado porque a Selecao não é encontrada no Catalogo.

1.2 WHEN o usuário tenta reenviar a mensagem THEN o mesmo erro se repete porque a Selecao_Guardada não é alterada.

1.3 WHEN o Perfil foi recriado em Configurações THEN uma seleção lembrada pelo navegador é recusada porque o identificador antigo não existe mais.

### Expected Behavior (Correct)

2.1 WHEN o administrador envia uma Selecao_Orfa THEN THE Servidor_de_Turnos SHALL executar o turno com o Modelo_Ativo.

2.2 WHEN o Servidor_de_Turnos substitui uma Selecao_Orfa do administrador THEN THE Servidor_de_Turnos SHALL gravar o Modelo_Ativo como Selecao_Guardada.

2.3 WHEN um Aluno envia uma Selecao_Orfa THEN THE Servidor_de_Turnos SHALL escolher o primeiro modelo disponível entre os liberados para esse Aluno.

2.4 WHEN o Servidor_de_Turnos substitui uma Selecao_Orfa THEN THE Servidor_de_Turnos SHALL registrar no log a mensagem `Replacing a model selection that no longer exists in the catalog`.

### Unchanged Behavior (Regression Prevention)

3.1 WHEN a Selecao existe no Catalogo THEN THE Servidor_de_Turnos SHALL CONTINUE TO usar exatamente essa Selecao.

3.2 WHEN a Selecao não existe, o Perfil existe e ela difere da Selecao_Guardada THEN THE Servidor_de_Turnos SHALL CONTINUE TO recusar o turno com `Invalid LLM selection`.

3.3 WHEN um Aluno envia uma Selecao existente que não foi liberada para ele THEN THE Servidor_de_Turnos SHALL CONTINUE TO recusar o turno.

3.4 WHEN um Aluno sem nenhum modelo liberado envia uma mensagem THEN THE Servidor_de_Turnos SHALL CONTINUE TO responder com o erro de acesso a modelo.

3.5 WHEN a mensagem não tem Selecao nem Selecao_Guardada THEN THE Servidor_de_Turnos SHALL CONTINUE TO aplicar o comportamento padrão.

## Bug Condition (Formal)

```pascal
FUNCTION isBugCondition(X)
  INPUT: X of type { selecao: Selecao?, guardada: Selecao?, catalogo: Catalogo }
  OUTPUT: boolean
  RETURN X.selecao != NULL
     AND NOT existe(X.catalogo, X.selecao)
     AND (NOT existePerfil(X.catalogo, X.selecao.profile_id)
          OR X.selecao = X.guardada)
END FUNCTION
```

```pascal
// Fix Checking
FOR ALL X WHERE isBugCondition(X) DO
  ASSERT turno_corrigido(X) usa modelo_existente_e_permitido
END FOR
```

```pascal
// Preservation Checking
FOR ALL X WHERE NOT isBugCondition(X) DO
  ASSERT turno_original(X) = turno_corrigido(X)
END FOR
```
