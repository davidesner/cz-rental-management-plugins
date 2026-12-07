#!/usr/bin/env node
// plugins/rental-management/ ships two manifests for one plugin: .claude-plugin/plugin.json (Claude)
// and .codex-plugin/plugin.json (ChatGPT / Codex). Each client detects an update by its own
// manifest's version, so bumping one and forgetting the other leaves that client on the old
// skills. The CHANGELOG must have an entry for the version, and the marketplaces must list the
// plugin by its name.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const PLUGIN = 'plugins/rental-management';
const read = (p) => JSON.parse(readFileSync(join(root, p), 'utf8'));

const claude = read(`${PLUGIN}/.claude-plugin/plugin.json`);
const codex = read(`${PLUGIN}/.codex-plugin/plugin.json`);
const marketplaces = [read('.claude-plugin/marketplace.json'), read('.agents/plugins/marketplace.json')];
const changelog = readFileSync(join(root, PLUGIN, 'CHANGELOG.md'), 'utf8');

const problems = [];
if (claude.version !== codex.version) {
  problems.push(`version: .claude-plugin ${claude.version} vs .codex-plugin ${codex.version}`);
}
if (claude.name !== codex.name) problems.push(`name: .claude-plugin ${claude.name} vs .codex-plugin ${codex.name}`);
if (!new RegExp(`^## ${claude.version.replace(/\./g, '\\.')}( |$)`, 'm').test(changelog)) {
  problems.push(`CHANGELOG.md has no "## ${claude.version}" entry`);
}
for (const m of marketplaces) {
  if (!m.plugins?.some((p) => p.name === claude.name)) problems.push(`marketplace ${m.name} does not list ${claude.name}`);
}

if (problems.length) {
  console.error(`check-plugin-version: the plugin manifests disagree.\n  ${problems.join('\n  ')}`);
  process.exit(1);
}
console.log(`check-plugin-version: ok (${claude.name} ${claude.version})`);
