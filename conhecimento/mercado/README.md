# Especialista em oportunidade: como ler

Base interna da equipe do EduTrilha (não é para o gestor da rede). Um arquivo por estado, todos com a mesma estrutura, para
conversar sobre: **quem compra o quê, quem são os concorrentes e o que vendem, quem perdeu dinheiro (VAAR e ICMS) e onde o
EduTrilha cabe, a que preço e por qual caminho de compra.**

| Estado | Arquivo | Compras | Situação |
|---|---|---|---|
| Pernambuco | [PE.md](PE.md) e [PE-contratos.md](PE-contratos.md) | PNCP 2023–2026, coleta completa de 26/12/2026 | pronto |
| Alagoas | AL.md | espera a nova coleta (`compras_educacao_AL_v2.jsonl`) | a gerar |
| Sergipe, Paraíba, Rio Grande do Norte | SE.md, PB.md, RN.md | coleta do recorte inteiro em andamento | a gerar |
| Comparação entre estados | (esta página, quando houver dois ou mais) | | |

## Regenerar

```bash
cd deeptutor-br/specs/20261225-1800-mercado-pe-se-pb-rn/scripts
<venv do sis2tea-backend>/bin/python especialista_mercado.py --uf PE
```

Cada estado tem dois arquivos: `<UF>.md` (a análise) e `<UF>-contratos.md` (cada contrato, por fornecedor e por rede: quem
contratou, objeto, valor, R$ por aluno, item principal com quantidade × preço unitário, modalidade, ata, link). Só leitura: arquivo do PNCP em `fontes/pncp/compras_educacao_<UF>.jsonl` (usa o `_v2` quando existir) e banco **local**
(o script se recusa a rodar fora de `localhost`). Escreve `conhecimento/mercado/<UF>.md`.

## Regras

- **Fato** é número com fonte e ano. **Leitura** vem marcada com 💡: interpretação ou hipótese para conversar.
- **Valor** de compra é o homologado ou contratado no PNCP, não o pago. 2023 quase não aparece (o PNCP só ficou obrigatório
  para os municípios em 2024). 2026 vai até a data da coleta.
- **Fora da coleta**: merenda, transporte escolar, obra, uniforme e limpeza (o coletor não guarda), e compra feita fora do PNCP.
- **Filtro do que é educação**, em camadas, cada uma contada na seção 0 de cada estado:
  1. software de outra área (saúde, tributos, folha, compras);
  2. unidade compradora de saúde ou assistência (sempre fora), ou de outra área quando o objeto não fala da rede de ensino;
  3. ensino superior, conservatório e autarquias fora da rede;
  4. objeto que não é solução educacional: hotel, buffet, aluguel de espaço, show, serviço jurídico ou tributário;
  5. valor acima de R$ 3.000 por aluno da rede: fora da soma e listado para conferir (quase sempre erro de digitação).
- **Pessoa física**: nunca aparece nome. O coletor já tira nome e documento de pessoa física. Empresa cuja razão social é nome
  de pessoa (ME, EPP, EIRELI, ou iniciais e sobrenome, ou prenome e sobrenome) aparece como "empresa individual", sem CNPJ,
  e o nome some também do texto do objeto. Nome de autor de livro também sai do objeto; do item, só o tipo de produto.
- **Estimativas** (perda de VAAR, ICMS até a média, faixa de preço, retorno) dizem como foram feitas ao lado do número.

## Tipos de solução (como as categorias do PNCP foram agrupadas)

| Tipo | Categorias do coletor | O EduTrilha oferece? |
|---|---|---|
| formação e acompanhamento | formação de professores; assessoria, mentoria e cursos; alfabetização e reforço | sim |
| material didático e sistema de ensino | sistema de ensino, apostila e livro | sim |
| avaliação, simulado e questões | avaliação e simulado | sim (banco de questões na plataforma) |
| plataforma e conteúdo digital | plataforma e conteúdo digital | sim |
| programa pedagógico (projetos, kits) | programa pedagógico | sim, em parte |
| software de gestão escolar | software: educação | não (adjacente) |
| robótica e equipamento | robótica e tecnologia | não |
| material escolar (consumo) | material escolar | não |

## VAAR e ICMS em uma linha

- **VAAR**: parte do Fundeb paga pela União a quem cumpre cinco condições (I diretor por mérito ou consulta; II 80% no Saeb;
  III reduzir desigualdade de aprendizagem; IV colaboração com o estado; V currículo pela BNCC) e melhora resultados. Quem não
  se habilita fica sem nada no ano. Em PE, a condição III é a que mais derruba.
- **ICMS educacional**: parte da cota municipal do ICMS repartida pelo resultado da educação. O bolo é fixo: o que uma rede
  ganha, outra perde. "Valor de um passo" = quanto a rede ganha por ano se o índice subir um passo, com os outros parados.

## Perguntas que o especialista responde bem

- Quais redes de PE perderam VAAR e por quê? Quanto deixaram de receber?
- Quem mais perde no ICMS educacional, e quanto vale um passo para essa rede?
- Essa rede compra o quê, de quem, por quanto e por qual caminho (pregão, ata, inexigibilidade, dispensa)?
- Quem são os concorrentes em formação, material, avaliação e plataforma, e em quantas redes estão?
- Quanto o mercado paga por aluno, por livro, por kit, por hora de formação?
- Qual a faixa de preço para essa rede, e cabe na dispensa?
- Que compras de 2026 ainda estão sem resultado (janela)?
- Esse fornecedor vendeu o quê, para quais redes, a que preço em cada contrato e por aluno? (`<UF>-contratos.md`)
- O que essa rede contratou, de quem, com qual objeto? (`<UF>-contratos.md`, por rede)
