/**
 * Lọc log bằng rule (không tốn token): logcat threadtime/brief, Java/Kotlin stack trace,
 * native backtrace/tombstone, build log (Gradle, Soong/Ninja, javac/kotlinc/clang), test log (JUnit/Gradle test, pytest).
 * Không phụ thuộc vscode → test được bằng node.
 */

// 12-06 11:43:01.123  1234  5678 E AndroidRuntime: msg
const THREADTIME_RE =
  /^(?:\d{4}-)?\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\.\d{3}\s+\d+\s+\d+\s+([VDIWEFA])\s+(.*?)\s*:\s?(.*)$/;
// E/AndroidRuntime( 1234): msg
const BRIEF_RE = /^([VDIWEFA])\/([^(:]+?)\s*(?:\(\s*\d+\))?:\s?(.*)$/;
const STACK_RE = /^\s*(at\s+\S+\(.*\)|Caused by:|\.\.\.\s*\d+\s+more|#\d+\s+pc\s)/;
const KEY_RE =
  /(Exception|Error|FATAL|ANR in|Caused by|tombstone|SIGSEGV|SIGABRT|failed|FAILED|Unresolved reference|cannot find symbol)/;
const EXC_NAME_RE = /\b(?:[A-Za-z_$][\w$]*\.)*[A-Z][\w$]*(?:Exception|Error)\b/g;

/** Frame của framework/thư viện: ít khi chứa root cause → ưu tiên frame code của mình. */
const FRAMEWORK_FRAME_RE =
  /\bat\s+(android\.|androidx\.test\.|java\.lang\.reflect\.|java\.lang\.Thread\.|java\.util\.concurrent\.|com\.android\.internal\.os\.|dalvik\.|org\.junit\.|junit\.framework\.|sun\.reflect\.|jdk\.internal\.|kotlinx\.coroutines\.|kotlin\.coroutines\.jvm\.|org\.gradle\.|worker\.org\.gradle\.|org\.robolectric\.|java\.base\/)/;
const ALWAYS_KEEP_FRAMES = 3;

// ----------------------------------------------------------------- build / test log
const BUILD_LINE_RE =
  /(^> Task :|^FAILURE:|^BUILD (FAILED|SUCCESSFUL)|^\* What went wrong|^\* Try:|^e: |^w: |^\[\s*\d+% \d+\/\d+\]|^FAILED: |^ninja: |\berror:|\bwarning:|^\s+at |Caused by:|\bFAILED\b|AssertionError|expected:|^Execution failed for task|^> Configure project|^Download https?:|^\d+ actionable tasks?|^={5,}|^_{5,}|^E\s{3}|^PASSED|^\S+ > \S+)/;
const BUILD_STRONG_RE = /(^FAILURE: Build failed|^BUILD FAILED|^FAILED: |^ninja: build stopped|^> Task :|^\* What went wrong|^=+ (FAILURES|short test summary))/m;
const BUILD_NOISE_RE =
  /(^\[\s*\d+% \d+\/\d+\](?!.*FAILED)|^> Task :\S+( (UP-TO-DATE|NO-SOURCE|FROM-CACHE|SKIPPED))?$|^Download https?:|^> Configure project|^Starting a Gradle Daemon|^<-+> \d+%|^\s*$|^PASSED|^\S+ > \S+.* PASSED$)/;
const BUILD_ERR_RE =
  /(\berror\b|\bFAILED\b|FAILURE|What went wrong|Exception|AssertionError|expected[: <]|Caused by|^e: |undefined reference|cannot find symbol|Unresolved reference|\bfatal\b|ninja: build stopped|^E\s{3})/i;

export type LogKind = 'logcat' | 'build';

export interface LogLine {
  level: string; // V D I W E F A hoặc '' nếu không parse được
  tag: string;
  msg: string;
  norm: string; // dạng đã bỏ timestamp/pid
}

export function parseLine(raw: string): LogLine {
  let m = THREADTIME_RE.exec(raw);
  if (m) {
    return { level: m[1], tag: m[2].trim(), msg: m[3], norm: `${m[1]}/${m[2].trim()}: ${m[3]}` };
  }
  m = BRIEF_RE.exec(raw);
  if (m) {
    return { level: m[1], tag: m[2].trim(), msg: m[3], norm: `${m[1]}/${m[2].trim()}: ${m[3]}` };
  }
  const t = raw.trimEnd();
  return { level: '', tag: '', msg: t, norm: t };
}

export function isLogLine(raw: string): boolean {
  return THREADTIME_RE.test(raw) || BRIEF_RE.test(raw) || STACK_RE.test(raw);
}

function looksLikeBuildLog(lines: string[]): boolean {
  if (BUILD_STRONG_RE.test(lines.join('\n'))) {
    return true;
  }
  const hits = lines.filter((l) => BUILD_LINE_RE.test(l)).length;
  return hits / Math.max(1, lines.length) >= 0.3;
}

/**
 * Tách prompt thành phần chỉ dẫn và phần log.
 * - logcat: nhận theo từng dòng (có thể không nằm trong fence)
 * - build/test log: một khối fenced (hoặc phần đuôi của prompt không fence) có ≥ minLines dòng và trông giống build log
 */
export function splitPromptAndLog(prompt: string, minLines: number): { instruction: string; log: string[]; kind: LogKind } {
  const lines = prompt.split(/\r?\n/);
  const logIdx = new Set<number>();
  let logcatLines = 0;
  lines.forEach((l, i) => {
    if (THREADTIME_RE.test(l) || BRIEF_RE.test(l)) {
      logcatLines++;
      logIdx.add(i);
    } else if (STACK_RE.test(l)) {
      logIdx.add(i);
    }
  });
  // logcat thật: phần lớn là dòng có tag/level, không chỉ là stack trace (stack trace JUnit/Gradle → build log)
  if (logIdx.size >= minLines && logcatLines >= Math.ceil(minLines / 2)) {
    const instruction = lines
      .filter((_, i) => !logIdx.has(i))
      .join('\n')
      .replace(/```[\w-]*\s*```/g, '') // fence rỗng còn sót
      .trim();
    return { instruction, log: lines.filter((_, i) => logIdx.has(i)), kind: 'logcat' };
  }

  // build/test log trong fenced block
  const fence = /```[^\n]*\n([\s\S]*?)```/g;
  let m: RegExpExecArray | null;
  while ((m = fence.exec(prompt))) {
    const body = m[1].replace(/\n$/, '').split(/\r?\n/);
    if (body.length >= minLines && looksLikeBuildLog(body)) {
      const instruction = (prompt.slice(0, m.index) + prompt.slice(m.index + m[0].length)).trim();
      return { instruction, log: body, kind: 'build' };
    }
  }

  // không fence: phần từ dòng log đầu tiên trở đi
  if (lines.length >= minLines && looksLikeBuildLog(lines)) {
    const first = lines.findIndex((l) => BUILD_LINE_RE.test(l));
    if (first >= 0 && lines.length - first >= minLines) {
      return { instruction: lines.slice(0, first).join('\n').trim(), log: lines.slice(first), kind: 'build' };
    }
  }
  return { instruction: prompt, log: [], kind: 'logcat' };
}

function isStackFrame(l: LogLine): boolean {
  return /^\s*at\s/.test(l.msg) || /^\s*#\d+\s+pc\s/.test(l.msg);
}

export interface TrimResult {
  text: string;
  keptLines: number;
  originalLines: number;
  keyTokens: string[]; // tên exception / lỗi đầu tiên — dùng để kiểm tra bản tóm tắt AI
}

/**
 * Chính sách giữ stack frame: luôn giữ ALWAYS_KEEP_FRAMES frame đầu, sau đó chỉ giữ frame
 * không thuộc framework, tối đa maxFrames frame mỗi đoạn trace.
 */
function frameFilter(maxFrames: number) {
  let run = 0;
  let kept = 0;
  let skipped = 0;
  return {
    reset(out: string[]) {
      if (skipped > 0) {
        out.push(`    ... (${skipped} framework/extra frames trimmed)`);
      }
      run = kept = skipped = 0;
    },
    accept(msg: string): boolean {
      run++;
      const keep = run <= ALWAYS_KEEP_FRAMES || (kept < maxFrames && !FRAMEWORK_FRAME_RE.test(msg));
      if (keep) {
        kept++;
      } else {
        skipped++;
      }
      return keep;
    },
  };
}

export function ruleTrim(rawLines: string[], opts = { contextBefore: 3, maxFrames: 8, maxRepeat: 2 }): TrimResult {
  const lines = rawLines.map(parseLine);
  const n = lines.length;

  // 1. đánh dấu dòng quan trọng + cửa sổ ngữ cảnh phía trước
  const keep = new Array<boolean>(n).fill(false);
  for (let i = 0; i < n; i++) {
    const l = lines[i];
    const important = l.level === 'E' || l.level === 'F' || l.level === 'A' || KEY_RE.test(l.msg) || isStackFrame(l);
    if (important) {
      keep[i] = true;
      for (let j = Math.max(0, i - opts.contextBefore); j < i; j++) {
        keep[j] = true;
      }
    }
  }
  // tombstone: bỏ register dump và memory map (rất dài, hiếm khi cần để tìm root cause)
  const REG_RE = /^\s*(x\d+|r\d+|lr|sp|pc|fp|ip|rax|rbx|rcx|rdx|rsi|rdi|rbp|rsp|rip)\s+[0-9a-f]{8,}/i;
  const MAP_RE = /^\s*(--->)?\s*[0-9a-f]{8,}-[0-9a-f]{8,}\s+[r-][w-][x-][ps]/i;
  let droppedDump = 0;
  for (let i = 0; i < n; i++) {
    if (keep[i] && (REG_RE.test(lines[i].msg) || MAP_RE.test(lines[i].msg))) {
      keep[i] = false;
      droppedDump++;
    }
  }

  // không có gì quan trọng → giữ W trở lên
  if (!keep.some(Boolean)) {
    lines.forEach((l, i) => (keep[i] = l.level === 'W'));
  }

  // 2. build output: lọc stack frame, gộp dòng lặp, đánh dấu khoảng trống
  const out: string[] = [];
  const seen = new Map<string, number>();
  const frames = frameFilter(opts.maxFrames);
  let inFrames = false;
  let lastKept = -2;
  let prevNorm = '';
  let repeat = 0;

  const flushRepeat = () => {
    if (repeat > 0) {
      out[out.length - 1] += `  (x${repeat + 1})`;
      repeat = 0;
    }
  };

  for (let i = 0; i < n; i++) {
    if (!keep[i]) {
      continue;
    }
    const l = lines[i];

    if (isStackFrame(l)) {
      inFrames = true;
      if (!frames.accept(l.msg)) {
        lastKept = i;
        continue;
      }
    } else if (inFrames) {
      flushRepeat();
      frames.reset(out);
      inFrames = false;
    }

    if (l.norm === prevNorm) {
      repeat++;
      lastKept = i;
      continue;
    }
    flushRepeat();

    // dòng lặp lại toàn cục (bỏ số) → chỉ giữ maxRepeat lần
    const sig = l.norm.replace(/\d+/g, '#');
    const count = (seen.get(sig) ?? 0) + 1;
    seen.set(sig, count);
    if (count > opts.maxRepeat && !isStackFrame(l)) {
      lastKept = i;
      continue;
    }

    if (lastKept >= 0 && i - lastKept > 1) {
      out.push('…');
    }
    out.push(l.norm);
    prevNorm = l.norm;
    lastKept = i;
  }
  flushRepeat();
  frames.reset(out);
  if (droppedDump > 0) {
    out.push(`(${droppedDump} register/memory-map lines dropped)`);
  }

  const keyTokens = Array.from(new Set(rawLines.join('\n').match(EXC_NAME_RE) ?? [])).slice(0, 10);
  return { text: out.join('\n'), keptLines: out.length, originalLines: n, keyTokens };
}

/**
 * Build/test log: giữ dòng lỗi + ngữ cảnh (dòng code + dấu ^ của compiler), bỏ progress/UP-TO-DATE/download,
 * lọc frame framework, gộp lỗi lặp, giới hạn tổng số dòng (giữ lỗi ĐẦU TIÊN — thường là root cause).
 */
export function buildTrim(rawLines: string[], opts = { before: 1, after: 2, maxFrames: 8, maxRepeat: 3, maxLines: 150 }): TrimResult {
  const n = rawLines.length;
  const lines = rawLines.map((l) => l.replace(/\s+$/, ''));
  const keep = new Array<boolean>(n).fill(false);

  for (let i = 0; i < n; i++) {
    const l = lines[i];
    if (BUILD_NOISE_RE.test(l)) {
      continue;
    }
    if (BUILD_ERR_RE.test(l) || /^\s+at\s/.test(l)) {
      keep[i] = true;
      for (let j = Math.max(0, i - opts.before); j < i; j++) {
        if (!BUILD_NOISE_RE.test(lines[j])) {
          keep[j] = true;
        }
      }
      const after = /What went wrong/.test(l) ? 3 : opts.after;
      for (let j = i + 1; j <= Math.min(n - 1, i + after); j++) {
        if (!BUILD_NOISE_RE.test(lines[j])) {
          keep[j] = true;
        }
      }
    } else if (/^(BUILD FAILED|FAILURE:|\d+ actionable tasks?|=+ .*(failed|passed|error).* =+$|\d+ tests? completed)/i.test(l)) {
      keep[i] = true; // dòng tổng kết
    }
  }

  const out: string[] = [];
  const seen = new Map<string, number>();
  const frames = frameFilter(opts.maxFrames);
  let inFrames = false;
  let lastKept = -2;
  let dupSkipped = 0;

  for (let i = 0; i < n; i++) {
    if (!keep[i]) {
      continue;
    }
    const l = lines[i];
    if (/^\s+at\s/.test(l)) {
      inFrames = true;
      if (!frames.accept(l)) {
        lastKept = i;
        continue;
      }
    } else if (inFrames) {
      frames.reset(out);
      inFrames = false;
    }
    if (out.length && out[out.length - 1].replace(/  \(x\d+\)$/, '') === l) {
      const m = /  \(x(\d+)\)$/.exec(out[out.length - 1]);
      out[out.length - 1] = `${l}  (x${m ? Number(m[1]) + 1 : 2})`;
      lastKept = i;
      continue;
    }
    // cùng thông báo lỗi ở nhiều file/dòng → chỉ giữ maxRepeat lần
    const sig = l.replace(/[\w./\\-]+\.(kt|java|cpp|cc|c|h|hpp|py|aidl|xml|kts|gradle):\d+(:\d+)?/g, 'F').replace(/\d+/g, '#');
    const count = (seen.get(sig) ?? 0) + 1;
    seen.set(sig, count);
    if (count > opts.maxRepeat && !/^\s+at\s/.test(l)) {
      dupSkipped++;
      lastKept = i;
      continue;
    }
    if (lastKept >= 0 && i - lastKept > 1) {
      out.push('…');
    }
    out.push(l.length > 300 ? `${l.slice(0, 160)} …[${l.length - 260} chars]… ${l.slice(-100)}` : l);
    lastKept = i;
  }
  frames.reset(out);
  if (dupSkipped > 0) {
    out.push(`(${dupSkipped} repeated error lines dropped)`);
  }

  let result = out;
  if (out.length > opts.maxLines) {
    const head = Math.floor(opts.maxLines * 0.8);
    const tail = opts.maxLines - head - 1;
    result = [...out.slice(0, head), `… (${out.length - head - tail} more lines trimmed)`, ...out.slice(out.length - tail)];
  }

  const joined = rawLines.join('\n');
  const excs = joined.match(EXC_NAME_RE) ?? [];
  const firstErrors = rawLines
    .filter((l) => /\berror:|^e: |FAILED: /.test(l))
    .slice(0, 3)
    .map((l) => l.replace(/^.*?(error:|e: |FAILED: )\s*/, '').replace(/^\S*:\d+:\d+:?\s*/, '').slice(0, 40).trim())
    .filter(Boolean);
  const keyTokens = Array.from(new Set([...excs, ...firstErrors])).slice(0, 10);
  return { text: result.join('\n'), keptLines: result.length, originalLines: n, keyTokens };
}

/** Chọn bộ lọc theo loại log. */
export function trimLog(lines: string[], kind: LogKind): TrimResult {
  return kind === 'build' ? buildTrim(lines) : ruleTrim(lines);
}

/** Kiểm tra bản tóm tắt của AI còn giữ đủ tên exception / lỗi chính không. */
export function digestKeepsKeys(digest: string, keyTokens: string[]): boolean {
  return keyTokens.every((k) => digest.includes(k.split('.').pop()!) || digest.includes(k));
}
