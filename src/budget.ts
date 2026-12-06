import * as vscode from 'vscode';

export interface TurnStats {
  mode: 'lean' | 'raw' | 'helper';
  parts: Record<string, number>; // Copilot input tokens per component
  copilotIn: number;
  copilotOut: number;
  rawEstimate: number; // input tokens if the request had been sent uncompressed
  companyCalls: number;
  notes: string[];
}

interface Totals {
  copilotIn: number;
  copilotOut: number;
  saved: number;
  turns: number;
  answeredByHelper: number;
  helperCopilot: number; // Copilot tokens spent by the helper model (already included in copilotIn/Out)
  toolCalls: number; // Token Guard tool calls made by Copilot agent mode
  toolSaved: number; // estimated tokens kept out of the agent loop by those tools
}

const KEY = 'tokenGuard.totals';
const EMPTY: Totals = { copilotIn: 0, copilotOut: 0, saved: 0, turns: 0, answeredByHelper: 0, helperCopilot: 0, toolCalls: 0, toolSaved: 0 };

export class Budget {
  private totals: Totals;
  private last?: TurnStats;
  private readonly item: vscode.StatusBarItem;

  constructor(private readonly memento: vscode.Memento) {
    this.totals = { ...EMPTY, ...(memento.get<Partial<Totals>>(KEY) ?? {}) };
    this.item = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Right, 100);
    this.item.command = 'tokenGuard.showStats';
    this.item.name = 'Token Guard';
    this.item.show();
    this.render();
  }

  get limit(): number {
    return vscode.workspace.getConfiguration('tokenGuard.budget').get<number>('limit') ?? 50000;
  }

  get used(): number {
    return this.totals.copilotIn + this.totals.copilotOut;
  }

  /** A Token Guard tool returned keptChars instead of originalChars (≈4 chars per token). */
  addToolSaving(originalChars: number, keptChars: number) {
    this.totals.toolCalls++;
    this.totals.toolSaved += Math.max(0, Math.round((originalChars - keptChars) / 4));
    this.persist();
  }

  record(t: TurnStats) {
    this.last = t;
    this.totals.turns++;
    if (t.mode === 'helper') {
      this.totals.answeredByHelper++;
    }
    this.totals.copilotIn += t.copilotIn;
    this.totals.copilotOut += t.copilotOut;
    if (t.mode === 'lean') {
      this.totals.saved += Math.max(0, t.rawEstimate - t.copilotIn);
    }
    this.persist();
  }

  /** Copilot tokens spent by the helper model (when it falls back to a cheap Copilot model). */
  addHelper(inTok: number, outTok: number) {
    this.totals.copilotIn += inTok;
    this.totals.copilotOut += outTok;
    this.totals.helperCopilot += inTok + outTok;
    this.persist();
  }

  reset() {
    this.totals = { ...EMPTY };
    this.last = undefined;
    this.persist();
  }

  private persist() {
    void this.memento.update(KEY, this.totals);
    this.render();
  }

  private render() {
    const pct = this.used / this.limit;
    this.item.text = `$(shield) ${fmt(this.used)}/${fmt(this.limit)}`;
    this.item.tooltip =
      `Token Guard — Copilot tokens used / budget\n` +
      `Estimated savings: ${fmt(this.totals.saved)}\n` +
      (this.totals.helperCopilot ? `Helper on Copilot: ${fmt(this.totals.helperCopilot)}\n` : '') +
      `Click for details`;
    this.item.backgroundColor =
      pct >= 0.9
        ? new vscode.ThemeColor('statusBarItem.errorBackground')
        : pct >= 0.7
          ? new vscode.ThemeColor('statusBarItem.warningBackground')
          : undefined;
  }

  report(
    companyUsage: { promptTokens: number; completionTokens: number; calls: number },
    copilotHelperUsage: { promptTokens: number; completionTokens: number; calls: number },
    helperStatus: string,
  ): string {
    const t = this.totals;
    const lines = [
      `### Token Guard — current session`,
      `| | Tokens |`,
      `|---|---:|`,
      `| Copilot input | ${fmt(t.copilotIn)} |`,
      `| Copilot output | ${fmt(t.copilotOut)} |`,
      `| **Total / budget** | **${fmt(this.used)} / ${fmt(this.limit)}** (${Math.round((this.used / this.limit) * 100)}%) |`,
      `| Estimated savings (vs. sending uncompressed) | ${fmt(t.saved)} |`,
      `| Helper on company model (${companyUsage.calls} calls, not counted) | ${fmt(companyUsage.promptTokens + companyUsage.completionTokens)} |`,
      `| Helper on Copilot (${copilotHelperUsage.calls} calls, included in total) | ${fmt(copilotHelperUsage.promptTokens + copilotHelperUsage.completionTokens)} |`,
      ``,
      `| Kept out of agent mode by Token Guard tools (${t.toolCalls} calls, estimate) | ${fmt(t.toolSaved)} |`,
      ``,
      `Turns: ${t.turns} — answered by the helper model: ${t.answeredByHelper}`,
      ``,
      `Helper: ${helperStatus}`,
    ];
    if (this.last) {
      const l = this.last;
      lines.push('', `#### Last turn (${l.mode})`, `| Component | Tokens |`, `|---|---:|`);
      for (const [k, v] of Object.entries(l.parts)) {
        lines.push(`| ${k} | ${fmt(v)} |`);
      }
      lines.push(`| output | ${fmt(l.copilotOut)} |`);
      if (l.mode === 'lean') {
        lines.push(`| _if sent uncompressed_ | _${fmt(l.rawEstimate)}_ |`);
      }
      if (l.notes.length) {
        lines.push('', ...l.notes.map((n) => `- ${n}`));
      }
    }
    return lines.join('\n');
  }
}

export function fmt(n: number): string {
  return n >= 1000 ? `${(n / 1000).toFixed(1)}k` : String(n);
}
