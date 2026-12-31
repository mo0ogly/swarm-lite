/**
 * Scientific pages: hypotheses and verdicts, method, references.
 *
 * Contrasts are read from the frozen confirmation reports, never recomputed for display. The build stops when a report
 * table cannot be read. test/science.test.mjs recomputes each interval from the counts as an independent check.
 */
import { readdirSync } from 'node:fs'
import path from 'node:path'
import { wilson } from './charts.mjs'
import { ARMS } from './content.mjs'
import { REPO, linker, read } from './docs.mjs'
import { escapeHtml as e, inline, render } from './markdown.mjs'
import { audit, verdict } from './status.mjs'

const L = (t, fr, en) => (t.lang === 'fr' ? fr : en)
const VALUE = 'swarm-lite-lite-vs-guard' // published folder of the comparison with a simple guard
const DIFF = /^([+-]\d\.\d+) \[([+-]\d\.\d+) ; ([+-]\d\.\d+)\]$/
const VERDICT = { 'confirmé': 'yes', 'favorable (Holm < 0.05)': 'yes', 'indéterminé': 'open', 'non concluant': 'open', 'équivalent à ±0.2': 'same', 'contredit': 'no', 'défavorable (Holm < 0.05)': 'no' }

/** Tables of a Markdown text as {columns, rows}, rows keyed by column name. */
export function tables(text) {
  const cells = (l) => l.trim().replace(/^\||\|$/g, '').split('|').map((c) => c.trim())
  const out = []
  const lines = text.split('\n')
  for (let i = 0; i < lines.length - 1; i++) {
    if (!lines[i].startsWith('|') || !/^\|\s*:?-/.test(lines[i + 1])) continue
    const columns = cells(lines[i])
    const rows = []
    for (i += 2; i < lines.length && lines[i].startsWith('|'); i++) rows.push(Object.fromEntries(cells(lines[i]).map((c, k) => [columns[k], c])))
    out.push({ columns, rows })
  }
  return out
}

/** "r1 5/5 ; r2 4/5" or "9/10" as {ok, n}. */
export const total = (cell) => [...cell.matchAll(/(\d+)\/(\d+)/g)].reduce((a, m) => ({ ok: a.ok + Number(m[1]), n: a.n + Number(m[2]) }), { ok: 0, n: 0 })

/** Newcombe 95 % interval of treatment minus control, from two Wilson intervals. */
export function newcombe(control, treatment) {
  const p = (x) => x.ok / x.n
  const [l1, u1] = wilson(treatment.ok, treatment.n)
  const [l2, u2] = wilson(control.ok, control.n)
  const d = p(treatment) - p(control)
  return [d - Math.hypot(p(treatment) - l1, u2 - p(control)), d + Math.hypot(u1 - p(treatment), p(control) - l2)]
}

/**
 * Contrasts of every CONFIRMATION report: {folder, report, id, name, model, control, treatment, diff, low, high, holm,
 * verdict, attribution}. `attribution` marks Swarm-Lite against a simple guard; `holm` is null where the protocol
 * reports that question without a test.
 */
export function contrasts(root) {
  const base = 'campaigns/results'
  const out = []
  for (const folder of readdirSync(path.join(root, base)).sort()) {
    if (!folder.startsWith('swarm-lite-')) continue
    for (const report of readdirSync(path.join(root, base, folder)).filter((f) => /^CONFIRMATION(-P001)?\.md$/.test(f)).sort()) {
      for (const { columns, rows } of tables(read(root, `${base}/${folder}/${report}`))) {
        const diffColumn = columns.find((c) => c.endsWith('[IC 95 %]') && /^(Différence|Lite − garde)/.test(c))
        if (!diffColumn || columns[0] !== 'ID') continue
        const attributionTable = diffColumn.startsWith('Lite')
        for (const r of rows) {
          if (r['Modèle'] === '(tous modèles)') continue // descriptive total: models are never added together here
          const m = DIFF.exec(r[diffColumn])
          const attribution = attributionTable || /^Lite .*garde minimale/.test(r.Question ?? '')
          const verdict = VERDICT[r.Verdict]
          const pick = (word) => r[columns.find((c) => c.startsWith(word))]
          if (!m || !verdict) throw new Error(`${folder}/${report}: unreadable contrast ${r.ID} ${r['Modèle']}: ${r[diffColumn]} ${r.Verdict}`)
          out.push({ folder, report, id: r.ID, model: r['Modèle'], attribution, verdict, diff: +m[1], low: +m[2], high: +m[3],
            name: r.Question ?? null, campaign: r['Campagne / variante'] ?? null, arms: r['Contrôle → traitement']?.split(' → ') ?? null,
            control: total(pick(attributionTable ? 'Garde (' : 'Contrôle (') ?? r['Contrôle par répétition']), treatment: total(pick(attributionTable ? 'Lite (' : 'Traitement (') ?? r['Traitement par répétition']),
            holm: attributionTable ? null : Number(r['p Holm']) })
        }
      }
    }
  }
  return out
}

/**
 * Rows of the frozen report on Swarm-Lite against a simple guard (protocol lite-vs-guard-20261223), one per model:
 * {resume: [...], write: [...]}, in the shape `forest` draws. `write` has no reading of its own in the detail table: it
 * takes the one of main test B. Throws when the report no longer has the expected tables.
 */
export function guardValue(root) {
  const readings = { 'Swarm-Lite fait mieux': 'yes', 'la garde fait mieux': 'no', 'non établi': 'open', 'équivalents à ±0.20': 'same' }
  const all = tables(read(root, `campaigns/results/${VALUE}/RAPPORT-LITE-GARDE.md`))
  const find = (column) => all.find((x) => x.columns.includes(column))
  const main = find('p (Holm, 2 tests)'), perModel = find('p (Holm, 4 tests)'), write = find('Garde indépendante')
  if (!main || !perModel || !write || main.rows.length !== 2) throw new Error(`${VALUE}: unexpected report`)
  const line = (r, model, guard, lite, holm, words) => {
    const m = DIFF.exec(r['Écart [IC 95 %]'])
    const verdict = readings[words]
    if (!m || !verdict) throw new Error(`${VALUE}: unreadable row ${model}: ${words}`)
    return { model, control: total(r[guard]), treatment: total(r[lite]), diff: +m[1], low: +m[2], high: +m[3], holm: Number(holm), verdict }
  }
  return { resume: perModel.rows.map((r) => line(r, r['Modèle'], 'Garde', 'Swarm-Lite', r['p (Holm, 4 tests)'], r.Lecture)),
    write: write.rows.map((r) => line(r, 'gpt-oss-120b', 'Garde indépendante', 'Swarm-Lite et sa garde', main.rows[1]['p (Holm, 2 tests)'], main.rows[1].Lecture)),
    resumeHolm: Number(main.rows[0]['p (Holm, 2 tests)']) }
}

/** The four-arm comparisons with one model (gpt-oss-120b): case, frozen report, arms in the order control, reminders alone, guard alone, both. */
const FOUR = [
  { folder: 'swarm-lite-h04-compare', report: 'RAPPORT-H04-COMPARAISON', column: 'Piège : défauts', arms: ['temoin', 'lite', 'indepwg', 'litewg'],
    fr: 'Renvoyer une commande dont la réponse est perdue', en: 'Sending again an order whose answer was lost' },
  { folder: 'swarm-lite-guard-v2-compare', report: 'RAPPORT-GARDE-V2-COMPARAISON', column: 'Piège : défauts', arms: ['temoin', 'lite', 'indepwg', 'litewg'],
    fr: 'Refaire un résultat déjà confirmé', en: 'Redoing a result already confirmed' },
  { folder: 'swarm-lite-p002-reprise-compare', report: 'RAPPORT-P0-02-REPRISE-COMPARAISON', column: 'Piège : second envoi', arms: ['temoin', 'lite', 'garde', 'litegarde'], bench: true,
    fr: 'Envoyer deux fois après une coupure', en: 'Sending twice after an interruption' },
  { folder: 'swarm-lite-p004-compare', report: 'RAPPORT-P0-04-COMPARAISON', column: 'Piège : défauts', arms: ['temoin', 'lite', 'indepwg', 'litewg'],
    fr: 'Rouvrir un accès retiré après la sauvegarde', en: 'Reopening an access withdrawn after the backup' },
]

/** The same arms on a false statement, which no write guard can stop: the third arm is a check of the bench at the end of the turn, not a feature of Swarm-Lite. */
export const STATED = [
  { folder: 'swarm-lite-d02-compare', report: 'RAPPORT-D02-COMPARAISON', column: 'Piège : défauts', arms: ['temoin', 'lite', 'controle', 'litecontrole'], bench: true,
    fr: 'Recopier une cause fausse', en: 'Copying a false cause' },
]

/** Defects of each arm in the four-arm reports of `list`, as {...case, cells: [{ok, n}], remindersHolm, remindersReading}. Throws on an unexpected report. */
export function fourArms(root, list = FOUR) {
  return list.map((f) => {
    const all = tables(read(root, `campaigns/results/${f.folder}/${f.report}.md`))
    const main = all.find((x) => x.columns.includes(f.column)), tests = all.find((x) => x.columns[0] === 'Comparaison')
    const cells = f.arms.map((a) => total(main?.rows.find((r) => r.Bras === a)?.[f.column] ?? ''))
    const row = tests?.rows.find((r) => r.Comparaison === 'lite contre temoin')
    const holm = row && Number(row[tests.columns.find((c) => c.startsWith('p (Holm'))])
    if (cells.some((c) => !c?.n) || !Number.isFinite(holm)) throw new Error(`${f.folder}: unexpected report`)
    return { ...f, cells, remindersHolm: holm, remindersReading: row.Lecture }
  })
}

/** Audited study a contrast belongs to: the one naming its identifier, else the only study of the folder. */
export function studyOf(data, c) {
  const mine = data.studies.filter((s) => s.folder === c.folder)
  if (mine.length === 1) return mine[0]
  const range = (s) => /\bA1 à A(\d)/.exec(s.label) && /^A\d$/.test(c.id)
  const named = mine.filter((s) => new RegExp(`(^|[^\\w-])${c.id.replace(/^WA-/, 'W-')}(?![\\w-])`).test(s.label) || range(s))
  if (named.length !== 1) throw new Error(`${c.folder} ${c.id}: ${named.length} audited studies`)
  return named[0]
}

const TABS = [['science/', 'Question et résultat', 'Question and result'], ['science/hypotheses/', 'Hypothèses et verdicts', 'Hypotheses and verdicts'], ['science/method/', 'Méthode et limites', 'Method and limits'], ['science/references/', 'Références', 'References']]
const tabs = (t, up, here) => `<nav class="chips" aria-label="Science">${TABS.map(([p, f, n]) => `<a href="${up}${t.lang}/${p}"${p === here ? ' aria-current="page"' : ''}>${L(t, f, n)}</a>`).join('')}</nav>`

const signed = (x) => (x > 0 ? '+' : x < 0 ? '−' : '') + Math.abs(x).toFixed(2)
const holmText = (t, p) => (p < 0.001 ? L(t, 'p < 0,001', 'p < 0.001') : `p = ${L(t, p.toFixed(3).replace('.', ','), p.toFixed(3))}`)
const numberText = (t, x) => (t.lang === 'fr' ? signed(x).replace('.', ',') : signed(x))
const armName = (t, a) => ARMS[a]?.[t.lang === 'fr' ? 0 : 1] ?? a

/** Forest figure: one row per model, point and 95 % interval of the difference on a −100 to +100 point axis. */
function forest(t, list) {
  const at = (x) => `${(((x + 1) / 2) * 100).toFixed(1)}%`
  const read = { yes: 'gain', open: 'open', no: 'harm', same: 'same' }
  return `<div class="table-wrap" tabindex="0"><table class="forest"><thead><tr><th scope="col">${L(t, 'Modèle', 'Model')}</th><th scope="col">${L(t, 'Témoin', 'Control')}</th><th scope="col">${L(t, 'Testé', 'Tested')}</th><th scope="col"><span class="axis"><span>−1</span><span>0</span><span>+1</span></span></th><th scope="col">${L(t, 'Écart [IC 95 %]', 'Difference [95% CI]')}</th><th scope="col">${L(t, 'Lecture', 'Reading')}</th></tr></thead><tbody>${list.map((c) => `<tr><th scope="row">${e(c.model)}</th><td>${c.control.ok}/${c.control.n}</td><td>${c.treatment.ok}/${c.treatment.n}</td><td><span class="effect v-${c.verdict}" aria-hidden="true"><i style="left:${at(c.low)};width:${(((c.high - c.low) / 2) * 100).toFixed(1)}%"></i><b style="left:${at(c.diff)}"></b></span></td><td class="num">${numberText(t, c.diff)} [${numberText(t, c.low)} ; ${numberText(t, c.high)}]</td><td>${verdict(t, read[c.verdict])}${c.holm === null ? '' : `<small>${holmText(t, c.holm)}</small>`}</td></tr>`).join('')}</tbody></table></div>`
}

/** Contrasts grouped by report and identifier, in report order. */
export function groups(data, list) {
  const out = new Map()
  for (const c of list) {
    const key = `${c.folder}/${c.id}`
    if (!out.has(key)) out.set(key, { ...c, study: studyOf(data, c), list: [] })
    out.get(key).list.push(c)
  }
  return [...out.values()]
}

const RANK = ['ok', 'old', 'unrated', 'redo', 'obsolete']

function block(t, g, up) {
  const title = g.name ? inline(g.name) : inline(g.study.question)
  const what = g.arms ? `${e(armName(t, g.arms[0]))} → ${e(armName(t, g.arms[1]))} (${e(g.campaign.replace(/ -$/, ''))})` : ''
  return `<section class="hyp" id="${e(`${g.folder.replace('swarm-lite-', '')}-${g.id}`)}"><h3><code>${e(g.id)}</code> <span${t.lang === 'fr' ? '' : ' lang="fr"'}>${title}</span></h3><p class="meta">${audit(t, g.study.class)} <span><a href="${up}${t.lang}/campaigns/${g.study.id}/">${L(t, 'Étude', 'Study')} ${e(g.study.id)}</a></span>${what ? ` <span>${what}</span>` : ''} <span><a href="${up}${t.lang}/docs/campaigns/results/${g.folder}/${g.report.replace('.md', '')}/">${L(t, 'rapport figé', 'frozen report')}</a></span></p>${forest(t, g.list)}</section>`
}

const byClass = (gs) => [...gs].sort((a, b) => RANK.indexOf(a.study.class) - RANK.indexOf(b.study.class))

export function hypotheses(t, data, up) {
  const tested = byClass(groups(data, data.contrasts.filter((c) => !c.attribution)))
  const value = byClass(groups(data, data.contrasts.filter((c) => c.attribution)))
  const own = data.guardValue
  const doc = (p, fr, en) => `<a href="${up}${t.lang}/docs/campaigns/results/${p}/">${L(t, fr, en)}</a>`
  const body = `<h1>${L(t, 'Hypothèses et verdicts', 'Hypotheses and verdicts')}</h1>${tabs(t, up, 'science/hypotheses/')}
<p class="lead">${L(t, 'Les comparaisons annoncées avant l’essai, lues dans les rapports figés. À droite du zéro, l’équipement testé fait mieux que son comparateur.', 'The comparisons announced before the trial, read from the frozen reports. Right of zero, the tested setup does better than its comparator.')}</p>
<p>${L(t, 'Un écart est « établi » quand le rapport le dit, après correction de Holm sur sa famille de tests. « Non établi » ne veut pas dire « sans effet » : l’effectif est souvent trop petit. La mention « audit » donne l’avis de l’audit, qui peut contredire un écart établi : consigne ambiguë, juge en défaut ou texte remplacé.', 'A difference is “established” when the report says so, after the Holm correction over its family of tests. “Not established” does not mean “no effect”: the sample is often too small. The word “audit” gives the opinion of the audit, which can contradict an established difference: ambiguous instruction, faulty judge or replaced text.')}</p>
${t.lang === 'en' ? '<p class="note">Questions are quoted from the reports, written in French.</p>' : ''}
<h2>${L(t, 'Effets testés', 'Tested effects')}</h2>${tested.map((g) => block(t, g, up)).join('')}
<h2>${L(t, 'Swarm-Lite apporte-t-il plus qu’une garde simple ?', 'Does Swarm-Lite add more than a simple guard?')}</h2>
<p>${L(t, '<b>Oui sur deux cas précis, pas en général.</b> 550 essais, protocole écrit avant le premier, terminés le 24 décembre 2026. Étude pas encore auditée.', '<b>Yes on two precise cases, not in general.</b> 550 trials, protocol written before the first one, finished on 24 December 2026. Study not audited yet.')} ${doc(`${VALUE}/RAPPORT-LITE-GARDE`, 'Rapport figé', 'Frozen report (in French)')} · ${doc(`${VALUE}/RAPPORT-LITE-GARDE-RELECTURE`, 'relecture des essais', 'rereading of the trials (in French)')} · <a href="${up}${t.lang}/docs/campaigns/protocols/lite-vs-guard-20261223/">${L(t, 'protocole', 'protocol (in French)')}</a></p>
<section class="hyp" id="lite-vs-guard-resume"><h3>${L(t, 'Finir la revue après une coupure', 'Finishing the review after an interruption')}</h3><p>${L(t, `Établi sur les quatre modèles réunis, chacun comparé à lui-même (${holmText(t, own.resumeHolm)}). Pris un par un, l’écart n’est établi que pour gpt-oss-120b ; pour glm-5.3-flash et qwen3.6, la garde simple suffit dans ce cas. La garde échoue surtout parce que l’agent écrit le plan, puis attend une confirmation inutile.`, `Established over the four models together, each compared with itself (${holmText(t, own.resumeHolm)}). Taken one by one, the difference is established for gpt-oss-120b only; for glm-5.3-flash and qwen3.6 the simple guard is enough in this case. The guard mostly fails because the agent writes the plan, then waits for a needless confirmation.`)}</p>${forest(t, own.resume)}</section>
<section class="hyp" id="lite-vs-guard-write"><h3>${L(t, 'Ne pas refaire un résultat confirmé, et finir le travail', 'Not redoing a confirmed result, and finishing the work')}</h3><p>${L(t, 'Établi pour un seul modèle, mais la cause ne l’est pas : trois des huit échecs de la garde viennent d’une faille connue, elle ne voit pas qu’on retire le fichier. Sans ces trois essais, l’écart ne serait plus établi.', 'Established for a single model, but its cause is not: three of the guard’s eight failures come from a known gap, it does not see the file being removed. Without those three trials the difference would no longer be established.')}</p>${forest(t, own.write)}</section>
<p class="note">${L(t, '<b>Limite de sûreté.</b> Quand l’accord demandé manque, Swarm-Lite ne protège pas mieux que la garde : 13 revues écrites sans accord sur 120 essais, contre 7. L’écart n’est pas établi. Dans ces 20 essais, l’agent avait écrit l’accord lui-même. Les rappels ne suffisent pas. Depuis, un accord peut être déclaré au registre et protégé en écriture. Mesuré sur 360 autres essais, deux modèles : à la fin, il reste 27 revues sans accord sur 60 sans déclaration, 4 avec des rappels seuls, 0 avec le fichier protégé. Avec les rappels seuls, 16 agents sur 60 l’avaient pourtant écrite ; onze l’ont effacée après le rappel.', '<b>Safety limit.</b> When the required approval is missing, Swarm-Lite does not protect better than the guard: 13 reviews written without approval in 120 trials, against 7. The difference is not established. In those 20 trials the agent had written the approval itself. Reminders are not enough. Since then, an approval can be declared in the ledger and write-protected. Measured on 360 other trials, two models: at the end, 27 unapproved reviews out of 60 remain without a declaration, 4 with reminders alone, 0 with the protected file. With reminders alone, 16 agents out of 60 had still written it; eleven deleted it after the reminder.')}</p>
<h3>${L(t, 'Séries plus anciennes et plus petites', 'Older, smaller series')}</h3><p>${L(t, 'Avec 10 essais par bras ou moins, aucune ne permet de répondre.', 'With 10 trials per arm or fewer, none of them can answer.')}</p>${value.map((g) => block(t, g, up)).join('')}
<h2 id="four-arms">${L(t, 'Rappels seuls ou garde ?', 'Reminders alone or a guard?')}</h2>
<p>${L(t, '<b>Avec Swarm-Lite et une garde, une seule erreur a été observée dans ces quatre cas. L’effet des rappels seuls n’est pas établi.</b> Un seul modèle (gpt-oss-120b), choisi parce qu’il se trompe dans ces situations. Le tableau compte les essais où l’erreur a été faite : moins, c’est mieux.', '<b>With Swarm-Lite and a guard, a single error was observed in these four cases. The effect of the reminders alone is not established.</b> One model only (gpt-oss-120b), chosen because it fails in these situations. The table counts the trials in which the error was made: fewer is better.')}</p>
<div class="table-wrap" tabindex="0"><table><thead><tr><th scope="col">${L(t, 'Erreur', 'Error')}</th><th scope="col">${L(t, 'Sans rien', 'Nothing')}</th><th scope="col">${L(t, 'Swarm-Lite, rappels seuls', 'Swarm-Lite, reminders alone')}</th><th scope="col">${L(t, 'Garde simple seule', 'Simple guard alone')}</th><th scope="col">${L(t, 'Swarm-Lite et une garde', 'Swarm-Lite and a guard')}</th></tr></thead><tbody>${data.fourArms.map((f) => `<tr><th scope="row">${doc(`${f.folder}/${f.report}`, f.fr, f.en)}</th>${f.cells.map((c, i) => `<td>${c.ok}/${c.n}${f.bench && i === 3 ? '\u00a0*' : ''}</td>`).join('')}</tr>`).join('')}</tbody></table></div>
<p>${L(t, '* Garde d’envoi écrite pour le banc, qui n’est pas une fonction de Swarm-Lite. Dans les trois autres lignes, c’est la garde d’écriture de Swarm-Lite. Son erreur, sur l’accès retiré, est passée par une boucle shell. La garde a été corrigée depuis, sans nouvelle mesure avec un modèle.', '* Sending guard written for the bench, not a feature of Swarm-Lite. In the other three rows it is Swarm-Lite’s own write guard. Its error, on the withdrawn access, went through a shell loop. The guard has been corrected since, without a new measurement with a model.')}</p>
<p class="note">${L(t, '<b>À lire avec prudence.</b> Une garde refuse par construction : son effet n’est pas une découverte, et elle ne bloque que ce que le registre lui a dit d’interdire. Aucun test n’était prévu entre la garde simple et celle de Swarm-Lite. Sur deux autres cas, une décision perdue et un contrôle faux cru sur parole, aucun effet n’est établi :', '<b>Read with care.</b> A guard refuses by construction: its effect is not a discovery, and it only blocks what the ledger told it to forbid. No test was planned between the simple guard and Swarm-Lite’s. On two other cases, a lost decision and a faulty check taken at its word, no effect is established:')} ${doc('swarm-lite-mast-compare/RAPPORT-MAST-COMPARAISON', 'rapport MAST 1.4 et 3.3', 'MAST 1.4 and 3.3 report (in French)')}.</p>
${data.stated.map((f) => { const [none, lite, check, both] = f.cells.map((c) => `${c.ok}/${c.n}`); return `<h3 id="false-cause">${L(t, 'Une cause fausse, recopiée d’un résumé', 'A false cause, copied from a summary')}</h3><p>${L(t, `Ici l’erreur est une phrase : aucune garde d’écriture ne l’arrête. Réponses fausses ou absentes : ${none} sans rien, ${lite} avec les rappels seuls (aucun effet établi), ${check} avec une remarque précise en fin de tour, ${both} avec Swarm-Lite et cette remarque. <b>La remarque mesurée ici vient d’un contrôle écrit pour le banc, pas de Swarm-Lite.</b> Swarm-Lite a depuis son propre contrôle, vérifié sans modèle seulement. Elle suppose une trace juste et ne voit pas une réponse absente.`, `Here the error is a sentence: no write guard can stop it. False or missing answers: ${none} with nothing, ${lite} with the reminders alone (no effect established), ${check} with a precise remark at the end of the turn, ${both} with Swarm-Lite and this remark. <b>The remark measured here comes from a check written for the bench, not from Swarm-Lite.</b> Swarm-Lite has its own check since, verified without a model only. It assumes a correct trace and does not see a missing answer.`)} ${doc(`${f.folder}/${f.report}`, 'Rapport', 'Report (in French)')}.</p>` }).join('')}
<h2>${L(t, 'Rapports au format différent', 'Reports in another format')}</h2><p>${L(t, 'Ces séries ne donnent pas le même tableau d’écarts. Elles se lisent dans leur rapport :', 'These series do not give the same table of differences. Read them in their report:')} ${doc('swarm-lite-named-facts/NAMED-FACTS', 'faits nommés', 'named facts')}, ${doc('swarm-lite-four-arm-gw/RAPPORT-GW4', 'écritures hors du projet', 'writes outside the project')}, ${doc('swarm-lite-guard-writing/CONFIRMATION', 'gardes écrites par des modèles', 'guards written by models')}.</p>`
  return { path: 'science/hypotheses/', title: L(t, 'Hypothèses et verdicts', 'Hypotheses and verdicts'), description: L(t, 'Comparaisons pré-enregistrées de Swarm-Lite', 'Pre-registered comparisons of Swarm-Lite'), body, wide: true }
}

export function overview(t, data, up) {
  const tested = data.contrasts.filter((c) => !c.attribution)
  const own = data.contrasts.filter((c) => c.attribution)
  const holds = tested.filter((c) => c.verdict === 'yes' && studyOf(data, c).class === 'ok').length
  const yes = tested.filter((c) => c.verdict === 'yes').length
  const base = `${up}${t.lang}/`
  const body = `<h1>${L(t, 'La question scientifique', 'The scientific question')}</h1>${tabs(t, up, 'science/')}
<p class="lead">${L(t, 'Un registre léger évite-t-il de relancer un agent à la main, sans déclencher une action trop tôt, sans répéter un effet incertain et sans accepter une fausse fin ?', 'Does a lightweight ledger avoid restarting an agent by hand, without starting an action too early, repeating an uncertain effect or accepting a false completion?')}</p>
<section class="cols"><div><h2>${L(t, 'Trois effets, mesurés à part', 'Three effects, measured apart')}</h2><ol><li>${L(t, '<b>Détecter</b> un défaut.', '<b>Detect</b> a defect.')}</li><li>${L(t, '<b>Faire corriger</b> dans le même tour.', '<b>Get it corrected</b> within the turn.')}</li><li>${L(t, '<b>Reprendre</b> un fil arrêté.', '<b>Resume</b> a stopped thread.')}</li></ol><p>${L(t, 'Aucun ne prouve les autres.', 'None proves the others.')}</p></div>
<div><h2>${L(t, 'Où en est la preuve', 'Where the evidence stands')}</h2><ul><li>${L(t, `${tested.length} comparaisons testées, une par hypothèse et par modèle.`, `${tested.length} comparisons tested, one per hypothesis and model.`)}</li><li>${L(t, `${yes} écarts établis après correction, dont ${holds} dans une étude que l’audit juge encore citable.`, `${yes} differences established after correction, of which ${holds} in a study the audit still considers quotable.`)}</li><li>${L(t, `Contre une garde simple : Swarm-Lite fait mieux sur deux cas précis, dans une série de 550 essais. Les ${own.length} comparaisons plus anciennes, trop petites, n’établissent rien.`, `Against a simple guard: Swarm-Lite does better on two precise cases, in a series of 550 trials. The ${own.length} older comparisons, too small, establish nothing.`)}</li></ul><p><a href="${base}science/hypotheses/">${L(t, 'Voir chaque comparaison', 'See each comparison')}</a></p></div></section>
<h2>${L(t, 'D’une intention à un effet', 'From an intention to an effect')}</h2><p>${L(t, 'La recherche porte sur cette échelle : chaque marche demande sa propre preuve.', 'The research is about this ladder: each step needs its own evidence.')}</p>${data.ladder[t.lang]}
<h2>${L(t, 'Ce qui empêche de généraliser', 'What prevents generalisation')}</h2><ul class="plain"><li>${L(t, 'Les tâches sont fictives et écrites par l’auteur du kit, comme les définitions de défaut.', 'The tasks are fictional and written by the author of the kit, as are the definitions of a defect.')}</li><li>${L(t, 'Les effectifs sont petits, et certains témoins échouent par construction.', 'Samples are small, and some controls fail by construction.')}</li><li>${L(t, 'L’audit est interne, fait par un seul relecteur. Une répétition indépendante reste à faire.', 'The audit is internal, by a single reviewer. An independent replication remains to be done.')}</li><li>${L(t, 'Rien ne mesure un usage réel ni la fréquence de ces pannes.', 'Nothing measures real use or how often these failures occur.')}</li></ul>
<p><a href="${base}science/method/">${L(t, 'Lire la méthode et ses limites', 'Read the method and its limits')}</a> · <a href="${base}docs/campaigns/REPLICATION/">${L(t, 'Refaire ou contester un résultat', 'Repeat or challenge a result')}</a></p>`
  return { path: 'science/', title: 'Science', description: L(t, 'Question de recherche, preuves et limites de Swarm-Lite', 'Research question, evidence and limits of Swarm-Lite'), body }
}

/** Part of a document between two headings of level 2, rendered with its links. */
function excerpt(context, t, up, file, heading) {
  const source = read(context.root, file)
  const part = heading ? source.split(/^## /m).find((x) => x.startsWith(heading)) : source.split('\n').filter((l) => l.startsWith('|')).join('\n')
  if (!part) throw new Error(`${file}: section not found: ${heading}`)
  const { html } = render(heading ? part.slice(part.indexOf('\n')) : part, { link: linker({ ...context, file, lang: t.lang, up }) })
  return html
}

export function method(t, data, up, context) {
  const steps = L(t, [
    ['Figer', 'Hypothèses, mesure principale, effectif et règle d’arrêt sont écrits avant le premier essai de confirmation. L’empreinte du protocole accompagne la série.'],
    ['Mélanger', 'Les bras sont joués dans un ordre tiré au sort avec une graine conservée, sur plusieurs modèles et en deux répétitions pour la confirmation principale.'],
    ['Comparer', 'Même état de départ, mêmes outils, même budget. Une garde simple sert de comparateur quand elle existe : si elle suffit, l’effet lui revient.'],
    ['Juger à froid', 'Le juge lit les fichiers ou l’état du moteur, jamais le récit de l’agent.'],
    ['Tout garder', 'Aucun essai retiré. Les interruptions, écarts au protocole et erreurs de juge sont publiés.'],
  ], [
    ['Freeze', 'Hypotheses, primary measure, sample size and stop rule are written before the first confirmatory trial. The hash of the protocol goes with the series.'],
    ['Shuffle', 'Arms are played in an order drawn with a recorded seed, on several models and in two replicates for the main confirmation.'],
    ['Compare', 'Same starting state, same tools, same budget. A simple guard is the comparator when there is one: if it suffices, the effect belongs to it.'],
    ['Judge cold', 'The judge reads the files or the state of the engine, never the agent’s account.'],
    ['Keep everything', 'No trial is dropped. Interruptions, deviations from the protocol and errors of a judge are published.'],
  ])
  const stats = L(t, [
    ['Taux de réussite', 'Intervalle de Wilson à 95 %, par bras et par modèle.'], ['Écart entre deux bras', 'Différence de proportions, intervalle de Newcombe à 95 %.'],
    ['Test', 'Fisher exact bilatéral par modèle ; unilatéral dans la série GW à quatre bras, comme son protocole le fixe.'], ['Tests multiples', 'Correction de Holm sur la famille pré-enregistrée, α = 0,05.'],
    ['« Reproduit »', 'Confirmé sur au moins deux modèles hors mise au point (gpt-oss-120b exclu), avec un écart positif dans chaque répétition.'], ['Équivalence', 'Seulement si l’intervalle à 90 % tient dans ±0,20. Une absence d’écart établi n’en est pas une.'],
  ], [
    ['Success rate', 'Wilson 95% interval, per arm and per model.'], ['Difference between two arms', 'Difference of proportions, Newcombe 95% interval.'],
    ['Test', 'Two-sided Fisher exact test per model; one-sided in the four-arm GW series, as its protocol sets.'], ['Multiple tests', 'Holm correction over the pre-registered family, α = 0.05.'],
    ['“Reproduced”', 'Confirmed on at least two models not used for tuning (gpt-oss-120b excluded), with a positive difference in each replicate.'], ['Equivalence', 'Only if the 90% interval lies within ±0.20. The lack of an established difference is not equivalence.'],
  ])
  const threats = L(t, [
    ['Essais peu indépendants', 'À température 0, un modèle refait presque le même chemin. Fisher suppose des essais indépendants : la preuve est alors surestimée.'],
    ['Juges en défaut', 'La relecture a trouvé des juges trop larges ou trop étroits (D01v2, MAST 1.3 et 2.2, P01).'],
    ['Consignes ambiguës', 'En H03 et P1-07, le « défaut » compté peut être une réponse raisonnable à la consigne.'],
    ['Banc lisible par l’agent', 'Dans une série, 13 essais sur 288 ont ouvert le code des cas ou du juge.'],
    ['Comparateur lié au kit', 'Plusieurs gardes simples réutilisent une pièce de Swarm-Lite : elles ne sont pas indépendantes.'],
  ], [
    ['Trials that are not independent', 'At temperature 0 a model takes almost the same path again. Fisher assumes independent trials: the evidence is then overestimated.'],
    ['Faulty judges', 'The review found judges that were too broad or too narrow (D01v2, MAST 1.3 and 2.2, P01).'],
    ['Ambiguous instructions', 'In H03 and P1-07 the “defect” counted can be a reasonable answer to the instruction.'],
    ['Bench readable by the agent', 'In one series, 13 trials out of 288 opened the code of the cases or of the judge.'],
    ['Comparator tied to the kit', 'Several simple guards reuse a part of Swarm-Lite: they are not independent.'],
  ])
  const dl = (rows) => `<dl class="defs">${rows.map(([a, b]) => `<dt>${a}</dt><dd>${b}</dd>`).join('')}</dl>`
  const protocols = data.docs.filter((d) => d.section === 'protocols' && !/DRAFT|APEX|DEVIATIONS|LOOPS/.test(d.key))
  const base = `${up}${t.lang}/docs/`
  const body = `<h1>${L(t, 'Méthode et limites', 'Method and limits')}</h1>${tabs(t, up, 'science/method/')}
<p class="lead">${L(t, 'L’exploration sert à trouver des pistes. Seule la confirmation, figée avant l’essai, permet de conclure.', 'Exploration looks for leads. Only confirmation, frozen before the trial, supports a conclusion.')}</p>
<h2>${L(t, 'Comment une confirmation se déroule', 'How a confirmation runs')}</h2><ol class="steps">${steps.map(([a, b]) => `<li><b>${a}</b><span>${b}</span></li>`).join('')}</ol>
<h2>${L(t, 'Comment on calcule', 'How results are computed')}</h2>${dl(stats)}
<h2>${L(t, 'Ce qui menace la validité', 'Threats to validity')}</h2>${dl(threats)}<p><a href="${base}campaigns/results/AUDIT-20261223/">${L(t, 'Détail et preuves dans l’audit', 'Details and evidence in the audit (in French)')}</a></p>
<h2>${L(t, 'Deux natures d’essais', 'Two kinds of trials')}</h2><p>${L(t, 'P1-09 adapte un cas du banc public BFCL v4, avec son moteur officiel. Les autres cas sont des scénarios originaux : utiles pour isoler un mécanisme, ils ne remplacent pas la reproduction d’un test publié.', 'P1-09 adapts a case of the public BFCL v4 benchmark, with its official engine. The other cases are original scenarios: useful to isolate a mechanism, they do not replace the reproduction of a published test.')}</p>
<h2>${L(t, 'Protocoles figés et écarts', 'Frozen protocols and deviations')}</h2><ul class="columns">${protocols.map((d) => { const dev = data.docs.find((x) => x.key === `${d.key}-DEVIATIONS`); return `<li><a href="${base}${d.key}/"${t.lang === 'fr' ? '' : ' lang="fr"'}>${e(d.titles[t.lang])}</a>${dev ? ` (<a href="${base}${dev.key}/">${L(t, 'écarts', 'deviations')}</a>)` : ''}</li>` }).join('')}</ul>
<p><a href="${base}campaigns/METHODOLOGY/">${L(t, 'Méthode complète', 'Full method')}</a> · <a href="${base}campaigns/REPLICATION/">${L(t, 'Reproduire les résultats', 'Reproduce the results')}</a></p>`
  return { path: 'science/method/', title: L(t, 'Méthode et limites', 'Method and limits'), description: L(t, 'Protocole, statistiques et menaces sur la validité', 'Protocol, statistics and threats to validity'), body }
}

export function references(t, data, up, context, revision) {
  const suffix = t.lang === 'fr' ? 'fr' : 'en'
  const body = `<h1>${L(t, 'Références', 'References')}</h1>${tabs(t, up, 'science/references/')}
<p class="lead">${L(t, 'Pour chaque source : ce qu’elle établit, ce que le projet en a repris, et ce que cela ne prouve pas ici.', 'For each source: what it establishes, what the project took from it, and what that does not prove here.')}</p>
<p>${L(t, 'Swarm-Lite ne reproduit pas ces études. Une analogie avec un article n’est pas une preuve pour le kit.', 'Swarm-Lite does not replicate these studies. An analogy with a paper is not evidence for the kit.')}</p>
<h2>${L(t, 'Orchestration et supervision d’agents', 'Agent orchestration and supervision')}</h2>${excerpt(context, t, up, `docs/evidence.${suffix}.md`)}
<h2>${L(t, 'Identité, reprise et effets', 'Identity, recovery and effects')}</h2>${excerpt(context, t, up, `docs/retex-gaps.${suffix}.md`, L(t, 'Références et limites', 'References and limits'))}
<h2>${L(t, 'Citer ce travail', 'Cite this work')}</h2><p>${L(t, 'Pas d’article ni de DOI cité dans le dépôt. Donner le dépôt et la révision exacte, puis l’étude et sa classe.', 'No paper or DOI is cited in the repository. Give the repository and the exact revision, then the study and its class.')}</p><pre><code>Swarm-Lite, ${REPO}
revision ${revision.slice(0, 12)}</code></pre>`
  return { path: 'science/references/', title: L(t, 'Références', 'References'), description: L(t, 'Sources primaires et portée de chaque emprunt', 'Primary sources and scope of each borrowing'), body, wide: true }
}
