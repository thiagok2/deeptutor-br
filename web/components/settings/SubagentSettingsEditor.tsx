"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { CheckCircle2, Loader2, RefreshCw, XCircle } from "lucide-react";
import { useTranslation } from "react-i18next";

import {
  SettingRow,
  SettingSection,
  SettingsPageHeader,
  selectClass,
  inputClass,
} from "@/components/settings/shared";
import { Toggle } from "@/components/settings/Toggle";
import { agentGlyph } from "@/components/agents/agent-icons";
import {
  getBackendOptions,
  getSubagentSettings,
  syncBackendOptions,
  updateSubagentSettings,
  type SubagentBackendConfig,
  type SubagentBackendOptions,
} from "@/lib/subagents-api";

type Lang = { zh: string; en: string; "pt-BR": string };

/** The CLI default sentinel — empty model/effort means "let the CLI decide". */
const CUSTOM = "__custom__";

// Defaults mirror BackendConfig in deeptutor/services/subagent/config.py so the
// form shows the same starting state the backend would synthesize.
const DEFAULTS: Required<
  Pick<
    SubagentBackendConfig,
    | "enabled"
    | "model"
    | "effort"
    | "system_prompt"
    | "permission_mode"
    | "sandbox"
    | "approval"
    | "network_access"
    | "ephemeral"
    | "auto_approve"
    | "thinking"
    | "forward_images"
  >
> = {
  enabled: true,
  model: "",
  effort: "",
  system_prompt: "",
  permission_mode: "bypassPermissions",
  sandbox: "workspace-write",
  approval: "never",
  network_access: false,
  ephemeral: false,
  auto_approve: true,
  thinking: true,
  forward_images: false,
};

/**
 * Which knobs each backend kind actually honors — the editor renders from this
 * table instead of per-kind branches. Mirrors what the Python backend reads:
 * e.g. only Claude Code / Gemini use `permission_mode`, only Codex has its
 * sandbox family, kimi/opencode/mimo take the `auto_approve` reply switch.
 */
type KindFeatures = {
  effort: boolean;
  systemPrompt: boolean;
  permissionMode: boolean;
  codexSandbox: boolean;
  autoApprove: boolean;
  thinking: boolean;
  forwardImages: boolean;
};

const KIND_FEATURES: Record<string, KindFeatures> = {
  claude_code: {
    effort: true,
    systemPrompt: true,
    permissionMode: true,
    codexSandbox: false,
    autoApprove: false,
    thinking: false,
    forwardImages: true,
  },
  codex: {
    effort: true,
    systemPrompt: false,
    permissionMode: false,
    codexSandbox: true,
    autoApprove: false,
    thinking: false,
    forwardImages: true,
  },
  gemini: {
    effort: false, // no reasoning-effort flag
    systemPrompt: true,
    permissionMode: true, // canonical values map onto --approval-mode
    codexSandbox: false,
    autoApprove: false,
    thinking: false,
    forwardImages: true, // @path syntax
  },
  kimi: {
    effort: false,
    systemPrompt: true,
    permissionMode: false,
    codexSandbox: false,
    autoApprove: true, // --yolo
    thinking: true, // --thinking / --no-thinking
    forwardImages: false, // no headless image input
  },
  opencode: {
    effort: true, // --variant
    systemPrompt: true,
    permissionMode: false,
    codexSandbox: false,
    autoApprove: true, // permission.asked replies
    thinking: false, // the event bus always streams reasoning
    forwardImages: true, // file parts on the server API
  },
  mimo: {
    effort: true,
    systemPrompt: true,
    permissionMode: false,
    codexSandbox: false,
    autoApprove: true,
    thinking: false,
    forwardImages: true,
  },
};

const FALLBACK_FEATURES: KindFeatures = KIND_FEATURES.claude_code;

const DISPLAY_NAMES: Record<string, string> = {
  claude_code: "Claude Code",
  codex: "Codex",
  gemini: "Gemini CLI",
  kimi: "Kimi CLI",
  opencode: "opencode",
  mimo: "MiMo Code",
};

// Per-kind flavor for the system-prompt section: how the instruction reaches
// the agent (a real flag, a native prompt field, or a first-message prefix).
const SYSTEM_PROMPT_HINT: Record<string, Lang> = {
  claude_code: {
    zh: "追加到该智能体的系统提示（--append-system-prompt）。",
    en: "Appended to the agent's system prompt (--append-system-prompt).",
    "pt-BR":
      "Anexado ao prompt de sistema do agente (--append-system-prompt).",
  },
  gemini: {
    zh: "Gemini CLI 没有系统提示 flag——该指令会前缀在每个新会话的第一条消息上。",
    en: "Gemini CLI has no system-prompt flag — the instruction is prefixed to each new session's first message.",
    "pt-BR":
      "A Gemini CLI não tem uma flag de prompt de sistema — a instrução é adicionada como prefixo à primeira mensagem de cada nova sessão.",
  },
  kimi: {
    zh: "Kimi CLI 没有系统提示 flag——该指令会前缀在每个新会话的第一条消息上。",
    en: "Kimi CLI has no system-prompt flag — the instruction is prefixed to each new session's first message.",
    "pt-BR":
      "A Kimi CLI não tem uma flag de prompt de sistema — a instrução é adicionada como prefixo à primeira mensagem de cada nova sessão.",
  },
  opencode: {
    zh: "通过服务器 API 的 system 字段注入到每个新会话。",
    en: "Injected into each new session via the server API's system field.",
    "pt-BR":
      "Injetado em cada nova sessão através do campo system da API do servidor.",
  },
  mimo: {
    zh: "通过服务器 API 的 system 字段注入到每个新会话。",
    en: "Injected into each new session via the server API's system field.",
    "pt-BR":
      "Injetado em cada nova sessão através do campo system da API do servidor.",
  },
};

const PERMISSION_MODES: { value: string; label: Lang }[] = [
  {
    value: "bypassPermissions",
    label: {
      zh: "绕过权限 · 全自主（推荐）",
      en: "Bypass permissions · autonomous (recommended)",
      "pt-BR": "Ignorar permissões · autônomo (recomendado)",
    },
  },
  {
    value: "acceptEdits",
    label: {
      zh: "自动接受编辑",
      en: "Accept edits automatically",
      "pt-BR": "Aceitar edições automaticamente",
    },
  },
  {
    value: "default",
    label: {
      zh: "默认 · 可能等待确认",
      en: "Default · may wait for prompts",
      "pt-BR": "Padrão · pode aguardar confirmações",
    },
  },
  {
    value: "plan",
    label: {
      zh: "计划模式 · 只读",
      en: "Plan mode · read-only",
      "pt-BR": "Modo de planejamento · somente leitura",
    },
  },
];

const SANDBOXES: { value: string; label: Lang }[] = [
  {
    value: "read-only",
    label: { zh: "只读", en: "Read-only", "pt-BR": "Somente leitura" },
  },
  {
    value: "workspace-write",
    label: {
      zh: "工作目录可写（推荐）",
      en: "Workspace write (recommended)",
      "pt-BR": "Diretório de trabalho gravável (recomendado)",
    },
  },
  {
    value: "danger-full-access",
    label: { zh: "完全访问", en: "Full access", "pt-BR": "Acesso total" },
  },
  {
    value: "bypass",
    label: {
      zh: "绕过沙箱与审批",
      en: "Bypass sandbox & approvals",
      "pt-BR": "Ignorar sandbox e aprovações",
    },
  },
];

const APPROVALS: { value: string; label: Lang }[] = [
  {
    value: "never",
    label: {
      zh: "从不询问（推荐）",
      en: "Never ask (recommended)",
      "pt-BR": "Nunca perguntar (recomendado)",
    },
  },
  {
    value: "on-failure",
    label: {
      zh: "失败时询问",
      en: "On failure",
      "pt-BR": "Em caso de falha",
    },
  },
  {
    value: "on-request",
    label: { zh: "按需询问", en: "On request", "pt-BR": "Sob demanda" },
  },
  {
    value: "untrusted",
    label: {
      zh: "不可信命令时询问",
      en: "Untrusted commands",
      "pt-BR": "Comandos não confiáveis",
    },
  },
];

// Gemini stores the same canonical permission values (the two CLIs' modes are
// semantically parallel); the labels name its native --approval-mode spellings.
const GEMINI_PERMISSION_MODES: { value: string; label: Lang }[] = [
  {
    value: "bypassPermissions",
    label: {
      zh: "YOLO · 全自主（推荐）",
      en: "YOLO · autonomous (recommended)",
      "pt-BR": "YOLO · autônomo (recomendado)",
    },
  },
  {
    value: "acceptEdits",
    label: {
      zh: "自动接受编辑（auto_edit）",
      en: "Auto-accept edits (auto_edit)",
      "pt-BR": "Aceitar edições automaticamente (auto_edit)",
    },
  },
  {
    value: "default",
    label: {
      zh: "默认 · 无人值守下改动会被拒绝",
      en: "Default · mutating tools are denied headless",
      "pt-BR":
        "Padrão · ferramentas que alteram dados são negadas sem supervisão",
    },
  },
  {
    value: "plan",
    label: {
      zh: "计划模式 · 只读",
      en: "Plan mode · read-only",
      "pt-BR": "Modo de planejamento · somente leitura",
    },
  },
];

export function SubagentSettingsEditor({ kind }: { kind: string }) {
  const { i18n } = useTranslation();
  const lang = i18n.language?.toLowerCase() ?? "";
  const langKey: keyof Lang = lang.startsWith("zh")
    ? "zh"
    : lang.startsWith("pt")
      ? "pt-BR"
      : "en";
  const tr = useCallback((l: Lang) => l[langKey], [langKey]);

  const [options, setOptions] = useState<SubagentBackendOptions | null>(null);
  const [config, setConfig] = useState<SubagentBackendConfig>({ ...DEFAULTS });
  const [customModel, setCustomModel] = useState(false);
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const Glyph = agentGlyph(kind);

  const fetchOptions = useCallback(async () => {
    const all = await getBackendOptions();
    return all.find((o) => o.kind === kind) ?? null;
  }, [kind]);

  const load = useCallback(async () => {
    setError(null);
    try {
      const [opts, settings] = await Promise.all([
        fetchOptions(),
        // An editor must show what is stored, never a cached copy.
        getSubagentSettings({ force: true }),
      ]);
      setOptions(opts);
      const stored = settings.backends?.[kind] ?? {};
      setConfig({ ...DEFAULTS, ...stored });
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  }, [fetchOptions, kind]);

  useEffect(() => {
    void load();
  }, [load]);

  const sync = useCallback(async () => {
    setSyncing(true);
    setError(null);
    try {
      // Actively re-pull this backend's catalog (CC scrapes /model live).
      setOptions(await syncBackendOptions(kind));
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setSyncing(false);
    }
  }, [kind]);

  // Persist a patch for THIS backend only; the API merges per field, so we send
  // just what changed and never clobber the other backend or unsent fields.
  const save = useCallback(
    async (patch: Partial<SubagentBackendConfig>) => {
      setConfig((prev) => ({ ...prev, ...patch }));
      setBusy(true);
      setError(null);
      try {
        await updateSubagentSettings({ backends: { [kind]: patch } });
      } catch (err) {
        setError(err instanceof Error ? err.message : String(err));
      } finally {
        setBusy(false);
      }
    },
    [kind],
  );

  const features = KIND_FEATURES[kind] ?? FALLBACK_FEATURES;
  const knownSlugs = useMemo(
    () => new Set((options?.models ?? []).map((m) => m.slug)),
    [options],
  );
  const showCustomModel =
    customModel || (config.model !== "" && !knownSlugs.has(config.model ?? ""));

  // Effort choices: per-model when the catalog carries each model's levels
  // (Codex, opencode family), else the backend's union (Claude Code). Falls
  // back to the union when the chosen model isn't a known slug.
  const effortChoices = useMemo(() => {
    if (config.model && knownSlugs.has(config.model)) {
      const m = options?.models.find((x) => x.slug === config.model);
      if (m?.efforts?.length) return m.efforts;
    }
    return options?.efforts ?? [];
  }, [config.model, knownSlugs, options]);

  const onModelSelect = useCallback(
    (value: string) => {
      if (value === CUSTOM) {
        setCustomModel(true);
        return;
      }
      setCustomModel(false);
      // Reset an effort the newly chosen model doesn't support.
      const m = options?.models.find((x) => x.slug === value);
      const patch: Partial<SubagentBackendConfig> = { model: value };
      if (
        config.effort &&
        m?.efforts?.length &&
        !m.efforts.includes(config.effort)
      ) {
        patch.effort = "";
      }
      void save(patch);
    },
    [options, config.effort, save],
  );

  const displayName = options?.display_name ?? DISPLAY_NAMES[kind] ?? kind;

  return (
    <div>
      <SettingsPageHeader
        title={displayName}
        description={tr({
          zh: `DeepTutor 通过 consult_subagent 调用本机 ${displayName} 时使用的模型、推理强度与运行参数。设置后即覆盖 CLI 的默认值；留空表示沿用 CLI 默认。`,
          en: `Model, reasoning effort, and run parameters DeepTutor drives the local ${displayName} with when consulting it. These override the CLI defaults; leave blank to keep the CLI's own default.`,
          "pt-BR": `Modelo, nível de esforço de raciocínio e parâmetros de execução que o DeepTutor usa ao consultar o ${displayName} local via consult_subagent. Esses valores substituem os padrões da CLI; deixe em branco para manter o padrão da própria CLI.`,
        })}
      />

      {loading && (
        <div className="flex items-center gap-2 text-[13px] text-[var(--muted-foreground)]">
          <Loader2 className="h-4 w-4 animate-spin" />
          {tr({ zh: "加载中…", en: "Loading…", "pt-BR": "Carregando…" })}
        </div>
      )}

      {!loading && error && (
        <div className="mb-5 rounded-xl border border-red-500/30 bg-red-500/10 px-4 py-3 text-[13px] text-red-600 dark:text-red-300">
          {error}
        </div>
      )}

      {!loading && options && (
        <>
          {/* Availability + sync. The model/effort lists change over time, so
              the user can re-pull them on demand. */}
          <SettingSection
            title={tr({
              zh: "连接与同步",
              en: "Connection & sync",
              "pt-BR": "Conexão e sincronização",
            })}
            description={tr({
              zh: "供应商会不定期增删模型与推理档位——随时点同步即可重新拉取最新列表。",
              en: "Vendors add and retire models and effort levels over time — sync any time to re-pull the latest lists.",
              "pt-BR":
                "Os fornecedores adicionam e removem modelos e níveis de esforço com o tempo — sincronize a qualquer momento para buscar as listas mais recentes.",
            })}
          >
            <SettingRow
              title={tr({
                zh: "本机状态",
                en: "On this machine",
                "pt-BR": "Nesta máquina",
              })}
              description={
                options.available
                  ? options.version
                  : options.detail ||
                    tr({
                      zh: "未在 PATH 上找到该 CLI。",
                      en: "CLI not found on PATH.",
                      "pt-BR": "CLI não encontrada no PATH.",
                    })
              }
              control={
                <span
                  className={`inline-flex items-center gap-1.5 text-[12px] ${
                    options.available
                      ? "text-emerald-600 dark:text-emerald-400"
                      : "text-amber-600 dark:text-amber-400"
                  }`}
                >
                  {Glyph ? <Glyph size={15} /> : null}
                  {options.available ? (
                    <CheckCircle2 className="h-3.5 w-3.5" />
                  ) : (
                    <XCircle className="h-3.5 w-3.5" />
                  )}
                  {options.available
                    ? tr({
                        zh: "已安装",
                        en: "Installed",
                        "pt-BR": "Instalado",
                      })
                    : tr({
                        zh: "未检测到",
                        en: "Not detected",
                        "pt-BR": "Não detectado",
                      })}
                </span>
              }
            />
            <SettingRow
              title={tr({
                zh: "模型列表",
                en: "Model list",
                "pt-BR": "Lista de modelos",
              })}
              description={
                options.synced_at
                  ? tr({
                      zh: `上次同步：${formatTs(options.synced_at, langKey)}`,
                      en: `Last synced: ${formatTs(options.synced_at, langKey)}`,
                      "pt-BR": `Última sincronização: ${formatTs(options.synced_at, langKey)}`,
                    })
                  : tr({
                      zh: "该 CLI 无可枚举的模型接口，下方为常用别名，可自定义任意模型名。",
                      en: "This CLI has no model-list API; below are the common aliases, and any model name is accepted.",
                      "pt-BR":
                        "Esta CLI não possui uma API de listagem de modelos; abaixo estão os apelidos comuns, e qualquer nome de modelo é aceito.",
                    })
              }
              control={
                <button
                  type="button"
                  disabled={syncing}
                  onClick={() => void sync()}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-[var(--border)] px-2.5 py-1.5 text-[12px] font-medium text-[var(--foreground)] transition-colors hover:border-[var(--foreground)]/40 disabled:opacity-60"
                >
                  <RefreshCw
                    className={`h-3.5 w-3.5 ${syncing ? "animate-spin" : ""}`}
                  />
                  {tr({ zh: "同步", en: "Sync", "pt-BR": "Sincronizar" })}
                </button>
              }
            />
          </SettingSection>

          <SettingSection
            title={tr({ zh: "模型", en: "Model", "pt-BR": "Modelo" })}
            description={tr({
              zh: "DeepTutor 调用该智能体时使用的模型与推理强度。",
              en: "The model and reasoning effort DeepTutor consults this agent with.",
              "pt-BR":
                "O modelo e o nível de esforço de raciocínio com que o DeepTutor consulta este agente.",
            })}
          >
            <SettingRow
              title={tr({ zh: "启用", en: "Enabled", "pt-BR": "Ativado" })}
              description={tr({
                zh: "关闭后，DeepTutor 不会在对话中调用该智能体。",
                en: "When off, DeepTutor won't consult this agent in chat.",
                "pt-BR":
                  "Quando desativado, o DeepTutor não consultará este agente no chat.",
              })}
              control={
                <Toggle
                  checked={config.enabled !== false}
                  disabled={busy}
                  onChange={(v) => void save({ enabled: v })}
                />
              }
            />
            <SettingRow
              title={tr({ zh: "模型", en: "Model", "pt-BR": "Modelo" })}
              control={
                <div className="flex w-[260px] flex-col items-end gap-2">
                  <select
                    className={selectClass}
                    disabled={busy}
                    value={showCustomModel ? CUSTOM : (config.model ?? "")}
                    onChange={(e) => onModelSelect(e.target.value)}
                  >
                    <option value="">
                      {tr({
                        zh: "CLI 默认",
                        en: "CLI default",
                        "pt-BR": "Padrão da CLI",
                      })}
                    </option>
                    {options.models.map((m) => (
                      <option key={m.slug} value={m.slug}>
                        {m.display_name}
                      </option>
                    ))}
                    {options.allow_custom_model && (
                      <option value={CUSTOM}>
                        {tr({
                          zh: "自定义…",
                          en: "Custom…",
                          "pt-BR": "Personalizado…",
                        })}
                      </option>
                    )}
                  </select>
                  {showCustomModel && (
                    <input
                      className={inputClass}
                      disabled={busy}
                      placeholder={tr({
                        zh: "输入模型名",
                        en: "Enter a model name",
                        "pt-BR": "Digite um nome de modelo",
                      })}
                      value={config.model ?? ""}
                      onChange={(e) =>
                        setConfig((p) => ({ ...p, model: e.target.value }))
                      }
                      onBlur={(e) =>
                        void save({ model: e.target.value.trim() })
                      }
                    />
                  )}
                </div>
              }
            />
            {features.effort && (
              <SettingRow
                title={tr({
                  zh: "推理强度",
                  en: "Reasoning effort",
                  "pt-BR": "Nível de esforço de raciocínio",
                })}
                control={
                  <select
                    className={`${selectClass} w-[260px]`}
                    disabled={busy || effortChoices.length === 0}
                    value={config.effort ?? ""}
                    onChange={(e) => void save({ effort: e.target.value })}
                  >
                    <option value="">
                      {tr({
                        zh: "CLI 默认",
                        en: "CLI default",
                        "pt-BR": "Padrão da CLI",
                      })}
                    </option>
                    {effortChoices.map((eff) => (
                      <option key={eff} value={eff}>
                        {eff}
                      </option>
                    ))}
                  </select>
                }
              />
            )}
          </SettingSection>

          {features.systemPrompt && (
            <SettingSection
              title={tr({
                zh: "系统提示",
                en: "System prompt",
                "pt-BR": "Prompt de sistema",
              })}
              description={`${tr(
                SYSTEM_PROMPT_HINT[kind] ?? SYSTEM_PROMPT_HINT.claude_code,
              )} ${tr({
                zh: "留空则使用 DeepTutor 的默认委派提示。",
                en: "Blank uses DeepTutor's default delegate instruction.",
                "pt-BR":
                  "Deixe em branco para usar a instrução de delegação padrão do DeepTutor.",
              })}`}
            >
              <div className="py-4">
                <textarea
                  className={`${inputClass} min-h-[96px] resize-y leading-relaxed`}
                  disabled={busy}
                  placeholder={tr({
                    zh: "（留空使用默认委派提示）",
                    en: "(blank uses the default delegate instruction)",
                    "pt-BR": "(em branco usa a instrução de delegação padrão)",
                  })}
                  value={config.system_prompt ?? ""}
                  onChange={(e) =>
                    setConfig((p) => ({ ...p, system_prompt: e.target.value }))
                  }
                  onBlur={(e) => void save({ system_prompt: e.target.value })}
                />
              </div>
            </SettingSection>
          )}

          <SettingSection
            title={tr({
              zh: "运行参数",
              en: "Run parameters",
              "pt-BR": "Parâmetros de execução",
            })}
            description={tr({
              zh: "DeepTutor 无人值守地驱动该智能体——默认值确保它不会卡在等待确认上。",
              en: "DeepTutor drives the agent unattended — the defaults ensure it never stalls waiting for an approval prompt.",
              "pt-BR":
                "O DeepTutor conduz o agente sem supervisão — os padrões garantem que ele nunca fique travado esperando uma confirmação.",
            })}
          >
            {features.permissionMode && (
              <SettingRow
                title={tr({
                  zh: "权限模式",
                  en: "Permission mode",
                  "pt-BR": "Modo de permissão",
                })}
                description={tr({
                  zh: "非「绕过权限」的模式可能让无人值守的运行卡住等待确认。",
                  en: "Modes other than bypass may stall an unattended run waiting for a prompt.",
                  "pt-BR":
                    'Modos diferentes de "ignorar permissões" podem travar uma execução sem supervisão à espera de confirmação.',
                })}
                control={
                  <select
                    className={`${selectClass} w-[260px]`}
                    disabled={busy}
                    value={config.permission_mode ?? DEFAULTS.permission_mode}
                    onChange={(e) =>
                      void save({ permission_mode: e.target.value })
                    }
                  >
                    {(kind === "gemini"
                      ? GEMINI_PERMISSION_MODES
                      : PERMISSION_MODES
                    ).map((o) => (
                      <option key={o.value} value={o.value}>
                        {tr(o.label)}
                      </option>
                    ))}
                  </select>
                }
              />
            )}

            {features.autoApprove && (
              <SettingRow
                title={tr({
                  zh: "自动批准",
                  en: "Auto-approve",
                  "pt-BR": "Aprovação automática",
                })}
                description={tr({
                  zh: "自动批准该智能体的权限请求。关闭后请求将被拒绝——无人值守运行无法交互确认。",
                  en: "Approve the agent's permission asks automatically. When off they are rejected — an unattended run can't confirm interactively.",
                  "pt-BR":
                    "Aprova automaticamente os pedidos de permissão do agente. Quando desativado, os pedidos são rejeitados — uma execução sem supervisão não pode confirmar interativamente.",
                })}
                control={
                  <Toggle
                    checked={config.auto_approve !== false}
                    disabled={busy}
                    onChange={(v) => void save({ auto_approve: v })}
                  />
                }
              />
            )}

            {features.thinking && (
              <SettingRow
                title={tr({
                  zh: "思考过程",
                  en: "Thinking",
                  "pt-BR": "Raciocínio",
                })}
                description={tr({
                  zh: "流式展示模型的思考过程（--thinking）。",
                  en: "Stream the model's thinking (--thinking).",
                  "pt-BR": "Transmite o raciocínio do modelo em tempo real (--thinking).",
                })}
                control={
                  <Toggle
                    checked={config.thinking !== false}
                    disabled={busy}
                    onChange={(v) => void save({ thinking: v })}
                  />
                }
              />
            )}

            {features.codexSandbox && (
              <>
                <SettingRow
                  title={tr({
                    zh: "沙箱",
                    en: "Sandbox",
                    "pt-BR": "Sandbox",
                  })}
                  control={
                    <select
                      className={`${selectClass} w-[260px]`}
                      disabled={busy}
                      value={config.sandbox ?? DEFAULTS.sandbox}
                      onChange={(e) => void save({ sandbox: e.target.value })}
                    >
                      {SANDBOXES.map((o) => (
                        <option key={o.value} value={o.value}>
                          {tr(o.label)}
                        </option>
                      ))}
                    </select>
                  }
                />
                <SettingRow
                  title={tr({
                    zh: "审批策略",
                    en: "Approval policy",
                    "pt-BR": "Política de aprovação",
                  })}
                  description={tr({
                    zh: "非「从不询问」可能让无人值守的运行卡住。",
                    en: "Anything but never may stall an unattended run.",
                    "pt-BR":
                      'Qualquer opção diferente de "nunca" pode travar uma execução sem supervisão.',
                  })}
                  control={
                    <select
                      className={`${selectClass} w-[260px]`}
                      disabled={busy}
                      value={config.approval ?? DEFAULTS.approval}
                      onChange={(e) => void save({ approval: e.target.value })}
                    >
                      {APPROVALS.map((o) => (
                        <option key={o.value} value={o.value}>
                          {tr(o.label)}
                        </option>
                      ))}
                    </select>
                  }
                />
                <SettingRow
                  title={tr({
                    zh: "命令联网",
                    en: "Command network access",
                    "pt-BR": "Acesso à rede para comandos",
                  })}
                  description={tr({
                    zh: "允许模型运行的 shell 命令访问网络（工作目录可写模式默认离线）。内置 web search 不受影响。",
                    en: "Let the model's shell commands reach the network (workspace-write is offline by default). The built-in web search is unaffected.",
                    "pt-BR":
                      "Permite que os comandos de shell executados pelo modelo acessem a rede (o modo de diretório gravável fica offline por padrão). A busca web integrada não é afetada.",
                  })}
                  control={
                    <Toggle
                      checked={Boolean(config.network_access)}
                      disabled={busy}
                      onChange={(v) => void save({ network_access: v })}
                    />
                  }
                />
                <SettingRow
                  title={tr({
                    zh: "临时会话",
                    en: "Ephemeral session",
                    "pt-BR": "Sessão temporária",
                  })}
                  description={tr({
                    zh: "不在 ~/.codex/sessions 下持久化本次会话。",
                    en: "Don't persist the session under ~/.codex/sessions.",
                    "pt-BR": "Não persiste esta sessão em ~/.codex/sessions.",
                  })}
                  control={
                    <Toggle
                      checked={Boolean(config.ephemeral)}
                      disabled={busy}
                      onChange={(v) => void save({ ephemeral: v })}
                    />
                  }
                />
              </>
            )}

            {features.forwardImages && (
              <SettingRow
                title={tr({
                  zh: "转发图片",
                  en: "Forward images",
                  "pt-BR": "Encaminhar imagens",
                })}
                description={tr({
                  zh: "允许 DeepTutor 把本轮对话中的图片附件转发给该智能体。",
                  en: "Let DeepTutor forward image attachments from the chat turn to this agent.",
                  "pt-BR":
                    "Permite que o DeepTutor encaminhe anexos de imagem da conversa para este agente.",
                })}
                control={
                  <Toggle
                    checked={Boolean(config.forward_images)}
                    disabled={busy}
                    onChange={(v) => void save({ forward_images: v })}
                  />
                }
              />
            )}
          </SettingSection>
        </>
      )}
    </div>
  );
}

function formatTs(value: string, langKey: keyof Lang): string {
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) return value;
  const locale =
    langKey === "zh" ? "zh-CN" : langKey === "pt-BR" ? "pt-BR" : "en-US";
  return parsed.toLocaleString(locale, {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

export default SubagentSettingsEditor;
