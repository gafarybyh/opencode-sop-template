#!/usr/bin/env node
/**
 * classify.mjs — compute the change class (A-E) from the diff, instead of
 * trusting the model to judge it at Phase 3.
 *
 * Why this exists: the SOP defines classes in prose, so a model decides the
 * class by reading prose. Two models decide differently, and an under-declared
 * class silently skips gates while an over-declared class runs browser checks on
 * a one-line fix. This script makes the class a deterministic function of the
 * changed files: same diff, same class, any model.
 *
 * It does NOT replace the model's judgment where judgment is genuinely needed
 * (is this a redesign?). It gives a floor: the class can be RAISED by the model
 * (declare why), never lowered below what the diff forces.
 *
 * Usage:
 *   node .opencode/scripts/classify.mjs                 # staged + unstaged + untracked
 *   node .opencode/scripts/classify.mjs --base HEAD~1   # diff against a ref
 *   node .opencode/scripts/classify.mjs --files a,b,c   # explicit paths
 *   node .opencode/scripts/classify.mjs --json          # machine-readable
 *
 * Output (stdout):
 *   CLASS: <A|B|C|D|E> — <one-line reason>
 *   GATES: <comma-separated gate ids for that class>
 *   FILES: <n> changed (<n> UI, <n> logic, <n> docs)
 *
 * Exit: 0 = classified · 2 = cannot classify (git failed / no files).
 */
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, resolve, join } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, "..", "..");

const argv = process.argv.slice(2);
const jsonOut = argv.includes("--json");
const baseIdx = argv.indexOf("--base");
const base = baseIdx >= 0 ? argv[baseIdx + 1] : null;
const filesIdx = argv.indexOf("--files");
const explicitFiles = filesIdx >= 0 ? (argv[filesIdx + 1] || "").split(",").map((s) => s.trim()).filter(Boolean) : null;

const die = (msg) => {
  console.error(`classify: ${msg}`);
  process.exit(2);
};

function gitLines(args) {
  try {
    const out = execFileSync("git", args, { cwd: root, encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] });
    return out.split("\n").map((l) => l.trim()).filter(Boolean);
  } catch {
    return [];
  }
}

// --- collect changed files with their status (A/C/D/M/R) --------------------
// status "A" = added (new file) is the deterministic signal for "new screen".
let changed = []; // [{ status, path }]
if (explicitFiles) {
  changed = explicitFiles.map((p) => {
    if (existsSync(join(root, p))) return { status: "M", path: p };
    // does not exist: tracked => deleted, untracked => about to be added
    let tracked = false;
    try {
      execFileSync("git", ["ls-files", "--error-unmatch", p], { cwd: root, stdio: "ignore" });
      tracked = true;
    } catch {
      tracked = false;
    }
    return { status: tracked ? "D" : "A", path: p };
  });
} else {
  if (base) {
    for (const l of gitLines(["diff", "--name-status", base])) {
      const [st, ...rest] = l.split(/\s+/);
      changed.push({ status: st[0], path: rest.join(" ") });
    }
  } else {
    // staged
    for (const l of gitLines(["diff", "--cached", "--name-status"])) {
      const [st, ...rest] = l.split(/\s+/);
      changed.push({ status: st[0], path: rest.join(" ") });
    }
    // unstaged (working tree vs index)
    for (const l of gitLines(["diff", "--name-status"])) {
      const [st, ...rest] = l.split(/\s+/);
      changed.push({ status: st[0], path: rest.join(" ") });
    }
    // untracked
    for (const p of gitLines(["ls-files", "--others", "--exclude-standard"])) {
      changed.push({ status: "A", path: p });
    }
  }
}

// de-dupe by path, keeping the "added" status if any source saw it as new
const byPath = new Map();
for (const c of changed) {
  const prev = byPath.get(c.path);
  if (!prev || (prev.status !== "A" && c.status === "A")) byPath.set(c.path, c);
}
const files = [...byPath.values()];

if (files.length === 0 && !explicitFiles) die("no changed files (nothing staged, unstaged, or untracked)");

// --- buckets ----------------------------------------------------------------
const UI_EXT = new Set([".html", ".css", ".scss", ".sass", ".less", ".jsx", ".tsx", ".vue", ".svelte", ".astro"]);
const LOGIC_EXT = new Set([
  ".js", ".mjs", ".cjs", ".ts", ".mts", ".cts", ".py", ".go", ".rs", ".rb", ".php",
  ".java", ".kt", ".kts", ".swift", ".cs", ".sql", ".graphql", ".gql", ".proto",
]);
const DOC_EXT = new Set([".md", ".mdx", ".txt", ".json", ".jsonc", ".yml", ".yaml", ".toml", ".ini", ".cfg", ".env"]);
const NATIVE_EXT = new Set([".dart"]);

const ext = (p) => {
  const d = p.lastIndexOf(".");
  const slash = p.lastIndexOf("/");
  return d > slash ? p.slice(d).toLowerCase() : "";
};
// shared component / token / layout / theme primitives force D for every screen
const SHARED_RE = /(^|\/)(components|ui|design-system|tokens?|theme|themes|styles?\/tokens|layout|layouts)\//i;

function isNativeProject() {
  if (existsSync(join(root, "pubspec.yaml"))) return true;
  const pkg = join(root, "package.json");
  if (existsSync(pkg)) {
    try {
      const s = readFileSync(pkg, "utf8");
      if (/"react-native"|"expo"/.test(s)) return true;
    } catch {
      /* ignore */
    }
  }
  return false;
}
const native = isNativeProject();

// --- per-file classification (a file can force a class) ---------------------
const CLASS_RANK = { A: 0, B: 1, C: 2, D: 3, E: 4 };
const GATES = {
  A: "G0,G2,G9,G8",
  B: "G0,G1,G2,G3,G7,G9,G8",
  C: "G0,G1,G2,G4,G5-fast,G9,G8",
  D: "G0,G1,G2,G3,G4,G5,G6,G7,G9,G8 (+G3b if server/schema)",
  E: "G0,G1,G2,G3,G6b,G7,G9,G8",
};

const reasons = [];
const notes = [];
let forced = "A";
const bump = (cls, why) => {
  if (CLASS_RANK[cls] > CLASS_RANK[forced]) forced = cls;
  reasons.push({ cls, why });
};

const counts = { ui: 0, logic: 0, docs: 0, native: 0, other: 0 };

for (const { status, path: p } of files) {
  const e = ext(p);
  const added = status === "A";

  if (NATIVE_EXT.has(e)) {
    counts.native++;
    bump("E", `${p} (native .dart)`);
    continue;
  }
  if (UI_EXT.has(e) && native && (e === ".tsx" || e === ".jsx")) {
    counts.native++;
    bump("E", `${p} (native TSX under react-native/expo)`);
    continue;
  }
  if (UI_EXT.has(e)) {
    counts.ui++;
    if (SHARED_RE.test(p)) {
      bump("D", `${p} (shared component/token/layout — affects every screen)`);
    } else if (added) {
      bump("D", `${p} (NEW UI file — new screen/component)`);
    } else {
      bump("C", `${p} (modify existing UI — tweak)`);
    }
    continue;
  }
  if (LOGIC_EXT.has(e)) {
    counts.logic++;
    bump("B", `${p} (logic)`);
    continue;
  }
  if (DOC_EXT.has(e)) {
    counts.docs++;
    continue;
  }
  if (/\.(test|spec)\.(js|ts|jsx|tsx|mjs|py|go|rs)$/.test(p) || /(__tests__|\/tests?\/)/.test(p)) {
    counts.logic++;
    bump("B", `${p} (tests)`);
    continue;
  }
  if (/\.(lock)$/.test(p)) {
    counts.docs++;
    notes.push(`${p}: lockfile change — supply-chain gate G2 audit applies`);
    continue;
  }
  counts.other++;
}

// A schema/migration/server change is class B at least, and if it touches a
// server it also needs G3b — surfaced as a note, not silently a doc change.
for (const { path: p } of files) {
  if (/(^|\/)(migrations?|schema|prisma|alembic|db)\//i.test(p) || /\.sql$/.test(p)) {
    bump("B", `${p} (schema/migration — G3b backend gate applies)`);
  }
  if (/(^|\/)(routes?|api|server|handlers?|controllers?)\//i.test(p) && LOGIC_EXT.has(ext(p))) {
    notes.push(`${p}: server surface — ensure qa-api.config.json exists (G3b)`);
  }
}

const classOut = forced;
const reason = reasons.length ? reasons[reasons.length - 1].why : "only docs/config changed";

if (jsonOut) {
  console.log(
    JSON.stringify(
      {
        class: classOut,
        gates: GATES[classOut],
        files: files.length,
        counts,
        reasons: reasons.map((r) => `${r.cls} — ${r.why}`),
        notes,
      },
      null,
      2
    )
  );
} else {
  console.log(`CLASS: ${classOut} — ${reason}`);
  console.log(`GATES: ${GATES[classOut]}`);
  console.log(
    `FILES: ${files.length} changed (${counts.ui} UI, ${counts.logic} logic, ${counts.docs} docs, ${counts.native} native, ${counts.other} other)`
  );
  if (reasons.length > 1) for (const r of reasons.slice(0, -1)) console.log(`  · ${r.cls} — ${r.why}`);
  for (const n of notes) console.log(`  ! ${n}`);
  if (classOut === "A") console.log("  -> no UI, no logic: skip build/tests/screenshots (Fast-path eligible).");
  if (classOut === "B") console.log("  -> logic only: build+typecheck+lint+test. NO browser, NO screenshots.");
  if (classOut === "C") console.log("  -> UI tweak: qa-gate + ONE screenshot at 1280. No 4-viewport sweep, no perf trace.");
  if (classOut === "D") console.log("  -> new screen/redesign: qa-gate + 4 viewports (320/768/1280/1440) + qa-perf.");
  if (classOut === "E") console.log("  -> native: analyze+test + device/emulator screenshot (G6b). NO browser gates.");
}
process.exit(0);
