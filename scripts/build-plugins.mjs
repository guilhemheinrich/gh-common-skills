#!/usr/bin/env node
// Build a Claude Code plugin marketplace from skills/<name>/ directories.
// One plugin per skill, plugin name = skill name.
//
// Usage: node scripts/build-plugins.mjs [--out dist] [--version X.Y.Z]
//        [--versions '{"<skill>":"X.Y.Z"}'] [--root DIR]
// Version precedence: the skill's entry in --versions (the `versions` object printed
// by scripts/next-version.mjs; a built skill missing from it is an error), else
// --version for every skill (local builds), else plugin.config.json `version`.

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const SEMVER = /^\d+\.\d+\.\d+$/;
const EXCLUDED_NAMES = new Set(['__pycache__', '.DS_Store', 'node_modules']);

const json = (value) => `${JSON.stringify(value, null, 2)}\n`;

/** Parse the YAML frontmatter of a SKILL.md: only single-line `key: value` scalars are supported. */
export function parseFrontmatter(text, label = 'SKILL.md') {
  const lines = text.replace(/^﻿/, '').split(/\r?\n/);
  if (lines[0] !== '---') throw new Error(`${label}: missing YAML frontmatter (the file must start with '---')`);
  const end = lines.indexOf('---', 1);
  if (end === -1) throw new Error(`${label}: unterminated YAML frontmatter (no closing '---')`);
  const data = {};
  for (const line of lines.slice(1, end)) {
    if (!line.trim() || line.trimStart().startsWith('#')) continue;
    const m = /^([A-Za-z0-9_-]+):\s*(.*)$/.exec(line);
    if (!m) continue; // continuation or nested content: not needed by this builder
    let value = m[2].trim();
    if (value.length >= 2 && /^(".*"|'.*')$/.test(value)) value = value.slice(1, -1);
    data[m[1]] = value;
  }
  return data;
}

/** True when a path (relative to the skill directory, POSIX separators) must not be shipped. */
function isExcluded(rel, isDir) {
  const parts = rel.split('/');
  const base = parts[parts.length - 1];
  if (EXCLUDED_NAMES.has(base)) return true;
  if (!isDir && base.endsWith('.pyc')) return true;
  // Dev-only tests: a `tests` directory found under a `scripts` directory.
  const i = parts.indexOf('scripts');
  return isDir && base === 'tests' && i !== -1 && i < parts.length - 1;
}

function copyTree(srcDir, destDir, rel = '') {
  fs.mkdirSync(destDir, { recursive: true });
  for (const entry of fs.readdirSync(srcDir, { withFileTypes: true }).sort((a, b) => (a.name < b.name ? -1 : 1))) {
    const childRel = rel ? `${rel}/${entry.name}` : entry.name;
    const src = path.join(srcDir, entry.name);
    const dest = path.join(destDir, entry.name);
    if (entry.isDirectory()) {
      if (isExcluded(childRel, true)) continue;
      copyTree(src, dest, childRel);
    } else if (entry.isFile()) {
      if (isExcluded(childRel, false)) continue;
      fs.copyFileSync(src, dest);
      fs.chmodSync(dest, fs.statSync(src).mode & 0o777);
    }
  }
}

/** Build the marketplace tree. Returns {marketplace, plugins}; throws on invalid skills. */
export function buildPlugins({ root, out, version, versions }) {
  const config = JSON.parse(fs.readFileSync(path.join(root, 'plugin.config.json'), 'utf8'));
  const fallbackVersion = version ?? config.version;
  if (!SEMVER.test(fallbackVersion)) throw new Error(`invalid version '${fallbackVersion}' (expected X.Y.Z)`);
  if (versions !== undefined) {
    for (const [name, v] of Object.entries(versions)) {
      if (typeof v !== 'string' || !SEMVER.test(v)) throw new Error(`invalid version '${v}' for skill '${name}' in --versions (expected X.Y.Z)`);
    }
  }

  const skillsDir = path.join(root, 'skills');
  const dirs = fs.existsSync(skillsDir)
    ? fs.readdirSync(skillsDir, { withFileTypes: true }).filter((e) => e.isDirectory()).map((e) => e.name).sort()
    : [];
  const skills = [];
  const errors = [];
  for (const dir of dirs) {
    const file = path.join(skillsDir, dir, 'SKILL.md');
    if (!fs.existsSync(file)) continue;
    const label = `skills/${dir}/SKILL.md`;
    const fm = parseFrontmatter(fs.readFileSync(file, 'utf8'), label);
    if (!fm.name) errors.push(`${label}: frontmatter 'name' is missing`);
    else if (fm.name !== dir) errors.push(`${label}: frontmatter name '${fm.name}' differs from the directory name '${dir}'`);
    if (!fm.description) errors.push(`${label}: frontmatter 'description' is missing`);
    if (fm.name === dir && fm.description) skills.push({ name: dir, description: fm.description });
  }
  if (errors.length) throw new Error(errors.join('\n'));

  if (versions !== undefined) {
    const missing = skills.filter((s) => !Object.hasOwn(versions, s.name)).map((s) => s.name);
    if (missing.length) throw new Error(`--versions has no version for skill(s): ${missing.join(', ')}`);
  }
  for (const s of skills) s.version = versions !== undefined ? versions[s.name] : fallbackVersion;

  const marketplace = {
    name: config.marketplace.name,
    owner: config.marketplace.owner,
    description: config.marketplace.description,
    plugins: skills.map((s) => ({ name: s.name, source: `./plugins/${s.name}`, description: s.description, version: s.version })),
  };

  if (fs.existsSync(out)) {
    const entries = fs.readdirSync(out);
    if (entries.length && !fs.existsSync(path.join(out, '.claude-plugin/marketplace.json'))) {
      throw new Error(`refusing to clean '${out}': not empty and not a previous build`);
    }
    fs.rmSync(out, { recursive: true });
  }
  fs.mkdirSync(path.join(out, '.claude-plugin'), { recursive: true });
  fs.writeFileSync(path.join(out, '.claude-plugin/marketplace.json'), json(marketplace));
  for (const s of skills) {
    const pluginDir = path.join(out, 'plugins', s.name);
    fs.mkdirSync(path.join(pluginDir, '.claude-plugin'), { recursive: true });
    const manifest = { name: s.name, description: s.description, author: config.marketplace.owner, version: s.version };
    fs.writeFileSync(path.join(pluginDir, '.claude-plugin/plugin.json'), json(manifest));
    copyTree(path.join(skillsDir, s.name), path.join(pluginDir, 'skills', s.name));
  }
  return { marketplace, plugins: skills.map((s) => s.name) };
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const args = process.argv.slice(2);
  const opt = (name, def) => {
    const i = args.indexOf(name);
    return i === -1 ? def : args[i + 1];
  };
  if (args.includes('--help')) {
    console.log(
      'Usage: node scripts/build-plugins.mjs [--out dist] [--version X.Y.Z] [--versions JSON] [--root DIR]\n' +
        '  --version X.Y.Z   one version for every plugin (local builds)\n' +
        '  --versions JSON   per-skill versions, e.g. \'{"my-skill":"1.2.3"}\' (the "versions" object of next-version.mjs);\n' +
        '                    takes precedence over --version; every built skill must be listed',
    );
    process.exit(0);
  }
  const defaultRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
  const root = path.resolve(opt('--root', defaultRoot));
  const version = opt('--version', undefined);
  if (version !== undefined && !SEMVER.test(version)) {
    console.error(`Invalid --version '${version}' (expected: X.Y.Z)`);
    process.exit(2);
  }
  let versions;
  const rawVersions = opt('--versions', undefined);
  if (rawVersions !== undefined) {
    try {
      versions = JSON.parse(rawVersions);
      if (versions === null || typeof versions !== 'object' || Array.isArray(versions)) throw new Error('not an object');
    } catch (e) {
      console.error(`Invalid --versions (expected a JSON object skill -> X.Y.Z): ${e.message}`);
      process.exit(2);
    }
  }
  try {
    const result = buildPlugins({ root, out: path.resolve(opt('--out', 'dist')), version, versions });
    console.log(`Built ${result.plugins.length} plugin(s): ${result.plugins.join(', ')}`);
  } catch (e) {
    console.error(`BUILD FAILED:\n${e.message}`);
    process.exit(1);
  }
}
