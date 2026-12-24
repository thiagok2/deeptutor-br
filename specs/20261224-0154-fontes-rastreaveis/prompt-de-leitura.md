# Roteiro da leitura crítica (tarefa de IA, design D7)

Use este roteiro para ler **um arquivo-fonte por vez** e escrever a sua anotação. Vale para qualquer agente.

## O que você recebe
- O arquivo `conhecimento/gestor/<pasta>/<nome>.md`, inteiro. Leia tudo antes de anotar.
- A lista `specs/20261224-0154-fontes-rastreaveis/links-oficiais.yaml` (os únicos endereços oficiais que você pode
  citar, pelo nome curto).
- As regras fixas que o script já aplica sozinho (não repita na anotação):
  - "(INEP nnnnnnnn)" vira link da escola no Observatório, uma vez por seção;
  - o código IBGE do título ou do primeiro parágrafo vira link do município, uma vez no topo;
  - links que o `.md` já tem continuam como estão.

## O que você escreve
`conhecimento/gestor/<pasta>/<nome>.anotacao.yaml`, no formato do design (seção "Anotação"). Campos:

### `titulo`
O título que o gestor entende, sem código IBGE nem jargão de arquivo. Curto. Ex.: "Maceió: escolas da rede
municipal, uma a uma".

### `esconder`
Só o que é **instrução ou andaime para o modelo** e confunde quem lê:
- linhas "Uso: ..." que dizem ao modelo quando usar o arquivo (se a linha descreve o público para uma pessoa, como
  "para pesquisadores e auditores", ela fica);
- as linhas "Contexto: ..." repetidas no começo de cada seção (servem para a busca achar o trecho; na página são
  ruído). A primeira, logo abaixo do título, fica: é a apresentação do arquivo;
- seções de regras de conduta ("ao responder", "não diga").
Não esconda ressalvas, limites ou números: a página mostra o que o modelo leu. Na dúvida, não esconda.
Formas: `linha_comeca: "<início exato da linha>"` (remove toda linha que começa assim; com `onde: secoes`, só dentro
das seções ##, e a apresentação abaixo do título fica) ou `secao: "<título exato do ##>"`.

### `fontes_oficiais`
Em quais seções vale "Fonte oficial: <nome>" no fim, para o gestor conferir na origem. Uma por seção no máximo
duas. Só quando a seção traz número que veio direto daquela fonte (Ideb → `ideb-resultados`; Saeb →
`saeb-resultados`; Censo → `censo-escolar-resultados`; VAAR → `vaar-indicadores`; regra do Fundeb →
`lei-fundeb-14113`). Não ponha em seção que é cálculo nosso (pares, projeção, ganho).

### `links_extra`
Links do Observatório que as regras fixas não fazem e que **ajudam a ver mais**: comparação entre redes
(`/observatorio/comparar/<ibge>/<ibge>`), aba do município (`/municipio/<ibge>/<rede|plano|financiamento|demografia>`),
plano do estado (`/uf/27/plano-municipal`). Use só esses formatos. No máximo 3 por arquivo; cada um no **primeiro**
lugar onde o assunto aparece (`trecho` exato + `secao`).

### `alertas`
O que você acha que o Thiago deve olhar: número que parece errado ou contradiz outro do mesmo arquivo, afirmação forte
sem fonte, frase que pode ser mal lida por um gestor ou por um jornalista. `trecho` exato + `nota` curta. Não corrija
nada; só aponte. Sem alerta, deixe a lista vazia.

## Autocrítica antes de gravar
1. Cada `trecho` existe exatamente no `.md`? (copie, não digite)
2. Algum link é só enfeite? Tire.
3. Escondi algo que uma pessoa precisa para entender um número? Devolva.
4. Inventei endereço? Só `links-oficiais.yaml`, os formatos do Observatório acima ou o que já está no `.md`.
5. `sha256` é o do `.md` que li (`shasum -a 256`), e `lido_em` a data de hoje.

## Depois
Rodar `python3 specs/20261224-0154-fontes-rastreaveis/gerar_fontes.py` e abrir a página gerada para conferir.
