/**
 * Bảo vệ code khỏi bị model công ty "tóm tắt hỏng":
 * thay mọi fenced code block bằng placeholder trước khi gửi, rồi khôi phục lại.
 */
export interface Protected {
  text: string;
  blocks: string[];
}

const FENCE_RE = /```[\s\S]*?```/g;

export function protectCode(text: string): Protected {
  const blocks: string[] = [];
  const out = text.replace(FENCE_RE, (m) => {
    blocks.push(m);
    return `⟦CODE_${blocks.length}⟧`;
  });
  return { text: out, blocks };
}

/** Trả về null nếu model làm mất placeholder → caller phải fallback. */
export function restoreCode(text: string, blocks: string[]): string | null {
  for (let i = 1; i <= blocks.length; i++) {
    if (!text.includes(`⟦CODE_${i}⟧`)) {
      return null;
    }
  }
  return text.replace(/⟦CODE_(\d+)⟧/g, (_, n) => blocks[Number(n) - 1] ?? '');
}

export function stripCode(text: string): string {
  return text.replace(FENCE_RE, '[code omitted]');
}

export function hasCodeFence(text: string): boolean {
  return /```/.test(text);
}

const FILE_RE = /[\w./-]+\.(?:kt|kts|java|py|cpp|cc|c|h|hpp|ts|js|aidl|xml|gradle|rs|go)\b/g;
const SYMBOL_RES = [
  /\b(?:fun|def|class|interface|object|enum class|data class|struct)\s+(?:<[^>]*>\s*)?(?:[\w.]+\.)?([A-Za-z_]\w*)/g,
  /^\s*(?:(?:public|private|protected|internal|static|final|override|suspend|virtual|inline|const|async)\s+)*[\w<>[\],:*&\s]+?\s+\**&?(?:\w+::)*([a-zA-Z_]\w*)\s*\([^;{]*\)\s*(?:const\s*)?(?:->\s*[\w<>:]+\s*)?\{/gm,
];
const NOT_SYMBOLS = new Set(['if', 'for', 'while', 'switch', 'catch', 'return', 'when', 'else', 'new', 'sizeof']);

export interface MaskResult {
  text: string;
  files: string[]; // tên file được nhắc tới (để gắn bản hiện tại)
  symbols: string[]; // hàm/class xuất hiện trong code đã che
  maskedBlocks: number;
}

/**
 * Che code block trong một câu trả lời CŨ: code đó đã được áp vào file (hoặc bị thay bằng bản mới hơn),
 * nên gửi lại chỉ tốn token và có thể khiến model sửa trên bản cũ. Thay bằng một dòng ghi chú
 * nêu file + symbol, để extension gắn BẢN HIỆN TẠI từ disk (file là nguồn sự thật).
 */
export function maskCodeBlocks(text: string, minLines = 4): MaskResult {
  const files = new Set<string>(text.match(FILE_RE) ?? []);
  const symbols = new Set<string>();
  let maskedBlocks = 0;
  const out = text.replace(/```([\w+-]*)[^\n]*\n([\s\S]*?)```/g, (whole, lang: string, body: string) => {
    const n = body.split('\n').filter((l) => l.trim()).length;
    if (n < minLines) {
      return whole; // snippet ngắn: giữ nguyên (rẻ, thường là ví dụ gọi hàm)
    }
    const syms: string[] = [];
    for (const re of SYMBOL_RES) {
      re.lastIndex = 0;
      let m: RegExpExecArray | null;
      while ((m = re.exec(body))) {
        if (!NOT_SYMBOLS.has(m[1]) && !syms.includes(m[1])) {
          syms.push(m[1]);
        }
      }
    }
    syms.slice(0, 12).forEach((s) => symbols.add(s));
    maskedBlocks++;
    const list = syms.slice(0, 8).join(', ');
    return `[${lang || 'code'} block, ${n} lines, sent earlier${list ? `: ${list}` : ''} — see "Current code" for the latest version]`;
  });
  return { text: out, files: [...files], symbols: [...symbols], maskedBlocks };
}

const VI_RE = /[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]/i;

export function hasVietnamese(text: string): boolean {
  return VI_RE.test(text);
}
