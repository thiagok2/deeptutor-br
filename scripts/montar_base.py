"""Divide o documento de um componente/ano em arquivos de base de conhecimento.

Uso: python scripts/montar_base.py matematica-9ano "Matemática, 9º ano"
Lê  especialistas/pacote-igor/<NN>-<id>.md  (o documento montado para validação)
Grava especialistas/base/<id>/*.md           (um assunto por arquivo, sem texto de revisão)
Só grava arquivos; não envia nada à plataforma.
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent / "especialistas"
# Nome de arquivo único entre todas as bases (spec 20261226-2359: a página /fontes/<nome> acha o arquivo pelo nome).
PREFIXO = {
    "matematica-9ano": "MAT9-",
    "lingua-portuguesa-9ano": "LP9-",
    "matematica-5ano": "MAT5-",
    "lingua-portuguesa-5ano": "LP5-",
}
# Bases ainda sem a validação do especialista pedagógico (spec 20261227-1700, resposta 3): todo arquivo abre com o aviso.
PRELIMINAR = {"matematica-5ano", "lingua-portuguesa-5ano"}
AVISO_PRELIMINAR = "> Versão preliminar, ainda não validada pelo especialista pedagógico.\n\n"
DROP = re.compile(
    r"^>?\s*\*{0,2}(Sua posição|Sua resposta|Para o Igor|Respostas do Igor|Versão preliminar, ainda não validada"
    r"|Igor \(oficina, estação|Em cada bloco há uma caixa)",
    re.I,
)


# O texto de base não pode apontar para arquivos que a plataforma não tem.
SUBST = [
    (r" \((núcleo, seção [\d.]+)\)", ""),
    (r'do núcleo \(`01-nucleo-comum.md`\)', 'do documento de base "Cardápio de caminhos para adaptar a atividade"'),
    (r"`especialistas/fontes/[\w-]+\.md`", "documento de base próprio"),
    (r"a do aluno traz só o \*\*gabarito com a resposta final\*\*; a do professor traz a \*\*resolução detalhada\*\* e os erros comuns",
     "a do aluno traz só os enunciados e o espaço de resposta, **sem gabarito**; a do professor traz o **gabarito com a resposta final**, a **resolução detalhada** e os erros comuns"),
    (r"Ver o núcleo comum\.", "Ver o cardápio de adaptações."),
    (r'seção "Para todos e para cada um" do núcleo comum \(`01-nucleo-comum.md`\)', 'documento de base "Cardápio de caminhos para adaptar a atividade"'),
    (r" \(([^()]*?), Igor, \d\d/\d\d\)", r" (\1)"),
    (r"é uma pergunta para o Igor", "ainda não está definida"),
    (r"com o Igor", "com os professores"),
    (r"que o Igor precisa validar", "ainda em validação"),
]


def limpar(texto: str) -> str:
    saida = []
    for linha in texto.split("\n"):
        if linha.startswith("<!--") or DROP.match(linha):
            continue
        linha = re.sub(r"\s*\((Igor, \d\d/\d\d(/\d{4})?)\)", "", linha)
        for velho, novo in SUBST:
            linha = re.sub(velho, novo, linha)
        saida.append(linha)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(saida)).strip() + "\n"


def secoes(texto: str, nivel: str) -> list[tuple[str, str]]:
    partes = re.split(rf"(?m)^({re.escape(nivel)} .*)$", texto)
    return [(partes[i], partes[i + 1]) for i in range(1, len(partes), 2)]


def main(ident: str, titulo: str) -> None:
    origem = next((RAIZ / "pacote-igor").glob(f"0*-{ident}.md"))
    t = limpar(origem.read_text(encoding="utf-8"))
    por_parte = {h.split(":")[0].replace("## ", ""): (h, c) for h, c in secoes(t, "##")}
    out = RAIZ / "base" / ident
    out.mkdir(parents=True, exist_ok=True)

    def grava(nome: str, h1: str, corpo: str) -> None:
        nome = PREFIXO.get(ident, ident.upper() + "-") + nome
        aviso = AVISO_PRELIMINAR if ident in PRELIMINAR else ""
        (out / nome).write_text(f"# {titulo}: {h1}\n\n{aviso}{corpo.strip()}\n", encoding="utf-8")
        print("ok", nome)

    p = por_parte
    grava("01-estacoes-e-niveis.md", "estações e níveis da escala do Saeb",
          p["Parte 1"][1] + "\n## O que o aluno provavelmente faz em cada nível\n" + p["Parte 2"][1])
    grava("02-habilidades-e-descritores.md", "habilidades do ReCAL, desdobramentos e descritores",
          p["Parte 3"][1])
    grava("03-como-ensinar-por-estacao.md", "como ensinar, estação por estação",
          p["Parte 4"][1])
    corpo5 = p["Parte 5"][1]
    seqs = secoes("\n" + corpo5, "###")
    intro = re.split(r"(?m)^### ", corpo5)[0]
    for h, c in seqs:
        letra = re.match(r"### Sequência (\w)", h).group(1).lower()
        grava(f"04{letra}-sequencia-{letra}.md", h.replace("### ", ""), (intro if letra == "a" else "") + c)
    grava("05-perguntas-rapidas-e-limites.md", "perguntas rápidas para saber a estação e limites conhecidos",
          p["Parte 6"][1] + "\n## Limites conhecidos desta base\n" + p["Lacunas conhecidas"][1])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
