# Design Document: ficha do professor

> Versão 1 (10/12/2026), rascunho para aprovação. Nada foi alterado no código.
> **Decisão de 10/12/2026: consulta direta ao banco** (ver requisitos). Módulo `deeptutor/edutrilha/ficha/`: `consultas.py` (uma definição serve às views `tutor_leitura` em produção e ao modo `cru` em desenvolvimento), `fonte.py` (psycopg, somente leitura, prazo de 4 s, sem registrar o URL), `__init__.py` (cache + reserva). Conexão por `EDUTRILHA_DATABASE_URL`; sem ela, a Ficha fica desligada.

## 1. Visão geral

```
 EduTrilha (API hoje; banco amanhã)
        │  Fonte_da_Ficha  (um arquivo, trocável)
        ▼
 deeptutor/edutrilha/ficha/
   fonte.py     busca  ─────────────┐
   modelo.py    formato + classificação de campos (pessoal? vai para a IA?)
   guarda.py    JSON por professor, validade, falha tolerada
   mascara.py   troca dado pessoal por identificador (e desfaz só na tela)
   para_ia.py   contexto da ficha para o modelo: só ids e rótulos permitidos
        │                              │
        ├─► cota (escola do gestor)    └─► home guiada (estações)  └─► tutor (tom)
        └─► tela: "o que o Edu sabe sobre você"
```

Tudo é módulo do fork. O upstream recebe no máximo **uma ligação**: onde o
contexto do professor é montado para o modelo (ponto a achar na Fase 0).

## 2. Armazenamento (nosso armazenamento de objetos em JSON)

```
<raiz de dados>/edutrilha/fichas/<edutrilha_id>.json        # professor, escola, formação, turmas, estações
<raiz de dados>/edutrilha/alunos/<edutrilha_id>.json        # dados pessoais dos alunos, SÓ para a tela
```

Dois arquivos de propósito: o primeiro pode ser lido por `para_ia`; o segundo
**nunca** é aberto por `para_ia` (teste garante). Formato:

```json
{
  "versao": 1, "buscado_em": 1765371000.0, "fresca_ate": 1765975800.0,
  "professor": {"id": "uuid", "funcao": "DOCENTE"},
  "escola": {"id": "uuid", "rotulo": "E. M. Exemplo"},
  "formacao": [{"id": "uuid", "rotulo": "Licenciatura em Matemática"}],
  "turmas": [{"id": "uuid", "rotulo": "5º A", "etapa": "EF-AI", "ano": 5,
              "componente": "Matemática", "aluno_ids": ["uuid", "uuid"]}],
  "estacoes": [{"codigo": "5N1.8", "rotulo": "…", "turma_id": "uuid",
                "niveis": {"insuficiente": 4, "basico": 11, "proficiente": 9, "avancado": 2}}]
}
```

`niveis` são **contagens** por nível, nunca lista de alunos por nível (o
atalho "Planejar" usa contagem; quem está em cada nível é identificador).

## 3. O que o banco do EduTrilha tem (conferido em 10/12/2026) e o contrato

Conferido por consulta **somente leitura** ao Postgres do EduTrilha (estrutura
e contagens; nenhum nome de aluno foi lido). Os campos da ficha vêm destas
tabelas:

| Parte da ficha | Origem no EduTrilha | Observações |
|---|---|---|
| Professor | `identidade.users` (`id`, `cargo`, `especialidade`, `tags`) | nome, CPF, e-mail e telefone existem, mas **não entram** na ficha da IA |
| Escola(s) | `identidade.vinculos_escola` (`user_id`, `escola_id`, `funcao`, `inicio`, `fim`) → `identidade.escolas` (`nome`, `codigo_inep`, `rede_id`) | um professor pode ter **mais de um vínculo** (e vínculos encerrados com `fim`); usar só os ativos |
| Turmas | `pedagogico.turma_professores` (`professor_id`, `turma_id`, `tipo_vinculo` POLIVALENTE ou ESPECIALISTA) → `pedagogico.turmas` (`nome`, `etapa`, `ano_escolar`, `escola_id`) | componente (matéria) vem de `pedagogico.turma_materias`/`materias` para o especialista |
| Estações (faixas) | `trilhas.faixas_de_estacao` (`componente` LP/MT, `ano_avaliado`, `ordem`, `nome`, `nivel_de`, `nivel_ate`) | tabela de referência; no 9º ano há linhas **repetidas** (provavelmente duas referências): deduplicar |
| Alunos por faixa | `trilhas.grupos` (`turma_id`, `componente`, `faixa`, `nome_da_faixa`, `nivel_complexidade`, **`estudantes_ids`**) | já guarda **só identificadores**; "Sem resultado nesta rodada" é um grupo à parte |
| Formação | **não existe** campo próprio; o mais próximo é `cargo`, `especialidade` e `tags` | decidir com o EduTrilha se cria `formacao` ou se usamos estes |
| Nomes dos alunos (só tela e máscara) | `pedagogico.estudantes` | nunca na ficha da IA |

Pontos que mudam o plano:

- **Alunos por identificador já é o formato do EduTrilha** (`estudantes_ids`): a ficha da IA carrega só contagens e ids; os nomes só entram na tabela da **máscara** (§4) e na tela.
- **Existem dados de demonstração** (`demonstracao = true` em turmas e usuários): a ficha deve carregar a marca, para o Tutor não tratar demonstração como dado real.
- **Estação** no Tutor hoje é um código de habilidade (ex.: 5N1.8). No EduTrilha, "estação" é a **faixa de proficiência** da turma (Insuficiente a Avançado) por componente; as habilidades ficam em `trilhas.habilidades` e `descritores`. A ligação entre os dois (habilidade ↔ faixa) precisa ser especificada na API.
- O EduTrilha tem um esquema `ia` (agentes, gateways, cotas, execuções), mas o Tutor **não depende dele**: tudo do Tutor vive em `tutor.*` (spec da cota, §12).

**Contrato pedido (agora por views, não por API; ver `specs/docs/pedido-ao-edutrilha-acesso-do-tutor.md`):** `GET /api/tutor/professores/{id}/ficha` (conta de
serviço do Tutor, só leitura) devolve escolas ativas, turmas, faixas e
**contagens + ids** por faixa; e `GET /api/tutor/professores/{id}/alunos`, em
chamada separada, devolve os nomes (só para a tela e a máscara). Erros: 404
professor sem ficha; 503 indisponível. Campos desconhecidos são ignorados;
campo ausente nunca derruba o Tutor.

## 4. Classificação de campos (padrão: não vai para a IA)

`modelo.py` declara cada campo com `ia: bool`. `para_ia` monta o contexto só
com campos `ia: true`; campo novo vindo do EduTrilha entra como `ia: false`
até alguém declarar. Hoje:

| Campo | Vai para a IA | Observação |
|---|---|---|
| escola.rotulo, turma.rotulo, etapa, ano, componente | sim | não identificam pessoa |
| estacao.codigo, rotulo, contagens por nível | sim | agregados |
| formacao.rotulo | sim (a confirmar, Pergunta 3) | |
| aluno_ids, turma.id, escola.id | sim | só identificadores |
| professor.nome, e-mail, CPF | não | |
| aluno.nome, matrícula, nascimento, foto, qualquer dado do arquivo `alunos/` | **nunca** | só tela |

### Máscara reversível (substituir, não proibir)

`mascara.py` monta, para cada professor, uma **tabela de pseudônimos** a partir
do arquivo `alunos/` e do nome do próprio professor (só em memória, por pedido):

| Dado | Variantes que viram o mesmo identificador |
|---|---|
| `Maria Souza Lima` | nome completo; `Maria Souza`; `Maria S. Lima`; `M. Souza Lima`; com/sem acento; MAIÚSCULAS; minúsculas |
| primeiro nome `Maria` | só se for **único** na turma do professor; se houver duas `Maria`, o primeiro nome isolado **não** é trocado e o professor recebe o aviso para usar o nome completo |
| CPF, e-mail, telefone, matrícula | por padrão (regex), mesmo de quem não está na ficha |

Regras para não errar nas **réplicas**:

1. **Ordem:** nomes mais longos primeiro, para `Maria Souza Lima` não virar `ALUNO_1 Souza Lima`.
2. **Palavra inteira:** usa limites de palavra sobre o texto já normalizado (sem acento, minúsculo), mapeando as posições de volta ao original; `Ana` não altera `Mariana` nem `banana`.
3. **Identificador estável** por aluno (derivado do id, não do nome), para a conversa fazer sentido de uma mensagem à outra.
4. **Um único ponto:** a máscara roda no **último passo antes do modelo** (camada de chamada, onde a mensagem final já reúne mensagem atual, histórico, anexos convertidos em texto, memória, resumo e título). Assim uma réplica guardada em qualquer lugar também é coberta, sem caçar rota por rota.
5. **Tabela por pedido:** é montada para o professor do pedido e descartada; o texto guardado em disco **não** é reescrito (o histórico mantém o que o professor digitou, e a máscara é reaplicada a cada envio).
6. **Anexos:** o texto extraído do arquivo passa pela mesma máscara; arquivo com muitos nomes vira muitos identificadores e isso é esperado.
7. **Desfazer só na tela:** a resposta do modelo chega com `ALUNO_7F3A`; a tela troca pelo nome (mesma tabela, no servidor, ao enviar a resposta ao navegador do **mesmo** professor). O que é guardado e reenviado ao modelo segue com o identificador. Identificador sem nome na tabela mostra "aluno não encontrado".
8. **Efeito colateral aceito:** o modelo pode "inventar" um identificador parecido; a tela só troca os que existem na tabela.

**Segunda trava independente:** depois da máscara, uma verificação procura
CPF, e-mail e **todo nome conhecido** (todas as variantes) no texto final e
**aborta o envio** se achar, registrando o incidente sem gravar o dado. Os dois
mecanismos têm testes próprios, com os mesmos casos de borda (acento, caixa,
abreviação, `Ana`/`Mariana`, homônimos, nome no meio de URL ou de nome de
arquivo, anexo, histórico).

O aviso ao professor passa a ser **informativo, não bloqueante** ("o Edu vê
`ALUNO_7F3A` no lugar do nome"), mais o aviso de homônimo.

## 5. Busca e validade

- No login (`login.sign_in`), depois da conta ligada: `ficha.garantir(id)` **sem esperar**: cópia com menos de **7 dias** é fresca e basta; mais velha é usada **assim mesmo** enquanto uma busca em segundo plano a renova (a validade de 24 h foi julgada curta).
- Falha: mantém a cópia, registra, tenta no próximo login. Sem cópia: ficha vazia e o resto do Tutor funciona como hoje.
- Cópia com mais de 30 dias e falha repetida: some do contexto (não usa dado velho demais) e avisa o admin.
- Atualização forçada: ação do admin na tela da equipe (spec da cota).
- Desativar conta: apaga ficha e arquivo de alunos em 30 dias.

## 6. Uso pelas outras frentes

- **Cota:** `ficha.escola_de(conta)` alimenta o filtro do gestor escolar; sem ficha, só o admin.
- **Home guiada:** `obterEstacoes()` (hoje exemplos em `contexto-professor.ts`) passa a receber as estações da API do Tutor (`GET /api/edutrilha/ficha`, só da própria conta); sem estações, mantém os atalhos genéricos.
- **Tutor:** um bloco curto no contexto ("Professor de Matemática, 5º ano, escola X; estação 5N1.8 com 11 alunos no básico"), montado por `para_ia`.

## 7. Evolução e upstream

- Trocar API por banco: só `fonte.py`.
- Nova informação do EduTrilha: entra `ia: false`; liberar é decisão registrada.
- Upstream: uma ligação no ponto do contexto do professor, no `como-estender-o-fork.md`, com teste.

## 8. Riscos

| Risco | Tratamento |
|---|---|
| Dado pessoal vazar para o modelo | máscara reversível no último passo + verificação de saída + testes de réplicas (acento, caixa, abreviação, homônimos, anexo, histórico) |
| Máscara trocar parte de outra palavra (`Ana`/`Mariana`) | limite de palavra sobre texto normalizado e testes dedicados |
| EduTrilha fora do ar | cópia por até 30 dias; login nunca espera |
| Campo novo sem classificação | entra como "não" |
| Divergência de formato com o EduTrilha | contrato escrito; campos desconhecidos ignorados; versão no arquivo |
