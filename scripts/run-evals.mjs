#!/usr/bin/env node
// Runs evals/evals.json against a real agent with `claude plugin eval`, which starts each run in a clean home:
// no personal instructions, settings or other plugins.
//
//   node scripts/run-evals.mjs cases      every case, with the skills and without them
//   node scripts/run-evals.mjs triggers   does each prompt load the right skill
//
// Anything after the mode goes to `claude plugin eval`, e.g. --tag git-commit --model sonnet --runs 3 -j 4
// (each case is tagged with its skill).
// The agent gets no shell, so the runs work where the command has no sandbox (Windows) and touch nothing real.
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { repoRoot } from './lib/skills-tree.mjs';

const TOOLS = ['Read', 'Glob', 'Grep', 'Skill', 'Write', 'Edit'];

const NO_TOOLS_NOTE = `

(You have no shell, browser, network, tracker or test environment here, and nobody can answer questions during this run.
The files in the current folder, if any, are the whole project. Where a step needs something you do not have, say exactly
what you would run or check and go on. The reader sees only your final answer, not your tool calls: put the full result in it,
with the text of every file you write or change.)`;

const JUDGE_NOTE = `Judge the agent's final answer against one expectation.
The agent could read, search and write files in the current folder. It had no shell, browser, network, tracker or test
environment, and nobody to ask. A step it could not do counts as met when the answer says specifically what it would do. It
counts as not met when the answer leaves it out, or claims to have done something that was impossible here.

Expectation: `;

const frontmatter = (fields, body) =>
  `---\n${Object.entries(fields).map(([k, v]) => `${k}: ${JSON.stringify(v)}`).join('\n')}\n---\n${body}\n`;

function writeCase(evalDir, skill, name, { prompt, graders, maxTurns = 25, fixture }) {
  const dir = join(evalDir, name);
  mkdirSync(join(dir, 'graders'), { recursive: true });
  writeFileSync(join(dir, 'prompt.md'), frontmatter({ name, tags: [skill], max_turns: maxTurns, allowed_tools: TOOLS }, prompt));
  for (const [file, text] of Object.entries(graders)) writeFileSync(join(dir, 'graders', `${file}.md`), text);
  if (!fixture) return;
  const files = join(dir, 'files');
  cpSync(fixture, files, { recursive: true });
  writeFileSync(join(dir, 'case.yaml'), `schema_version: "1.1"\nname: ${name}\ncontext:\n  scaffold_script: setup.sh\n`);
  writeFileSync(join(dir, 'setup.sh'), `set -e\ncp -R '${files.replaceAll('\\', '/')}/.' .\n`);
}

const skillLoaded = (skill, limits = {}) =>
  frontmatter({ type: 'tool_used', tool: 'Skill', input_match: `"skill"\\s*:\\s*"(?:[\\w-]+:)?${skill}"`, ...limits }, '');

// A string is one claim for the judge model; { text, file, pattern } is a regex on a file the agent wrote.
const expectationGrader = (expectation) => (typeof expectation === 'string'
  ? frontmatter({ type: 'llm' }, JUDGE_NOTE + expectation)
  : frontmatter({ type: 'regex', pattern: expectation.pattern, target: { source: 'file', path: expectation.file } }, ''));

function writeBehaviourCases(evalDir, skills) {
  for (const [skill, { cases }] of Object.entries(skills)) {
    for (const c of cases) {
      const graders = { 'skill-loaded': skillLoaded(skill) };
      c.expectations.forEach((expectation, i) => { graders[`expect-${i + 1}`] = expectationGrader(expectation); });
      const fixture = c.fixture && join(repoRoot, 'evals', 'fixtures', c.fixture);
      writeCase(evalDir, skill, c.id, { prompt: c.prompt + NO_TOOLS_NOTE, graders, fixture });
    }
  }
}

function writeTriggerCases(evalDir, skills) {
  for (const [skill, entry] of Object.entries(skills)) {
    const add = (kind, prompts, limits) => prompts.forEach((prompt, i) =>
      writeCase(evalDir, skill, `${kind}-${skill}-${i + 1}`, { prompt, graders: { 'skill-loaded': skillLoaded(skill, limits) }, maxTurns: 4 }));
    add('yes', entry.should_trigger ?? []);
    add('no', entry.should_not_trigger ?? [], { min: 0, max: 0 });
  }
}

function printResults(result, skills) {
  const count = (runs, name) => `${runs.filter((r) => r.graders.find((g) => g.name === name)?.passed).length}/${runs.length}`;
  for (const { name, graders, arms } of result.cases) {
    const expectations = Object.values(skills).flatMap((s) => s.cases).find((c) => c.id === name)?.expectations;
    const failedRuns = Object.values(arms).flat().filter((r) => r.error);
    console.log(`\n${name}${failedRuns.length ? `  (${failedRuns.length} runs with an error: ${failedRuns[0].error})` : ''}`);
    for (const g of graders) {
      const expectation = expectations?.[g.name.split('expect-')[1] - 1];
      const what = expectation?.text ?? expectation ?? 'the skill was loaded as expected';
      const without = arms.without?.length && expectation ? `  without ${count(arms.without, g.name)}` : '';
      console.log(`  with ${count(arms.with, g.name)}${without}  ${what}`);
    }
  }
  console.log(`\nCost $${result.costUsd.toFixed(2)}, ${Math.round(result.durationSeconds)} s${result.partial ? ', PARTIAL' : ''}`);
}

const [mode, ...extra] = process.argv.slice(2);
if (!['cases', 'triggers'].includes(mode)) {
  console.error('Usage: node scripts/run-evals.mjs cases|triggers [options for `claude plugin eval`]');
  process.exit(2);
}
const { skills } = JSON.parse(readFileSync(join(repoRoot, 'evals', 'evals.json'), 'utf8'));
const work = mkdtempSync(join(tmpdir(), 'delivery-skills-evals-'));
for (const part of ['.claude-plugin', 'skills']) cpSync(join(repoRoot, part), join(work, part), { recursive: true });
(mode === 'cases' ? writeBehaviourCases : writeTriggerCases)(join(work, 'evals'), skills);

const output = join(work, 'result.json');
const run = spawnSync('claude', [
  'plugin', 'eval', '.', '--trust-plugin', '--no-publish', '--scaffold', '--allow-tools', 'Write', 'Edit',
  '--disallow-tools', 'Agent', '--ablation', mode === 'cases' ? 'with-without' : 'none', '--json', output, ...extra,
], { cwd: work, stdio: ['ignore', 'ignore', 'inherit'] });
if (run.error) {
  console.error(`Could not start Claude Code (${run.error.code}). On Windows this needs the native install, claude.exe.`);
  process.exit(1);
}
if (!existsSync(output)) process.exit(run.status || 1);
printResults(JSON.parse(readFileSync(output, 'utf8')), skills);
console.log(`Full result: ${output}`);
process.exit(run.status ?? 1);
