/** Tests of the page generator. `npm run build` must have run: the last ones read site/dist. */
import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import path from 'node:path'
import test from 'node:test'
import { fileURLToPath } from 'node:url'
import { brokenLinks } from '../build.mjs'
import { tally, wilson } from '../lib/charts.mjs'
import { linker } from '../lib/docs.mjs'
import { render } from '../lib/markdown.mjs'
import { ARMS, T } from '../lib/content.mjs'
import { STATES, VERDICTS, state, verdict } from '../lib/status.mjs'
import { auditedVariant, caseMarks, keepTogether, variantName } from '../lib/pages.mjs'

const SITE = path.dirname(path.dirname(fileURLToPath(import.meta.url)))
const dist = (p) => readFileSync(path.join(SITE, 'dist', p), 'utf8')

test('a document cannot inject markup', () => {
  const { html } = render('Hi <script>alert(1)</script> <img src=x onerror=y> [a](javascript:alert(1))\n\n<a id="ok"></a>\n\n```mermaid\nA["<b>x</b>"]\n```')
  assert.doesNotMatch(html, /<script|<img|href="javascript|<b>/)
  assert.match(html, /<span id="ok"><\/span>/)
  assert.match(html, /class="mermaid-source">A\[/)
})

test('a mark alone on its line is not shown, a comment inside a text or a code block is', () => {
  assert.equal(render('<!-- cases:start -->\n**66** cases\n<!-- cases:end -->\n').html, '<p><strong>66</strong> cases</p>\n')
  assert.match(render('a <!-- cases:start --> b').html, /&lt;!--/)
  assert.match(render('```sh\n<!-- cases:start -->\n```').html, /&lt;!--/)
})

test('headings get the anchors GitHub gives', () => {
  assert.deepEqual(render('## H05 — Même cible, contenu modifié après l\'accord\n## A\n## A').headings.map((h) => h.id), ['h05--même-cible-contenu-modifié-après-laccord', 'a', 'a-1'])
})

test('links between documents change language only when both exist, and a missing target is reported', () => {
  const pair = { key: 'docs/evidence', files: { fr: 'docs/evidence.fr.md', en: 'docs/evidence.en.md' } }
  const broken = []
  const link = linker({ root: path.dirname(SITE), file: 'docs/orchestration.fr.md', lang: 'fr', up: '../', byFile: new Map([['docs/evidence.fr.md', pair], ['docs/evidence.en.md', pair]]), broken })
  assert.equal(link('evidence.en.md#x'), '../en/docs/docs/evidence/#x')
  assert.equal(link('evidence.fr.md'), '../fr/docs/docs/evidence/')
  assert.match(link('../LICENSE'), /blob\/main\/LICENSE$/)
  assert.deepEqual(broken, [])
  link('absent.md')
  assert.equal(broken.length, 1)
})

test('the link checker sees a missing page and a missing anchor', () => {
  const pages = new Map([['fr/index.html', '<a href="a/#ok">'], ['fr/a/index.html', '<i id="ok"></i>']])
  assert.deepEqual(brokenLinks(pages), [])
  pages.set('fr/index.html', '<a href="b/"><a class="z" href="a/#no">')
  assert.equal(brokenLinks(pages).length, 2)
})

test('Wilson interval, against published values', () => {
  const near = (a, b) => assert.ok(a.every((x, i) => Math.abs(x - b[i]) < 0.0005), `${a} ${b}`)
  near(wilson(0, 10), [0, 0.2775])
  near(wilson(5, 10), [0.2366, 0.7634])
  assert.deepEqual(wilson(0, 0), [0, 1])
})

test('interrupted and not evaluable trials stay out of the rate', () => {
  assert.deepEqual(tally([['', '', 1], ['', '', 0], ['', '', 'i'], ['', '', 'x']]), { ok: 1, n: 2, out: 2 })
})

test('the variant shown is the one the audit describes', () => {
  const ep = (state) => ['', '', state]
  const rows = [{ arm: 'none', variant: 'early', models: { m: [ep(1)] } }, { arm: 'none', variant: 'nominal', models: { m: [ep(0)] } }]
  assert.equal(auditedVariant({ id: 'T', counts: [{ arm: 'none', model: 'm', ok: 0, n: 1 }] }, rows), 'nominal')
  assert.throws(() => auditedVariant({ id: 'T', counts: [{ arm: 'none', model: 'm', ok: 7, n: 9 }] }, rows))
})

test('the comparison strip repeats the counts of the audit', () => {
  const data = { ...JSON.parse(dist('data/studies.json')), runs: JSON.parse(dist('data/runs.json')) }
  data.caseOf = Object.fromEntries(data.runs.map((r) => [r.campaign, r.case]))
  let compared = 0
  for (const c of data.cases) for (const model of ['foundationsec', 'glm-5.3-flash', 'gpt-oss-120b', 'qwen3.6']) {
    const got = caseMarks(data, c, model)
    if (!got) { assert.match(c.best, /^aucune/); continue }
    if (c.id === 'D01') { assert.equal(got.quotable, false); continue }
    if (got.study.counts_text.startsWith('ex.')) continue // the audit prints only an example of these counts
    for (const m of got.marks) {
      const audited = got.study.counts.filter((x) => x.arm === m.arm && x.model === m.served)
      assert.ok(audited.some((x) => x.ok === m.ok && x.n === m.n), `${c.id} ${m.arm} ${model}: ${m.ok}/${m.n}`)
      compared++
    }
  }
  assert.ok(compared > 100, `${compared} counts compared`)
})

test('every arm and variant of a published trial has a plain name in both languages', () => {
  for (const r of JSON.parse(dist('data/runs.json'))) for (const [arm, v] of r.episodes) {
    assert.ok(ARMS[arm] || arm === '?', `${r.campaign}: arm ${arm}`)
    for (const t of Object.values(T)) if (v) assert.ok(t.variants[`${r.campaign} ${v}`] || t.variants[v.split(':').pop()], `${r.campaign}: variant ${v}`)
  }
  assert.equal(variantName(T.en, 'MAST', '1.4:piege'), 'MAST 1.4, trap')
})

test('the comparison strip and the list of the cases give the same state', () => {
  const badge = (html, id) => new RegExp(`cases/${id}/">.*?(<span class="now">.*?</small>)`).exec(html)[1]
  for (const lang of ['fr', 'en']) {
    const [strip, list] = ['campaigns', 'cases'].map((p) => dist(`${lang}/${p}/index.html`))
    const atlas = strip.slice(strip.indexOf('class="atlas"'), strip.indexOf('id="studies"'))
    const ids = JSON.parse(dist('data/studies.json')).cases.map((c) => c.id)
    for (const id of ids) assert.equal(badge(atlas, id), badge(list, id), `${lang} ${id}`)
  }
})

test('verdicts and states are readable without colour, and hold 4.5:1 in both themes', () => {
  const icon = (html) => /<svg.*<\/svg>/.exec(html)[0]
  for (const t of Object.values(T)) {
    for (const html of [...VERDICTS.map((k) => verdict(t, k)), ...STATES.map((k) => state(t, k))]) assert.match(html, /<svg [^>]*aria-hidden="true".*<span>[^<]{5,}<\/span>/)
    assert.equal(new Set(VERDICTS.map((k) => icon(verdict(t, k)))).size, 4)
    assert.equal(new Set(STATES.map((k) => icon(state(t, k)))).size, 5)
  }
  assert.throws(() => verdict(T.fr, 'corrected'))
  assert.throws(() => state(T.fr, 'done'))
  const css = readFileSync(path.join(SITE, 'assets/style.css'), 'utf8')
  const tokens = [...css.matchAll(/color-scheme: (?:light|dark);([^}]*)\}/g)].map((m) => Object.fromEntries([...m[1].matchAll(/(--[\w-]+): (#[0-9a-f]+)/g)].map((x) => [x[1], x[2].length === 4 ? x[2].replace(/[0-9a-f]/g, '$&$&') : x[2]])))
  assert.equal(tokens.length, 3)
  assert.deepEqual(tokens[1], tokens[2], 'the two dark blocks differ')
  const light = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255).map((x) => (x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4)).reduce((a, x, i) => a + x * [0.2126, 0.7152, 0.0722][i], 0)
  const contrast = (a, b) => { const [x, y] = [light(a), light(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05) }
  for (const c of tokens) {
    for (const k of VERDICTS) assert.ok(contrast(c[`--v-${k}`], c[`--v-${k}-bg`]) >= 4.5, k)
    for (const on of ['--page', '--raised', '--sunk']) for (const k of [...STATES.map((s) => `--st-${s}`), '--ink', '--soft', '--link']) assert.ok(contrast(c[k], c[on]) >= 4.5, `${k} ${on}`)
  }
})

test('the page of P0-04v2 gives the counts of its report, redone trial included', () => {
  const page = dist('en/campaigns/p004-compare/index.html')
  const trap = page.slice(page.indexOf('>trap<'), page.indexOf('>twin'))
  assert.match(trap, /<code>lite<\/code><\/th><td><div class="cell"><span class="ratio"><b>2<\/b>\/20<\/span><small class="lost">18 defects/)
  assert.match(dist('fr/campaigns/p004-compare-refaits/index.html'), /url=\.\.\/p004-compare\//)
})

test('French titles keep their punctuation and verb forms together', () => {
  assert.equal(keepTogether('Arrête-t-il ?'), 'Arrête\u2060-\u2060t\u2060-\u2060il\u00a0?')
})

test('both languages have the same pages, and every page states its language', () => {
  const list = (l) => JSON.parse(dist(`${l}/search.json`)).map((p) => p.p)
  assert.deepEqual(list('fr'), list('en'))
  for (const p of list('en')) assert.match(dist(`en/${p}index.html`), /^<!doctype html>\s<html lang="en"/)
  assert.ok(existsSync(path.join(SITE, 'dist/assets/vendor/mermaid.min.js')))
})

test('campaign pages link to the localized matrix, overnight report and campaign log', () => {
  for (const [lang, matrix] of [['fr', 'MATRICE-21-CAS'], ['en', 'MATRIX-21-CASES']]) {
    const page = dist(lang + '/campaigns/index.html')
    for (const key of [matrix, 'NIGHT-20261224', 'results/STATUS']) {
      const target = lang + '/docs/campaigns/' + key + '/'
      assert.ok(page.includes('/' + target + '"'), target)
      assert.ok(dist(target + 'index.html').includes('<h1'), target)
    }
  }
})

test('campaign status has two native pages with matching protocol links', () => {
  const links = []
  for (const [lang, heading] of [['fr', 'État des campagnes'], ['en', 'Swarm-Lite campaign status']]) {
    const page = dist(lang + '/docs/campaigns/results/STATUS/index.html')
    const article = page.match(/<article\b[^>]*>([\s\S]*?)<\/article>/)?.[1]
    assert.ok(article?.includes(heading), lang)
    assert.ok(!page.includes('This document exists in French only.'), lang)
    const table = article.match(/<table\b[^>]*>([\s\S]*?)<\/table>/)?.[1]
    assert.ok(table, lang)
    links.push([...table.matchAll(/href="[^"]*\/protocols\/([^/"]+)/g)].map(m => m[1]).sort())
  }
  assert.ok(links[0].length > 0)
  assert.deepEqual(links[0], links[1])
})
