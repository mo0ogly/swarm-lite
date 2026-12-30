/** Dashboard: its figures against the exported data, in both languages. */
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import path from 'node:path'
import test from 'node:test'
import { fileURLToPath } from 'node:url'
import { progress, replays } from '../lib/dashboard.mjs'

const SITE = path.dirname(path.dirname(fileURLToPath(import.meta.url)))
const dist = (p) => readFileSync(path.join(SITE, 'dist', p), 'utf8')
const json = (p) => JSON.parse(readFileSync(path.join(SITE, '..', p), 'utf8'))
const data = { ...JSON.parse(dist('data/studies.json')), runs: JSON.parse(dist('data/runs.json')), anomalies: json('campaigns/anomalies.json') }
const pages = ['fr', 'en'].map((l) => dist(`${l}/dashboard/index.html`))
const section = (html, id) => new RegExp(`<section id="${id}">.*?</section>`, 's').exec(html)[0]

test('every coded case is counted once, and the ones without a trial are all listed', () => {
  const steps = progress(data)
  assert.equal(steps.length, data.catalogue.length)
  const waiting = steps.filter((c) => c.step === 'waiting')
  assert.deepEqual(waiting.map((c) => c.id).sort(), data.catalogue.filter((c) => !c.trials).map((c) => c.id).sort())
  for (const html of pages) for (const c of waiting) assert.ok(section(html, 'waiting').includes(`<code>${c.id}</code>`), c.id)
  const known = Object.fromEntries(steps.map((c) => [c.id, c.step]))
  assert.deepEqual([known['P1-09'], known['MAST 1.4'], known['H05-retrait'], known['D03-sonde']], ['with', 'with', 'with', 'alone'])
})

test('each campaign is on the page, under its own state', () => {
  for (const [i, html] of pages.entries()) for (const c of data.campaigns.filter((x) => x.question)) {
    const id = { published: 'done', superseded: 'archives' }[c.state] ?? 'next'
    if (id === 'next') assert.ok(section(html, id).includes(`campaigns/${c.id}/`), c.id)
    if (id === 'done') assert.ok(section(html, id).includes(c.question[i].split(/[^\p{L}]/u)[0]), c.id)
  }
  assert.equal(section(pages[0], 'done').match(/<li><p class="meta">/g).length, data.campaigns.filter((c) => c.state === 'published' && c.question).length)
})

test('every open defect without a judged new trial is listed once', () => {
  const { ready, todo } = replays(data)
  assert.equal(ready.length + todo.length, data.anomalies.anomalies.filter((a) => !a.closed && a.replay.kind !== 'done').length)
  for (const html of pages) for (const a of [...ready, ...todo]) assert.equal(section(html, 'again').split(`#${a.id.toLowerCase()}"`).length, 2, a.id)
})
