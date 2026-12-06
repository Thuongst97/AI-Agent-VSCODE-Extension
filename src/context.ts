import * as vscode from 'vscode';
import { createHash } from 'crypto';
import { SUMMARY_SYSTEM } from './prompts';
import { stripCode } from './codeGuard';

export interface Turn {
  user: string;
  assistant: string;
}

/** Ghép ChatContext.history thành các cặp user/assistant. */
export function extractTurns(history: ReadonlyArray<vscode.ChatRequestTurn | vscode.ChatResponseTurn>): Turn[] {
  const turns: Turn[] = [];
  let pending: string | undefined;
  for (const h of history) {
    if (h instanceof vscode.ChatRequestTurn) {
      pending = (h.command ? `/${h.command} ` : '') + h.prompt;
    } else if (h instanceof vscode.ChatResponseTurn) {
      const text = h.response
        .map((p) => (p instanceof vscode.ChatResponseMarkdownPart ? p.value.value : ''))
        .join('');
      turns.push({ user: pending ?? '', assistant: text });
      pending = undefined;
    }
  }
  return turns;
}

/** Cache tóm tắt để không gọi lại model công ty mỗi lượt. */
const summaryCache = new Map<string, string>();

/** Anything that can complete a (system, user) prompt — the company model or the Copilot helper. */
export interface Completer {
  complete(system: string, user: string, opts?: { maxTokens?: number; temperature?: number }, cancel?: vscode.CancellationToken): Promise<string>;
}

export async function summarizeOlder(
  company: Completer,
  older: Turn[],
  cancel: vscode.CancellationToken,
): Promise<string> {
  if (older.length === 0) {
    return '';
  }
  const key = createHash('md5')
    .update(older.map((t) => t.user + '\u0000' + t.assistant.slice(0, 200)).join('\u0001'))
    .digest('hex');
  const hit = summaryCache.get(key);
  if (hit) {
    return hit;
  }

  // tăng dần: nếu đã có tóm tắt của (older - 1 lượt) thì chỉ gộp thêm 1 lượt mới
  const prevKey = createHash('md5')
    .update(older.slice(0, -1).map((t) => t.user + '\u0000' + t.assistant.slice(0, 200)).join('\u0001'))
    .digest('hex');
  const prev = older.length > 1 ? summaryCache.get(prevKey) : undefined;

  const toText = (ts: Turn[]) =>
    ts.map((t) => `USER: ${stripCode(t.user)}\nASSISTANT: ${stripCode(t.assistant).slice(0, 2000)}`).join('\n\n');

  const input = prev
    ? `EXISTING SUMMARY:\n${prev}\n\nNEW EXCHANGE:\n${toText(older.slice(-1))}`
    : toText(older);

  const summary = await company.complete(SUMMARY_SYSTEM, input, { maxTokens: 400 }, cancel);
  summaryCache.set(key, summary);
  return summary;
}

/** Code liên quan: selection → hàm/class đang đứng → không có gì. Kèm #file/#selection user đính. */
export async function gatherCode(request: vscode.ChatRequest, maxLines: number): Promise<string> {
  const chunks: string[] = [];
  const cap = (s: string) => {
    const ls = s.split(/\r?\n/);
    return ls.length > maxLines ? ls.slice(0, maxLines).join('\n') + `\n// ... (${ls.length - maxLines} lines truncated)` : s;
  };

  for (const ref of request.references) {
    try {
      if (ref.value instanceof vscode.Uri) {
        const doc = await vscode.workspace.openTextDocument(ref.value);
        chunks.push(`File: ${vscode.workspace.asRelativePath(doc.uri)}\n\`\`\`${doc.languageId}\n${cap(doc.getText())}\n\`\`\``);
      } else if (ref.value instanceof vscode.Location) {
        const doc = await vscode.workspace.openTextDocument(ref.value.uri);
        chunks.push(
          `File: ${vscode.workspace.asRelativePath(doc.uri)} (lines ${ref.value.range.start.line + 1}-${ref.value.range.end.line + 1})\n\`\`\`${doc.languageId}\n${cap(doc.getText(ref.value.range))}\n\`\`\``,
        );
      }
    } catch {
      /* bỏ qua ref không đọc được */
    }
  }
  if (chunks.length) {
    return chunks.join('\n\n');
  }

  const editor = vscode.window.activeTextEditor;
  if (!editor) {
    return '';
  }
  const doc = editor.document;
  const rel = vscode.workspace.asRelativePath(doc.uri);

  if (!editor.selection.isEmpty) {
    const r = editor.selection;
    return `File: ${rel} (lines ${r.start.line + 1}-${r.end.line + 1})\n\`\`\`${doc.languageId}\n${cap(doc.getText(r))}\n\`\`\``;
  }

  // hàm/method/class nhỏ nhất chứa con trỏ
  const symbols = await vscode.commands.executeCommand<vscode.DocumentSymbol[]>(
    'vscode.executeDocumentSymbolProvider',
    doc.uri,
  );
  const wanted = new Set([
    vscode.SymbolKind.Function,
    vscode.SymbolKind.Method,
    vscode.SymbolKind.Constructor,
    vscode.SymbolKind.Class,
  ]);
  let best: vscode.DocumentSymbol | undefined;
  const walk = (list: vscode.DocumentSymbol[] | undefined) => {
    for (const s of list ?? []) {
      if (s.range.contains(editor.selection.active)) {
        if (wanted.has(s.kind)) {
          best = s;
        }
        walk(s.children);
      }
    }
  };
  walk(symbols);
  if (!best) {
    return '';
  }
  return `File: ${rel} — ${best.name} (lines ${best.range.start.line + 1}-${best.range.end.line + 1})\n\`\`\`${doc.languageId}\n${cap(doc.getText(best.range))}\n\`\`\``;
}

export function hasSelection(): boolean {
  const e = vscode.window.activeTextEditor;
  return !!e && !e.selection.isEmpty;
}

/**
 * "File là nguồn sự thật": khi code cũ trong history bị che, gắn BẢN HIỆN TẠI của các file/symbol đó.
 * File nhỏ (≤ maxLines) → cả file; file lớn → chỉ các symbol đã xuất hiện trong code bị che.
 * Bỏ qua file đã có sẵn trong `alreadyIncluded` (selection / #file / hàm đang đứng).
 */
export async function currentCode(files: string[], symbols: string[], maxLines: number, alreadyIncluded: string): Promise<string> {
  const chunks: string[] = [];
  let budgetLines = maxLines * 2;
  const wanted = new Set(symbols);
  const docs: vscode.TextDocument[] = [];

  for (const f of files.slice(0, 6)) {
    const base = f.split('/').pop()!;
    try {
      const found = await vscode.workspace.findFiles(`**/${base}`, '**/{node_modules,build,out,.git,.gradle}/**', 2);
      const hit = found.find((u) => u.path.endsWith(f)) ?? found[0];
      if (hit) {
        docs.push(await vscode.workspace.openTextDocument(hit));
      }
    } catch {
      /* bỏ qua */
    }
  }
  const active = vscode.window.activeTextEditor?.document;
  if (!docs.length && active) {
    docs.push(active); // code cũ không nhắc tên file → giả định là file đang mở
  }

  for (const doc of docs) {
    if (budgetLines <= 0) {
      break;
    }
    const rel = vscode.workspace.asRelativePath(doc.uri);
    if (alreadyIncluded.includes(`File: ${rel}\n`)) {
      continue;
    }
    const lines = doc.getText().split(/\r?\n/);
    if (lines.length <= Math.min(maxLines, budgetLines)) {
      chunks.push(`File: ${rel}\n\`\`\`${doc.languageId}\n${doc.getText()}\n\`\`\``);
      budgetLines -= lines.length;
      continue;
    }
    const symbolsInDoc = await vscode.commands.executeCommand<vscode.DocumentSymbol[]>('vscode.executeDocumentSymbolProvider', doc.uri);
    const picked: vscode.DocumentSymbol[] = [];
    const walk = (list: vscode.DocumentSymbol[] | undefined) => {
      for (const s of list ?? []) {
        if (wanted.has(s.name) && s.kind !== vscode.SymbolKind.Class) {
          picked.push(s);
        } else {
          walk(s.children);
        }
      }
    };
    walk(symbolsInDoc);
    for (const s of picked) {
      const text = doc.getText(s.range);
      const n = text.split('\n').length;
      if (n > budgetLines) {
        break;
      }
      chunks.push(`File: ${rel} — ${s.name} (lines ${s.range.start.line + 1}-${s.range.end.line + 1})\n\`\`\`${doc.languageId}\n${text}\n\`\`\``);
      budgetLines -= n;
    }
  }
  return chunks.join('\n\n');
}
