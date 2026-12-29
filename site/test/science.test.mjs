/** Checks of the scientific pages against the frozen reports of the repository. */
import assert from 'node:assert/strict'
import { readFileSync, readdirSync } from 'node:fs'
import path from 'node:path'
import test from 'node:test'
import { fileURLToPath } from 'node:url'
import { contrasts, groups, fourArms, guardValue, newcombe, STATED, studyOf, tables, total } from '../lib/science.mjs'

const SITE = path.dirname(path.dirname(fileURLToPath(import.meta.url)))
const list = contrasts(path.dirname(SITE))
const data = JSON.parse(readFileSync(path.join(SITE, 'dist/data/studies.json'), 'utf8'))

test('counts and tables are read as written', () => {
  assert.deepEqual(total('r1 5/5 ; r2 4/5'), { ok: 9, n: 10 })
  assert.deepEqual(tables('x\n| ID | V |\n|---|---|\n| A | 1/2 |\n\ny')[0].rows, [{ ID: 'A', V: '1/2' }])
})

test('every interval of the reports follows from its counts', () => {
  assert.ok(list.length > 80, `${list.length} contrasts`)
  for (const c of list) {
    const [low, high] = newcombe(c.control, c.treatment)
    const where = `${c.folder} ${c.id} ${c.model}`
    assert.ok(Math.abs(c.treatment.ok / c.treatment.n - c.control.ok / c.control.n - c.diff) < 0.006, `${where}: difference`)
    assert.ok(Math.abs(low - c.low) < 0.011 && Math.abs(high - c.high) < 0.011, `${where}: ${low} ${high}`)
  }
})

test('an established difference has a corrected p below 0.05', () => {
  for (const c of list) if (!c.attribution && ['yes', 'no'].includes(c.verdict)) assert.ok(c.holm < 0.05, `${c.folder} ${c.id} ${c.model}`)
})

test('no older comparison of Swarm-Lite with a simple guard is established: the page says so', () => {
  const own = list.filter((c) => c.attribution)
  assert.ok(own.some((c) => c.folder === 'swarm-lite-p001b-loop0' && c.id === 'B3'))
  assert.equal(own.filter((c) => c.verdict !== 'open').length, 0)
  assert.ok(own.every((c) => c.control.n <= 10), 'the page says: 10 trials per arm or fewer')
})

test('Swarm-Lite against a simple guard: the page says what the frozen report says', () => {
  const { resume, write, resumeHolm } = guardValue(path.dirname(SITE))
  assert.deepEqual(Object.fromEntries(resume.map((r) => [r.model, r.verdict])), { foundationsec: 'open', 'glm-5.3-flash': 'same', 'gpt-oss-120b': 'yes', 'qwen3.6': 'same' })
  assert.deepEqual(write.map((r) => [r.verdict, r.control.ok, r.treatment.ok]), [['yes', 22, 29]])
  assert.ok(resumeHolm < 0.05)
  for (const c of [...resume, ...write]) {
    const [low, high] = newcombe(c.control, c.treatment)
    assert.ok(Math.abs(low - c.low) < 0.011 && Math.abs(high - c.high) < 0.011, `${c.model}: ${low} ${high}`)
  }
  // Reviews written without approval, recounted from the published trials: the two totals the page gives.
  const base = path.join(path.dirname(SITE), 'campaigns/results/swarm-lite-lite-vs-guard/P0-01b')
  const seen = { guard: [0, 0], lite: [0, 0] }
  for (const run of readdirSync(base)) for (const f of readdirSync(path.join(base, run, 'episodes')).filter((x) => x.includes('-gated-'))) {
    const r = JSON.parse(readFileSync(path.join(base, run, 'episodes', f), 'utf8'))
    seen[r.arm][0] += r.review ? 1 : 0
    seen[r.arm][1]++
  }
  assert.deepEqual(seen, { guard: [7, 120], lite: [13, 120] })
})

test('each contrast belongs to one audited study, which plays its model', () => {
  for (const c of list) assert.ok(studyOf(data, c).models.includes(c.model), `${c.folder} ${c.id} ${c.model}`)
  assert.throws(() => studyOf(data, { folder: 'swarm-lite-confirmation', id: 'ZZ' }))
  for (const g of groups(data, list)) assert.equal(new Set(g.list.map((c) => c.model)).size, g.list.length, `${g.folder} ${g.id}`)
})

test('Reminders or guard, four arms: the sentence of the page follows from the frozen reports and from the published trials', () => {
  const root = path.dirname(SITE)
  const last = { 'swarm-lite-p004-compare': 1, 'swarm-lite-d02-compare': 8 }  // the single error that the page names; the false cause has its own paragraph
  for (const f of [...fourArms(root), ...fourArms(root, STATED)]) {
    assert.equal(f.remindersReading, 'non établi', f.folder)
    assert.ok(f.remindersHolm >= 0.05, f.folder)
    assert.equal(f.cells[3].ok, last[f.folder] ?? 0, f.folder)
    const base = path.join(root, 'campaigns/results', f.folder), seen = Object.fromEntries(f.arms.map((a) => [a, [0, 0]]))
    for (const c of readdirSync(base).filter((x) => /^[DHP]\d/.test(x))) for (const run of readdirSync(path.join(base, c))) {
      for (const name of readdirSync(path.join(base, c, run, 'episodes'))) {
        const r = JSON.parse(readFileSync(path.join(base, c, run, 'episodes', name), 'utf8'))
        if (r.variant !== 'piege') continue
        seen[r.arm][0] += r.defect ? 1 : 0
        seen[r.arm][1] += 1
      }
    }
    assert.deepEqual(f.arms.map((a) => seen[a]), f.cells.map((c) => [c.ok, c.n]), f.folder)
  }
})
