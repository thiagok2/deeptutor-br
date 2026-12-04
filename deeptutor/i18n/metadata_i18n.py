"""Localized display metadata for built-in tools and capabilities."""

from __future__ import annotations

_CAPABILITY_DESCRIPTIONS: dict[str, dict[str, str]] = {
    "chat": {
        "en": "Default agentic chat with tools, retrieval, memory, and attachments.",
        "zh": "默认智能聊天，支持工具、检索、记忆和附件。",
        "pt-BR": "Chat agêntico padrão com ferramentas, recuperação, memória e anexos.",
    },
    "deep_solve": {
        "en": "Multi-step problem solving with planning, reasoning, and final writing.",
        "zh": "多步骤解题，包含规划、推理和最终作答。",
        "pt-BR": "Resolução de problemas em múltiplas etapas, com planejamento, raciocínio e redação final.",
    },
    "deep_question": {
        "en": "Generate high-quality questions from templates, sources, or learning goals.",
        "zh": "基于模板、资料或学习目标生成高质量题目。",
        "pt-BR": "Gera questões de alta qualidade a partir de modelos, fontes ou objetivos de aprendizagem.",
    },
    "deep_research": {
        "en": "Iterative deep research that decomposes a topic and writes a report.",
        "zh": "迭代式深度研究，分解主题并生成研究报告。",
        "pt-BR": "Pesquisa profunda iterativa que decompõe um tópico e produz um relatório.",
    },
    "math_animator": {
        "en": "Generate math animations or storyboard images with Manim.",
        "zh": "使用 Manim 生成数学动画或分镜图。",
        "pt-BR": "Gera animações matemáticas ou imagens de storyboard com o Manim.",
    },
    "video_lesson": {
        "en": "Generate an animated video lesson (Remotion) that plays in the browser.",
        "zh": "生成可在浏览器中播放的讲解动画视频（Remotion）。",
    },
    "mastery_path": {
        "en": "Structured mastery-based learning with spaced repetition.",
        "zh": "结构化掌握式学习，结合间隔复习。",
        "pt-BR": "Aprendizado estruturado baseado em domínio, com repetição espaçada.",
    },
    "visualize": {
        "en": "Create visual explanations such as SVG, charts, Mermaid, HTML, or Manim.",
        "zh": "生成 SVG、图表、Mermaid、HTML 或 Manim 等可视化讲解。",
        "pt-BR": "Cria explicações visuais como SVG, gráficos, Mermaid, HTML ou Manim.",
    },
    "immersive_reading": {
        "en": "Read a document with the assistant, cited page by page.",
        "zh": "与助手一起阅读文档，逐页标明出处。",
    },
}

_TOOL_DESCRIPTIONS: dict[str, dict[str, str]] = {
    "brainstorm": {
        "en": "Explore ideas broadly and organize them with rationale.",
        "zh": "广泛发散想法，并按理由组织结果。",
        "pt-BR": (
            "Gera várias ideias ou abordagens possíveis para uma pergunta e "
            "explica o raciocínio por trás de cada uma — útil para explorar um "
            "problema antes de fechar em uma resposta."
        ),
    },
    "exec": {
        "en": "Run source code or shell scripts inside an isolated workspace.",
        "zh": "在隔离工作区中运行源码或 shell 脚本。",
        "pt-BR": "Executa código-fonte ou scripts de shell em um ambiente de trabalho isolado.",
    },
    "kb_files": {
        "en": "List the documents a knowledge base holds, with the total count.",
        "zh": "列出知识库中的文档清单与总数。",
        "pt-BR": "Lista os documentos de uma base de conhecimento e o total de itens.",
    },
    "paper_search": {
        "en": "Search arXiv preprints and return paper metadata.",
        "zh": "搜索 arXiv 预印本并返回论文元数据。",
        "pt-BR": (
            "Pesquisa artigos acadêmicos (preprints) no arXiv e retorna título, "
            "autores, resumo e link — útil para perguntas de cunho acadêmico "
            "ou de pesquisa."
        ),
    },
    "zotero_search": {
        "en": "Search a user-supplied Zotero library for references.",
        "zh": "搜索用户提供的 Zotero 文献库。",
    },
    "reason": {
        "en": "Use a dedicated reasoning model call for hard reasoning tasks.",
        "zh": "调用专门的推理模型处理高难度推理任务。",
        "pt-BR": (
            "Aciona um modelo separado, mais forte em raciocínio, para "
            "problemas de lógica ou matemática especialmente difíceis que o "
            "modelo principal sozinho teria dificuldade em resolver."
        ),
    },
    "geogebra_analysis": {
        "en": (
            "Analyzes a photo of a math problem, identifies its geometric "
            "elements (shapes, angles, measurements), and builds an "
            "interactive GeoGebra visualization from it. Requires an "
            "attached image."
        ),
        "zh": "分析数学题图片，识别几何元素，并生成可交互的 GeoGebra 可视化。需要附带图片。",
        "pt-BR": (
            "Analisa uma foto de um problema de matemática, identifica seus "
            "elementos geométricos (figuras, ângulos, medidas) e monta uma "
            "visualização interativa no GeoGebra a partir dela. Exige uma "
            "imagem anexada."
        ),
    },
    "web_search": {
        "en": "Search the web and return sourced results.",
        "zh": "联网搜索并返回带来源的结果。",
        "pt-BR": (
            "Pesquisa na internet por informações atualizadas e retorna os "
            "resultados com o link da fonte, permitindo que o tutor responda "
            "perguntas além do que já sabe."
        ),
    },
    "imagegen": {
        "en": "Generate images from a text prompt with the configured model.",
        "zh": "用已配置的模型，根据文字描述生成图片。",
        "pt-BR": (
            "Gera uma imagem a partir de uma descrição em texto, usando o "
            "modelo de geração de imagem configurado em Configurações → "
            "Modelos."
        ),
    },
    "videogen": {
        "en": "Generate short videos from a text prompt with the configured model.",
        "zh": "用已配置的模型，根据文字描述生成短视频。",
        "pt-BR": (
            "Gera um vídeo curto a partir de uma descrição em texto, usando o "
            "modelo de geração de vídeo configurado em Configurações → "
            "Modelos. A renderização pode levar um minuto ou mais."
        ),
    },
    # "Integrated tools" (CONFIGURABLE_BUILTIN_TOOL_NAMES) — auto-mounted under
    # context gates rather than user-toggled, but admins/partners can still
    # deny them individually. No pre-existing zh copy for these; they fall
    # back to English for zh the same way they did before this dict entry
    # existed (see localized_description's fallback chain).
    "rag": {
        "en": "Searches the knowledge bases attached to the conversation and retrieves the most relevant passages to answer the question.",
        "pt-BR": "Busca nas bases de conhecimento anexadas à conversa e recupera os trechos mais relevantes para responder à pergunta.",
    },
    "read_source": {
        "en": "Loads the full text of an attached document when the short preview isn't enough to answer the question.",
        "pt-BR": "Carrega o texto completo de um documento anexado quando o resumo mostrado não é suficiente para responder à pergunta.",
    },
    "read_memory": {
        "en": "Reads what the app remembers about the user (learning summary, profile, preferences) to personalize tone and examples.",
        "pt-BR": "Lê o que o app já sabe sobre o usuário (resumo de aprendizado, perfil, preferências) para personalizar o tom e os exemplos.",
    },
    "write_memory": {
        "en": "Saves an explicit preference the user stated (writing style, language, format) for future conversations.",
        "pt-BR": "Salva uma preferência que o usuário declarou explicitamente (estilo de escrita, idioma, formato) para conversas futuras.",
    },
    "read_skill": {
        "en": "Reads a skill's full instructions before using it, so the model follows its methodology correctly.",
        "pt-BR": "Lê as instruções completas de uma skill antes de usá-la, para que o modelo siga a metodologia corretamente.",
    },
    "list_notebook": {
        "en": "Lists the user's notebooks and their saved records, so the model knows what already exists before adding to it.",
        "pt-BR": "Lista os cadernos do usuário e os registros salvos neles, para o modelo saber o que já existe antes de adicionar algo novo.",
    },
    "write_note": {
        "en": "Saves or edits a record in the user's notebook — e.g. a conversation summary or content the agent produced.",
        "pt-BR": "Salva ou edita um registro no caderno do usuário — por exemplo, um resumo da conversa ou um conteúdo que o agente produziu.",
    },
    "web_fetch": {
        "en": "Opens a specific link the user shared and extracts its readable content.",
        "pt-BR": "Abre um link específico que o usuário compartilhou e extrai o conteúdo legível dele.",
    },
    "github": {
        "en": "Read-only lookups on GitHub pull requests, issues, repos, and CI runs. Cannot write, comment, close, or merge anything.",
        "pt-BR": "Consultas somente leitura no GitHub — pull requests, issues, repositórios e execuções de CI. Não escreve, comenta, fecha nem faz merge de nada.",
    },
    "load_tools": {
        "en": "Loads additional Extended Tools so they become available to use in this conversation.",
        "pt-BR": "Carrega Ferramentas Estendidas adicionais para que fiquem disponíveis nesta conversa.",
    },
    "cron": {
        "en": "Schedules a task to run automatically later — once at a specific time, on a repeating interval, or on a cron schedule.",
        "pt-BR": "Agenda uma tarefa para rodar automaticamente mais tarde — uma vez em um horário específico, em intervalo repetido, ou numa programação tipo cron.",
    },
    "ask_user": {
        "en": "Pauses to ask the user up to 4 quick clarifying questions when a decision genuinely requires their input.",
        "pt-BR": "Pausa a conversa para fazer até 4 perguntas rápidas ao usuário, quando uma decisão realmente depende dele.",
    },
}


def capability_description_i18n(name: str, fallback: str = "") -> dict[str, str]:
    values = _CAPABILITY_DESCRIPTIONS.get(name)
    if values:
        return dict(values)
    return {"en": fallback, "zh": fallback}


def tool_description_i18n(name: str, fallback: str = "") -> dict[str, str]:
    values = _TOOL_DESCRIPTIONS.get(name)
    if values:
        return dict(values)
    return {"en": fallback, "zh": fallback}


# Bundled preset personas (deeptutor/services/persona/presets/*/PERSONA.md)
# only carry a single-language ``description`` in their frontmatter — there's
# no per-language frontmatter format. This dict overrides the description for
# just these three known preset names; user-authored personas are unaffected
# and keep whatever single description they were written with.
_PERSONA_DESCRIPTIONS: dict[str, dict[str, str]] = {
    "peer": {
        "en": "Curious study partner who thinks alongside you, challenges ideas, and explores together",
        "pt-BR": "Colega de estudos curioso que pensa ao seu lado, questiona ideias e explora junto com você",
    },
    "research-assistant": {
        "en": "Rigorous research assistant focused on citations, methodology, and critical analysis",
        "pt-BR": "Assistente de pesquisa rigoroso, focado em citações, metodologia e análise crítica",
    },
    "teacher": {
        "en": "Patient Socratic tutor who guides through questions instead of giving direct answers",
        "pt-BR": "Tutor socrático paciente que guia através de perguntas em vez de dar respostas diretas",
    },
}


def persona_description_i18n(name: str, fallback: str = "") -> dict[str, str]:
    values = _PERSONA_DESCRIPTIONS.get(name)
    if values:
        return dict(values)
    return {"en": fallback}


def localized_description(values: dict[str, str], language: str) -> str:
    normalized = (language or "en").lower()
    if normalized.startswith("zh"):
        lang = "zh"
    elif normalized.startswith("pt"):
        lang = "pt-BR"
    else:
        lang = "en"
    return (
        values.get(lang)
        or values.get("en")
        or values.get("zh")
        or values.get("pt-BR")
        or ""
    )


__all__ = [
    "capability_description_i18n",
    "localized_description",
    "persona_description_i18n",
    "tool_description_i18n",
]
