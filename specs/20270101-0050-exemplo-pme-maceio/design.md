# Design: cenário de exemplo do gestor da rede de Maceió (novo PME e recomposição)

Status: aprovado pelo Thiago em 01/01/2027 ("aprovado mas vamos sim criar as chaves de produção com Claude"), com a
D8 acrescentada. Requisitos aprovados em 01/01 com as três propostas: lei na íntegra se a fonte oficial estiver no ar,
três metas completas, cópia por conta.

## Achados (01/01)

1. **Onde cada coisa mora.** Cada conta tem a própria pasta `data/users/<uid>/`:
   - **coleções e materiais:** no catálogo da leitura, `user/workspace/reading/_catalog.sqlite3`, e no armazém de
     materiais;
   - **páginas da escrita:** em `user/workspace/co-writer/documents/doc_<id>/`;
   - **conversas:** no armazém de sessões (`get_session_store()`). A conversa do Companheiro se liga à coleção por
     `catalog.attach_session`. A do "Perguntar ao Edu" se prende a um bloco da página por `threads.json` (módulo
     `deeptutor.notes.threads`).
2. **Escrever na conta de outra pessoa.** O upstream já tem `user_context(user, prepare_paths=True)` em
   `deeptutor/multi_user/paths.py`. Um script liga a conta e chama os mesmos serviços das rotas: ingestão da leitura,
   `storage.create_document` da escrita e o armazém de sessões. Não precisa de senha nem de rota nova.
3. **Modelos.** A produção só tem perfis OpenAI; o ativo é `gpt-5.4-mini`, e não há perfil Claude. O local tem um
   perfil Anthropic com `claude-sonnet-5-5` e chave cadastrada (hoje o ativo local é o OpenAI `gpt-4o-mini`). O plano
   Max do Thiago traz créditos mensais de API (US$ 100), usados por uma organização do Claude Console ligada ao plano;
   vencem a cada ciclo e não valem no app nem no Claude Code. O perfil Claude da produção entra pela D8.
4. **Imagem.** A imagem leva `deeptutor/`, `scripts/` e `web/`, mas não `conhecimento/`. O que o cenário precisar em
   produção tem de morar dentro de `deeptutor/`.
5. **Quem é gestor da rede.** `papel_da_conta(conta)` e `catalogo.redes_do_papel(papel)`, a mesma fonte do painel do
   gestor e da Equipe (spec 20261231-1710).

## Decisões

### D1. Um pacote do cenário, dentro do código do fork

O pacote fica em `deeptutor/edutrilha/exemplos/pme_maceio/` e vai junto na imagem.

| Arquivo | O que é |
|---|---|
| `cenario.yaml` | nome e versão do cenário, rede (`2704302`), nome da coleção, lista dos materiais, árvore de páginas e lista das conversas (pergunta, onde fica, para qual material ou página) |
| `materiais/*.md` | cópias legíveis das bases. Saem das linhas "Contexto:" e dos avisos internos, e entra um cabeçalho com a fonte e a data. São geradas pelo montador (D2), nunca à mão |
| `materiais/lei-15388-2026.pdf` (ou `.html`) | texto oficial da Lei 15.388/2026, baixado do Planalto ou do DOU, se estiver no ar |
| `minuta/*.md` | a página "Comece aqui", a página principal do PME e as 8 subpáginas, escritas por mim a partir das bases (D4) |
| `conversas.json` | perguntas e respostas geradas no ensaio (D5) e revisadas |

### D2. Montador: das bases ao pacote

- O montador é `python -m deeptutor.edutrilha.exemplos.montar pme_maceio`, rodado no repositório e nunca em
  produção.
- Ele lê as bases listadas no `cenario.yaml` em `conhecimento/`, limpa e grava em `materiais/`.
- Materiais:
  - `pme-roteiro-novo-plano`, `pme-repertorio-de-metas`, `pne-2026-2036-lei-e-prazos`;
  - de Maceió: `metas-pme`, `sintese-integrada`, `saeb-niveis`, `plano-de-ganho`,
    `financiamento-retrospectiva-perspectivas`, `escolas-municipais` (para a recomposição);
  - `normas-maceio`.
- Ao fim, o montador roda os filtros de segurança e falha se algum pegar:
  - padrão de CPF;
  - "saldo" junto de PDDE;
  - nome de pessoa da lista de bloqueio das bases;
  - dado de aluno.

### D3. Semeador: do pacote às contas

O semeador é `python -m deeptutor.edutrilha.exemplos.semear pme_maceio`.

- **Sem `--aplicar`:** só mostra o que faria. Lista as contas, só com id e papel (sem nome nem CPF), e o que seria
  criado em cada uma.
- **Com `--aplicar`:** cria. `--conta <id>` limita a uma conta (para o ensaio e para quem entrar depois).
- **Contas:** todas as do Tutor cujo `papel_da_conta` é gestor da rede e cuja rede, por `redes_do_papel`, é a 2704302.
  O admin fica de fora.
- **Para cada conta**, dentro de `user_context(conta, prepare_paths=True)`:
  1. ingere os materiais com a mesma função do envio pela tela (`ingest_reading_material` + `register_manifest`) e
     cria a coleção com `create_workspace`;
  2. cria as páginas com `storage.create_document(title, content, parent_id)`: a principal primeiro, depois as
     subpáginas na ordem, com "Comece aqui" fixada no topo;
  3. importa as conversas: `create_session` + `add_message` (pergunta e resposta, com as fontes), ligadas à coleção
     (`attach_session`) ou presas ao bloco da página (`threads`).
- **Registro por conta:** `user/edutrilha/exemplos.json` guarda `{cenário: {versão, coleção, materiais, páginas,
  sessões}}`.
  - O que está no registro nunca é tocado de novo. Se a pessoa editou ou apagou, fica como ela deixou.
  - O que não está no registro é criado.
  - Rodar de novo não duplica, e uma conta nova de gestor recebe tudo na próxima rodada.
- Nada de IA no semeador. A cota do gestor não é usada.

### D4. A minuta (conteúdo)

A minuta é escrita por mim, a partir das bases, no tom do parceiro do gestor ("gestor quer números": curto, número com
fonte e leitura).

- **Página principal:** o que é a minuta ("minuta de trabalho gerada com as bases do Tutor; não é documento oficial; a
  comissão decide"), o prazo (art. 34, cerca de julho de 2027, a confirmar) e o índice.
- **Subpáginas:**
  1. **Comissão e cronograma:** composição sugerida pelo roteiro e cronograma de 15 meses a partir de hoje.
  2. **Balanço do PME 2015–2025:** o placar das 19 metas do `metas-pme`, com as ressalvas ("texto preliminar de
     agosto de 2015", "não alcançada não é juízo").
  3. **Diagnóstico:** por etapa e por território, com a síntese integrada, as escolas e o Saeb por níveis.
  4. **Metas e estratégias:** três metas completas na ficha do roteiro (educação infantil, aprendizagem pelo Saeb e
     tempo integral). As outras ficam com o valor-base e as perguntas para a comissão.
  5. **Plano de recomposição das aprendizagens:** escolas prioritárias por faixa, pelo `saeb-niveis` e pelo
     `plano-de-ganho`, por código Inep e nome da escola, sem pessoas; ações de um ano ligadas à meta de aprendizagem.
  6. **Financiamento:** retrospectiva, VAAR e ICMS educacional em faixas ("estimativa, não promessa").
  7. **Monitoramento:** o desenho da seção 4 do roteiro.
  8. **Consulta pública:** etapas e modelo de chamada.
- **Lacunas:** o que falta fica como "[a comissão completa: <dado que faltaria>]".
- **Fontes:** cada número traz a fonte entre parênteses. No fim de cada página vem a linha "Fontes: …" com o nome
  legível do material da coleção.
- **"Comece aqui":** de 6 a 8 ações curtas (R5.1), cada uma com o lugar onde clicar.

### D5. Conversas de exemplo: geradas uma vez no ensaio local, com o Claude

As respostas são geradas no Tutor local, pelo caminho real da ferramenta. Assim tudo é revisado antes de chegar à
produção, e nenhuma conta de produção fica com conversa de ensaio. A chave é a "tutor-local" da D8.

1. O semeador aplica o cenário na conta do secretário demo, sem as conversas.
2. O perfil Anthropic (`claude-sonnet-5-5`) fica ativo no local só durante a rodada. Depois volta o perfil de hoje.
3. Um script do navegador (Playwright) entra como o secretário demo e faz cada pergunta do `cenario.yaml`:
   - no Companheiro da coleção (de 6 a 8 perguntas);
   - no "Perguntar ao Edu" da minuta (de 3 a 4 perguntas, selecionando o bloco indicado).
4. O exportador lê essas sessões no armazém local e grava `conversas.json`: pergunta, resposta, fontes citadas e lugar.
5. Revisão: eu leio todas. O que tiver número sem fonte, dado errado ou fuga do tema volta para uma nova pergunta ou
   sai. O Thiago confere na tela.
6. Custo: estimado antes de rodar, com o preço oficial do modelo e o tamanho real do contexto medido numa pergunta. A
   rodada só acontece com ok. Os créditos são os do plano Max (D8).

### D6. Produção

A ordem, com ok a cada passo:

1. commit e push;
2. deploy (imagem com o pacote);
3. backup do volume;
4. `docker exec … semear pme_maceio`, sem `--aplicar` (lista de contas para o Thiago ver);
5. `--aplicar`;
6. conferência na tela com uma conta de gestor da rede.

O semeador nunca roda no deploy automático.

### D7. Testes

- **Montador:** a limpeza tira "Contexto:" e o YAML, e os filtros de segurança pegam CPF, "saldo do PDDE" e nome da
  lista de bloqueio.
- **Semeador**, numa pasta de dados temporária com duas contas falsas (gestor da rede de Maceió e professor):
  - só o gestor recebe;
  - sem `--aplicar`, nada muda;
  - a segunda rodada não duplica;
  - página editada e coleção apagada pela pessoa ficam como estão;
  - o registro é gravado.
- **Pacote:** o `cenario.yaml` aponta para arquivos que existem; `conversas.json` tem pergunta, resposta e lugar
  válidos; cada página da minuta tem a linha "Fontes:".
- **Ensaio:** captura da coleção, da minuta e de duas conversas no computador e no celular.

### D8. Perfil Claude no local e na produção

Para esta spec e para os próximos usos de API (cenários, testes de qualidade, parceiros específicos).

1. **Console (Thiago):** organização do Claude Console ligada ao plano Max. Duas chaves com nome: "tutor-local" e
   "tutor-prod", para poder revogar uma sem parar a outra. Se o Console permitir, limite de gasto no workspace.
2. **Local (Thiago, pela tela):** a chave do perfil Anthropic `llm-profile-default` passa a ser a "tutor-local". O
   perfil continua inativo; o padrão segue OpenAI.
3. **Produção (Thiago, pela tela, logado como admin):** Configurações > Modelos > novo perfil de LLM, provedor
   Anthropic, modelo `claude-sonnet-5-5`, chave "tutor-prod".
   - **Não é o perfil ativo.** O `gpt-5.4-mini` continua o padrão de todas as contas.
   - **Sem liberação (grant) para ninguém** nesta spec. Só o admin vê e usa. Liberar para uma conta ou para um parceiro
     é decisão à parte, com ok.
4. **A chave nunca passa por mim:** o Thiago cola na tela. Eu confiro pela leitura do catálogo, só ids, provedor,
   modelos, se há chave (sim ou não) e qual perfil é o ativo.
5. **Sem deploy.** O catálogo fica no volume de dados. Se a tela não refletir, reiniciar pelo Coolify, com ok.

## Riscos

- **Materiais longos.** Um `.md` grande vira muitas seções no leitor. É o mesmo comportamento do envio pela tela, e as
  bases já são divididas por assunto.
- **Dados velhos nas cópias.** Se as bases forem atualizadas, as contas já semeadas ficam com a versão antiga. O
  `versão` do cenário permite uma rodada futura que avisa, sem sobrescrever.
- **Chave na produção.** A "tutor-prod" fica no volume de dados, como as chaves OpenAI. O backup do volume passa a
  levá-la também. Se vazar, revogar no Console e cadastrar outra.
- **Projeções do Inep por município.** Ainda não saíram (roteiro, seção 1). A minuta diz isso onde as metas dependem
  delas.
