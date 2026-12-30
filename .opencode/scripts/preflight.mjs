#!/usr/bin/env node
/**
 * preflight.mjs - one command the agent MUST run at Phase 1, printing the
 * tokens the handoff is checked for. It makes "did you actually look at the
 * codebase?" and "which verify mode is set?" observable facts, not prose the
 * model may skip.
 *
 * Why this exists: models skip graphify and skip reading verify mode when the
 * instruction is prose, and two models skip differently. A required token that
 * the handoff can be checked against turns a soft instruction into a gap that
 * shows up. This script cannot force the agent to use the graph - nothing can -
 * but it makes the omission visible and machine-checkable.
 *
 * It does four things:
 *   1. Report whether a codebase graph exists (and build it once if --build).
 *   2. Report the persisted verify mode (.opencode/verify-mode).
 *   3. Report tool readiness (node, git, graphify, chrome) as TOOLS:.
 *   4. Print GRAPH:, VERIFY-MODE: and TOOLS: tokens for the handoff.
 *
 * Usage:
 *   node .opencode/scripts/preflight.mjs            # report only
 *   node .opencode/scripts/preflight.mjs --build    # build the graph first if absent
 *   node .opencode/scripts/preflight.mjs --update   # refresh an existing graph
 *   node .opencode/scripts/preflight.mjs --json
 *
 * Exit: 0 = reported  -  2 = graphify missing  -  3 = build/update blocked or failed.
 */
import { existsSync, readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, resolve, join } from "node:path";
import { execFileSync } from "node:child_process";
import { graphifyIgnoreIssue } from "./graphify-ignore.mjs";
import { DEFAULT_VERIFY_MODE, readVerifyMode } from "./verify-mode.mjs";

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, "..", "..");
const argv = process.argv.slice(2);
const jsonOut = argv.includes("--json");
const doBuild = argv.includes("--build");
const doUpdate = argv.includes("--update");
const ignoreIssue = graphifyIgnoreIssue(root);
let graphIssue = ignoreIssue;
let exitCode = 0;

// --- 1. graph state ---------------------------------------------------------
const graphJson = join(root, "graphify-out", "graph.json");
let graphExists = existsSync(graphJson);
let graphNodes = null;
let graphBuilt = false;

function hasGraphify() {
  return hasCommand("graphify");
}

function hasCommand(name) {
  try {
    execFileSync(process.platform === "win32" ? "where" : "which", [name], { stdio: "ignore" });
    return true;
  } catch {
    return false;
  }
}

function hasChrome() {
  const candidates = [
    process.env.CHROME_PATH,
    process.env.LOCALAPPDATA && join(process.env.LOCALAPPDATA, "Google/Chrome/Application/chrome.exe"),
    process.env.PROGRAMFILES && join(process.env.PROGRAMFILES, "Google/Chrome/Application/chrome.exe"),
    process.env["PROGRAMFILES(X86)"] && join(process.env["PROGRAMFILES(X86)"], "Google/Chrome/Application/chrome.exe"),
    "/usr/bin/google-chrome",
    "/usr/bin/google-chrome-stable",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  ].filter(Boolean);
  if (candidates.some((candidate) => existsSync(candidate))) return true;
  return ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser"].some(hasCommand);
}

if (ignoreIssue && (doBuild || doUpdate)) {
  exitCode = 3;
} else if (doUpdate || (!graphExists && doBuild)) {
  if (doUpdate && !graphExists) {
    graphIssue = "no existing graph; use --build";
    exitCode = 3;
  } else if (!hasGraphify()) {
    graphIssue = "graphify is not on PATH";
    exitCode = 2;
  } else {
    const hadGraph = graphExists;
    try {
      execFileSync("graphify", ["update", "."], { cwd: root, stdio: "ignore" });
      graphExists = existsSync(graphJson);
      graphBuilt = !hadGraph && graphExists;
      if (!graphExists) {
        graphIssue = "graphify did not create graphify-out/graph.json";
        exitCode = 3;
      }
    } catch {
      graphExists = existsSync(graphJson);
      graphIssue = "graphify update failed";
      exitCode = 3;
    }
  }
}

if (graphExists && !graphIssue) {
  try {
    const g = JSON.parse(readFileSync(graphJson, "utf8"));
    // graphify's shape varies; take a common count if present.
    graphNodes =
      (Array.isArray(g.nodes) && g.nodes.length) ||
      (Array.isArray(g.entities) && g.entities.length) ||
      (g.stats && (g.stats.nodes || g.stats.entityCount)) ||
      null;
  } catch {
    graphIssue = "graphify-out/graph.json is unreadable or invalid";
    graphBuilt = false;
    if (doBuild || doUpdate) exitCode = 3;
  }
}

const graphToken = graphIssue
  ? `GRAPH: ${graphExists ? "not usable" : "absent"} - ${graphIssue}`
  : graphExists
    ? `GRAPH: ${graphNodes != null ? graphNodes + " nodes" : "present"}`
    : "GRAPH: absent";

// --- 2. verify mode ---------------------------------------------------------
const verifyFile = join(root, ".opencode", "verify-mode");
const verifyMode = readVerifyMode(root);
if (!existsSync(verifyFile)) {
  try {
    mkdirSync(join(root, ".opencode"), { recursive: true });
    writeFileSync(verifyFile, `${DEFAULT_VERIFY_MODE}\n`, { flag: "wx" });
  } catch {
    /* best-effort: reporting works without the file */
  }
}
const verifyToken = `VERIFY-MODE: ${verifyMode}`;

// --- 3. tool readiness ------------------------------------------------------
const tools = { node: process.version, git: hasCommand("git"), graphify: hasGraphify(), chrome: hasChrome() };
const toolToken = `TOOLS: node ${tools.node}, git ${tools.git ? "ok" : "missing"}, graphify ${tools.graphify ? "ready" : "missing"}, chrome ${tools.chrome ? "ready" : "missing"}`;

// --- output -----------------------------------------------------------------
if (jsonOut) {
  console.log(JSON.stringify({ graph: { exists: graphExists, nodes: graphNodes, built: graphBuilt, issue: graphIssue, token: graphToken }, verifyMode, verifyToken, tools, toolToken }, null, 2));
} else {
  console.log(graphToken);
  console.log(verifyToken);
  console.log(toolToken);
  if (ignoreIssue) {
    console.log("  ! review the root .graphifyignore per DEVELOPMENT.md before building or updating.");
  } else if (!graphExists && !graphIssue) {
    console.log("  ! no graphify-out/graph.json - use preflight --build after the Phase 1 review.");
  }
  if (graphBuilt) console.log("  + graph built this run.");
  if (!tools.chrome) console.log("  ! chrome missing - web render evidence (qa-gate/qa-perf) cannot be produced; report it as unverified.");
  console.log("  -> Verification policy: DEVELOPMENT.md, Phase 4. /ship always selects full.");
}
process.exitCode = exitCode;
