#!/usr/bin/env node
import { readFileSync, readdirSync, statSync, existsSync } from 'node:fs';
import { dirname, extname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const MAX_RULE_BYTES = 24_000;
const MAX_CODE_LINES = 300;
const SKILL_NAME_RE = /^[a-z0-9][a-z0-9-]{1,63}$/;
const SKIP_DIRS = new Set([
  '.git',
  'node_modules',
  '.venv',
  'venv',
  '__pycache__',
  '.pytest_cache',
  '.ruff_cache',
  'rag-data',
  'graphify-out',
]);
const TEXT_EXTS = new Set([
  '.md', '.mdx', '.txt', '.json', '.jsonl', '.toml', '.yaml', '.yml',
  '.py', '.mjs', '.js', '.ts', '.sh', '.ps1', '.template', '',
]);
const CODE_EXTS = new Set(['.py', '.mjs', '.js', '.ts', '.sh', '.ps1']);
const SECRET_PATTERNS = [
  /sk-(?:proj-|live-|test-)?[A-Za-z0-9_-]{24,}/,
  /sk-ant-[A-Za-z0-9_-]{24,}/,
  /(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{24,}/,
  /AKIA[0-9A-Z]{16}/,
  /-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----/,
];

const errors = [];

function walk(dir) {
  const out = [];
  for (const entry of readdirSync(dir)) {
    if (SKIP_DIRS.has(entry)) {
      continue;
    }
    const full = join(dir, entry);
    const st = statSync(full);
    if (st.isDirectory()) {
      out.push(...walk(full));
    } else {
      out.push(full);
    }
  }
  return out;
}

function checkRuleSize(relPath) {
  const full = join(ROOT, relPath);
  const bytes = Buffer.byteLength(readFileSync(full, 'utf8'), 'utf8');
  if (bytes > MAX_RULE_BYTES) {
    errors.push(`Rule exceeds 24,000-byte AGY cap: ${relPath} (${bytes} bytes)`);
  }
}

function checkSkill(skillFile) {
  const text = readFileSync(skillFile, 'utf8').replace(/\r\n/gu, '\n');
  const match = /^---\n([\s\S]*?)\n---\n/u.exec(text);
  if (!match) {
    errors.push(`Missing YAML frontmatter: ${skillFile}`);
    return;
  }
  const fm = match[1] ?? '';
  const nameMatch = /^name:\s*([^\n]+)$/m.exec(fm);
  const descMatch = /^description:\s*/m.exec(fm);
  if (!nameMatch || !SKILL_NAME_RE.test((nameMatch[1] ?? '').trim())) {
    errors.push(`Invalid skill name in frontmatter: ${skillFile}`);
  }
  if (!descMatch) {
    errors.push(`Missing description in frontmatter: ${skillFile}`);
  }
}

function checkRelativeLinks(mdFile) {
  const text = readFileSync(mdFile, 'utf8').replace(/```[\s\S]*?```/gu, '');
  const re = /\[[^\]]+\]\(([^)]+)\)/gu;
  for (const m of text.matchAll(re)) {
    const target = (m[1] ?? '').split('#')[0]?.trim() ?? '';
    if (!target || /^(?:https?:|mailto:|file:|#)/u.test(target)) {
      continue;
    }
    const resolved = resolve(dirname(mdFile), target);
    if (!existsSync(resolved)) {
      errors.push(`Broken relative link in ${mdFile}: ${target}`);
    }
  }
}

function main() {
  const files = walk(ROOT);
  let checkedJson = 0;
  let checkedSkills = 0;
  let checkedRules = 0;
  let checkedCode = 0;

  for (const file of files) {
    const rel = file.slice(ROOT.length + 1).replaceAll('\\', '/');
    const ext = extname(file).toLowerCase();
    if (!TEXT_EXTS.has(ext)) {
      continue;
    }
    const content = readFileSync(file, 'utf8');

    if (ext === '.sh' && content.includes('\r\n')) {
      errors.push(`Unix shell script contains CRLF line endings: ${rel}`);
    }

    if (CODE_EXTS.has(ext)) {
      const lineCount = content.replace(/\r\n/gu, '\n').split('\n').length;
      if (lineCount > MAX_CODE_LINES) {
        errors.push(`Code file exceeds ${MAX_CODE_LINES}-line clean-code limit: ${rel} (${lineCount} lines)`);
      }
      checkedCode += 1;
    }

    const isScrubTest = rel.endsWith('test_scrubber.py') || rel.endsWith('eval_rag.py');
    if (!isScrubTest) {
      for (const pat of SECRET_PATTERNS) {
        if (pat.test(content)) {
          errors.push(`Potential secret pattern found in ${rel}`);
        }
      }
    }

    if (rel === 'AGENTS.md' || rel.startsWith('rules/') || rel.endsWith('AGENTS.md') || rel.endsWith('CLAUDE.md')) {
      checkRuleSize(rel);
      checkedRules += 1;
    }
    if (rel.endsWith('/SKILL.md')) {
      checkSkill(file);
      checkedSkills += 1;
    }
    if (rel.endsWith('.json')) {
      try {
        JSON.parse(content);
        checkedJson += 1;
      } catch (err) {
        errors.push(`Invalid JSON in ${rel}: ${String(err)}`);
      }
    }
    if (rel.endsWith('.jsonl')) {
      const lines = content.split('\n').filter((l) => l.trim().length > 0);
      for (const [idx, line] of lines.entries()) {
        try {
          const obj = JSON.parse(line);
          if (typeof obj.expected_source === 'string' && !existsSync(join(ROOT, obj.expected_source))) {
            errors.push(`Missing expected_source in ${rel}:${idx + 1}: ${obj.expected_source}`);
          }
        } catch (err) {
          errors.push(`Invalid JSONL in ${rel}:${idx + 1}: ${String(err)}`);
        }
      }
      checkedJson += 1;
    }
    if (rel.endsWith('.md') || rel === 'llms.txt') {
      checkRelativeLinks(file);
    }
  }

  if (errors.length > 0) {
    console.error('PACK VALIDATION FAILED:\n' + errors.map((e) => ` - ${e}`).join('\n'));
    process.exit(1);
  }

  console.log(
    `PACK VALIDATION OK: ${files.length} files, ${checkedRules} rule files (all <= 24 KB), ${checkedCode} code files (all <= ${MAX_CODE_LINES} lines), ${checkedSkills} skills, ${checkedJson} JSON/JSONL files, 0 broken links, 0 secret matches.`,
  );
}

main();
