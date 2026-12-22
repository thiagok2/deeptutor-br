# Design: base ampla de todos os municípios

## Onde fica

- **Gerador:** `specs/20261219-1100-base-de-achados/scripts/base_ampla.py`, junto dos outros geradores da base.
  - Importa as funções do backend do Observatório (`sis2tea-backend/app/observatorio`), com `PYTHONPATH` apontando para o backend. Não copia a lógica.
  - Lê o banco local `postgresql://localhost/edutrilha`. Só lê; não escreve.
- **Saída:** `conhecimento/gestor/municipios-<uf>/`, com:
  - um arquivo por município: `<ibge>-<nome-sem-acento>-ficha.md`;
  - os arquivos do estado: `<UF>-municipios-ranking-do-ganho.md`, `<UF>-municipios-perdas-e-2027.md` e `<UF>-municipios-a-conferir.md`.
- **Manifesto (`conhecimento/gestor/bases.yaml`):**
  - a base `financiamento` deixa de ser separada: a pasta entra na base `comum`, que passa a ter as regras de financiamento;
  - uma base nova, `municipios-al`, compartilhada, com as fichas e os arquivos do estado;
  - os parceiros ficam com `[comum, <rede>, municipios-al]`;
  - o especialista de finanças fica com `[comum, municipios-al]`.
- **Panorama de Alagoas na comum:** `AL-panorama-municipios.md`, gerado pelo mesmo comando. Traz os números do estado: soma e mediana das redes, quantas ganham e quantas perdem, e o Ideb e o aprendizado adequado do estado. Não traz nenhuma rede em particular.

## O que se reaproveita do backend

| Parte da ficha | Função |
|---|---|
| Porte, indicadores, séries, Ideb, Saeb, VAAR, perda, extras | `comparar.do_municipio` |
| Alavancas do plano de ganho, Ideb da rede, medida (gasto e Fundeb) | `plano.da_rede` |
| Ranking do estado, mediana, quem ganha e quem perde | `plano.municipais_do_estado` |
| Municípios parecidos | `comparar.parecidos` |
| Oferta pública e privada | a função da rota `/contexto/municipios/{ibge}/oferta` |
| Aviso de resultado fora do comum | `a_conferir.de_linhas` (já vem em `a_conferir` nas respostas) |

Se faltar alguma conta, ela entra no backend, com teste, e não no gerador.

## Formato da ficha

Pensada para a busca do DeepTutor: pedaços de 512 tokens (sobreposição 50), busca por sentido e por palavra juntas, 5 pedaços por base, até 3 bases por parceiro. O pedaço chega sozinho ao modelo, então:

- **O nome do município vai em cada título e no começo de cada linha** ("- **Murici, ...:**"). As escolas levam "(Murici, Inep X)" no título.
- **Sem tabela.** Tabela cortada perde o cabeçalho; tudo é linha com rótulo.
- **Palavras de quem pergunta** nos títulos e linhas: "perderam VAAR", "MDE (manutenção e desenvolvimento do ensino)", "por pouco do adequado".
- **Uma ficha por município, com todas as escolas dentro** (nada de um arquivo por escola). Tamanho de 24 KB (Pindoba) a 200 KB (Maceió); a base inteira tem 5 MB.

Seções, nesta ordem: como está a rede; deficiências; o que já ganhou; VAAR ano a ano; o que aconteceu de 2019 a 2025; a rede ano a ano; dinheiro da educação (com mínimos legais); oportunidades; onde o esforço rende mais; escolas por grupo do Saeb; com quem aprender; com quem comparar; posição entre as 102; quem oferece a educação; outros indicadores; perguntas que o gestor faz; o que não se sabe; cada escola da rede.

### Dados ausentes e dados velhos

- **Não se aplica ≠ não se sabe.** Etapa sem matrícula na rede é "não se aplica"; indicador sem dado é "não se sabe". Nunca vira zero.
- **Escola sem Ideb nem Saeb** recebe o motivo que o Censo mostra: só educação infantil; só EJA; sem turma de 5º nem de 9º ano; menos de 10 alunos no 5º e no 9º ano. Sem motivo no Censo: "não se sabe o motivo".
- **Ideb antigo não vale como atual.** Se a escola deixou de oferecer a etapa, ou o último Ideb é anterior a 2023, a linha diz "só histórico".
- **Escola que sumiu do Censo** (nem 2024 nem 2025) aparece só numa lista de nomes.
- **Duas contagens de alunos, cada uma com seu nome:** matrículas do Censo e alunos contados no VAAR (base do "por aluno").
- **Percentual acima de 100%** (creche, pré-escola, CadÚnico) vem com a explicação: a conta usa a população de 2022.
- **Resultado a conferir** (Ideb 2025 ≥ 8 nos anos iniciais ou ≥ 7 nos finais) leva o aviso na rede, nas listas do estado e nas médias de escola muito altas.
- **Empates** no ranking aparecem juntos ("Empatadas, 19 redes, todas com R$ 0"), sem ordem inventada.

## Atualizar

```
cd specs/20261219-1100-base-de-achados/scripts
PYTHONPATH=<backend> python3 base_ampla.py --uf AL      # refaz as fichas e os arquivos do estado
```

- A ordem é fixa (municípios por código; listas por valor e depois por nome), e o arquivo só é regravado se o texto mudou.
- A data da ficha é a da última carga do banco (`max(carregado_em)`), não a hora em que o gerador rodou. Assim, rodar de novo sem carga nova não muda nada.
- Ao fim, o gerador mostra quantas fichas foram criadas, mudadas ou mantidas.

## Testes

- `test_base_ampla.py` (7 testes): rede sem dado nenhum não quebra; etapa não oferecida vira "não se aplica"; Ideb antigo vira histórico; escola fechada vai para a lista; números de Murici batem com a API; Maceió sem aviso; nenhuma tabela, None ou nan; rodar duas vezes não muda nada.
- Perguntas por papel (secretária, prefeito, técnico financeiro, coordenadora, diretora, Seduc), com a busca por palavra do próprio DeepTutor nas bases de cada parceiro: 13 de 13 trazem o trecho da resposta entre os 5 primeiros.

## Riscos

- **A busca traz o município errado.** Por isso o nome do município vai em cada título e cada ficha fica curta. Conferir com perguntas-teste antes de publicar.
- **Tamanho.** A base municipios-al tem 5 MB (cerca de 4.000 pedaços). Indexar leva alguns minutos; perguntar não fica mais lento.
- **Repositório público.** As fichas só têm dado público, agregado por rede, sem nome de aluno ou professor.
