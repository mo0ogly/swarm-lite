/** Page of the anomalies, against the register of the repository. */
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { existsSync, readFileSync } from 'node:fs'
import path from 'node:path'
import test from 'node:test'
import { fileURLToPath } from 'node:url'
import { anchor, stage } from '../lib/anomalies.mjs'

const SITE = path.dirname(path.dirname(fileURLToPath(import.meta.url)))
const ROOT = path.dirname(SITE)
const { anomalies } = JSON.parse(readFileSync(path.join(ROOT, 'campaigns/anomalies.json'), 'utf8'))
const page = (l) => readFileSync(path.join(SITE, `dist/${l}/anomalies/index.html`), 'utf8')
const entry = (html, a) => html.slice(html.indexOf(`id="${anchor(a)}"`)).split('</article>')[0]

test('the page and the register agree on where each anomaly stands', () => {
  const code = 'import json,sys;sys.path.insert(0,"campaigns");import anomalies as a;print(json.dumps([a.stage(x) for x in json.load(open("campaigns/anomalies.json",encoding="utf-8"))["anomalies"]]))'
  assert.deepEqual(anomalies.map(stage), JSON.parse(execFileSync('python3', ['-B', '-c', code], { cwd: ROOT, encoding: 'utf8' })))
})

test('both languages show every anomaly once, with its five steps', () => {
  for (const l of ['fr', 'en']) for (const a of anomalies) {
    assert.equal(page(l).split(`id="${anchor(a)}"`).length, 2, `${l} ${a.id}`)
    assert.equal(entry(page(l), a).match(/<li class="(done|todo)">/g).length, 5, `${l} ${a.id}`)
  }
})

test('a fix outside the main version is said so, and nothing is called corrected', () => {
  for (const a of anomalies) {
    const html = entry(page('en'), a)
    assert.equal(html.includes('In the main version'), a.fix.state === 'main', a.id)
    for (const f of a.fix.files) assert.ok(existsSync(path.join(ROOT, 'campaigns', f)), `${a.id} ${f}`)
    if (stage(a) !== 'closed') assert.doesNotMatch(html, /\bcorrected\b|is fixed/i, a.id)
    assert.equal(html.includes('was not present in these trials'), !a.product_present, a.id)
  }
  assert.match(page('en'), /A written fix is not a corrected defect/)
  assert.match(page('fr'), /Un correctif écrit n’est pas un défaut corrigé/)
})

test('the page of a case leads to its anomalies', () => {
  assert.match(readFileSync(path.join(SITE, 'dist/fr/cases/P0-04/index.html'), 'utf8'), /anomalies\/#ano-01.*anomalies\/#ano-02/s)
})
