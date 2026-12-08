// Run: node --test scripts/build.test.mjs
import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { buildPlugins, parseFrontmatter } from './build-plugins.mjs';
import { commitBump, nextVersion, versionsForRef } from './next-version.mjs';

const repo = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const cli = path.join(repo, 'scripts/build-plugins.mjs');
const config = JSON.parse(fs.readFileSync(path.join(repo, 'plugin.config.json'), 'utf8'));
const tmp = () => fs.mkdtempSync(path.join(os.tmpdir(), 'skills-build-'));
const readJson = (file) => JSON.parse(fs.readFileSync(file, 'utf8'));

/** Sorted list of relative POSIX paths of every file under dir. */
function listFiles(dir, rel = '') {
  const out = [];
  for (const e of fs.readdirSync(path.join(dir, rel), { withFileTypes: true })) {
    const r = rel ? `${rel}/${e.name}` : e.name;
    if (e.isDirectory()) out.push(...listFiles(dir, r));
    else out.push(r);
  }
  return out.sort();
}

/** Minimal repo root with plugin.config.json and the given skills ({dir: SKILL.md content}). */
function fakeRoot(skills) {
  const root = tmp();
  fs.copyFileSync(path.join(repo, 'plugin.config.json'), path.join(root, 'plugin.config.json'));
  for (const [dir, content] of Object.entries(skills)) {
    fs.mkdirSync(path.join(root, 'skills', dir), { recursive: true });
    fs.writeFileSync(path.join(root, 'skills', dir, 'SKILL.md'), content);
  }
  return root;
}

const realOut = tmp();
const realBuild = buildPlugins({ root: repo, out: realOut, version: '1.2.3' });
const skillRoot = path.join(realOut, 'plugins/purchase-research/skills/purchase-research');

test('real repo: tree shape', () => {
  assert.deepEqual(realBuild.plugins, ['purchase-research']);
  assert.ok(fs.existsSync(path.join(realOut, '.claude-plugin/marketplace.json')));
  assert.ok(fs.existsSync(path.join(realOut, 'plugins/purchase-research/.claude-plugin/plugin.json')));
  assert.ok(fs.existsSync(path.join(skillRoot, 'SKILL.md')));
  assert.ok(fs.existsSync(path.join(skillRoot, 'references/scorecard.md')));
  assert.ok(fs.existsSync(path.join(skillRoot, 'templates/report.md')));
});

test('real repo: marketplace.json and plugin.json content', () => {
  const m = readJson(path.join(realOut, '.claude-plugin/marketplace.json'));
  assert.equal(m.name, 'gh-common-skills');
  assert.deepEqual(m.owner, { name: 'guilhemheinrich' });
  assert.equal(m.description, config.marketplace.description);
  assert.equal(m.plugins.length, 1);
  assert.equal(m.plugins[0].name, 'purchase-research');
  assert.equal(m.plugins[0].source, './plugins/purchase-research');
  assert.ok(m.plugins[0].description.length > 0);
  const p = readJson(path.join(realOut, 'plugins/purchase-research/.claude-plugin/plugin.json'));
  assert.equal(p.name, 'purchase-research');
  assert.equal(p.description, m.plugins[0].description);
  assert.deepEqual(p.author, { name: 'guilhemheinrich' });
  const raw = fs.readFileSync(path.join(realOut, '.claude-plugin/marketplace.json'), 'utf8');
  assert.ok(raw.endsWith('}\n') && !raw.endsWith('\n\n'));
  assert.ok(raw.startsWith('{\n  "'));
});

test('real repo: version propagates to marketplace and plugin manifests', () => {
  const m = readJson(path.join(realOut, '.claude-plugin/marketplace.json'));
  const p = readJson(path.join(realOut, 'plugins/purchase-research/.claude-plugin/plugin.json'));
  assert.equal(m.plugins[0].version, '1.2.3');
  assert.equal(p.version, '1.2.3');
  const out2 = tmp();
  buildPlugins({ root: repo, out: out2 });
  assert.equal(readJson(path.join(out2, '.claude-plugin/marketplace.json')).plugins[0].version, config.version);
});

test('real repo: dev-only files are excluded, runtime files are shipped', () => {
  const files = listFiles(skillRoot);
  assert.ok(!files.some((f) => f.includes('/tests/') || f.startsWith('tests/')), 'no tests directory');
  assert.ok(!files.some((f) => f.includes('fixtures')), 'no fixtures');
  assert.ok(!files.some((f) => f.includes('__pycache__') || f.endsWith('.pyc') || f.endsWith('.DS_Store')));
  assert.ok(!files.some((f) => f.includes('node_modules')));
  for (const f of ['scripts/jsonld_probe/probe.py', 'scripts/jsonld_probe/README.md', 'scripts/jsonld_probe/Dockerfile']) {
    assert.ok(files.includes(f), `${f} must be shipped`);
  }
});

test('build is deterministic', () => {
  const out2 = tmp();
  buildPlugins({ root: repo, out: out2, version: '1.2.3' });
  const a = listFiles(realOut);
  assert.deepEqual(listFiles(out2), a);
  for (const f of a) assert.ok(fs.readFileSync(path.join(realOut, f)).equals(fs.readFileSync(path.join(out2, f))), f);
});

test('excludes caches and nested scripts/**/tests, keeps tests elsewhere', () => {
  const root = fakeRoot({ demo: '---\nname: demo\ndescription: A demo skill\n---\n# Demo\n' });
  const base = path.join(root, 'skills/demo');
  const put = (rel, content = 'x') => {
    fs.mkdirSync(path.dirname(path.join(base, rel)), { recursive: true });
    fs.writeFileSync(path.join(base, rel), content);
  };
  put('scripts/tool/run.py');
  put('scripts/tool/__pycache__/run.cpython-310.pyc');
  put('scripts/tool/stray.pyc');
  put('scripts/tool/tests/test_run.py');
  put('references/tests/keep.md');
  put('.DS_Store');
  put('node_modules/pkg/index.js');
  const out = tmp();
  buildPlugins({ root, out });
  assert.deepEqual(listFiles(path.join(out, 'plugins/demo/skills/demo')), ['SKILL.md', 'references/tests/keep.md', 'scripts/tool/run.py']);
});

test('keeps file modes (POSIX only)', { skip: process.platform === 'win32' }, () => {
  const root = fakeRoot({ demo: '---\nname: demo\ndescription: d\n---\n' });
  const script = path.join(root, 'skills/demo/run.sh');
  fs.writeFileSync(script, '#!/bin/sh\n');
  fs.chmodSync(script, 0o755);
  const out = tmp();
  buildPlugins({ root, out });
  assert.equal(fs.statSync(path.join(out, 'plugins/demo/skills/demo/run.sh')).mode & 0o777, 0o755);
});

test('error: name differs from the directory name', () => {
  const root = fakeRoot({ demo: '---\nname: other\ndescription: d\n---\n' });
  const r = spawnSync('node', [cli, '--root', root, '--out', path.join(tmp(), 'o')], { encoding: 'utf8' });
  assert.equal(r.status, 1);
  assert.match(r.stderr, /name 'other' differs from the directory name 'demo'/);
});

test('error: missing name', () => {
  const root = fakeRoot({ demo: '---\ndescription: d\n---\n' });
  assert.throws(() => buildPlugins({ root, out: path.join(tmp(), 'o') }), /'name' is missing/);
});

test('error: missing description', () => {
  const root = fakeRoot({ demo: '---\nname: demo\n---\n' });
  const r = spawnSync('node', [cli, '--root', root, '--out', path.join(tmp(), 'o')], { encoding: 'utf8' });
  assert.equal(r.status, 1);
  assert.match(r.stderr, /'description' is missing/);
});

test('error: missing frontmatter', () => {
  const root = fakeRoot({ demo: '# no frontmatter\n' });
  assert.throws(() => buildPlugins({ root, out: path.join(tmp(), 'o') }), /missing YAML frontmatter/);
});

test('refuses to clean a non-empty directory that is not a previous build', () => {
  const out = tmp();
  fs.writeFileSync(path.join(out, 'precious.txt'), 'keep me');
  assert.throws(() => buildPlugins({ root: repo, out }), /refusing to clean/);
  assert.ok(fs.existsSync(path.join(out, 'precious.txt')));
  // A previous build is cleaned and rebuilt.
  assert.doesNotThrow(() => buildPlugins({ root: repo, out: realOut, version: '1.2.3' }));
});

test('CLI builds with --root, --out and --version', () => {
  const out = path.join(tmp(), 'o');
  execFileSync('node', [cli, '--root', repo, '--out', out, '--version', '4.5.6'], { encoding: 'utf8' });
  assert.equal(readJson(path.join(out, '.claude-plugin/marketplace.json')).plugins[0].version, '4.5.6');
  const bad = spawnSync('node', [cli, '--out', out, '--version', 'nope'], { encoding: 'utf8' });
  assert.equal(bad.status, 2);
});

test('parseFrontmatter: scalars, quotes, CRLF', () => {
  assert.deepEqual(parseFrontmatter('---\r\nname: a\r\ndescription: "Say: hi"\r\n---\r\nbody'), { name: 'a', description: 'Say: hi' });
});

test('commitBump', () => {
  assert.equal(commitBump('feat: add x'), 'minor');
  assert.equal(commitBump('feat(scope): add x'), 'minor');
  assert.equal(commitBump('fix: y'), 'patch');
  assert.equal(commitBump('perf: y'), 'patch');
  assert.equal(commitBump('revert: y'), 'patch');
  assert.equal(commitBump('docs: y'), 'none');
  assert.equal(commitBump('chore(dist): y'), 'none');
  assert.equal(commitBump('feat!: y'), 'major');
  assert.equal(commitBump('fix(api)!: y'), 'major');
  assert.equal(commitBump('fix: y\n\nBREAKING CHANGE: z'), 'major');
  assert.equal(commitBump('random message'), 'none');
});

test('nextVersion', () => {
  assert.equal(nextVersion('0.1.0', []), '0.1.1');
  assert.equal(nextVersion('0.1.0', ['docs: a']), '0.1.1');
  assert.equal(nextVersion('0.1.0', ['fix: a']), '0.1.1');
  assert.equal(nextVersion('0.1.4', ['fix: a', 'feat: b']), '0.2.0');
  assert.equal(nextVersion('1.2.3', ['feat: b', 'fix!: c']), '2.0.0');
  assert.throws(() => nextVersion('1.2', []), /invalid base version/);
});

test('--versions: per-skill versions in marketplace.json and plugin.json', () => {
  const root = fakeRoot({
    a: '---\nname: a\ndescription: Skill a\n---\n',
    b: '---\nname: b\ndescription: Skill b\n---\n',
  });
  const out = tmp();
  buildPlugins({ root, out, version: '9.9.9', versions: { a: '1.2.3', b: '0.4.0' } });
  const m = readJson(path.join(out, '.claude-plugin/marketplace.json'));
  assert.deepEqual(m.plugins.map((p) => [p.name, p.version]), [['a', '1.2.3'], ['b', '0.4.0']]);
  assert.equal(readJson(path.join(out, 'plugins/a/.claude-plugin/plugin.json')).version, '1.2.3');
  assert.equal(readJson(path.join(out, 'plugins/b/.claude-plugin/plugin.json')).version, '0.4.0');
  // Without --versions, --version applies to every skill.
  const out2 = tmp();
  buildPlugins({ root, out: out2, version: '7.7.7' });
  assert.deepEqual(readJson(path.join(out2, '.claude-plugin/marketplace.json')).plugins.map((p) => p.version), ['7.7.7', '7.7.7']);
});

test('--versions: error when a built skill is missing from the map or a version is invalid', () => {
  const root = fakeRoot({
    a: '---\nname: a\ndescription: Skill a\n---\n',
    b: '---\nname: b\ndescription: Skill b\n---\n',
  });
  assert.throws(() => buildPlugins({ root, out: path.join(tmp(), 'o'), versions: { a: '1.0.0' } }), /no version for skill\(s\): b/);
  assert.throws(() => buildPlugins({ root, out: path.join(tmp(), 'o'), versions: { a: '1.0.0', b: 'x' } }), /invalid version 'x' for skill 'b'/);
  const r = spawnSync('node', [cli, '--root', root, '--out', path.join(tmp(), 'o'), '--versions', JSON.stringify({ a: '1.0.0' })], { encoding: 'utf8' });
  assert.equal(r.status, 1);
  assert.match(r.stderr, /no version for skill\(s\): b/);
  const bad = spawnSync('node', [cli, '--root', root, '--out', path.join(tmp(), 'o'), '--versions', '{oops'], { encoding: 'utf8' });
  assert.equal(bad.status, 2);
  const ok = path.join(tmp(), 'o');
  execFileSync('node', [cli, '--root', root, '--out', ok, '--versions', JSON.stringify({ a: '1.0.0', b: '2.0.0' })], { encoding: 'utf8' });
  assert.equal(readJson(path.join(ok, 'plugins/b/.claude-plugin/plugin.json')).version, '2.0.0');
});

// ---- per-skill versioning on a throwaway git repository ----

const SEED = '0.1.0';
const git = (cwd, ...args) => execFileSync('git', ['-c', 'commit.gpgsign=false', '-c', 'tag.gpgsign=false', ...args], { cwd, encoding: 'utf8' });

/** Write files ({relative path: content}) and commit them with the given message. */
function commit(cwd, message, files) {
  for (const [rel, content] of Object.entries(files)) {
    const file = path.join(cwd, ...rel.split('/'));
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(file, content);
  }
  git(cwd, 'add', '-A');
  git(cwd, 'commit', '-m', message);
}

/** Git repository with skills a and b, plugin.config.json and one initial commit. */
function gitFixture() {
  const cwd = tmp();
  git(cwd, 'init', '-q');
  git(cwd, 'config', 'user.name', 'Test');
  git(cwd, 'config', 'user.email', 'test@example.com');
  commit(cwd, 'chore: init', {
    'plugin.config.json': JSON.stringify({ version: SEED }),
    'README.md': 'readme\n',
    'skills/a/SKILL.md': '---\nname: a\ndescription: Skill a\n---\n',
    'skills/b/SKILL.md': '---\nname: b\ndescription: Skill b\n---\n',
  });
  return cwd;
}

const tag = (cwd, name) => git(cwd, 'tag', '-a', name, '-m', name);
const plan = (cwd, ref = 'HEAD') => versionsForRef({ cwd, ref, seed: SEED });
const released = (p) => p.release.map((r) => r.skill);

test('versions: first release is the seed patch bump for every skill', () => {
  const cwd = gitFixture();
  const p = plan(cwd);
  assert.deepEqual(p.versions, { a: '0.1.1', b: '0.1.1' });
  assert.deepEqual(p.release, [
    { skill: 'a', version: '0.1.1', tag: 'a-v0.1.1' },
    { skill: 'b', version: '0.1.1', tag: 'b-v0.1.1' },
  ]);
});

function tagged() {
  const cwd = gitFixture();
  tag(cwd, 'a-v0.1.1');
  tag(cwd, 'b-v0.1.1');
  return cwd;
}

test('versions: tags on HEAD are reused without release', () => {
  const cwd = tagged();
  const p = plan(cwd);
  assert.deepEqual(p.versions, { a: '0.1.1', b: '0.1.1' });
  assert.deepEqual(p.release, []);
});

test('versions: a fix touching only skill a bumps a and leaves b unchanged', () => {
  const cwd = tagged();
  commit(cwd, 'fix(a): x', { 'skills/a/SKILL.md': '---\nname: a\ndescription: Skill a v2\n---\n' });
  const p = plan(cwd);
  assert.deepEqual(p.versions, { a: '0.1.2', b: '0.1.1' });
  assert.deepEqual(p.release, [{ skill: 'a', version: '0.1.2', tag: 'a-v0.1.2' }]);
});

test('versions: a feat touching only skill b bumps b minor, a unchanged', () => {
  const cwd = tagged();
  commit(cwd, 'feat(b): y', { 'skills/b/new.md': 'new\n' });
  const p = plan(cwd);
  assert.deepEqual(p.versions, { a: '0.1.1', b: '0.2.0' });
  assert.deepEqual(released(p), ['b']);
});

test('versions: a commit touching both skills bumps each by its own type', () => {
  const cwd = tagged();
  commit(cwd, 'feat: both', { 'skills/a/x.md': 'x\n', 'skills/b/x.md': 'x\n' });
  commit(cwd, 'fix(a): only a', { 'skills/a/y.md': 'y\n' });
  const p = plan(cwd);
  assert.deepEqual(p.versions, { a: '0.2.0', b: '0.2.0' });
  assert.deepEqual(released(p), ['a', 'b']);
});

test('versions: changes outside skills/ bump nothing', () => {
  const cwd = tagged();
  commit(cwd, 'feat: readme', { 'README.md': 'changed\n' });
  commit(cwd, 'fix!: scripts', { 'scripts/build.mjs': 'x\n', 'plugin.config.json': JSON.stringify({ version: SEED, extra: true }) });
  const p = plan(cwd);
  assert.deepEqual(p.versions, { a: '0.1.1', b: '0.1.1' });
  assert.deepEqual(p.release, []);
});

test('versions: a breaking feat! bumps major', () => {
  const cwd = tagged();
  commit(cwd, 'feat(a)!: drop old format', { 'skills/a/z.md': 'z\n' });
  const p = plan(cwd);
  assert.deepEqual(p.versions, { a: '1.0.0', b: '0.1.1' });
  assert.deepEqual(released(p), ['a']);
});

test('versions: a docs commit touching a skill still gives a patch', () => {
  const cwd = tagged();
  commit(cwd, 'docs(b): wording', { 'skills/b/SKILL.md': '---\nname: b\ndescription: Skill b docs\n---\n' });
  const p = plan(cwd);
  assert.deepEqual(p.versions, { a: '0.1.1', b: '0.1.2' });
  assert.deepEqual(released(p), ['b']);
});

test('versions: the latest tag wins and an older ref still resolves', () => {
  const cwd = tagged();
  commit(cwd, 'fix(a): one', { 'skills/a/1.md': '1\n' });
  tag(cwd, 'a-v0.1.2');
  commit(cwd, 'fix(a): two', { 'skills/a/2.md': '2\n' });
  assert.deepEqual(plan(cwd).versions, { a: '0.1.3', b: '0.1.1' });
  assert.deepEqual(plan(cwd, 'HEAD~1').versions, { a: '0.1.2', b: '0.1.1' });
  assert.deepEqual(plan(cwd, 'HEAD~1').release, []);
});

test('versions: next-version CLI prints the plan of this repository as one JSON object', () => {
  const out = execFileSync('node', [path.join(repo, 'scripts/next-version.mjs')], { cwd: repo, encoding: 'utf8' });
  const real = JSON.parse(out);
  assert.ok(real.versions && typeof real.versions['purchase-research'] === 'string');
  assert.ok(Array.isArray(real.release));
});
