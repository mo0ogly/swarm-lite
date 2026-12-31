/**
 * The two scales of the site, kept apart on sight and never carried by colour alone.
 *
 * Verdict, a filled tag: what a comparison established. State, an outlined pill: where a campaign stands. The opinion of the audit of
 * 23 December is a third thing and is written as plain text, without a colour of its own.
 */
import { escapeHtml as e } from './markdown.mjs'

const svg = (shape) => `<svg viewBox="0 0 12 12" width="11" height="11" aria-hidden="true" focusable="false">${shape}</svg>`
const ring = '<circle cx="6" cy="6" r="4.6" fill="none" stroke="currentColor" stroke-width="1.6"/>'
const ICONS = {
  gain: svg('<path d="M6 1.2 11.2 10.6H.8z" fill="currentColor"/>'),
  open: svg('<circle cx="6" cy="6" r="4.2" fill="none" stroke="currentColor" stroke-width="2.2"/>'),
  none: svg('<path d="M1.5 6h9" stroke="currentColor" stroke-width="2.4"/>'),
  harm: svg('<path d="M6 10.8.8 1.4h10.4z" fill="currentColor"/>'),
  prepared: svg(`${ring}<path d="M6 6V1.4A4.6 4.6 0 0 1 10.6 6z" fill="currentColor"/>`),
  queued: svg(`${ring}<path d="M6 1.4a4.6 4.6 0 0 1 0 9.2z" fill="currentColor"/>`),
  running: svg('<path d="M2 .9 11 6l-9 5.1z" fill="currentColor"/>'),
  published: svg('<circle cx="6" cy="6" r="5.3" fill="currentColor"/>'),
  superseded: svg(`${ring}<path d="M2.6 9.4 9.4 2.6" stroke="currentColor" stroke-width="1.6"/>`),
}
ICONS.same = svg('<path d="M1.5 4h9M1.5 8h9" stroke="currentColor" stroke-width="1.8"/>')
export const VERDICTS = ['gain', 'open', 'none', 'harm']
export const STATES = ['prepared', 'queued', 'running', 'published', 'superseded']
/** Words of the data (register, series) that are shown with the colour of another verdict: nothing was tested, so nothing is established. */
const SHOWN = { no_verdict: 'none', described: 'none' }

/** Verdict tag. `word` replaces the usual word when the page must be more precise. Throws on an unknown verdict. */
export function verdict(t, key, word) {
  const shown = SHOWN[key] ?? key
  if (!VERDICTS.includes(shown) && shown !== 'same') // "same": an equivalence within a margin, read in one report only
     throw new Error(`unknown verdict ${key}`)
  return `<span class="tag v-${shown}" title="${e(t.verdictHelp[key] ?? t.verdictHelp[shown])}">${ICONS[shown]}<span>${e(word ?? t.verdicts[key])}</span></span>`
}

/** State pill of a campaign. `date` is written out for a state that is declared, not read from the published files. */
export function state(t, key, date = '') {
  if (!STATES.includes(key)) throw new Error(`unknown state ${key}`)
  return `<span class="state st-${key}" title="${e(t.progressHelp[key])}">${ICONS[key]}<span>${e(t.progress[key])}${date ? ` · ${e(date)}` : ''}</span></span>`
}

/** How a defect is known, as a word with its meaning. */
export const evidence = (t, key) => `<span title="${e(t.evidenceHelp[key])}">${e(t.evidence[key])}</span>`

/** Opinion of the audit, in plain text. */
export const audit = (t, key) => `<span class="audit" title="${e(t.classHelp[key])}">${key === 'unrated' ? e(t.classes.unrated) : `${e(t.auditOf)} ${e(t.classes[key].toLowerCase())}`}</span>`

/** Reading key shown above the lists: the four verdicts with their meaning, and what the word "not established" does not say. */
export const verdictKey = (t) => `<div class="key"><dl>${VERDICTS.map((k) => `<div><dt>${verdict(t, k)}</dt><dd>${e(t.verdictHelp[k])}</dd></div>`).join('')}</dl></div>`
export const stateKey = (t) => `<div class="key"><dl>${STATES.map((k) => `<div><dt>${state(t, k)}</dt><dd>${e(t.progressHelp[k])}</dd></div>`).join('')}</dl></div>`
