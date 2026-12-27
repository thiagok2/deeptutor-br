# Design: gestores usam o modo professor com as turmas que alcançam

Status: aprovado pelo Thiago em 26/12/2026.

Tudo fica no módulo do fork (`deeptutor/edutrilha/`, `web/features/edutrilha/`). Nenhum arquivo novo do upstream
é tocado.

## Achado que orienta o design

Hoje, todo o caminho do professor lê as turmas de um lugar só: a **Ficha** da conta (`ligacao.ficha_da_conta`). Dela
saem a lista de turmas da tela, a estação (`ler_estacao`), a página da turma (`ler_turma`), os nomes dos alunos
(`nomes_dos_codigos`), o PEI, o bloco enviado ao modelo (`montar_bloco`) e o especialista (`parceiro_da_selecao`).
Cada uma dessas funções já confere se a turma pedida está na Ficha.

O design aproveita isso: em vez de mexer em cada função, troca **de onde vem a lista de turmas**. Para o gestor, ela
passa a ser a das turmas que ele alcança. A conferência de cada função continua igual e passa a valer para o alcance.

A Ficha "de identidade" (nome, escola e perfil no alto da tela e na página Ficha) **não muda**. O alcance é outro
objeto, do mesmo tipo, usado só no caminho do professor.

## D1. O alcance: `deeptutor/edutrilha/contexto/alcance.py` (novo)

```python
def ficha_do_alcance(conta: str) -> Ficha | None
```

| Perfil da conta | Resultado |
|---|---|
| Docente | `ficha_da_conta(conta)`, sem mudança |
| Gestor escolar | Ficha com as turmas das escolas do vínculo (`vinculos_escola.escola_id`) |
| Gestor da rede | Ficha com as turmas de todas as escolas da rede (`escolas.rede_id = vinculos_escola.rede_id`) |
| Outro / erro | `None` (nega) |

- As consultas novas ficam em `contexto/consultas.py`, lendo as tabelas direto, como já fazem `gestor/consultas.py` e
  as estações. Só entram turma ativa e escola ativa, e as estações vêm da mesma consulta de hoje (`turma_faixas`).
- `Ficha.escolas` traz só as escolas com turma. Cada turma tem `escola_id`, e a tela agrupa por escola.
- Há um cache por conta de 10 minutos, no mesmo diretório do cache da Ficha. Se o banco falhar, usa a última cópia
  (`atual=False`), como a Ficha já faz.
- **Limite de escala:** com milhares de turmas na rede, a lista inteira fica pesada. Hoje Maceió tem 14. Fica anotado:
  depois de 300 turmas, a lista passa a ser buscada por escola.

## D2. Quem usa o alcance

Troca `ficha_da_conta(...)` por `ficha_do_alcance(...)` nestes pontos, todos do fork:

| Arquivo | Uso |
|---|---|
| `contexto/api.py` | `/estacao`, `/nomes`, `/turma/{id}`, `/turma/{id}/pei/{codigo}` |
| `contexto/ligacao.py` | `_parceiro_da_turma`, `texto_do_contexto` |
| `ver_como.py` | `_tem_turmas` (sorteio de professor) continua com a Ficha; o gestor não muda |

E as regras de quem vê:
- `gestor_da_aula(conta)` passa a ser `alcanca_turmas(conta)`: gestor com pelo menos uma turma no alcance.
- `ve_turmas()` e `_como_professor()` usam o mesmo critério. Assim o modo professor aparece para o gestor da rede e
  para o gestor escolar com turma na escola (R1).

**Rota nova:** `GET /api/edutrilha/contexto/turmas`. Devolve as escolas e as turmas do alcance, no mesmo formato da
Ficha da tela (`FichaTurma`, `FichaEscola`). O docente continua usando a Ficha. O gestor, no modo professor, usa essa
rota.

## D3. O bloco do modelo para o gestor

`montar_bloco` hoje descreve "o professor": a escola principal e as matérias de todas as turmas. Para o gestor, o
bloco recebe uma Ficha **recortada à turma escolhida** (`recortar(ficha, turma_id)`, só aquela turma e a escola dela).
A linha de perfil passa a dizer "Gestor(a) da rede consultando a turma, no lugar do professor" (ou "Gestor(a)
escolar"). Assim o modelo não mistura escolas.

## D4. Especialistas para todos (R5): `politica_docente.conceder_modelo`

No login, toda conta ligada ao EduTrilha (docente e gestores) recebe também os parceiros do
`contexto/mapa_parceiros.json` (hoje Matemática e Língua Portuguesa 9º ano). Isso é somado ao que já é concedido. O
servidor continua escolhendo o especialista pela turma (`_parceiro_da_turma`), e o seletor segue escondido.
`_rota_do_gestor` só olha os parceiros do gestor, então o especialista nunca vira destino do modo gestor.

## D5. Registro (R7)

Em `aplicar`, quando o turno de um gestor vem com uma turma, chama
`log_usage("edutrilha_turma", turma_id, "consulta_do_gestor", {"escola_id": ...})`. Isso grava no log de auditoria
do servidor. O administrador no "ver como" já é registrado pela própria spec do ver como.

Para não gravar a cada mensagem, registra uma vez por conta, turma e dia (memória do processo).

## D6. Tela

`useContexto.ts`:
- `permitido` passa a usar `meu.alcanca_turmas` (novo campo de `/meu-parceiro`, no lugar de `da_aula`);
- no modo professor, o gestor lê `/contexto/turmas` em vez da Ficha.

`ContextoDaConversa.tsx`:
- quando as turmas vêm de mais de uma escola, aparece primeiro a escolha da escola (chips com o nome da escola e o
  número de turmas, e busca quando passa de 12). Escolhida a escola, aparecem as turmas dela, como hoje;
- com uma escola só, o passo some.

`selecao.ts`: a seleção ganha `escolaId`. Trocar de escola limpa turma e estação.

**"Voltar ao início" (R4):** um botão em `SeloDeContexto` e na home do gestor no modo professor. Ele faz
`limparSelecao()` e `definirModoDoGestor("gestor")`.

**Modo por conta (R10):** a chave do `localStorage` passa a incluir a conta da tela
(`edutrilha:modo-do-gestor:<conta>`). `/meu-parceiro` devolve `conta` para isso. O servidor continua conferindo.

## D7. Consolidar antes (R9)

Testes novos que fixam o que existe, escritos **antes** de mexer:
- gestor por IBGE e por UF; sem parceiro próprio, o padrão Alagoas;
- docente nunca recebe o parceiro do gestor;
- o destino do turno vem do servidor (o `consult_partner_id` do navegador é descartado);
- modo professor pedido por quem não alcança turma: ignorado.

Testes da mudança:
- alcance por perfil (docente igual a hoje; gestor escolar só a escola; gestor da rede só a rede);
- turma de fora do alcance recusada em `/estacao`, `/turma/{id}`, `/nomes`, PEI e no turno;
- bloco recortado à turma e perfil de gestor;
- especialistas concedidos no login;
- registro uma vez por turma e dia;
- tela: passo da escola, "Voltar ao início" e modo por conta.

## D8. Papel da tela (R13), aprovado em 26/12

Hoje a decisão está em `ligacao.py` (`e_docente`, `gestor_da_aula`, `ve_turmas`, `_como_professor`) e, na tela, em
`useListaGuiada().contexto`, `eGestor`, `alcanca_turmas ?? da_aula` e no `gestorDaAula` do `ChatWorkspace`. Vira um
lugar só, sem mudar o comportamento.

**Servidor: `deeptutor/edutrilha/papel.py` (novo)**

```python
@dataclass(frozen=True)
class Papel:
    tipo: str            # "docente" | "gestor_escolar" | "gestor_rede" | "admin" | "outro"
    conta: str | None    # a conta da tela (ver como) ou None no "como gestor da rede"
    rede_id: str | None
    como_rede: bool      # administrador usando o papel de gestor de uma rede (D9)
    alcanca_turmas: bool
    parceiros: tuple[ParceiroDoPapel, ...]   # do catálogo (D10), com tipo e rótulo

def papel_da_tela() -> Papel   # cache por requisição; erro: Papel("outro"), que nega tudo
def pode_modo_professor(p: Papel) -> bool   # gestor (ou admin como gestor) que alcança turmas
def usa_contexto(p: Papel, payload) -> bool # docente, ou modo professor pedido e permitido
```

- `ligacao.py`, `contexto/api.py` e `/meu-parceiro` passam a perguntar só ao `Papel`. As quatro funções somem (ou ficam
  como atalhos de uma linha até o fim da etapa, removidas na limpeza).
- `alcance.ficha_do_alcance` recebe o `Papel` em vez de descobrir o perfil de novo.
- `/meu-parceiro` devolve `papel` (tipo, como_rede, rede, alcanca_turmas, parceiros). `da_aula` continua no JSON, com o
  mesmo valor, porque o `ChatWorkspace` (upstream) o lê; sem mudar o upstream.

**Tela: `web/features/edutrilha/papel/usePapel.ts` (novo)**

Um hook, alimentado por `/meu-parceiro`, devolve: `tipo`, `homeDeGestor`, `podeModoProfessor`, `modo`, `passos`
(rede/escola/turma/estação), `parceiroDeNormas`. `useContextoDaTela`, `HomeDoGestor`, `TrocaDeModo` e o selo passam a
ler dele. O professor: `podeModoProfessor = false`, sem troca, sem home de gestor.

## D9. Administrador como gestor da rede (R11)

- **Servidor (`ver_como.py`, fork):** além de "ver como pessoa", guarda "como gestor da rede" (`rede_id`) por
  administrador, no mesmo arquivo de estado e com o mesmo registro de auditoria (`_registrar`). Os dois são exclusivos:
  entrar em um encerra o outro. Rotas: `GET /api/edutrilha/ver-como/redes` (redes com turma: nome, UF, escolas,
  turmas, com busca), `POST /ver-como/rede {rede_id}`, e o `DELETE` atual encerra os dois.
- `papel_da_tela()`: administrador com rede ativa → `Papel(tipo="gestor_rede", como_rede=True, rede_id=…)`. Alcance =
  turmas da rede (`alcance._buscar([rede_id], [])`, cache por rede); parceiro do gestor = o da rede (IBGE/UF), como
  para um gestor de verdade; especialistas e normas do catálogo. Fora disso, o administrador é `admin`, igual a hoje.
- Registro das turmas consultadas: `log_usage` não grava administrador, então vai para `logger.info` (conta, rede,
  turma), uma vez por turma e dia, no mesmo `registrar_consulta_do_gestor`.
- **Tela:** página `web/app/(workspace)/edutrilha/como-gestor/page.tsx` (arquivo novo, só chama o componente do fork)
  com `EscolhaDaRede.tsx` (busca, cartões com nome, UF e número de turmas). Entrada: item "Acessar como gestor da rede"
  no `MenuVerComo`. A `FaixaVerComo` mostra "Como gestor da rede · Maceió", com "Trocar a rede" e "Voltar à minha
  tela". Daí em diante é a tela do gestor, sem código próprio.
- "Voltar ao início" (modo professor) volta ao modo gestor daquela rede; "Voltar à minha tela" encerra.

## D10. Catálogo de parceiros (R12, R13)

> **Ajuste na implementação (26/12):** em vez de um JSON único, o catálogo é o módulo `catalogo.py`, que lê os mapas
> que já existiam (`gestor/mapa_parceiros_gestor.json`, também lido pela busca e pela conferência de números, e
> `contexto/mapa_parceiros.json`) e um mapa novo, `parceiros_normas.json`. Mover os mapas obrigaria a mexer na busca e
> na conferência sem ganho; quem decide continua sendo um lugar só. O link das normas usa o mesmo campo do turno
> (`edutrilha_modo = "normas"`), então nenhuma chave nova passa pelo upstream.
>
> **Upstream (ok do Thiago, 26/12; também `request_preparer.py`: `raw_config.pop("edutrilha_modo")`, que faltava desde a spec do acesso por perfil e derrubava o turno com "Extra inputs are not permitted"):** para o turno do administrador "como gestor da rede" passar pela política do gestor
> (rota ao parceiro da rede, especialista e bloco da turma), `multi_user/learning_access.py` troca as duas linhas do
> fork que já existem (`pessoa_vista` → `ver_como.politica_vista`). Sem isso, a tela fica como a do gestor, mas o
> turno do administrador segue sem a rota do servidor.

`deeptutor/edutrilha/parceiros_catalogo.json` substitui `contexto/mapa_parceiros.json` e a busca do parceiro da rede
espalhada em `gestor/`. Cada linha:

```json
{"id": "…", "tipo": "rede_gestor" | "especialista" | "normas_da_rede",
 "papeis": ["docente", "gestor_escolar", "gestor_rede"],
 "alcance": {"ibge": "2704302"} | {"uf": "AL"} | {"todos": true},
 "por": {"componente": "MT", "anos": ["5"]}}        // só no especialista
```

- `deeptutor/edutrilha/catalogo.py` (novo): `parceiros_do_papel(papel)`, `especialista_da_turma(papel, turma,
  componente)`, `normas_da_rede(papel)`. O parceiro da rede do gestor continua com a regra de hoje (IBGE, depois UF,
  depois o padrão de Alagoas), agora lida do catálogo; testes da consolidação garantem que nada muda.
- Concessão no login (`politica_docente.conceder_modelo`) = `parceiros_do_papel`. O administrador já vê todos.
- **Normas da rede no turno:** o link manda `config.edutrilha_parceiro = "normas"` (pedido, não id). O servidor troca
  pelo `normas_da_rede(papel)`; sem parceiro na rede, o turno segue sem ele. O id vindo do navegador continua
  descartado.
- **Tela:** `LinkDasNormas.tsx` na home do professor e na do gestor (dentro de componentes do fork), visível só se
  `usePapel().parceiroDeNormas`. Abre conversa nova com o pedido "normas" guardado para o turno, como o modo professor.
- Nesta rodada: um parceiro de exemplo no catálogo de testes; nenhum parceiro real é criado.

## Arquivos

| Novo | Alterado (todos do fork) |
|---|---|
| `deeptutor/edutrilha/contexto/alcance.py` | `contexto/api.py`, `contexto/ligacao.py`, `contexto/consultas.py`, `contexto/bloco.py` |
| `tests/multi_user/test_edutrilha_alcance.py` | `politica_docente.py`, `ficha/api.py` (`/meu-parceiro`) |
| `tests/multi_user/test_edutrilha_rota_por_perfil.py` (consolidação) | `web/features/edutrilha/contexto/*`, `gestor/meuParceiro.ts`, `gestor/HomeDoGestor.tsx` |
| `web/tests/edutrilha-gestor-professor.spec.tsx` | |
