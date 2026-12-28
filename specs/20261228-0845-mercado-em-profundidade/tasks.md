# Tarefas: mercado em profundidade

Status: implementada e em produção 28/12 (conferência 50/50 no gpt-4.1-mini; base mercado 923 arquivos). Falta: Bahia (11) e commit (com ok).

1. [x] `concorrencia.py`: marcar o `top` (D1) e gravar `trechos/.dados/<UF>.json` (D6). — R1, R5
2. [x] `produtos(f)` com agrupamento dos itens e faixa de preço unitário; seção "Produtos" nas fichas do `top`. — R2
3. [x] Seção "Como entra nas redes" (amparo traduzido, recompra, ata, mais de um vencedor). — R3
4. [x] Relação com o EduTrilha: classificação, seção na ficha e trecho `<UF>-17-edutrilha-e-os-lideres.md`. — R4
5. [x] Tabela-resumo `<UF>-00b-os-que-mais-vendem-N.md`. — R1
6. [x] `regional.py`: panorama NE, trechos NE e linha "Em outros estados" nas fichas. — R5
7. [x] Gerar PE, PB, AL, RN, SE + regional; conferir à mão Learning Set (AL+SE), um líder por estado e um empresa
       individual (não cruza estado). — R6
8. [x] `alma.md`: regras de produto, relação (leitura) e entre estados. — D7
9. [x] `conferencia.py`: perguntas novas (3 por estado + 5 regionais); rodar no gpt-4.1-mini; tudo passa. — R7
10. [x] `local.py`: `anexar` chama `regional.py` e refaz a base; `local.py refazer` agora. — D9
11. [ ] Bahia quando terminar a coleta: limpeza da spec anterior + este formato + conferência. — R8
12. [x] Produção: `publicar.py` (plano, depois `--executar`), só com ok do Thiago. — R7

## Notas da implementação (28/12)

- Produtos agrupados pelo tipo (não por texto: o PNCP descreve o mesmo serviço com palavras diferentes em cada rede), com
  até 3 descrições reais de exemplo; livro paradidático sem títulos (trazem autor). Padrões novos antes do filtro de
  equipamento: "capacitação de pessoal/gestão da aprendizagem" = formação (FGV em SE); "ambiente tecnológico/laboratório
  maker" = robótica e laboratório maker (CIP em PB).
- Relação "complementa" = tipo principal em robótica, software de gestão ou cursos para alunos (sem exigir venda pedagógica).
- Panorama NE: os 10 maiores em valor entre os que estão em 2+ estados, mais os 5 presentes em mais estados.
- Conferência: 50 perguntas (30 antigas + produto, relação e outros estados por UF + 5 regionais).
