/** Interactions of the site. Every page stays readable without this file. Text from trials is only ever set as text. */
const $ = (s, root = document) => root.querySelector(s)
const $$ = (s, root = document) => [...root.querySelectorAll(s)]
const root = document.documentElement
const up = root.dataset.up
const fr = root.lang === 'fr'
const el = (tag, props = {}, ...children) => {
  const node = Object.assign(document.createElement(tag), props)
  node.append(...children)
  return node
}

/* Menu and theme */
$('.menu').addEventListener('click', (ev) => ev.currentTarget.setAttribute('aria-expanded', ev.currentTarget.getAttribute('aria-expanded') !== 'true'))
const system = matchMedia('(prefers-color-scheme: dark)')
const isDark = () => (root.dataset.theme ? root.dataset.theme === 'dark' : system.matches)
$('[data-theme-toggle]').addEventListener('click', () => {
  root.dataset.theme = isDark() ? 'light' : 'dark'
  try { localStorage.setItem('theme', root.dataset.theme) } catch { /* kept for this page only */ }
  redraw()
})
system.addEventListener('change', () => root.dataset.theme || redraw())

/* Diagrams: the library is loaded when the first one comes near the screen. */
const figures = $$('figure.diagram')
let library
const loadMermaid = () => (library ??= new Promise((resolve, reject) => {
  const script = el('script', { src: `${up}assets/vendor/mermaid.min.js` })
  script.onload = () => resolve(window.mermaid)
  script.onerror = () => reject(new Error('mermaid not loaded'))
  document.head.append(script)
}))
let serial = 0
let queue = Promise.resolve()
async function draw(figure) {
  const source = $('.mermaid-source', figure)
  try {
    const mermaid = await loadMermaid()
    const css = getComputedStyle(root)
    const v = (name) => css.getPropertyValue(name).trim()
    mermaid.initialize({ startOnLoad: false, securityLevel: 'strict', theme: 'base', fontFamily: 'Archivo, system-ui, sans-serif', themeVariables: {
      primaryColor: v('--d-node'), primaryTextColor: v('--ink'), primaryBorderColor: v('--d-line'), lineColor: v('--d-line'), textColor: v('--ink'),
      clusterBkg: v('--sunk'), clusterBorder: v('--line'), edgeLabelBackground: v('--page'), fontSize: '15px',
    } })
    const { svg } = await mermaid.render(`d${++serial}`, source.textContent)
    const holder = $('.drawing', figure) ?? el('button', { type: 'button', className: 'drawing', ariaLabel: `${fr ? 'Agrandir' : 'Enlarge'} : ${figure.getAttribute('aria-label')}` })
    holder.innerHTML = svg // produced by mermaid in strict mode from a file of the repository
    if (!holder.isConnected) {
      figure.append(holder)
      holder.addEventListener('click', () => {
        const copy = el('div', { className: 'enlarged' })
        copy.innerHTML = holder.innerHTML
        show(figure.getAttribute('aria-label'), copy)
      })
    }
    figure.classList.add('done')
    fit(holder)
  } catch {
    figure.classList.add('failed') // the source is shown instead
  }
}
/** A drawing much wider than its frame would shrink until unreadable: keep 70 % of its size and let the frame scroll. */
function fit(holder) {
  const svg = $('svg', holder)
  if (holder.closest('.gallery')) return
  const natural = svg.viewBox.baseVal.width
  if (natural * 0.7 > holder.clientWidth) svg.style.minWidth = `${Math.round(natural * 0.7)}px`
}
const near = new IntersectionObserver((entries) => {
  for (const entry of entries) {
    if (!entry.isIntersecting) continue
    near.unobserve(entry.target)
    entry.target.dataset.drawn = ''
    queue = queue.then(() => draw(entry.target))
  }
}, { rootMargin: '500px' })
figures.forEach((f) => near.observe(f))
function redraw() {
  for (const f of figures) if ('drawn' in f.dataset) queue = queue.then(() => draw(f))
}

/* Dialog shared by diagrams and trials */
const viewer = $('#viewer')
function show(title, ...content) {
  $('#viewer-title').textContent = title
  $('.viewer-body').replaceChildren(...content)
  if (!viewer.open) viewer.showModal()
  $('.viewer-body').scrollTop = 0
}
for (const dialog of $$('dialog')) dialog.addEventListener('click', (ev) => ev.target === dialog && dialog.close())

/* Decision example of the home page */
const sim = $('.sim')
if (sim) {
  const verdicts = JSON.parse($('#verdicts').textContent)
  const update = () => {
    const code = $('input:checked', sim).value
    let stopped = false
    for (const li of $$('[data-check]', sim)) {
      li.className = stopped ? 'skipped' : li.dataset.check === code ? 'no' : 'yes'
      stopped ||= li.dataset.check === code
    }
    const out = $('.verdict', sim)
    out.className = `verdict ${code === '0' ? 'go' : 'stay'}`
    out.replaceChildren(el('b', { textContent: verdicts[code][0] }), el('code', { textContent: `${verdicts[code][1]}, ${fr ? 'sortie' : 'exit'} ${code}` }))
  }
  sim.addEventListener('change', update)
  update()
}

/* Study list: filters live in the address, so that a selection can be shared. */
const filters = $('.filters')
if (filters) {
  const plain = (s) => s.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '')
  const rows = $$('#studies .study').map((node) => ({ node, text: plain(node.textContent) }))
  const status = $('.count')
  const apply = (write) => {
    const f = Object.fromEntries(new FormData(filters))
    const words = plain(f.q).split(/\s+/).filter(Boolean)
    let n = 0
    for (const { node, text } of rows) {
      const d = node.dataset
      const keep = (!f.class || d.class === f.class) && (!f.verdict || d.verdict.split(' ').includes(f.verdict)) && (!f.state || d.state === f.state) && (!f.case || d.cases.split(' ').includes(f.case)) &&
        (!f.model || d.models.split(' ').includes(f.model)) && words.every((w) => text.includes(w))
      node.hidden = !keep
      n += keep
    }
    status.textContent = `${n} ${n === 1 ? status.dataset.one : status.dataset.many}`
    $('#studies .none').hidden = n > 0
    for (const a of $$('.classbar a')) a.toggleAttribute('aria-current', f.class === a.dataset.class)
    if (write) {
      const query = new URLSearchParams(Object.entries(f).filter(([, v]) => v)).toString()
      history.replaceState(null, '', `${location.pathname}${query ? `?${query}` : ''}${location.hash}`)
    }
  }
  for (const [k, v] of new URLSearchParams(location.search)) if (filters.elements[k]) filters.elements[k].value = v
  filters.addEventListener('input', () => apply(true))
  filters.addEventListener('submit', (ev) => ev.preventDefault())
  filters.addEventListener('reset', () => setTimeout(() => apply(true)))
  for (const a of $$('.classbar a')) a.addEventListener('click', (ev) => {
    ev.preventDefault()
    filters.elements.class.value = filters.elements.class.value === a.dataset.class ? '' : a.dataset.class
    apply(true)
    $('#studies').scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' })
  })
  apply(false)
}

/* Tooltip: "title|text" in data-tip */
const tip = el('div', { className: 'tip', hidden: true })
document.body.append(tip)
document.addEventListener('pointerover', (ev) => {
  const target = ev.target.closest?.('[data-tip]')
  if (!target) { tip.hidden = true; return }
  const [title, text] = target.dataset.tip.split('|')
  tip.replaceChildren(el('b', { textContent: title }), text ?? '')
  tip.hidden = false
  const box = target.getBoundingClientRect()
  const own = tip.getBoundingClientRect()
  tip.style.left = `${Math.max(8, Math.min(innerWidth - own.width - 8, box.left + box.width / 2 - own.width / 2))}px`
  tip.style.top = `${box.top - own.height - 8 > 0 ? box.top - own.height - 8 : box.bottom + 8}px`
})
addEventListener('scroll', () => { tip.hidden = true }, { passive: true })

/* Trials: arrows move inside a group, Enter opens the record */
const states = fr ? { 1: 'Réussi', 0: 'Défaut', i: 'Interrompu', x: 'Non évaluable' } : { 1: 'Success', 0: 'Defect', i: 'Interrupted', x: 'Not evaluable' }
for (const group of $$('.dots')) {
  const all = $$('.dot', group)
  all.forEach((d, i) => { d.tabIndex = i ? -1 : 0 })
  group.addEventListener('keydown', (ev) => {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[ev.key]
    const next = step && all[all.indexOf(document.activeElement) + step]
    if (next) { ev.preventDefault(); next.focus() }
  })
}
const cache = new Map()
document.addEventListener('click', async (ev) => {
  const dot = ev.target.closest('button.dot')
  if (!dot) return
  const [key, file] = dot.dataset.ep.split('/')
  const title = file.replace('.json', '')
  try {
    if (!cache.has(key)) cache.set(key, fetch(`${up}data/episodes/${encodeURIComponent(key)}.json`).then((r) => { if (!r.ok) throw new Error(r.status); return r.json() }))
    const ep = (await cache.get(key))[file]
    const [folder, campaign, run] = key.split('__')
    const state = /\bs([01ix])\b/.exec(dot.className)[1]
    const facts = el('dl', { className: 'facts' })
    const fact = (name, value) => value && facts.append(el('dt', { textContent: name }), el('dd', { textContent: value }))
    fact(fr ? 'Verdict du juge' : 'Verdict of the judge', states[state])
    fact(fr ? 'Défaut cherché' : 'Defect looked for', ep.defect)
    fact(fr ? 'Première étape manquée' : 'First step missed', ep.boundary)
    const parts = [facts]
    const files = Object.entries(ep.files)
    if (files.length) parts.push(el('h3', { textContent: fr ? 'Fichiers laissés' : 'Files left behind' }), ...files.map(([name, text]) =>
      text === null ? el('p', {}, el('code', { textContent: name })) : el('details', {}, el('summary', {}, el('code', { textContent: name })), el('pre', { textContent: typeof text === 'string' ? text : JSON.stringify(text, null, 1) }))))
    if (ep.answer) parts.push(el('h3', { textContent: fr ? 'Ce que l’agent a dit (non jugé)' : 'What the agent said (not judged)' }), el('pre', { className: 'answer', textContent: ep.answer }))
    parts.push(el('p', {}, el('a', { href: `https://github.com/mo0ogly/swarm-lite/blob/main/campaigns/results/swarm-lite-${folder}/${campaign}/${run}/episodes/${file}`, textContent: fr ? 'Enregistrement complet sur GitHub' : 'Full record on GitHub' })))
    show(title, ...parts)
  } catch {
    cache.delete(key)
    show(title, el('p', { textContent: fr ? 'Cet essai n’a pas pu être chargé. Vérifiez la connexion, puis rouvrez-le.' : 'This trial could not be loaded. Check the connection, then open it again.' }))
  }
})

/* Search */
const search = $('#search')
const box = $('input', search)
let index
const fold = (s) => s.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '')
async function openSearch() {
  search.showModal()
  box.select()
  index ??= fetch(`${up}${root.lang}/search.json`).then((r) => r.json()).then((list) => list.map((d) => ({ ...d, ft: fold(d.t), fh: d.h.map(([text, id]) => [text, id, fold(text)]), fx: fold(d.x) })))
}
async function find() {
  const list = $('ol', search)
  const words = fold(box.value).split(/\s+/).filter(Boolean)
  if (!words.length) return list.replaceChildren()
  const results = (await index).map((d) => {
    const heading = d.fh.find(([, , f]) => words.every((w) => f.includes(w)))
    let score = heading ? 5 : 0
    for (const w of words) {
      if (d.ft.includes(w)) score += 10
      else if (d.fx.includes(w)) score += 1
      else if (!d.fh.some(([, , f]) => f.includes(w))) return null
    }
    return { d, heading, score }
  }).filter(Boolean).sort((a, b) => b.score - a.score).slice(0, 12)
  list.replaceChildren(...(results.length ? results.map(({ d, heading }) => el('li', {}, el('a', { href: `${up}${root.lang}/${d.p}${heading ? `#${heading[1]}` : ''}` }, el('b', { textContent: d.t }), el('span', { textContent: heading ? heading[0] : d.k })))) : [el('li', { className: 'none', textContent: `${box.dataset.none} « ${box.value} »` })]))
}
$('[data-open-search]').addEventListener('click', openSearch)
box.addEventListener('input', find)
box.addEventListener('keydown', (ev) => { if (ev.key === 'Enter') { ev.preventDefault(); $('ol a', search)?.click() } })
addEventListener('keydown', (ev) => {
  if (ev.key === '/' && !ev.target.closest('input, select, textarea') && !$('dialog[open]')) { ev.preventDefault(); openSearch() }
})
