import * as vscode from 'vscode';
import { CompanyLLM } from './companyLlm';

/**
 * "Helper model" = the cheap model that does routing, history summaries, spec rewrites,
 * log digests and translation — never the main coding answer.
 *
 * Sources:
 *  - company: the internal OpenAI-compatible model (does not count against Copilot tokens)
 *  - copilot: a cheap Copilot model via vscode.lm (DOES count against Copilot tokens/quota)
 *
 * Provider "auto": company first; if it is not configured or fails, fall back to Copilot
 * (the company model is then skipped for a cool-down period so every request is not slowed by timeouts).
 */
export type HelperTask = 'router' | 'answer' | 'summary' | 'spec' | 'logDigest' | 'translate' | 'test';
export type HelperSource = 'company' | 'copilot';

const COOL_DOWN_MS = 5 * 60 * 1000;
/**
 * Cheapest Copilot models first, from GitHub's per-token price table (docs "Models and pricing", Oct 2026):
 *   GPT-6 Luna / Claude Haiku 5.5   $0.10 in · $0.50 out per 1M tokens   (Haiku 5.5: ≤100K input)
 *   GPT-5.6 Luna, GPT-5.4 nano, MAI-Code-1.1-Flash   $0.20 in · ~$1.20 out
 * Generic patterns come last. Matched against "family id name", lower-cased.
 * Prices change — set tokenGuard.helper.copilotFamily (or use "Select Helper Model...") to pin a model.
 */
const CHEAP_RANK: RegExp[] = [
  /gpt-?6[^a-z]*luna/,
  /haiku[^0-9]*5[.-]?5/,
  /gpt-?5[.-]?6[^a-z]*luna/,
  /gpt-?5[.-]?4[^a-z]*nano/,
  /mai-?code.*flash/,
  /luna|nano/,
  /haiku|flash|mini|lite/,
];

export interface CopilotHelperUsage {
  promptTokens: number;
  completionTokens: number;
  calls: number;
}

export class HelperRouter {
  readonly copilotUsage: CopilotHelperUsage = { promptTokens: 0, completionTokens: 0, calls: 0 };
  lastSource: HelperSource | undefined;
  lastModelName: string | undefined;
  private companyDownUntil = 0;
  private companyLastError: string | undefined;

  constructor(
    readonly company: CompanyLLM,
    /** called for every Copilot helper call so the budget counts it */
    private readonly onCopilotTokens: (inTok: number, outTok: number) => void,
  ) {}

  private get cfg() {
    const c = vscode.workspace.getConfiguration('tokenGuard.helper');
    return {
      provider: c.get<'auto' | 'company' | 'copilot' | 'off'>('provider') ?? 'auto',
      family: (c.get<string>('copilotFamily') ?? '').trim(),
      vendor: (c.get<string>('copilotVendor') ?? '').trim() || 'copilot',
      copilotTasks: c.get<HelperTask[]>('copilotTasks') ?? ['summary'],
    };
  }

  private companyUsable(): boolean {
    return this.company.isConfigured() && Date.now() >= this.companyDownUntil;
  }

  /** Which source would serve this task right now (undefined = no helper available). */
  sourceFor(task: HelperTask): HelperSource | undefined {
    const { provider, copilotTasks } = this.cfg;
    if (provider === 'off') {
      return undefined;
    }
    if ((provider === 'company' || provider === 'auto') && this.companyUsable()) {
      return 'company';
    }
    if (provider === 'copilot' || provider === 'auto') {
      return task === 'test' || copilotTasks.includes(task) ? 'copilot' : undefined;
    }
    return undefined;
  }

  available(task: HelperTask): boolean {
    return this.sourceFor(task) !== undefined;
  }

  /** Human-readable status, used by the stats view and the test command. */
  describe(): string {
    const { provider, family, vendor } = this.cfg;
    const company = this.company.isConfigured()
      ? Date.now() < this.companyDownUntil
        ? `company model unavailable (${this.companyLastError ?? 'error'}), retry in ${Math.ceil((this.companyDownUntil - Date.now()) / 60000)} min`
        : 'company model configured'
      : 'company model not configured';
    return `provider=${provider}; ${company}; fallback helper=${family ? `${vendor}/${family}` : 'auto-pick cheapest Copilot model'}`;
  }

  async complete(
    task: HelperTask,
    system: string,
    user: string,
    opts: { maxTokens?: number; temperature?: number } = {},
    cancel?: vscode.CancellationToken,
  ): Promise<string> {
    const { provider } = this.cfg;
    if (provider === 'off') {
      throw new Error('Helper model is turned off (tokenGuard.helper.provider = off)');
    }
    if ((provider === 'company' || provider === 'auto') && this.companyUsable()) {
      try {
        const out = await this.company.complete(system, user, opts, cancel);
        this.lastSource = 'company';
        this.lastModelName = 'company model';
        return out;
      } catch (e: any) {
        if (cancel?.isCancellationRequested) {
          throw e;
        }
        this.companyLastError = String(e?.message ?? e).slice(0, 120);
        if (provider === 'company') {
          throw e;
        }
        this.companyDownUntil = Date.now() + COOL_DOWN_MS; // auto: fall back to Copilot
      }
    }
    if (this.sourceFor(task) !== 'copilot') {
      throw new Error(`No helper model available for "${task}"`);
    }
    return this.copilotComplete(system, user, cancel);
  }

  /** Pick the configured family, or the cheapest-looking Copilot model. */
  async pickCopilotModel(): Promise<vscode.LanguageModelChat | undefined> {
    const { family, vendor } = this.cfg;
    if (family) {
      const [m] = await vscode.lm.selectChatModels({ vendor, family });
      if (m) {
        return m;
      }
    }
    const all = await vscode.lm.selectChatModels({ vendor: 'copilot' });
    if (!all.length) {
      return undefined;
    }
    const score = (m: vscode.LanguageModelChat) => {
      const s = `${m.family} ${m.id} ${m.name}`.toLowerCase();
      const i = CHEAP_RANK.findIndex((re) => re.test(s));
      return i < 0 ? CHEAP_RANK.length : i;
    };
    return [...all].sort((a, b) => score(a) - score(b) || a.maxInputTokens - b.maxInputTokens)[0];
  }

  private async copilotComplete(system: string, user: string, cancel?: vscode.CancellationToken): Promise<string> {
    const model = await this.pickCopilotModel();
    if (!model) {
      throw new Error('No Copilot model available for the helper');
    }
    const token = cancel ?? new vscode.CancellationTokenSource().token;
    // vscode.lm has no system role: send instructions + input as one user message
    const msg = vscode.LanguageModelChatMessage.User(`${system}\n\n---\n${user}`);
    const res = await model.sendRequest([msg], { justification: 'Token Guard helper (summaries, routing, specs)' }, token);
    let out = '';
    for await (const chunk of res.text) {
      out += chunk;
    }
    const inTok = await model.countTokens(msg, token);
    const outTok = out ? await model.countTokens(out, token) : 0;
    this.copilotUsage.calls++;
    this.copilotUsage.promptTokens += inTok;
    this.copilotUsage.completionTokens += outTok;
    this.onCopilotTokens(inTok, outTok);
    this.lastSource = 'copilot';
    this.lastModelName = model.name;
    return out.trim();
  }
}
