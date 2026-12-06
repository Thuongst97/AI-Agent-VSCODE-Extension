// Bridge to the real Token Guard code + tokenizer. Usage: echo JSON | node helper.js <cmd>
const path = require('path');
const TG = '/home/claude/token-guard';
const { getEncoding } = require(path.join(TG, 'node_modules/js-tiktoken'));
const { splitPromptAndLog, trimLog } = require(path.join(TG, 'out/logTrimmer.js'));
const { maskCodeBlocks } = require(path.join(TG, 'out/codeGuard.js'));
const prompts = require(path.join(TG, 'out/prompts.js'));
const enc = getEncoding('o200k_base');

let buf = '';
process.stdin.on('data', (d) => (buf += d));
process.stdin.on('end', () => {
  const inp = buf ? JSON.parse(buf) : {};
  const cmd = process.argv[2];
  let out;
  if (cmd === 'count') {
    out = inp.texts.map((t) => (t ? enc.encode(t).length : 0));
  } else if (cmd === 'trim') {
    const { instruction, log, kind } = splitPromptAndLog(inp.prompt, inp.minLines ?? 20);
    if (!log.length) {
      out = { instruction, log: '', orig: 0, kept: 0, keys: [] };
    } else {
      const r = trimLog(log, kind);
      out = { instruction, log: r.text, orig: r.originalLines, kept: r.keptLines, keys: r.keyTokens };
    }
  } else if (cmd === 'mask') {
    out = maskCodeBlocks(inp.text);
  } else if (cmd === 'prompts') {
    out = prompts;
  }
  process.stdout.write(JSON.stringify(out));
});
