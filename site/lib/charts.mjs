/** Server-side figures. Every rate comes with its numbers: a small sample must look small. */
import { escapeHtml as e } from './markdown.mjs'

/** Wilson 95 % interval of k successes out of n, as [low, high]. Returns [0, 1] when n is 0. */
export function wilson(k, n) {
  if (!n) return [0, 1]
  const z = 1.959964, p = k / n, d = 1 + (z * z) / n
  const mid = (p + (z * z) / (2 * n)) / d
  const half = (z * Math.sqrt((p * (1 - p)) / n + (z * z) / (4 * n * n))) / d
  return [Math.max(0, mid - half), Math.min(1, mid + half)]
}

const pct = (x) => `${+(x * 100).toFixed(1)}%`

/** Successes and trials of a list of episode rows. Interrupted and not evaluable trials are outside n. */
export function tally(rows) {
  const judged = rows.filter((r) => r[2] === 0 || r[2] === 1)
  return { ok: judged.filter((r) => r[2] === 1).length, n: judged.length, out: rows.length - judged.length }
}

/** Interval bar with its point, on a 0 to 100 % track. */
export function interval({ ok, n }) {
  if (!n) return ''
  const [lo, hi] = wilson(ok, n)
  return `<span class="interval" aria-hidden="true"><i style="left:${pct(lo)};width:${pct(hi - lo)}"></i><b style="left:${pct(ok / n)}"></b></span>`
}

/** One mark per trial. Shape carries the state as well as colour. `data-ep` opens the trial (assets/episodes.js). */
export function dots(rows, t) {
  return `<span class="dots">${rows
    .map(([, , state, , , file, key]) => `<button type="button" class="dot s${state}" data-ep="${e(key)}/${e(file)}" aria-label="${e(`${t.states[state]}, ${file.replace('.json', '')}`)}"></button>`)
    .join('')}</span>`
}

/** Strip comparing up to three arms on one track. `marks`: [{role, ok, n, name}]. */
export function strip(marks) {
  const at = new Map()
  return `<span class="strip">${marks
    .map((m) => {
      const x = m.ok / m.n
      const row = at.get(x) ?? 0
      at.set(x, row + 1)
      return `<i class="m-${m.role}" style="left:${pct(x)};--row:${row}"></i>`
    })
    .join('')}</span>`
}
