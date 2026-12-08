#!/usr/bin/env node
// Compute the next semantic version of every published plugin (one per skill)
// from per-skill git tags and Conventional Commits. Claude Code only offers an
// update when a plugin's `version` string changes, so only the skills whose
// content changed get a new version.
//
// Usage: node scripts/next-version.mjs [--ref HEAD]
// Prints one compact JSON object on stdout:
//   {"versions": {"<skill>": "x.y.z"}, "release": [{"skill", "version", "tag"}]}
// `versions` holds the version every skill must carry; `release` lists only the
// skills that need a new tag `<skill>-v<version>` (created by the CI workflow
// after a successful publish, never by this script). The seed version comes from
// plugin.config.json and is used for a skill's first release (patch bump).
//
// Limit: only commits touching skills/<skill>/ count for that skill. Changes
// outside skills/ (this script, the build script, the workflow, README,
// plugin.config.json) bump no skill, even when they change the build output.

import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const SEMVER = /^\d+\.\d+\.\d+$/;
const ORDER = { none: 0, patch: 1, minor: 2, major: 3 };

/** Bump level implied by one commit message (subject + body). */
export function commitBump(message) {
  const [subject = ''] = message.split('\n');
  if (/^BREAKING[ -]CHANGE:/m.test(message) || /^\w+(\([^)]*\))?!:/.test(subject)) return 'major';
  const type = subject.match(/^(\w+)(\([^)]*\))?:/)?.[1];
  if (type === 'feat') return 'minor';
  if (type === 'fix' || type === 'perf' || type === 'revert') return 'patch';
  return 'none';
}

/**
 * Next version after `base` for the given commit messages.
 * A release always changes the shipped content, so it never stays below a patch bump.
 */
export function nextVersion(base, messages) {
  if (!SEMVER.test(base)) throw new Error(`invalid base version '${base}'`);
  let level = 'patch';
  for (const m of messages) if (ORDER[commitBump(m)] > ORDER[level]) level = commitBump(m);
  const [maj, min, pat] = base.split('.').map(Number);
  if (level === 'major') return `${maj + 1}.0.0`;
  if (level === 'minor') return `${maj}.${min + 1}.0`;
  return `${maj}.${min}.${pat + 1}`;
}

const git = (cwd, ...args) => execFileSync('git', args, { cwd, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }).trim();

function cmp(a, b) {
  const [x, y] = [a, b].map((v) => v.split('.').map(Number));
  for (let i = 0; i < 3; i++) if (x[i] !== y[i]) return x[i] - y[i];
  return 0;
}

/** Versions (highest first) of the tags `<skill>-v<semver>` among the given tag names. */
function tagVersions(skill, tags) {
  const prefix = `${skill}-v`;
  return tags
    .filter((t) => t.startsWith(prefix) && SEMVER.test(t.slice(prefix.length)))
    .map((t) => t.slice(prefix.length))
    .sort((a, b) => cmp(b, a));
}

const lines = (text) => text.split('\n').map((s) => s.trim()).filter(Boolean);

/** Latest tagged version of `skill` reachable from `ref`, or null. */
function latestTagVersion(cwd, skill, ref) {
  const match = `${skill}-v[0-9]*`;
  try {
    const tag = git(cwd, 'describe', '--tags', '--abbrev=0', '--match', match, ref);
    const [v] = tagVersions(skill, [tag]);
    if (v) return v;
  } catch {
    // No tag reachable: fall through to the explicit listing below.
  }
  // describe may have returned a tag failing the semver check: pick the highest valid one.
  const [v] = tagVersions(skill, lines(git(cwd, 'tag', '--merged', ref, '--list', match)));
  return v ?? null;
}

/** Skill directory names under skills/ that contain a SKILL.md. */
export function listSkills(root) {
  const dir = path.join(root, 'skills');
  if (!fs.existsSync(dir)) return [];
  return fs
    .readdirSync(dir, { withFileTypes: true })
    .filter((e) => e.isDirectory() && fs.existsSync(path.join(dir, e.name, 'SKILL.md')))
    .map((e) => e.name)
    .sort();
}

/**
 * Resolve, for every skill, the version to publish at `ref` and which skills need a new tag.
 * `skills` defaults to the skills found under `cwd`/skills.
 */
export function versionsForRef({ cwd, ref = 'HEAD', seed, skills = listSkills(cwd) }) {
  const versions = {};
  const release = [];
  for (const skill of skills) {
    const own = tagVersions(skill, lines(git(cwd, 'tag', '--points-at', ref, '--list', `${skill}-v[0-9]*`)));
    if (own.length) {
      versions[skill] = own[0];
      continue;
    }
    const base = latestTagVersion(cwd, skill, ref);
    let version;
    if (base === null) {
      // No tag yet: the first release is a plain patch bump of the seed version.
      // The pre-tag history is deliberately ignored, it would replay old breaking
      // commits and jump straight to 1.0.0.
      version = nextVersion(seed, []);
    } else {
      const raw = git(cwd, 'log', '--format=%B%x00', `${skill}-v${base}..${ref}`, '--', `skills/${skill}`);
      const messages = raw.split('\0').map((s) => s.trim()).filter(Boolean);
      if (!messages.length) {
        versions[skill] = base;
        continue;
      }
      version = nextVersion(base, messages);
    }
    versions[skill] = version;
    release.push({ skill, version, tag: `${skill}-v${version}` });
  }
  return { versions, release };
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
  const i = process.argv.indexOf('--ref');
  const config = JSON.parse(fs.readFileSync(path.join(root, 'plugin.config.json'), 'utf8'));
  console.log(JSON.stringify(versionsForRef({ cwd: root, ref: i === -1 ? 'HEAD' : process.argv[i + 1], seed: config.version })));
}
