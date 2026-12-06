#!/usr/bin/env node
/**
 * Token Guard — OFFLINE benchmark (không cần gọi model).
 * Đo phần tiết kiệm TẤT ĐỊNH: lọc log, giới hạn history, chọn code context, spec tiếng Anh.
 * Tokenizer: o200k_base (GPT-4o/4.1/5 family) — xấp xỉ cho model Copilot.
 *
 *   npm run compile && node bench/offline.js                 # dữ liệu mẫu
 *   node bench/offline.js --log my_logcat.txt                 # log thật của anh
 *   node bench/offline.js --chat chat.json                    # chat export thật
 *   node bench/offline.js --summary-tokens 300 --keep 3       # đổi giả định
 *   node bench/offline.js --json out.json                     # xuất số liệu
 */
const fs = require('fs');
const path = require('path');
const { getEncoding } = require('js-tiktoken');
const { splitPromptAndLog, ruleTrim } = require('../out/logTrimmer.js');
const { COPILOT_RULES } = require('../out/prompts.js');
const data = require('./data.js');

const enc = getEncoding('o200k_base');
const tok = (s) => (s ? enc.encode(s).length : 0);

const args = process.argv.slice(2);
const arg = (k, d) => {
  const i = args.indexOf(k);
  return i >= 0 ? args[i + 1] : d;
};
const KEEP = Number(arg('--keep', 3));
const SUMMARY_TOKENS = Number(arg('--summary-tokens', 0)); // 0 = dùng bản tóm tắt mẫu
const results = {};

const pct = (a, b) => (b ? `${Math.round((1 - a / b) * 100)}%` : '-');
const row = (...c) => console.log('| ' + c.join(' | ') + ' |');

// ---------------------------------------------------------------- 1. LOG
console.log('\n## 1. Lọc log (rule-based, không gọi AI)\n');
row('Log', 'Dòng gốc → còn', 'Tokens gốc', 'Tokens sau lọc', 'Giảm', 'Giữ đủ exception?');
row('---', '---', '---:', '---:', '---:', '---');
const logs = arg('--log') ? [{ name: path.basename(arg('--log')), text: fs.readFileSync(arg('--log'), 'utf8') }] : data.logs();
results.logs = [];
for (const l of logs) {
  const prompt = `Sửa giúp lỗi này:\n${l.text}`;
  const { log } = splitPromptAndLog(prompt, 20);
  const src = log.length ? log : l.text.split(/\r?\n/);
  const r = ruleTrim(src);
  const a = tok(src.join('\n'));
  const b = tok(r.text);
  const keysOk = r.keyTokens.every((k) => r.text.includes(k));
  results.logs.push({ name: l.name, lines: [r.originalLines, r.keptLines], tokens: [a, b], keysOk });
  row(l.name, `${r.originalLines} → ${r.keptLines}`, a, b, pct(b, a), keysOk ? '✅' : '❌');
}

// ---------------------------------------------------------------- 2. HISTORY
console.log(`\n## 2. Phiên chat nhiều lượt — input gửi Copilot mỗi lượt (giữ ${KEEP} lượt + tóm tắt)\n`);
let turns;
if (arg('--chat')) {
  turns = data.loadChat(fs.readFileSync(arg('--chat'), 'utf8'));
} else {
  turns = data.session();
}
const summaryText = data.sampleSummary();
const summaryTok = SUMMARY_TOKENS || tok(summaryText);
const rulesTok = tok(COPILOT_RULES);

row('Lượt', 'Raw (gửi toàn bộ)', 'Lean', 'Giảm lượt này', 'Raw cộng dồn', 'Lean cộng dồn', 'Giảm cộng dồn');
row('---:', '---:', '---:', '---:', '---:', '---:', '---:');
let cumRaw = 0;
let cumLean = 0;
results.session = [];
for (let i = 0; i < turns.length; i++) {
  const prev = turns.slice(0, i);
  const cur = tok(turns[i].user);
  const pair = (t) => tok(t.user) + tok(t.assistant);
  const raw = prev.reduce((s, t) => s + pair(t), 0) + cur;
  const older = prev.length - KEEP;
  const lean = rulesTok + (older > 0 ? summaryTok : 0) + prev.slice(-KEEP).reduce((s, t) => s + pair(t), 0) + cur;
  cumRaw += raw;
  cumLean += lean;
  results.session.push({ turn: i + 1, raw, lean, cumRaw, cumLean });
  row(i + 1, raw, lean, pct(lean, raw), cumRaw, cumLean, pct(cumLean, cumRaw));
}
console.log(`\n_Tóm tắt history giả định ${summaryTok} tokens (${SUMMARY_TOKENS ? '--summary-tokens' : 'bản mẫu 12 dòng'}); rules ${rulesTok} tokens._`);

// ---------------------------------------------------------------- 3. CODE CONTEXT
console.log('\n## 3. Code context: cả file vs hàm đang sửa\n');
const f = data.bigFile();
const fn = data.extractFunction(f, 'onPropertyEvent');
const fileTok = tok(f);
const fnTok = tok(fn);
results.context = { file: fileTok, fn: fnTok };
row('', 'Tokens');
row('---', '---:');
row(`Cả file (${f.split('\n').length} dòng)`, fileTok);
row(`Chỉ hàm (${fn.split('\n').length} dòng)`, fnTok);
row('**Giảm**', pct(fnTok, fileTok));

// ---------------------------------------------------------------- 4. OUTPUT (ước tính)
console.log('\n## 4. Output: in lại cả file vs chỉ hàm đã sửa (ước tính — phụ thuộc model có tuân rules không)\n');
results.output = { wholeFile: fileTok, fnOnly: fnTok };
row('Model in lại cả file', fileTok);
row('Model chỉ trả hàm đã sửa', fnTok);
row('**Giảm (cận trên)**', pct(fnTok, fileTok));

// ---------------------------------------------------------------- 5. SPEC
console.log('\n## 5. Prompt tiếng Việt vs spec tiếng Anh (spec viết tay, mô phỏng model công ty)\n');
row('Prompt', 'VI tokens', 'EN spec tokens', 'Giảm');
row('---', '---:', '---:', '---:');
results.spec = [];
let sv = 0;
let se = 0;
for (const p of data.specPairs()) {
  const a = tok(p.vi);
  const b = tok(p.en);
  sv += a;
  se += b;
  results.spec.push({ vi: a, en: b });
  row(p.vi.slice(0, 50).replace(/\n/g, ' ') + '…', a, b, pct(b, a));
}
row('**Tổng**', sv, se, pct(se, sv));

if (arg('--json')) {
  fs.writeFileSync(arg('--json'), JSON.stringify(results, null, 2));
  console.log(`\nĐã ghi ${arg('--json')}`);
}
