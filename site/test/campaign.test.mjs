/** Pages of the campaigns, against the data exported from the published files. */
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import path from 'node:path'
import test from 'node:test'
import { fileURLToPath } from 'node:url'
import { nbsp } from '../lib/markdown.mjs'

const SITE = path.dirname(path.dirname(fileURLToPath(import.meta.url)))
const dist = (p) => readFileSync(path.join(SITE, 'dist', p), 'utf8')
const { campaigns } = JSON.parse(dist('data/studies.json'))
const told = campaigns.filter((c) => c.question)
const plain = (html) => html.replace(/<[^>]+>/g, ' ').replace(/&#39;/g, '’').replace(/\s+/g, ' ')

test('each recent campaign says in both languages what came out, what it does not prove and what was compared', () => {
  assert.ok(told.length >= 29)
  for (const c of told) for (const [i, l] of ['fr', 'en'].entries()) {
    const box = /<section class="brief".*?<\/section>/s.exec(dist(`${l}/campaigns/${c.id}/index.html`))[0]
    for (const text of [c.plain, c.not_proved, c.compared]) assert.ok(plain(box).includes(plain(l === 'fr' ? nbsp(text[0]) : text[1])), `${l} ${c.id}: ${text[i]}`)
    assert.equal(box.match(/<h3>/g).length, 3, c.id) // the limit is a heading of the same level as the result, never folded
    assert.doesNotMatch(box, /<details/)
    assert.equal((box.match(/<li>/g) ?? []).length, c.comparisons.length, c.id)
  }
})

test('every comparison names whose effect it is, with both counts', () => {
  for (const c of told) for (const k of c.comparisons) {
    const page = plain(dist(`en/campaigns/${c.id}/index.html`))
    assert.ok(page.includes(`${k.treated[0]}/${k.treated[1]}`) && page.includes(`${k.controlled[0]}/${k.controlled[1]}`), c.id)
    if (k.subject === 'bench') assert.ok(page.includes('Check of the bench, not Swarm-Lite'), c.id)
  }
})

test('“not established” is never told as “no effect”, except to say that it is not', () => {
  const wrong = [/sans effet|aucun effet|pas d’effet|montré d’effet/i, /has no effect|without effect|no effect/i]
  for (const c of told) for (const text of [c.plain, c.not_proved]) for (const i of [0, 1]) assert.doesNotMatch(text[i], wrong[i], c.id)
})

test('a campaign without results shows no verdict and its declared date', () => {
  for (const c of campaigns.filter((x) => x.declared)) {
    const page = dist(`en/campaigns/${c.id}/index.html`)
    const box = /<section class="brief".*?<\/section>/s.exec(page)[0]
    assert.doesNotMatch(box, /class="tag|\d\/\d/, c.id)
    assert.match(page, /as declared on \d+ \w+ 20\d\d/, c.id)
  }
})

test('the campaigns of a case are listed in order, the current one marked', () => {
  const list = /<h3>P0-04<\/h3><ol class="versions">(.*?)<\/ol>/s.exec(dist('fr/campaigns/p004-compare/index.html'))[1]
  const shown = [...list.matchAll(/<b>C(\d+)<\/b>/g)].map((m) => Number(m[1]))
  assert.ok(shown.length >= 4) // a later campaign takes the next number
  assert.deepEqual(shown, shown.map((_, i) => i + 1))
  assert.match(list, /aria-current="true"><b>C3</)
  assert.match(dist('fr/campaigns/K1/index.html'), /st-superseded/)
})

test('the list shows every recent campaign, the next ones with their date, and all four verdicts, zeros included', () => {
  for (const l of ['fr', 'en']) {
    const page = dist(`${l}/campaigns/index.html`)
    for (const c of told) assert.ok(page.includes(`campaigns/${c.id}/">`), `${l} ${c.id}`)
    const next = page.slice(page.indexOf('id="next"'), page.indexOf('id="improve"'))
    assert.equal(next.match(/class="state /g).length, campaigns.filter((c) => c.declared).length)
    const days = campaigns.filter((c) => c.declared).map((c) => Number(c.declared.as_of.slice(8))).sort()
    assert.deepEqual([...next.matchAll(/(\d+)(?:er)? (?:décembre|December|janvier|January) 20\d\d/g)].map((m) => Number(m[1])).sort(), days)
    const score = /<table class="score">.*?<\/table>/s.exec(page)[0]
    assert.deepEqual([...score.matchAll(/v-(gain|open|none|harm)"/g)].map((m) => m[1]), ['gain', 'open', 'none', 'harm'])
    const all = told.flatMap((c) => c.comparisons)
    assert.deepEqual([...score.matchAll(/<td class="num">(\d+)</g)].map((m) => Number(m[1])), ['gain', 'open', 'no_verdict', 'harm'].flatMap((v) => ['product', 'bench'].map((s) => all.filter((k) => k.subject === s && k.verdict === v).length)))
    assert.match(page, /anomalies\/#written/)
  }
})

test('the campaign log names every declared campaign, in both languages', () => {
  for (const l of ['fr', 'en']) {
    const page = dist(`${l}/docs/campaigns/results/STATUS/index.html`)
    for (const c of campaigns.filter((x) => x.declared)) assert.ok(page.includes(`/protocols/${c.protocol.replace('.md', '')}/`), `${l} ${c.id}`)
  }
})
