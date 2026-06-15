#!/usr/bin/env node

const fs = require("fs");
const os = require("os");
const path = require("path");

const packageRoot = path.resolve(__dirname, "..");
const defaultSource = path.join(packageRoot, "skills");
const packageJson = JSON.parse(
  fs.readFileSync(path.join(packageRoot, "package.json"), "utf8")
);

const VALID_AGENTS = new Set(["all", "claude", "codex", "copilot", "cursor", "agents"]);
const VALID_SCOPES = new Set(["project", "user"]);

function usage() {
  return `cad-dev-skills ${packageJson.version}

Usage:
  cad-dev-skills install [options]
  cad-dev-skills list [options]

Options:
  --agent <name>    all, claude, codex, copilot, cursor, agents, or comma-separated list
                    Default: all
  --scope <scope>   project or user. Default: project
  --target <path>   Project root or home-like root to install under
  --source <path>   Source skills directory. Default: bundled skills/
  --force           Replace existing skill directories
  --dry-run         Print what would change without writing files
  -h, --help        Show help
  -v, --version     Show version

Examples:
  cad-dev-skills install --agent all --scope user
  cad-dev-skills install --agent claude --scope project
  cad-dev-skills install --agent cursor,copilot,codex --scope project --force
`;
}

function fail(message) {
  console.error(`Error: ${message}`);
  process.exitCode = 1;
}

function parseArgs(argv) {
  const opts = {
    command: null,
    agent: "all",
    scope: "project",
    target: null,
    source: defaultSource,
    force: false,
    dryRun: false,
    help: false,
    version: false
  };

  const positionals = [];

  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];

    if (arg === "-h" || arg === "--help") {
      opts.help = true;
      continue;
    }
    if (arg === "-v" || arg === "--version") {
      opts.version = true;
      continue;
    }
    if (arg === "--force") {
      opts.force = true;
      continue;
    }
    if (arg === "--dry-run") {
      opts.dryRun = true;
      continue;
    }

    if (arg.startsWith("--")) {
      const eq = arg.indexOf("=");
      const key = eq === -1 ? arg.slice(2) : arg.slice(2, eq);
      let value = eq === -1 ? null : arg.slice(eq + 1);

      if (["agent", "agents", "scope", "target", "source"].includes(key)) {
        if (value === null) {
          i += 1;
          value = argv[i];
        }
        if (!value) {
          throw new Error(`--${key} requires a value`);
        }
      }

      switch (key) {
        case "agent":
        case "agents":
          opts.agent = value;
          break;
        case "scope":
          opts.scope = value;
          break;
        case "target":
          opts.target = value;
          break;
        case "source":
          opts.source = value;
          break;
        default:
          throw new Error(`unknown option --${key}`);
      }
      continue;
    }

    positionals.push(arg);
  }

  opts.command = positionals[0] || "help";
  return opts;
}

function expandAgents(agentValue) {
  const requested = agentValue
    .split(",")
    .map((agent) => agent.trim().toLowerCase())
    .filter(Boolean);

  if (requested.length === 0) {
    throw new Error("--agent must name at least one agent");
  }

  for (const agent of requested) {
    if (!VALID_AGENTS.has(agent)) {
      throw new Error(
        `unknown agent "${agent}". Use all, claude, codex, copilot, cursor, or agents`
      );
    }
  }

  if (requested.includes("all")) {
    return ["claude", "codex", "copilot", "cursor", "agents"];
  }

  return [...new Set(requested)];
}

function resolveTargets(opts) {
  if (!VALID_SCOPES.has(opts.scope)) {
    throw new Error('scope must be "project" or "user"');
  }

  const source = path.resolve(opts.source);
  const root = path.resolve(opts.target || (opts.scope === "user" ? os.homedir() : process.cwd()));
  const agents = expandAgents(opts.agent);
  const targets = [];

  for (const agent of agents) {
    let dest;

    if (opts.scope === "project") {
      const projectDirs = {
        claude: [".claude", "skills"],
        codex: [".agents", "skills"],
        copilot: [".github", "skills"],
        cursor: [".cursor", "skills"],
        agents: [".agents", "skills"]
      };
      dest = path.join(root, ...projectDirs[agent]);
    } else if (agent === "codex" && !opts.target && process.env.CODEX_HOME) {
      dest = path.join(path.resolve(process.env.CODEX_HOME), "skills");
    } else {
      const userDirs = {
        claude: [".claude", "skills"],
        codex: [".codex", "skills"],
        copilot: [".copilot", "skills"],
        cursor: [".cursor", "skills"],
        agents: [".agents", "skills"]
      };
      dest = path.join(root, ...userDirs[agent]);
    }

    targets.push({ agent, dest });
  }

  const seen = new Set();
  return targets.filter((target) => {
    const key = normalize(target.dest);
    if (seen.has(key)) {
      return false;
    }
    seen.add(key);
    return true;
  }).map((target) => ({ ...target, source }));
}

function normalize(filePath) {
  const resolved = path.resolve(filePath);
  return process.platform === "win32" ? resolved.toLowerCase() : resolved;
}

function samePath(a, b) {
  try {
    return normalize(fs.realpathSync.native(a)) === normalize(fs.realpathSync.native(b));
  } catch {
    return normalize(a) === normalize(b);
  }
}

function listSkills(sourceDir) {
  if (!fs.existsSync(sourceDir)) {
    throw new Error(`skills source not found: ${sourceDir}`);
  }

  return fs.readdirSync(sourceDir, { withFileTypes: true })
    .filter((entry) => entry.isDirectory())
    .map((entry) => entry.name)
    .filter((name) => fs.existsSync(path.join(sourceDir, name, "SKILL.md")))
    .sort();
}

function copyDir(src, dest) {
  fs.mkdirSync(dest, { recursive: true });
  for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
    const from = path.join(src, entry.name);
    const to = path.join(dest, entry.name);

    if (entry.isDirectory()) {
      copyDir(from, to);
    } else if (entry.isSymbolicLink()) {
      const linkTarget = fs.readlinkSync(from);
      try {
        fs.symlinkSync(linkTarget, to);
      } catch (error) {
        if (error.code !== "EEXIST") {
          throw error;
        }
      }
    } else if (entry.isFile()) {
      fs.copyFileSync(from, to);
    }
  }
}

function installToTarget(target, opts) {
  const sourceSkills = listSkills(target.source);
  const sourceLabel = path.relative(process.cwd(), target.source) || target.source;
  const destLabel = path.relative(process.cwd(), target.dest) || target.dest;

  console.log(`\n${target.agent}: ${sourceLabel} -> ${destLabel}`);

  if (samePath(target.source, target.dest)) {
    console.log("  skip: source and destination are the same directory");
    return { installed: 0, skipped: sourceSkills.length };
  }

  let installed = 0;
  let skipped = 0;

  if (!opts.dryRun) {
    fs.mkdirSync(target.dest, { recursive: true });
  }

  for (const skill of sourceSkills) {
    const from = path.join(target.source, skill);
    const to = path.join(target.dest, skill);

    if (samePath(from, to)) {
      console.log(`  skip ${skill}: source and destination are the same`);
      skipped += 1;
      continue;
    }

    if (fs.existsSync(to) && !opts.force) {
      console.log(`  skip ${skill}: already exists (use --force to replace)`);
      skipped += 1;
      continue;
    }

    if (opts.dryRun) {
      console.log(`  would install ${skill}`);
      installed += 1;
      continue;
    }

    if (fs.existsSync(to) && opts.force) {
      fs.rmSync(to, { recursive: true, force: true });
    }
    copyDir(from, to);
    console.log(`  installed ${skill}`);
    installed += 1;
  }

  return { installed, skipped };
}

function runInstall(opts) {
  const targets = resolveTargets(opts);
  let installed = 0;
  let skipped = 0;

  for (const target of targets) {
    const result = installToTarget(target, opts);
    installed += result.installed;
    skipped += result.skipped;
  }

  const mode = opts.dryRun ? "Dry run complete" : "Install complete";
  console.log(`\n${mode}: ${installed} installed, ${skipped} skipped.`);
}

function runList(opts) {
  const source = path.resolve(opts.source);
  for (const skill of listSkills(source)) {
    console.log(skill);
  }
}

function main() {
  let opts;

  try {
    opts = parseArgs(process.argv.slice(2));
  } catch (error) {
    fail(error.message);
    console.error(usage());
    return;
  }

  if (opts.version) {
    console.log(packageJson.version);
    return;
  }

  if (opts.help || opts.command === "help") {
    console.log(usage());
    return;
  }

  try {
    if (opts.command === "install") {
      runInstall(opts);
    } else if (opts.command === "list") {
      runList(opts);
    } else {
      fail(`unknown command "${opts.command}"`);
      console.error(usage());
    }
  } catch (error) {
    fail(error.message);
  }
}

main();
