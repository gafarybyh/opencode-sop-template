#!/usr/bin/env node
/**
 * preflight.mjs — one command the agent MUST run at Phase 1, printing the
 * tokens the handoff is checked for. It makes "did you actually look at the
 * codebase?" and "which verify mode is set?" observable facts, not prose the
 * model may skip.
 *
 * Why this exists: models skip graphify and skip reading verify mode when the
 * instruction is prose, and two models skip differently. A required token that
 * the handoff can be checked against turns a soft instruction into a gap that
 * shows up. This script cannot force the agent to use the graph — nothing can —
 * but it makes the omission visible and machine-checkable.
 *
 * It does three things:
 *   1. Report whether a codebase graph exists (and build it once if --build).
 *   2. Report the persisted verify mode (.opencode/verify-mode).
 *   3. Print GRAPH: and VERIFY-MODE: tokens to paste into the handoff.
 *
 * Usage:
 *   node .opencode/scripts/preflight.mjs            # report only
 *   node .opencode/scripts/preflight.mjs --build    # build the graph first if absent
 *   node .opencode/scripts/preflight.mjs --json
 *
 * Exit: 0 = reported · 2 = graphify requested but not installed (build requested).
 */
import { existsSync, readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, resolve, join } from "node:path";
import { execFileSync } from "node:child_process";

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, "..", "..");
const argv = process.argv.slice(2);
const jsonOut = argv.includes("--json");
const doBuild = argv.includes("--build");

// --- 1. graph state ---------------------------------------------------------
const graphJson = join(root, "graphify-out", "graph.json");
let graphExists = existsSync(graphJson);
let graphNodes = null;
let graphBuilt = false;

function hasGraphify() {
  try {
    execFileSync(process.platform === "win32" ? "where" : "which", ["graphify"], { stdio: "ignore" });
    return true;
  } catch {
    return false;
  }
}

if (!graphExists && doBuild) {
  if (!hasGraphify()) {
    console.error("preflight: --build requested but `graphify` is not on PATH.");
    console.error("           install it, or run without --build and let Phase 1 continue graph-less.");
    process.exit(2);
  }
  try {
    execFileSync("graphify", ["update", "."], { cwd: root, stdio: "ignore" });
    graphExists = existsSync(graphJson);
    graphBuilt = graphExists;
  } catch {
    graphExists = existsSync(graphJson);
  }
}

if (graphExists) {
  try {
    const g = JSON.parse(readFileSync(graphJson, "utf8"));
    // graphify's shape varies; take a common count if present.
    graphNodes =
      (Array.isArray(g.nodes) && g.nodes.length) ||
      (Array.isArray(g.entities) && g.entities.length) ||
      (g.stats && (g.stats.nodes || g.stats.entityCount)) ||
      null;
  } catch {
    graphNodes = null;
  }
}

const graphToken = graphExists ? `GRAPH: ${graphNodes != null ? graphNodes + " nodes" : "present"}` : "GRAPH: absent";

// --- 2. verify mode ---------------------------------------------------------
const verifyFile = join(root, ".opencode", "verify-mode");
let verifyMode = "ask";
if (existsSync(verifyFile)) {
  const v = readFileSync(verifyFile, "utf8").trim().toLowerCase();
  if (["auto", "ask", "off"].includes(v)) verifyMode = v;
} else {
  try {
    mkdirSync(join(root, ".opencode"), { recursive: true });
    writeFileSync(verifyFile, "ask\n");
  } catch {
    /* best-effort: reporting works without the file */
  }
}
const verifyToken = `VERIFY-MODE: ${verifyMode}`;

// --- output -----------------------------------------------------------------
if (jsonOut) {
  console.log(JSON.stringify({ graph: { exists: graphExists, nodes: graphNodes, built: graphBuilt, token: graphToken }, verifyMode, verifyToken }, null, 2));
} else {
  console.log(graphToken);
  console.log(verifyToken);
  if (!graphExists) {
    console.log("  ! no graphify-out/graph.json — run `graphify update .` (Phase 1) or preflight --build.");
    console.log("  ! paste the GRAPH: token into the handoff so the skip is visible, not silent.");
  }
  if (graphBuilt) console.log("  + graph built this run.");
  console.log(`  -> Phase 1 exit: paste these two tokens. If verify mode is 'ask', the`);
  console.log(`     Phase 4 checkpoint asks once; 'auto' runs full verify; 'off' is a user waiver.`);
}
process.exit(0);
