import * as vscode from 'vscode';

export const SECRET_KEY = 'tokenGuard.company.apiKey';

export interface CompanyUsage {
  promptTokens: number;
  completionTokens: number;
  calls: number;
}

/**
 * Client cho model công ty qua endpoint OpenAI-compatible.
 * Hỗ trợ cả /chat/completions và /completions (legacy).
 */
export class CompanyLLM {
  readonly usage: CompanyUsage = { promptTokens: 0, completionTokens: 0, calls: 0 };

  constructor(private readonly secrets: vscode.SecretStorage) {}

  private get cfg() {
    const c = vscode.workspace.getConfiguration('tokenGuard.company');
    return {
      baseUrl: (c.get<string>('baseUrl') ?? '').trim().replace(/\/+$/, ''),
      model: (c.get<string>('model') ?? '').trim(),
      apiStyle: c.get<'chat' | 'completion'>('apiStyle') ?? 'chat',
      timeoutMs: c.get<number>('timeoutMs') ?? 30000,
      extraHeaders: c.get<Record<string, string>>('extraHeaders') ?? {},
    };
  }

  isConfigured(): boolean {
    const { baseUrl, model } = this.cfg;
    return !!baseUrl && !!model;
  }

  private endpoint(baseUrl: string, style: 'chat' | 'completion'): string {
    if (/\/(chat\/)?completions$/.test(baseUrl)) {
      return baseUrl; // user đã ghi URL đầy đủ
    }
    return style === 'chat' ? `${baseUrl}/chat/completions` : `${baseUrl}/completions`;
  }

  /**
   * Gọi model công ty, trả về text. Ném lỗi nếu thất bại — caller tự fallback.
   */
  async complete(
    system: string,
    user: string,
    opts: { maxTokens?: number; temperature?: number } = {},
    cancel?: vscode.CancellationToken,
  ): Promise<string> {
    const cfg = this.cfg;
    if (!cfg.baseUrl || !cfg.model) {
      throw new Error('tokenGuard.company.baseUrl / tokenGuard.company.model are not set');
    }
    const style = /\/chat\/completions$/.test(cfg.baseUrl)
      ? 'chat'
      : /\/completions$/.test(cfg.baseUrl)
        ? 'completion'
        : cfg.apiStyle;
    const url = this.endpoint(cfg.baseUrl, style);
    const apiKey = await this.secrets.get(SECRET_KEY);

    const body =
      style === 'chat'
        ? {
            model: cfg.model,
            messages: [
              { role: 'system', content: system },
              { role: 'user', content: user },
            ],
            max_tokens: opts.maxTokens ?? 1024,
            temperature: opts.temperature ?? 0,
            stream: false,
          }
        : {
            model: cfg.model,
            prompt: `${system}\n\n### Input\n${user}\n\n### Output\n`,
            max_tokens: opts.maxTokens ?? 1024,
            temperature: opts.temperature ?? 0,
            stream: false,
          };

    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), cfg.timeoutMs);
    const sub = cancel?.onCancellationRequested(() => controller.abort());

    try {
      const res = await fetch(url, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(apiKey ? { Authorization: `Bearer ${apiKey}` } : {}),
          ...cfg.extraHeaders,
        },
        body: JSON.stringify(body),
        signal: controller.signal,
      });
      if (!res.ok) {
        const text = await res.text().catch(() => '');
        throw new Error(`Company LLM HTTP ${res.status}: ${text.slice(0, 300)}`);
      }
      const json: any = await res.json();
      const out: string =
        style === 'chat' ? json?.choices?.[0]?.message?.content ?? '' : json?.choices?.[0]?.text ?? '';

      this.usage.calls++;
      if (json?.usage) {
        this.usage.promptTokens += json.usage.prompt_tokens ?? 0;
        this.usage.completionTokens += json.usage.completion_tokens ?? 0;
      } else {
        // ước lượng thô nếu server không trả usage
        this.usage.promptTokens += Math.ceil((system.length + user.length) / 4);
        this.usage.completionTokens += Math.ceil(out.length / 4);
      }
      return out.trim();
    } finally {
      clearTimeout(timer);
      sub?.dispose();
    }
  }
}
