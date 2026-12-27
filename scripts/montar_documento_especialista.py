"""Monta UM documento por componente e ano, juntando o banco do EduTrilha (Saeb) e o ReCAL (BNCC + DESDP).

Uso (variáveis EDUTRILHA_DB_* no ambiente; a senha nunca é impressa):
    python scripts/montar_documento_especialista.py MT 9 ../drive/RecAL.pdf > especialistas/pacote-igor/02-matematica-9ano.md
    python scripts/montar_documento_especialista.py MT 5 ../drive/RecAL.pdf > especialistas/pacote-igor/04-matematica-5ano.md

Fontes, marcadas no texto: [Saeb/EduTrilha] banco · [ReCAL] PDF do referencial · [Proposta] ligação feita por nós, a validar.
Só dado de referência (currículo, escala, matriz); nenhum dado de pessoa.
"""

from __future__ import annotations

import os
import re
import sys

import psycopg

sys.path.insert(0, os.path.dirname(__file__))
import extrair_recal  # noqa: E402

NOMES = {"MT": "Matemática", "LP": "Língua Portuguesa"}
SIGLA_RECAL = {"MT": "MA", "LP": "LP"}

# QEdu (Anexo F da spec 058 do EduTrilha): o que cada estação pede
FOCO_ESTACAO = {
    "Insuficiente": "recuperação de conteúdos",
    "Básico": "reforço escolar",
    "Proficiente": "aprofundamento",
    "Avançado": "atividades desafiadoras",
}

# MT: unidade temática do ReCAL/BNCC -> tema dos descritores do Saeb
TEMA_MT = {
    "Números": "Números e operações/álgebra e funções",
    "Álgebra": "Números e operações/álgebra e funções",
    "Geometria": "Espaço e forma",
    "Grandezas e medidas": "Grandezas e medidas",
    "Probabilidade e estatística": "Tratamento da informação",
}
# MT: cabeçalho do texto da escala -> tema dos descritores
ESCALA_MT = {
    "NÚMEROS E OPERAÇÕES; ÁLGEBRA E FUNÇÕES": "Números e operações/álgebra e funções",
    "ESPAÇO E FORMA": "Espaço e forma",
    "GRANDEZAS E MEDIDAS": "Grandezas e medidas",
    "TRATAMENTO DE INFORMAÇÕES": "Tratamento da informação",
}
# LP: tópico dos descritores do Saeb -> prática de linguagem do ReCAL
PRATICA_LP = {
    "Procedimentos de leitura": "Leitura",
    "Implicações do suporte, do gênero e/ou do enunciador na compreensão do texto": "Leitura",
    "Coerência e coesão no processamento do texto": "Leitura",
    "Relação entre textos": "Leitura",
    "Relações entre recursos expressivos e efeitos de sentido": "Análise linguística",
    "Variação linguística": "Análise linguística",
}


AVISO_GERADO = '<!-- ARQUIVO GERADO por scripts/montar_documento_especialista.py. Não edite aqui: as Partes 4 a 6 vêm de especialistas/fontes/ e as Partes 1 a 3, do banco do EduTrilha e do ReCAL. -->\n'


def nome_arquivo(componente: str, ano: int) -> str:
    return ("matematica" if componente == "MT" else "lingua-portuguesa") + f"-{ano}ano"


def _num(codigo: str) -> int:
    m = re.search(r"\d+", codigo)
    return int(m.group()) if m else 0


def _conexao() -> dict:
    """EDUTRILHA_DB_* por partes ou, sem elas, o EDUTRILHA_DATABASE_URL do .env (spec 20261227-1700)."""
    if os.environ.get("EDUTRILHA_DB_HOST"):
        return {
            "host": os.environ["EDUTRILHA_DB_HOST"],
            "port": os.environ.get("EDUTRILHA_DB_PORT", "5432"),
            "dbname": os.environ["EDUTRILHA_DB_NAME"],
            "user": os.environ["EDUTRILHA_DB_USER"],
            "password": os.environ["EDUTRILHA_DB_PASSWORD"],
        }
    return {"conninfo": os.environ["EDUTRILHA_DATABASE_URL"]}


def _ler_banco(componente: str, ano: str):
    with psycopg.connect(**_conexao(), connect_timeout=5, autocommit=True) as conn:
        conn.read_only = True
        cur = conn.cursor()
        cur.execute(
            "SELECT DISTINCT ordem, nome, nivel_de, nivel_ate FROM trilhas.faixas_de_estacao "
            "WHERE componente=%s AND ano_avaliado=%s AND deleted_at IS NULL ORDER BY ordem",
            (componente, ano),
        )
        faixas = cur.fetchall()
        cur.execute(
            "SELECT nivel, minimo, descricao FROM trilhas.niveis_da_escala "
            "WHERE componente=%s AND ano_avaliado=%s AND deleted_at IS NULL ORDER BY nivel",
            (componente, ano),
        )
        niveis = cur.fetchall()
        cur.execute(
            "SELECT codigo, tema, descricao FROM trilhas.descritores "
            "WHERE componente=%s AND ano_avaliado=%s AND deleted_at IS NULL",
            (componente, ano),
        )
        descritores = sorted(cur.fetchall(), key=lambda d: _num(d[0]))
    return faixas, niveis, descritores


def _estacao_do_nivel(faixas, nivel: int) -> str:
    for _, nome, de, ate in faixas:
        if nivel >= de and (ate is None or nivel <= ate):
            return nome
    return ""


def _progressao_mt(niveis, faixas) -> dict[str, list[tuple[int, str, list[str]]]]:
    """Por tema, o que o aluno faz em cada nível (o texto do Inep vem agrupado por tema)."""
    por_tema: dict[str, list[tuple[int, str, list[str]]]] = {}
    for nivel, _, descricao in niveis:
        atual: str | None = None
        itens: dict[str, list[str]] = {}
        for linha in (descricao or "").splitlines():
            linha = linha.strip()
            if linha in ESCALA_MT:
                atual = ESCALA_MT[linha]
            elif linha.startswith("•") and atual:
                itens.setdefault(atual, []).append(linha.lstrip("• ").strip())
        for tema, bullets in itens.items():
            por_tema.setdefault(tema, []).append((nivel, _estacao_do_nivel(faixas, nivel), bullets))
    return por_tema


def montar(componente: str, ano: int, pdf: str) -> str:
    nome = NOMES[componente]
    faixas, niveis, descritores = _ler_banco(componente, f"{ano}º ano")
    sigla = SIGLA_RECAL[componente]
    vistos: set[str] = set()
    habilidades = []
    for h in extrair_recal.extrair(pdf, sigla, f"{ano:02d}"):  # a mesma habilidade pode repetir em campos de atuação
        if h["codigo"] not in vistos:
            vistos.add(h["codigo"])
            habilidades.append(h)
    esperadas = extrair_recal.ESPERADAS.get((sigla, ano), set())
    faltam = sorted(esperadas - vistos)

    o: list[str] = [AVISO_GERADO, f"# {nome}, {ano}º ano: o que o especialista precisa saber\n"]
    o.append(
        "> **Específico** de componente e ano. O que vale para todos os especialistas está em `01-nucleo-comum.md`.\n"
        "> Documento **montado por programa** (`scripts/montar_documento_especialista.py`) a partir de duas fontes, "
        "juntas aqui porque o especialista usa tudo ao mesmo tempo. Cada trecho diz de onde veio:\n"
        ">\n"
        "> - **[Saeb/EduTrilha]**: escala, estações e descritores, do banco do EduTrilha;\n"
        "> - **[ReCAL]**: habilidades, objetos de conhecimento e DESDP, lidos do PDF do Referencial Curricular de Alagoas (com a página);\n"
        "> - **[Proposta]**: ligação que **nós** fizemos entre as duas fontes e que o Igor precisa validar.\n"
    )
    o.append(
        "## Como o especialista usa este documento\n\n"
        "1. Parte com a **estação** do grupo (Parte 1) e o que o aluno **já faz** naquele nível (Parte 2).\n"
        "2. Escolhe o **tema** (Parte 3) e olha as **habilidades do ReCAL** com as sugestões de trabalho (DESDP) e os **descritores** que a prova mede.\n"
        "3. Monta os módulos **no nível do grupo**, com foco na próxima estação, e deixa claro o que é nível estimado.\n"
        "4. Usa as **sequências prontas** (Parte 5) como modelo, adaptando ao grupo.\n\n"
        "**Para o Igor:** as Partes 1 a 3 são **referência** (do Saeb e do ReCAL): basta conferir por amostra. "
        "As Partes 4 a 6 são **propostas nossas** e é onde mais precisamos da sua validação.\n"
    )

    # Parte 1
    o.append("## Parte 1: as quatro estações [Saeb/EduTrilha]\n")
    o.append(
        "A estação junta níveis da escala. O foco de trabalho de cada uma segue o QEdu "
        "(recuperação, reforço, aprofundamento e desafio).\n"
    )
    for _, estacao, de, ate in faixas:
        faixa = f"nível {de} em diante" if ate is None else (f"nível {de}" if de == ate else f"níveis {de} a {ate}")
        o.append(f"- **{estacao}**: {faixa}. Foco: {FOCO_ESTACAO.get(estacao, '')}.")

    # Parte 2
    o.append("\n## Parte 2: o que o aluno provavelmente faz em cada nível [Saeb/EduTrilha]\n")
    for nivel, minimo, descricao in niveis:
        corte = f", a partir de {int(minimo)} pontos" if minimo is not None else ""
        o.append(f"### Nível {nivel} ({_estacao_do_nivel(faixas, nivel) or 'sem estação'}{corte})\n\n{(descricao or '').strip()}\n")

    # Parte 3
    o.append("## Parte 3: por tema, o que se mede e o que se ensina\n")
    o.append(
        "> **[Proposta]** O EduTrilha ainda não liga cada descritor a uma habilidade (a tabela existe e está vazia). "
        "Por isso juntamos **por tema**: os descritores de um tema e as habilidades do ReCAL do mesmo tema ficam lado a lado. "
        "A ligação fina, descritor a descritor, é uma pergunta para o Igor.\n"
    )
    if componente == "MT":
        progressao = _progressao_mt(niveis, faixas)
        temas = list(dict.fromkeys(TEMA_MT.values()))
        for tema in temas:
            o.append(f"### {tema}\n")
            ds = [d for d in descritores if d[1] == tema]
            o.append("**Descritores [Saeb/EduTrilha]**\n")
            o.extend(f"- **{c}**: {d.strip()}" for c, _, d in ds)
            o.append("")
            prog = progressao.get(tema, [])
            if prog:
                o.append("**Progressão pelos níveis [Saeb/EduTrilha]** (o que o aluno faz neste tema, nível a nível)\n")
                for nivel, estacao, bullets in prog:
                    o.append(f"- *Nível {nivel} ({estacao})*: " + " ".join(b if b.endswith(".") else b + "." for b in bullets))
                o.append("")
            hs = [h for h in habilidades if TEMA_MT.get(h["unidade"]) == tema]
            o.append("**Habilidades e DESDP [ReCAL]**\n")
            o.extend(_bloco_habilidade(h) for h in hs)
            o.append("")
    else:
        topicos = {}
        for c, t, d in descritores:
            topicos.setdefault(PRATICA_LP.get(t, "Leitura"), {}).setdefault(t, []).append((c, d))
        for pratica in ("Leitura", "Análise linguística", "Produção de textos", "Oralidade"):
            o.append(f"### {pratica}\n")
            if pratica in topicos:
                o.append("**Descritores [Saeb/EduTrilha]**\n")
                for topico, itens in topicos[pratica].items():
                    o.append(f"\n*{topico}*\n")
                    o.extend(f"- **{c}**: {d.strip()}" for c, d in itens)
                o.append("")
            else:
                o.append("**Descritores [Saeb/EduTrilha]**: o Saeb **não mede** esta prática em prova; o ReCAL, sim. Vale para o ensino, não para o descritor.\n")
            hs = [h for h in habilidades if h["unidade"].lower().startswith(pratica.split()[0].lower())]
            o.append("**Habilidades e DESDP [ReCAL]**\n")
            o.extend(_bloco_habilidade(h) for h in hs)
            o.append("")
        sem = [h for h in habilidades if not h["unidade"]]
        if sem:
            o.append("### Habilidades sem prática identificada na leitura\n")
            o.extend(_bloco_habilidade(h) for h in sem)

    # Partes pedagógicas (escritas por nós, em especialistas/fontes/); entram antes das lacunas
    extra = os.path.join(os.path.dirname(__file__), "..", "especialistas", "fontes", f"{nome_arquivo(componente, ano)}-metodos.md")
    if os.path.exists(extra):
        o.append(open(extra, encoding="utf-8").read().rstrip() + "\n")

    # Lacunas
    o.append("## Lacunas conhecidas\n")
    o.append("- A ligação descritor a descritor com as habilidades **não existe** no EduTrilha; a juntada acima é por tema **[Proposta]**.")
    o.append("- Diretrizes e atividades por descritor e nível: **vazias** no EduTrilha. É o que o especialista ajuda a construir com o Igor.")
    o.append("- O texto introdutório do ReCAL (abordagem do componente) está em `especialistas/fontes/recal-introducao.md` (fonte oficial, com páginas do PDF).")
    o.append("- O texto do **Ideb** está em `especialistas/fontes/ideb-para-professor.md` (fontes do Inep).")
    o.append("- O texto do **Saveal e do IDEAL** (Seduc/AL) está em `especialistas/fontes/saveal-e-ideal.md`; a fórmula do IDEAL atual não está em documento oficial encontrado.")
    o.append("- O **banco de questões** já existe no EduTrilha (`trilhas.itens`, com nível de Bloom). Faltam mais itens revisados e o Tutor ainda não o lê.")
    if faltam:
        o.append("- Habilidades que a leitura automática do ReCAL **não localizou**, para conferir no PDF: " + ", ".join(faltam) + ".")
    return "\n".join(o) + "\n"


def _bloco_habilidade(h: dict) -> str:
    objeto = f" ({h['objeto']})" if h["objeto"] else ""
    desdp = h["desdp"] or "_sem DESDP no PDF para esta habilidade_"
    return f"- **{h['codigo']}**{objeto} [ReCAL, p. {h['pagina']}]: {h['habilidade']}\n  - *DESDP:* {desdp}"


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    print(montar(sys.argv[1], int(sys.argv[2]), sys.argv[3]), end="")
