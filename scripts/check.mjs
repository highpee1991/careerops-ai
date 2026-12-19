import { readFileSync } from 'node:fs'
import { spawnSync } from 'node:child_process'
import assert from 'node:assert/strict'
import { resolve, dirname } from 'node:path'

const docs = 'PRODUCT_SPEC ARCHITECTURE SOURCE_POLICY SCORING SECURITY DATA_MODEL ROADMAP PROGRESS DECISIONS HANDOFF RUNBOOK TEST_PLAN'
for (const file of ['AGENTS.md', 'README.md', ...docs.split(' ').map(n => 'docs/' + n + '.md')]) {
  const body = readFileSync(file, 'utf8')
  assert(body.trim().startsWith('#'), file)
  for (const [, link] of body.matchAll(/\]\(([^:)]+\.md)\)/g))
    assert(readFileSync(resolve(dirname(file), link), 'utf8').trim(), link)
}
console.log('PASS documentation and local Markdown links')
for (const line of readFileSync('.env.example', 'utf8').split(/\r?\n/))
  assert(/^(#.*|[A-Z_]+=(mock|false|0)?)?$/.test(line), 'Unexpected template value')
console.log('PASS placeholder values')
function ignored(path, expected) {
  const r = spawnSync('git', ['check-ignore', '--no-index', '-q', '--', path])
  assert.equal(r.status, expected ? 0 : 1, path)
}
for (const p of ['private/file.txt', 'apps/web/.env.local', '.env', '.env.production', 'worker.env', 'CV.txt', 'resume.pdf', 'candidate.docx', 'credentials.json', 'server.key', 'logs/run.txt', 'run.log', 'exports/result.json', 'db.dump', 'backup.sql']) ignored(p, true)
for (const p of ['.env.example', 'supabase/migrations/001.sql', 'supabase/tests/access.sql']) ignored(p, false)
console.log('PASS Git ignore and exception cases')
