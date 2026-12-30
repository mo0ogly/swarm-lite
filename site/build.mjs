/**
 * Build the website of Swarm-Lite into site/dist.
 *
 *   cd site && npm ci && npm run build
 *
 * Everything shown is read from this repository at build time. The build stops on a missing source, an audit row that
 * cannot be read, a broken internal link or a home-page finding whose class changed: no page is published half true.
 */
import { spawnSync } from 'node:child_process'
import { cpSync, existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { diagram, escapeHtml as e, render } from './lib/markdown.mjs'
import { COMPONENTS } from './lib/content.mjs'
import { REPO, SECTIONS, collect, fileFor, linker, read } from './lib/docs.mjs'
import { anomalies } from './lib/anomalies.mjs'
import { pending } from './lib/campaign.mjs'
import { dashboard } from './lib/dashboard.mjs'
import * as pages from './lib/pages.mjs'
import * as science from './lib/science.mjs'

const SITE = path.dirname(fileURLToPath(import.meta.url))
const ROOT = path.dirname(SITE)
const DIST = path.join(SITE, 'dist')
const { T } = pages

function run(command, args) {
  const r = spawnSync(command, args, { cwd: ROOT, encoding: 'utf8' })
  if (r.status !== 0) throw new Error(`${command} ${args.join(' ')} failed: ${r.stderr || r.error}`)
  return r.stdout.trim()
}

/** Diagrams of one Markdown text, each with the closest heading above it. */
function diagramsOf(source) {
  const out = []
  const { headings } = render(source)
  let index = -1, block = null
  for (const line of source.split('\n')) {
    if (block) {
      if (line.startsWith('```')) { out.push({ source: block.join('\n'), heading: headings[index] }); block = null } else block.push(line)
    } else if (line.startsWith('```')) block = line.trim() === '```mermaid' ? [] : null, block ?? (block = undefined)
    else if (/^#{1,6} /.test(line)) index++
  }
  return out
}

/** Sections of campaigns/schemas/cas-N, per case: the drawing of the trial and what surrounds it. */
function caseSections(lang, up, context) {
  const out = {}
  const files = [...context.byFile.keys()].filter((f) => (lang === 'fr' ? /schemas\/cas-\d+\.fr\.md$/ : /schemas\/cas-\d+\.md$/).test(f))
  for (const file of files.sort((a, b) => a.localeCompare(b, 'en', { numeric: true }))) {
    for (const part of read(ROOT, file).split(/^## /m).slice(1)) {
      const [title, ...rest] = part.split('\n')
      const id = /^((?:P\d-\d\d|[A-Z]\d\d))/.exec(title)?.[1]
      if (!id) continue
      const html = render(rest.join('\n'), { link: linker({ ...context, file, lang, up }) }).html
      ;(out[id] ??= []).push({ html: `<section class="trial"><h3>${e(title)}</h3>${html}</section>` })
    }
  }
  return out
}

function frame(t, page, up, revision) {
  const here = (p) => ((page.nav ?? page.path).startsWith(p) ? ' aria-current="true"' : '')
  const link = (p, name) => `<a href="${up}${t.lang}/${p}"${here(p)}>${e(name)}</a>`
  return `<!doctype html>
<html lang="${t.lang}" data-up="${up}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${e(page.path ? `${page.title} · Swarm-Lite` : `Swarm-Lite · ${t.tagline}`)}</title><meta name="description" content="${e(page.description)}">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data:; connect-src 'self'; base-uri 'none'; form-action 'self'">
<link rel="alternate" hreflang="${t.other}" href="${up}${t.other}/${page.path}"><link rel="icon" href="${up}assets/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="${up}assets/style.css"><script src="${up}assets/theme.js"></script><script type="module" src="${up}assets/app.js"></script></head>
<body><a class="skip" href="#main">${t.skip}</a>
<header class="top"><a class="brand" href="${up}${t.lang}/"><img src="${up}assets/icon.svg" alt="" width="26" height="26">Swarm-Lite</a>
<button type="button" class="menu" aria-expanded="false" aria-controls="nav">${t.menu}</button>
<nav id="nav">${link('handles/', t.nav.handles)}${link('dashboard/', t.nav.dashboard)}${link('campaigns/', t.nav.campaigns)}${link('cases/', t.nav.cases)}${link('science/', t.nav.science)}${link('diagrams/', t.nav.diagrams)}${link('docs/', t.nav.docs)}</nav>
<div class="tools"><button type="button" data-open-search>${t.search}</button><button type="button" data-theme-toggle aria-label="${t.theme}" title="${t.theme}"><svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><circle cx="10" cy="10" r="7" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M10 3a7 7 0 0 1 0 14z" fill="currentColor"/></svg></button><a href="${up}${t.other}/${page.path}" lang="${t.other}" hreflang="${t.other}">${t.otherName}</a></div></header>
<main id="main"${page.wide ? ' class="wide"' : ''}>${page.body}</main>
<footer><p>${t.footer}. ${t.updated} <a href="${REPO}/commit/${revision}"><code>${revision.slice(0, 10)}</code></a></p><p><a href="${REPO}">GitHub</a> · <a href="${REPO}/blob/main/LICENSE">${t.license}</a></p></footer>
<dialog id="search" aria-label="${t.search}"><form method="dialog"><input type="search" placeholder="${t.searchHint}" aria-label="${t.search}" data-none="${t.noResult}"><button>${t.close}</button></form><ol></ol></dialog>
<dialog id="viewer" aria-labelledby="viewer-title"><form method="dialog"><h2 id="viewer-title"></h2><button>${t.close}</button></form><div class="viewer-body"></div></dialog></body></html>`
}

/** Internal links of the built pages whose file or anchor is missing. */
export function brokenLinks(written) {
  const ids = new Map([...written].map(([p, html]) => [p, new Set([...html.matchAll(/ id="([^"]+)"/g)].map((m) => m[1]))]))
  const missing = []
  for (const [from, html] of written) {
    for (const [, raw] of html.matchAll(/<a [^>]*?href="([^"]*)"/g)) {
      const href = raw.replaceAll('&amp;', '&')
      if (/^(https?:|mailto:)/.test(href)) continue
      const [target, hash] = href.replace(/\?[^#]*/, '').split('#')
      const page = target ? path.posix.join(path.posix.dirname(from), target, target.endsWith('/') ? 'index.html' : '') : from
      if (!ids.has(page)) missing.push(`${from} -> ${href}`)
      else if (hash && !ids.get(page).has(decodeURIComponent(hash))) missing.push(`${from} -> ${href} (anchor)`)
    }
  }
  return missing
}

function build() {
  // --keep-data: skip the export while working on the pages. A published site is always built without it.
  const keep = process.argv.includes('--keep-data') && existsSync(path.join(DIST, 'data/runs.json'))
  for (const name of existsSync(DIST) ? readdirSync(DIST) : []) if (!(keep && name === 'data')) rmSync(path.join(DIST, name), { recursive: true })
  mkdirSync(path.join(DIST, 'data'), { recursive: true })
  if (!keep) console.log(run('python3', ['-B', 'site/export_data.py', path.join(DIST, 'data')]))
  const json = (name) => JSON.parse(readFileSync(path.join(DIST, 'data', name), 'utf8'))
  const data = { ...json('studies.json'), runs: json('runs.json') }
  data.caseOf = Object.fromEntries(data.runs.map((r) => [r.campaign, r.case]))
  for (const c of COMPONENTS) read(ROOT, c.source)
  for (const name of ['anomalies', 'series']) run('python3', ['-B', `campaigns/${name}.py`, '--check'])
  data.anomalies = JSON.parse(read(ROOT, 'campaigns/anomalies.json'))
  data.matrix = JSON.parse(read(ROOT, 'campaigns/case_matrix.json'))
  data.caseIds = data.cases.map((c) => c.id)
  data.tabs = pages.tabs

  data.docs = collect(ROOT)
  const byFile = new Map(data.docs.flatMap((d) => Object.values(d.files).map((f) => [f, d])))
  const broken = []
  const context = { root: ROOT, byFile, broken }
  for (const d of data.docs) d.titles = Object.fromEntries(['fr', 'en'].map((l) => [l, render(read(ROOT, fileFor(d, l))).title || d.key]))
  for (const s of data.studies) {
    const report = s.reports.find((r) => r.startsWith('RAPPORT'))
    if (!s.question && report) s.reportTitle = render(read(ROOT, `campaigns/results/${s.folder}/${report}`)).title
  }

  data.diagrams = {}
  data.architecture = {}
  data.ladder = {}
  data.contrasts = science.contrasts(ROOT)
  data.guardValue = science.guardValue(ROOT)
  data.fourArms = science.fourArms(ROOT)
  data.stated = science.fourArms(ROOT, science.STATED)
  data.caseSections = {}
  for (const lang of ['fr', 'en']) {
    data.diagrams[lang] = SECTIONS.map((section) => ({
      ...section,
      items: data.docs.filter((d) => d.section === section.id).flatMap((d) => diagramsOf(read(ROOT, fileFor(d, lang))).map((x) => {
        const deep = x.heading && x.heading.level > 1 && !d.key.startsWith('docs/campaigns/cases/')
        const title = deep ? x.heading.text : d.titles[lang]
        return { key: d.key, title, anchor: deep ? x.heading.id : '', html: diagram(x.source, title) }
      })),
    })).filter((g) => g.items.length)
    data.architecture[lang] = diagram(diagramsOf(read(ROOT, lang === 'fr' ? 'README.fr.md' : 'README.md'))[0].source, 'Swarm-Lite')
    const ladder = diagramsOf(read(ROOT, `docs/orchestration.${lang}.md`)).find((x) => /échelle de preuve|evidence ladder|ladder/i.test(x.heading?.text ?? ''))
    if (!ladder) throw new Error(`docs/orchestration.${lang}.md: evidence ladder not found`)
    data.ladder[lang] = diagram(ladder.source, ladder.heading.text)
  }

  const revision = run('git', ['rev-parse', 'HEAD'])
  const written = new Map()
  const put = (name, content) => {
    mkdirSync(path.dirname(path.join(DIST, name)), { recursive: true })
    writeFileSync(path.join(DIST, name), content)
    if (name.endsWith('.html')) written.set(name, content)
  }
  for (const t of Object.values(T)) {
    const index = []
    const add = (make, p, kind) => {
      const up = '../'.repeat(p.split('/').length)
      const page = make(up)
      if (page.path !== p) throw new Error(`page path ${page.path} differs from ${p}`)
      put(`${t.lang}/${p}index.html`, frame(t, page, up, revision))
      if (kind) index.push({ p, k: kind, t: page.title, h: page.search?.headings.slice(1).map((h) => [h.text, h.id]) ?? [], x: (page.search?.text ?? '').slice(0, 6000) })
    }
    add((up) => pages.home(t, data, up), '')
    add((up) => pages.handles(t, data, up), 'handles/', t.nav.handles)
    add((up) => dashboard(t, data, up), 'dashboard/', t.nav.dashboard)
    add((up) => pages.campaigns(t, data, up), 'campaigns/', t.nav.campaigns)
    add((up) => anomalies(t, data, up, context), 'anomalies/', t.nav.campaigns)
    add((up) => pages.cases(t, data, up), 'cases/', t.nav.cases)
    add((up) => science.overview(t, data, up), 'science/', t.nav.science)
    add((up) => science.hypotheses(t, data, up), 'science/hypotheses/', t.nav.science)
    add((up) => science.method(t, data, up, context), 'science/method/', t.nav.science)
    add((up) => science.references(t, data, up, context, revision), 'science/references/', t.nav.science)
    add((up) => pages.diagrams(t, data, up), 'diagrams/', t.nav.diagrams)
    add((up) => pages.docsIndex(t, data, up), 'docs/', t.nav.docs)
    for (const s of data.studies) add((up) => pages.study(t, data, s, up), pages.studyPath(s), t.nav.campaigns)
    for (const c of data.campaigns.filter((x) => x.declared)) add((up) => pending(t, data, c, up), `campaigns/${c.id}/`, t.nav.campaigns)
    for (const c of data.cases) add((up) => { data.caseSections[t.lang] = caseSections(t.lang, up, context); return pages.casePage(t, data, c, up) }, `cases/${c.id}/`, t.nav.cases)
    for (const d of data.docs) add((up) => pages.docPage(t, data, d, up, context), `docs/${d.key}/`, t.nav.docs)
    put(`${t.lang}/search.json`, JSON.stringify(index))
  }
  // A complement (redone trials, witnesses) had its own page: its address leads to the campaign it belongs to.
  for (const s of data.studies) for (const f of s.folders.slice(1)) for (const lang of ['fr', 'en']) {
    const to = `../${s.id}/`
    mkdirSync(path.join(DIST, lang, 'campaigns', f.replace('swarm-lite-', '')), { recursive: true })
    writeFileSync(path.join(DIST, lang, 'campaigns', f.replace('swarm-lite-', ''), 'index.html'), `<!doctype html><html lang="${lang}"><head><meta charset="utf-8"><title>Swarm-Lite</title><meta http-equiv="refresh" content="0; url=${to}"></head><body><p><a href="${to}">${e(s.id)}</a></p></body></html>`)
  }
  put('index.html', `<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Swarm-Lite</title><script src="assets/entry.js"></script><meta http-equiv="refresh" content="1; url=fr/"></head><body><p><a href="fr/">Français</a> · <a href="en/">English</a></p></body></html>`)
  put('.nojekyll', '')

  cpSync(path.join(SITE, 'assets'), path.join(DIST, 'assets'), { recursive: true })
  const modules = path.join(SITE, 'node_modules')
  cpSync(path.join(modules, 'mermaid/dist/mermaid.min.js'), path.join(DIST, 'assets/vendor/mermaid.min.js'))
  cpSync(path.join(modules, 'mermaid/LICENSE'), path.join(DIST, 'assets/vendor/mermaid.LICENSE'))
  for (const [from, to] of [['@fontsource-variable/archivo/files/archivo-latin-wdth-normal.woff2', 'archivo.woff2'], ['@fontsource/jetbrains-mono/files/jetbrains-mono-latin-400-normal.woff2', 'jetbrains-mono.woff2']]) {
    cpSync(path.join(modules, from), path.join(DIST, 'assets/fonts', to))
    cpSync(path.join(modules, from.split('/').slice(0, 2).join('/'), 'LICENSE'), path.join(DIST, 'assets/fonts', `${to}.LICENSE`))
  }

  const problems = [...new Set([...broken, ...brokenLinks(written)])]
  if (problems.length) throw new Error(`${problems.length} broken links:\n${problems.join('\n')}`)
  console.log(`${written.size} pages, ${readdirSync(path.join(DIST, 'data/episodes')).length} episode files, revision ${revision.slice(0, 10)}`)
}

if (process.argv[1] === fileURLToPath(import.meta.url)) build()
