// The framework's extension for pi (4.23.0): in pi it holds what the hooks hold in Claude Code
// and in Codex, and the person's yes before what reaches the remote.
//
// WHY. pi runs no hook of a plugin: a package brings skills and extensions, and an extension sees
// every call of a tool before it runs (`tool_call`), the start of a session (`session_start`),
// the start of each run of the agent (`before_agent_start`) and the moment it is about to settle
// (`agent_before_settle`). pi has no sandbox of the system around what it runs either, so here
// the write guard is the only block behind a write of its file tools, and nothing asks the
// person before a command, as Claude Code's permissions do.
//
// WHAT IT DOES.
// - `write` and `edit`: the write guard, `hooks/guard.py --harness pi`, on its stdin the call in
//   Claude Code's form (`Write`/`Edit`, `tool_input.file_path`, `cwd`, `session_id`), once for
//   each reading of the path pi could give it -- as written against the session's folder, `~`
//   expanded, a leading `@` taken off, other spaces read as spaces --, the call stopped on the
//   first one stopped. Only the guard's yes, exit 0, lets it through: its stop, exit 2, blocks
//   with what it said, and so does every other answer -- an error, a signal, a timeout, no
//   `python3` -- and an error of the extension itself on the way, caught here rather than left
//   to pi, since nothing else stands behind it. Run with `spawnSync` and its `input`:
//   `pi.exec` gives the child no stdin, and the guard reading an empty one would let everything
//   through (the gate G-6).
// - `bash`: first the person's yes for the commands of `pi/confirm.json` (the owner's answer D3
//   A), asked with `ctx.ui.select` on "No" and "Yes", in this order, so that an Enter is a no,
//   and refused where pi runs with no interface -- but for the one form of a command its
//   `except` takes whole, the to-do's reading, `consult.py ... poll`, run with no yes asked where
//   pi has an interface (4.24.0, the owner's answer D1 B) --; then the command gets
//   `CLAUDE_PLUGIN_ROOT`, where the skills' commands find the framework, and the declaration of
//   the harness, `FRAMEWORK_DATA_AI_HARNESS=pi`, put in front of it -- the change to a call's
//   input pi documents. pi gives the command `PI_SESSION_ID` itself.
// - `session_start`: the start, `hooks/session_start.py --harness pi`, with `{source, cwd,
//   session_id}` on its stdin and `FRAMEWORK_DATA_AI_ATTENDED=0` where pi runs with no
//   interface; `before_agent_start` adds its text to the system prompt of each run.
// - `agent_before_settle`: the review's witness, `hooks/witness.py --harness pi` on an input in
//   the form of Claude Code's `Stop`: a session about to settle while a `critic.py` it started
//   still runs is asked to go on, once.
//
// THE DECLARATION. To the hooks the harness is declared by their argument alone, `--harness pi`,
// never by a `FRAMEWORK_DATA_AI_HARNESS` the extension inherits, which it takes out of their
// environment; to the commands by the variable, as Codex's configuration gives it.
//
// JavaScript and no import from pi's package, so that `tests/selfcheck.py` loads it with `node`
// and a fake `pi` that has `on`; `package.json` says `"type": "module"`, without which `node`
// warns (MODULE_TYPELESS_PACKAGE_JSON) and reads it again as a module.
import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, isAbsolute, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const HOOKS = join(ROOT, "hooks");
const CONFIRM_FILE = join(ROOT, "pi", "confirm.json");
const DECLARATION = "FRAMEWORK_DATA_AI_HARNESS";
const ATTENDED = "FRAMEWORK_DATA_AI_ATTENDED";
// The hooks' limits in `hooks/hooks.json`, in seconds.
const SECONDS = { "guard.py": 30, "session_start.py": 120, "witness.py": 10 };
// The spaces pi may read as a plain space in a path: the guard judges that reading too.
const OTHER_SPACES = /[\u00A0\u2000-\u200A\u202F\u205F\u3000]/g;

const quote = (s) => "'" + String(s).replace(/'/g, "'\\''") + "'";

function sessionOf(ctx) {
  try {
    const id = ctx?.sessionManager?.getSessionId?.();
    return typeof id === "string" && id ? id : undefined;
  } catch {
    return undefined;
  }
}

// Where nobody can answer: pi with no interface (`ctx.hasUI` not true, as under `-p`), or run as
// json or rpc, where what answers is a program.
function withoutWindow(ctx) {
  if (!ctx || ctx.hasUI !== true) return true;
  const argv = process.argv.map(String);
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "-p" || argv[i] === "--print") return true;
    if (argv[i] === "--mode" && /^(json|rpc)$/i.test(argv[i + 1] ?? "")) return true;
    if (/^--mode=(json|rpc)$/i.test(argv[i])) return true;
  }
  return false;
}

// A hook of the framework, run as Claude Code runs it: the input on stdin, in the session's
// folder, its limit, the harness in its argument.
function hook(script, input, ctx, extra = {}) {
  const env = { ...process.env };
  delete env[DECLARATION];
  delete env[ATTENDED];
  Object.assign(env, extra);
  const options = {
    input: JSON.stringify(input), env, encoding: "utf8", timeout: SECONDS[script] * 1000,
    killSignal: "SIGKILL", maxBuffer: 8 * 1024 * 1024,
  };
  if (typeof ctx?.cwd === "string" && ctx.cwd) options.cwd = ctx.cwd;
  try {
    return spawnSync("python3", ["-I", join(HOOKS, script), "--harness", "pi"], options);
  } catch (e) {
    return { status: null, signal: null, error: e, stdout: "", stderr: "" };
  }
}

const answered = (r) => !r.error && !r.signal && (r.status === 0 || r.status === 2);

// THE GUARD.
function readings(given, cwd) {
  const base = typeof cwd === "string" && cwd ? cwd : process.cwd();
  const forms = new Set([given, given.replace(OTHER_SPACES, " ")]);
  for (const f of [...forms]) if (f.startsWith("@")) forms.add(f.slice(1));
  const out = new Set();
  for (const f of forms) {
    out.add(isAbsolute(f) ? f : resolve(base, f));
    if (f === "~" || f.startsWith("~/")) out.add(join(homedir(), f.slice(1)));
  }
  return [...out];
}

function guardWrite(event, ctx) {
  const input = event.input ?? {};
  const given = input.path ?? input.file_path;
  if (typeof given !== "string" || !given.trim()) {
    return { block: true, reason: "The framework's write guard cannot read where this call "
      + "writes, and stops it: ask the person." };
  }
  const tool = event.toolName === "write" ? "Write" : "Edit";
  for (const path of readings(given, ctx?.cwd)) {
    const r = hook("guard.py", {
      hook_event_name: "PreToolUse", tool_name: tool, tool_input: { file_path: path },
      cwd: ctx?.cwd, session_id: sessionOf(ctx),
    }, ctx);
    if (answered(r) && r.status === 0) continue;
    if (answered(r)) {
      return { block: true, reason: (r.stderr || "").trim()
        || "The framework's write guard stops this write: ask the person." };
    }
    const why = r.error ? String(r.error) : r.signal ? `signal ${r.signal}` : `exit ${r.status}`;
    const said = (r.stderr || "").trim().split("\n").slice(-3).join(" ").slice(-400);
    return { block: true, reason: `The framework's write guard did not answer (${why}`
      + `${said ? `: ${said}` : ""}), and in pi nothing else stands behind it: the write is `
      + "stopped. Ask the person." };
  }
  return undefined;
}

// THE PERSON'S YES (D3 A), on the commands of `pi/confirm.json`. A file that does not read asks
// for every command: the list is the only thing that tells them apart.
// From 4.24.0 (the owner's answer D1 B of 22/12) an entry's `except` is a form of its command
// that runs with no yes asked: the to-do's reading, `consult.py ... poll`, so that the to-do
// reads the team's site by itself. Matched on the whole text of the command, with regard to
// case -- anchored here, so that a form inside a longer command, after a `;` or before a `&&`,
// is no form --, and only where no other entry finds the command; where pi runs with no
// interface it is blocked as the rest, the waiver being of the window alone.
function confirmList() {
  try {
    const data = JSON.parse(readFileSync(CONFIRM_FILE, "utf8"));
    const list = data.commands.map((c) => {
      if (c.except !== undefined && typeof c.except?.pattern !== "string") {
        throw new Error(`the except of ${c.name} gives no pattern`);
      }
      return { name: String(c.name), pattern: new RegExp(c.pattern, "i"),
        except: c.except === undefined ? null : new RegExp(`^(?:${c.except.pattern})$`) };
    });
    if (!list.length) throw new Error("no command listed");
    return { list };
  } catch (e) {
    return { broken: `${e}` };
  }
}
const CONFIRM = confirmList();

// The entry that wants the yes for `command`, and whether its form is excepted: the first entry
// that finds it and does not except it, or, where every entry that finds it excepts it, the first.
function needsYes(command) {
  if (CONFIRM.broken) {
    return { name: `any command, since pi/confirm.json does not read (${CONFIRM.broken})` };
  }
  const hit = CONFIRM.list.filter((c) => c.pattern.test(command));
  if (!hit.length) return null;
  const asked = hit.find((c) => !(c.except && c.except.test(command)));
  return asked ? { name: asked.name } : { name: hit[0].name, excepted: true };
}

async function askThePerson(command, ctx) {
  const needed = needsYes(command);
  if (!needed) return undefined;
  const named = needed.name;
  if (withoutWindow(ctx)) {
    if (needed.excepted) {
      return { block: true, reason: `This command (${named}, the to-do's reading) runs in pi `
        + "without the person's yes only where pi has an interface, and here it has none: it is "
        + "stopped, and the to-do shows the reading before. Say so in one line and go on." };
    }
    return { block: true, reason: `This command (${named}) runs in pi only on the person's yes, `
      + "and pi runs here with no interface, where nobody can give it: it is stopped. Give the "
      + "person the line, to run in a terminal of theirs." };
  }
  if (needed.excepted) return undefined;
  // pi's `confirm` offers "Yes" first, and its window starts on the first choice: an Enter
  // given by reflex pushed (G-13, pi 1.5.2, where `confirm` takes no other default). Its own
  // window, `select`, with "No" first: only "Yes", picked, is a yes (4.23.0). That `select`
  // starts on "No" here is tried on a fake pi alone, not yet in pi itself; any other answer, or
  // no `select`, blocks.
  let yes = false;
  try {
    yes = (await ctx.ui.select("framework-data-ai: your yes\n"
      + `This command (${named}) is yours to run, by the framework's rules:\n\n${command}\n\nRun it?`,
      ["No", "Yes"])) === "Yes";
  } catch {
    yes = false;
  }
  if (yes) return undefined;
  return { block: true, reason: `The person did not give their yes to this command (${named}): `
    + "it is stopped. Do not run it another way; ask the person, or give them the line to run "
    + "themselves." };
}

export default function (pi) {
  let startText = "";
  let continued = false;

  pi.on("session_start", async (event, ctx) => {
    startText = "";
    const r = hook("session_start.py",
      { source: event?.reason, cwd: ctx?.cwd, session_id: sessionOf(ctx) }, ctx,
      withoutWindow(ctx) ? { [ATTENDED]: "0" } : {});
    if (!r.error && !r.signal && r.status === 0) startText = (r.stdout || "").trim();
  });

  pi.on("before_agent_start", async (event) => {
    if (!startText || typeof event?.systemPrompt !== "string") return undefined;
    return { systemPrompt: `${event.systemPrompt}\n\n${startText}` };
  });

  pi.on("tool_call", async (event, ctx) => {
    if (event?.toolName === "write" || event?.toolName === "edit") {
      try {
        return guardWrite(event, ctx);
      } catch (e) {
        return { block: true, reason: `The framework's write guard could not be run (${e}), and `
          + "in pi nothing else stands behind it: the write is stopped. Ask the person." };
      }
    }
    if (event?.toolName !== "bash") return undefined;
    const command = event.input?.command;
    if (typeof command !== "string") {
      return { block: true, reason: "The framework's extension cannot read this command, and "
        + "stops it: write it again as text." };
    }
    const refused = await askThePerson(command, ctx);
    if (refused) return refused;
    event.input.command = `export CLAUDE_PLUGIN_ROOT=${quote(ROOT)}; export ${DECLARATION}=pi;\n`
      + command;
    return undefined;
  });

  // The witness, once: the turn it asked for is not asked again, as Claude Code's `Stop` with
  // `stop_hook_active`. An error of the witness lets the session settle, as the hook does.
  pi.on("agent_before_settle", async (event, ctx) => {
    const again = continued;
    continued = false;
    const r = hook("witness.py", {
      hook_event_name: "Stop", session_id: sessionOf(ctx), cwd: ctx?.cwd, stop_hook_active: again,
    }, ctx);
    if (again || r.error || r.signal || r.status !== 0) return undefined;
    let said;
    try {
      said = JSON.parse((r.stdout || "").trim() || "{}");
    } catch {
      return undefined;
    }
    if (said?.decision !== "block" || typeof said.reason !== "string") return undefined;
    continued = true;
    const entries = Array.isArray(event?.entries) ? event.entries : [];
    return { entries: [...entries, { type: "custom_message", customType: "framework-data-ai-witness",
      content: said.reason, display: false }], continue: true };
  });
}
