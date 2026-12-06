#!/usr/bin/env python3
"""
AICT token benchmark harness: raw (Copilot-like) vs lean (Token Guard pipeline).

  python3 harness.py step     -> ingest finished replies, create next jobs, print pending jobs (JSON lines)
  python3 harness.py report   -> results table

A "job" is a payload file for a model (coder or company-model proxy) and a reply file
it must write. The orchestrator (human or agent) runs the jobs, then calls `step` again.
"""
import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "tasks"))
from tasks import TASKS  # noqa: E402

RUN = os.path.join(ROOT, os.environ.get("RUN_DIR", "run"))
MODES = tuple(os.environ.get("MODES", "raw,lean").split(","))
V02 = os.environ.get("TG_VERSION", "0.1") in ("0.2", "0.3")
V03 = os.environ.get("TG_VERSION", "0.1") == "0.3"  # helper on cheap Copilot model: summary only, no spec
SPEC_MIN_TOKENS = 150
HIDDEN = os.path.join(ROOT, "hidden_x9")
STATE = os.path.join(RUN, "state.json")
KEEP_RECENT = 3
MAX_CTX_LINES = 200
MAX_FIX_PER_TURN = 1
RAW_SYSTEM = "You are GitHub Copilot, an AI programming assistant in VS Code. Help the user with their code."


def node(cmd, payload):
    r = subprocess.run(["node", os.path.join(ROOT, "helper.js"), cmd], input=json.dumps(payload),
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def count(*texts):
    return sum(node("count", {"texts": list(texts)}))


PROMPTS = node("prompts", {})
LEAN_RULES_VI = PROMPTS["COPILOT_RULES"] + "\n" + PROMPTS["VI_RULE"]
LEAN_RULES = PROMPTS["COPILOT_RULES"]
VI_RE = re.compile(r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]", re.I)


# ----------------------------------------------------------------------------- state
def load():
    if os.path.exists(STATE):
        return json.load(open(STATE))
    st = {"specs": None, "spec_job": None, "spec_tokens": {}, "branches": {}}
    for tid, t in TASKS.items():
        for mode in MODES:
            key = f"{tid}:{mode}"
            d = os.path.join(RUN, tid, mode)
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, t["file"]), "w").write(t["starter"])
            st["branches"][key] = {"task": tid, "mode": mode, "turn": 0, "fixes": 0, "fix_pending": None,
                                   "transcript": [], "steps": [], "job": None, "summaries": {}, "done": False,
                                   "seq": 0}
    save(st)
    return st


def save(st):
    os.makedirs(RUN, exist_ok=True)
    json.dump(st, open(STATE, "w"), indent=1, ensure_ascii=False)


def fpath(b):
    return os.path.join(RUN, b["task"], b["mode"], TASKS[b["task"]]["file"])


# ----------------------------------------------------------------------- code context
def focus_code(src, names):
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return "\n".join(src.splitlines()[:MAX_CTX_LINES])
    lines = src.splitlines()
    chunks = []

    def grab(node):
        start = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])]) - 1
        chunks.append("\n".join(lines[start:node.end_lineno]))

    for node in ast.walk(tree):
        nm = getattr(node, "name", None)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and nm in names:
            grab(node)
        elif isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id in names for t in node.targets):
            grab(node)
    out = "\n\n".join(chunks).splitlines()
    return "\n".join(out[:MAX_CTX_LINES])


def lean_code_context(b, focus):
    src = open(fpath(b)).read()
    if not src.strip():
        return ""
    name = TASKS[b["task"]]["file"]
    if len(src.splitlines()) <= MAX_CTX_LINES:  # user attaches #file (extension caps at 200 lines)
        return f"File: {name}\n```python\n{src}\n```"
    code = focus_code(src, focus or [])
    return f"File: {name} (relevant part)\n```python\n{code}\n```" if code else ""


# ----------------------------------------------------------------------- merge reply
CODE_RE = re.compile(r"```([\w+-]*)[^\n]*\n(.*?)```", re.S)


def _span(node):
    start = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])
    return start - 1, node.end_lineno


def _names(tree):
    out = set()
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.add(n.name)
    return out


def _is_test(n):
    return getattr(n, "name", "").startswith(("test_", "Test"))


def _drop_self_import(code):
    return "\n".join(l for l in code.splitlines()
                     if not re.match(rf"\s*from\s+{re.escape(MODNAME[0])}\s+import\b", l)) + "\n"


def merge_code(existing, new):
    import textwrap
    new = textwrap.dedent(new)
    # bare methods (first arg self) -> wrap into their class so they replace the method
    try:
        _nt = ast.parse(new)
        _et = ast.parse(existing) if existing.strip() else None
    except SyntaxError:
        _nt = _et = None
    if _nt is not None and _et is not None:
        owner = {}
        for c in _et.body:
            if isinstance(c, ast.ClassDef):
                for m in c.body:
                    if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        owner.setdefault(m.name, c.name)
        classes = [c.name for c in _et.body if isinstance(c, ast.ClassDef)]
        bare = [n for n in _nt.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                and n.args.args and n.args.args[0].arg == "self" and (n.name in owner or len(classes) == 1)]
        if bare and len(bare) == len([n for n in _nt.body if not isinstance(n, (ast.Import, ast.ImportFrom))]):
            cls = owner.get(bare[0].name) or classes[0]
            new = f"class {cls}:\n" + textwrap.indent(new, "    ")
    try:
        nt = ast.parse(new)
    except SyntaxError:
        return existing, "syntax"
    if not existing.strip():
        return _drop_self_import(new), "full"
    et = ast.parse(existing)
    en, nn = _names(et), {n for n in _names(nt) if not n.startswith(("test_", "Test"))}
    def _methods(tree, name):
        c = next((n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == name), None)
        return {m.name for m in c.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))} if c else set()
    classes_ok = all(_methods(et, c) <= _methods(nt, c) for c in en if _methods(et, c))
    if en and en <= nn and classes_ok:
        return _drop_self_import(new), "full"
    src = existing
    new_lines = new.splitlines()

    def seg(node):
        a, z = _span(node)
        return "\n".join(new_lines[a:z])

    for node in nt.body:
        tree = ast.parse(src)
        lines = src.splitlines()
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            if isinstance(node, ast.ImportFrom) and node.module == MODNAME[0]:
                continue  # usage example importing the module itself
            s = seg(node)
            if s.strip() not in [l.strip() for l in lines]:
                imps = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
                at = imps[-1].end_lineno if imps else 0
                lines[at:at] = [s]
                src = "\n".join(lines) + "\n"
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if _is_test(node):
                continue
            old = next((n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == node.name), None)
            if old:
                a, z = _span(old)
                lines[a:z] = seg(node).splitlines()
            else:
                lines += ["", ""] + seg(node).splitlines()
            src = "\n".join(lines) + "\n"
        elif isinstance(node, ast.ClassDef):
            if _is_test(node):
                continue
            old = next((n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == node.name), None)
            if not old:
                lines += ["", ""] + seg(node).splitlines()
                src = "\n".join(lines) + "\n"
                continue
            old_m = {n.name for n in old.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
            new_m = {n.name for n in node.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
            if old_m <= new_m:  # full class given
                a, z = _span(old)
                lines[a:z] = seg(node).splitlines()
                src = "\n".join(lines) + "\n"
                continue
            for m in node.body:  # partial class: merge methods only
                if not isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                tree = ast.parse(src)
                lines = src.splitlines()
                cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == node.name)
                om = next((n for n in cls.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == m.name), None)
                body = seg(m).splitlines()
                if om:
                    a, z = _span(om)
                    lines[a:z] = body
                else:
                    lines[cls.end_lineno:cls.end_lineno] = [""] + body
                src = "\n".join(lines) + "\n"
        elif isinstance(node, ast.Assign) and all(isinstance(t, ast.Name) for t in node.targets):
            names = {t.id for t in node.targets}
            old = next((n for n in tree.body if isinstance(n, ast.Assign) and names & {t.id for t in n.targets if isinstance(t, ast.Name)}), None)
            if old:
                a, z = _span(old)
                lines[a:z] = seg(node).splitlines()
            elif all(n.lstrip("_").isupper() for n in names):  # new CONSTANT only (skip usage-example vars)
                first = next((n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))), None)
                at = (_span(first)[0] if first else len(lines))
                lines[at:at] = seg(node).splitlines() + [""]
            src = "\n".join(lines) + "\n"
    try:
        ast.parse(src)
    except SyntaxError:
        return existing, "merge-broke"
    return src, "merge"


MODNAME = [""]


def apply_reply(b, reply):
    MODNAME[0] = TASKS[b["task"]]["file"][:-3]
    path = fpath(b)
    src = open(path).read()
    how = []
    for lang, code in CODE_RE.findall(reply):
        if lang.lower() not in ("python", "py", ""):
            continue
        src2, h = merge_code(src, code)
        how.append(h)
        src = src2
    open(path, "w").write(src)
    return how


# ---------------------------------------------------------------------------- tests
def run_tests(b, upto_turn, all_tests=False):
    tid = b["task"]
    d = tempfile.mkdtemp()
    shutil.copy(fpath(b), d)
    for f in os.listdir(os.path.join(HIDDEN, tid.split("_")[0])):
        m = re.match(r"test_t(\d+)\.py$", f)
        if m and not all_tests and int(m.group(1)) > upto_turn + 1:
            continue
        shutil.copy(os.path.join(HIDDEN, tid.split("_")[0], f), d)
    expected = sum(open(os.path.join(d, f)).read().count("\ndef test_") + open(os.path.join(d, f)).read().startswith("def test_")
                   for f in os.listdir(d) if f.startswith("test_"))
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "--tb=short", "-p", "no:cacheprovider", ],
                       cwd=d, capture_output=True, text=True, timeout=120)
    out = r.stdout + r.stderr
    passed = int(m.group(1)) if (m := re.search(r"(\d+) passed", out)) else 0
    shutil.rmtree(d, ignore_errors=True)
    return passed, expected, out


def short_failure(out, n=40):
    lines = [l for l in out.splitlines() if l.strip()]
    keep = [l for l in lines if not l.startswith(("platform", "rootdir", "plugins", "collected"))]
    return "\n".join(keep[:n])


# --------------------------------------------------------------------------- payloads
def render(system, history, final):
    parts = [f"=== SYSTEM ===\n{system}"]
    for t in history:
        parts.append(f"=== USER ===\n{t['user']}")
        parts.append(f"=== ASSISTANT ===\n{t['assistant']}")
    parts.append(f"=== USER ===\n{final}")
    return "\n\n".join(parts)


def strip_code(s):
    return re.sub(r"```.*?```", "[code omitted]", s, flags=re.S)


def make_job(st, b, kind, model, text, meta):
    b["seq"] += 1
    jid = f"{b['task']}.{b['mode']}.{b['seq']:02d}.{kind}"
    d = os.path.join(RUN, "jobs")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, jid + ".payload.md")
    r = os.path.join(d, jid + ".reply.md")
    open(p, "w").write(text)
    b["job"] = {"id": jid, "kind": kind, "model": model, "payload": p, "reply": r, "meta": meta}


def next_action(st, key):
    b = st["branches"][key]
    t = TASKS[b["task"]]
    if b["done"] or b["job"]:
        return
    is_fix = b["fix_pending"] is not None
    turn = t["turns"][b["turn"]]
    name = t["file"]
    src = open(fpath(b)).read()

    if is_fix:
        prompt = f"Tests are failing:\n```\n{b['fix_pending']}\n```\nPlease fix."
    else:
        prompt = turn["prompt"]

    if b["mode"] == "raw":
        final = prompt
        if src.strip():
            final += f"\n\nCurrent file `{name}`:\n```python\n{src}\n```"
        text = render(RAW_SYSTEM, b["transcript"], final)
        make_job(st, b, "coder", "sonnet", text, {"user_hist": prompt, "fix": is_fix})
        return

    # ---------------- lean pipeline (emulates Token Guard @lean) ----------------
    if st["specs"] is None:
        return  # wait for spec job
    older = b["transcript"][:-KEEP_RECENT] if len(b["transcript"]) > KEEP_RECENT else []
    if older and str(len(older)) not in b["summaries"]:
        prev = b["summaries"].get(str(len(older) - 1))
        tt = lambda ts: "\n\n".join(f"USER: {strip_code(x['user'])}\nASSISTANT: {strip_code(x['assistant'])[:2000]}" for x in ts)
        inp = f"EXISTING SUMMARY:\n{prev}\n\nNEW EXCHANGE:\n{tt(older[-1:])}" if prev else tt(older)
        make_job(st, b, "summary", "haiku", f"=== SYSTEM ===\n{PROMPTS['SUMMARY_SYSTEM']}\n\n=== USER ===\n{inp}", {"n": len(older)})
        return
    tr = node("trim", {"prompt": prompt, "minLines": 20})
    instruction, logblock = tr["instruction"], tr["log"]
    if is_fix:
        spec = instruction
    else:
        spec = st["specs"][b["task"]][b["turn"]] or instruction
        if V02 and count(instruction) < SPEC_MIN_TOKENS:
            spec = instruction  # v0.2: short prompts are not rewritten
    vi = bool(VI_RE.search(prompt))
    system = LEAN_RULES_VI if vi else LEAN_RULES
    history = []
    if older:
        history_summary = b["summaries"][str(len(older))]
    else:
        history_summary = None
    recent = b["transcript"][-KEEP_RECENT:]
    masked_syms = set()
    if V02:  # v0.2: mask code in older assistant turns (keep the latest one)
        new_recent = []
        for i, t in enumerate(recent):
            if i < len(recent) - 1:
                m = node("mask", {"text": t["assistant"]})
                masked_syms.update(m["symbols"])
                t = {"user": t["user"], "assistant": m["text"]}
            new_recent.append(t)
        recent = new_recent
    final_parts = [spec]
    ctx = lean_code_context(b, turn.get("focus"))
    if ctx:
        final_parts.append("Relevant code:\n" + ctx)
    if V02 and masked_syms:
        src_now = open(fpath(b)).read()
        if len(src_now.splitlines()) > MAX_CTX_LINES:  # small files are already attached whole
            extra = masked_syms - set(turn.get("focus") or [])
            cur = focus_code(src_now, extra) if extra else ""
            if cur:
                final_parts.append("Current code (latest version on disk — older code in this chat is outdated):\n"
                                   f"```python\n{cur}\n```")
    if logblock:
        final_parts.append("Log (filtered):\n```\n" + logblock + "\n```")
    final = "\n\n".join(final_parts)
    if history_summary:
        system = system + "\n\nSummary of earlier conversation:\n" + history_summary
    text = render(system, recent, final)
    # history entry = original prompt with log trimmed (extension v0.1.3 behaviour)
    hist_user = instruction + ("\n```\n" + logblock + "\n```" if logblock else "")
    make_job(st, b, "coder", "sonnet", text, {"user_hist": hist_user, "fix": is_fix,
                                              "log": [tr.get("orig", 0), tr.get("kept", 0)]})


def ingest(st, key):
    b = st["branches"][key]
    j = b["job"]
    if not j or not os.path.exists(j["reply"]):
        return
    reply = open(j["reply"]).read()
    payload = open(j["payload"]).read()
    tin, tout = count(payload), count(reply)
    if j["kind"] == "summary":
        b["summaries"][str(j["meta"]["n"])] = reply.strip()
        b["steps"].append({"kind": "summary", "haiku_in": tin, "haiku_out": tout})
        b["job"] = None
        return
    t = TASKS[b["task"]]
    how = apply_reply(b, reply)
    p, tot, out = run_tests(b, b["turn"])
    is_fix = j["meta"]["fix"]
    b["transcript"].append({"user": j["meta"]["user_hist"], "assistant": reply})
    b["steps"].append({"kind": "fix" if is_fix else "turn", "turn": b["turn"] + 1, "in": tin, "out": tout,
                       "passed": p, "total": tot, "apply": how, "log": j["meta"].get("log")})
    b["job"] = None
    if p < tot and b["fixes"] < MAX_FIX_PER_TURN:
        b["fixes"] += 1
        b["fix_pending"] = short_failure(out)
        return
    b["fixes"] = 0
    b["fix_pending"] = None
    b["turn"] += 1
    if b["turn"] >= len(t["turns"]):
        b["done"] = True
        fp, ft, _ = run_tests(b, 99, all_tests=True)
        b["final"] = [fp, ft]


def spec_job(st):
    if st["specs"] is not None:
        return None
    if V03:  # Copilot helper: spec rewrite is not in the default copilotTasks
        st["specs"] = {tid: [None] * len(t["turns"]) for tid, t in TASKS.items()}
        return None
    j = st["spec_job"]
    if j and os.path.exists(j["reply"]):
        raw = open(j["reply"]).read()
        m = re.search(r"\{.*\}", raw, re.S)
        data = json.loads(m.group(0))
        specs = {}
        for tid, t in TASKS.items():
            specs[tid] = []
            for i, turn in enumerate(t["turns"]):
                instr = node("trim", {"prompt": turn["prompt"], "minLines": 20})["instruction"]
                s = data.get(f"{tid}#{i}")
                # verify: identifiers in backticks must survive
                idents = re.findall(r"`([^`]+)`", instr)
                if s and all(x.split("(")[0] in s for x in idents):
                    specs[tid].append(s)
                    st["spec_tokens"][f"{tid}#{i}"] = [count(PROMPTS["SPEC_SYSTEM"], instr), count(s)]
                else:
                    specs[tid].append(None)
        st["specs"] = specs
        return None
    if not j:
        items = {}
        for tid, t in TASKS.items():
            for i, turn in enumerate(t["turns"]):
                instr = node("trim", {"prompt": turn["prompt"], "minLines": 20})["instruction"]
                if V02 and count(instr) < SPEC_MIN_TOKENS:
                    continue
                items[f"{tid}#{i}"] = instr
        d = os.path.join(RUN, "jobs")
        os.makedirs(d, exist_ok=True)
        p, r = os.path.join(d, "specs.payload.md"), os.path.join(d, "specs.reply.json")
        text = (f"=== SYSTEM ===\n{PROMPTS['SPEC_SYSTEM']}\n\nApply the rules above to EACH request below independently. "
                "Return ONE JSON object mapping each key to its spec string.\n\n=== USER ===\n" + json.dumps(items, ensure_ascii=False, indent=1))
        open(p, "w").write(text)
        st["spec_job"] = {"id": "specs", "kind": "spec", "model": "haiku", "payload": p, "reply": r}
    return st["spec_job"]


def rewind(key, n_steps=1):
    """Undo the last coder step(s) of a branch (harness bug fixes) and re-ingest its reply."""
    st = load()
    b = st["branches"][key]
    if b["job"] and os.path.exists(b["job"]["payload"]) and not os.path.exists(b["job"]["reply"]):
        os.remove(b["job"]["payload"])
    coder = [i for i, x in enumerate(b["steps"]) if x["kind"] in ("turn", "fix")]
    cut = coder[-n_steps]
    b["steps"] = b["steps"][:cut]
    kept = [x for x in b["steps"] if x["kind"] in ("turn", "fix")]
    b["transcript"] = b["transcript"][:len(kept)]
    # replay kept replies onto starter
    open(fpath(b), "w").write(TASKS[b["task"]]["starter"])
    jobs = sorted(f for f in os.listdir(os.path.join(RUN, "jobs")) if f.startswith(f"{b['task']}.{b['mode']}.") and f.endswith(".coder.reply.md"))
    for f in jobs[:len(kept)]:
        apply_reply(b, open(os.path.join(RUN, "jobs", f)).read())
    redo = jobs[len(kept)]
    last = kept[-1] if kept else None
    b["turn"] = (last["turn"] if last and last["passed"] < last["total"] and b["fixes"] == 0 and False else 0)
    # recompute turn/fix state from kept steps
    turn, fixes, pending = 0, 0, None
    for x in kept:
        if x["passed"] < x["total"] and fixes < MAX_FIX_PER_TURN:
            fixes, pending = fixes + 1, "?"
        else:
            fixes, pending, turn = 0, None, turn + 1
    b["turn"], b["fixes"] = turn, fixes
    b["fix_pending"] = None
    b["done"] = False
    jid = redo.replace(".reply.md", "")
    b["seq"] = int(jid.split(".")[2])
    meta_fix = pending is not None
    prompt = TASKS[b["task"]]["turns"][turn]["prompt"]
    b["job"] = {"id": jid, "kind": "coder", "model": "sonnet", "payload": os.path.join(RUN, "jobs", jid + ".payload.md"),
                "reply": os.path.join(RUN, "jobs", redo), "meta": {"user_hist": prompt, "fix": meta_fix}}
    if meta_fix:
        print("WARNING: rewinding into a fix step; user_hist approximated", file=sys.stderr)
    save(st)


def step():
    st = load()
    sj = spec_job(st)
    for key in st["branches"]:
        ingest(st, key)
    for key in st["branches"]:
        next_action(st, key)
    save(st)
    jobs = [b["job"] for b in st["branches"].values() if b["job"] and not os.path.exists(b["job"]["reply"])]
    if sj and not os.path.exists(sj["reply"]):
        jobs.append(sj)
    for j in jobs:
        print(json.dumps({k: j[k] for k in ("id", "kind", "model", "payload", "reply")}))
    done = sum(b["done"] for b in st["branches"].values())
    print(f"# pending={len(jobs)} done={done}/{len(st['branches'])}", file=sys.stderr)


def report():
    st = load()
    rows = []
    for key, b in st["branches"].items():
        turns = [s for s in b["steps"] if s["kind"] in ("turn", "fix")]
        rows.append({
            "key": key, "done": b["done"],
            "coder_in": sum(s["in"] for s in turns), "coder_out": sum(s["out"] for s in turns),
            "haiku": sum(s.get("haiku_in", 0) + s.get("haiku_out", 0) for s in b["steps"]),
            "fixes": sum(1 for s in turns if s["kind"] == "fix"),
            "first_try": sum(1 for s in turns if s["kind"] == "turn" and s["passed"] == s["total"]),
            "n_turns": len(TASKS[b["task"]]["turns"]),
            "final": b.get("final"),
            "apply": [s["apply"] for s in turns],
        })
    print(json.dumps({"rows": rows, "spec_tokens": st["spec_tokens"]}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    if sys.argv[1] == "rewind":
        rewind(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1)
    else:
        {"step": step, "report": report}[sys.argv[1]]()
