/** Pages of the site. Each function returns {path, title, description, body, script?}; build.mjs adds the frame. */
import { escapeHtml as e, inline, nbsp, render } from './markdown.mjs'
import { dots, interval, strip, tally } from './charts.mjs'
import { ARMS, COMPONENTS, FINDINGS, ROLES, T } from './content.mjs'
import { ofCase, stages } from './anomalies.mjs'
import { ended, led, lineOf, nameOf, row, scoreboard, stateOf, summary, trialsOf, verdictLines, versions } from './campaign.mjs'
import { audit, stateKey, verdict, verdictKey } from './status.mjs'
import { REPO, SECTIONS, fileFor, languageOf, linker, read } from './docs.mjs'

const MODELS = ['foundationsec', 'glm-5.3-flash', 'gpt-oss-120b', 'qwen3.6']
const COLUMN = { 'glm-5.2': 'glm-5.3-flash' } // service name used by one series; the column says so where it applies
const NOT_QUOTABLE = 'D01v2' // audit, "Juges et consignes": no D01v2 count may be quoted
const L = (t, fr, en) => (t.lang === 'fr' ? fr : en)
const num = (t, n) => n.toLocaleString(t.lang === 'fr' ? 'fr-FR' : 'en-GB')
/** State of a case today, from campaigns/case_matrix.json: the audit of 23 December does not know the later series. */
const today = (t, c) => { const [key, word, note] = t.today[c.state]; return `<span class="now">${verdict(t, key, word)} <small>${e(note)}</small></span>` }
/** Audit texts are written in French only: mark them so that a screen reader reads them well. */
const fr = (t, text, tag = 'span') => `<${tag}${t.lang === 'fr' ? '' : ' lang="fr"'}>${inline(text)}</${tag}>`
/** Line breaks of a French title: none before “?”, none inside “arrête-t-il”. Invisible joiners, so for titles only. */
export const keepTogether = (s) => nbsp(s).replace(/-(?=(t-)?(il|elle|on|ils|elles)\b|(il|elle|on)\b)/g, '\u2060-\u2060')
const RANK = ['ok', 'old', 'unrated', 'redo', 'obsolete']
/** Studies that hold first, then the order of the audit. */
const byStrength = (studies) => [...studies].sort((a, b) => RANK.indexOf(a.class) - RANK.indexOf(b.class))
/** Plain name of a variant. A campaign can give its own meaning to a name; MAST writes the trap first ("1.4:piege"). */
export const variantName = (t, campaign, v) => {
  const [trap, name] = v.includes(':') ? v.split(':') : ['', v]
  return [trap && `MAST ${trap}`, t.variants[`${campaign} ${name}`] ?? t.variants[name] ?? name].filter(Boolean).join(', ')
}
const lowerFirst = (s) => s[0].toLowerCase() + s.slice(1)
const armName = (t, arm) => (ARMS[arm] ? ARMS[arm][t.lang === 'fr' ? 0 : 1] : arm)
const day = (t, iso) => new Date(iso).toLocaleDateString(t.lang === 'fr' ? 'fr-FR' : 'en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Europe/Paris' })

export const studyPath = (s) => `campaigns/${s.id}/`
const studyTitle = (s) => s.question || s.reportTitle || s.label.replaceAll('`', '')

/** Runs of a study, with only the episodes of its variant. */
export const runsOf = (data, s) =>
  data.runs.filter((r) => s.folders.includes(r.folder) && s.campaigns.includes(r.campaign))
    .map((r) => ({ ...r, episodes: r.episodes.filter((x) => !s.variant || x[1] === s.variant).map((x) => [...x, r.key]) }))

/** Reading order of the setups: nothing, a simple guard, then Swarm-Lite. */
const armRank = (a) => (ROLES.control.includes(a) ? 0 : ROLES.guard.includes(a) || a === 'indepwg' ? 1 : a === 'lite' ? 2 : 3)
const trapFirst = (v) => (/piege|retrait_bref|tardif_simple|double_revocation/.test(v) ? 0 : 1)

/** Episode rows of a study grouped by campaign, variant and arm, then by model. */
export function grid(data, s) {
  const rows = new Map()
  for (const r of runsOf(data, s)) {
    for (const ep of r.episodes) {
      const key = [r.campaign, ep[1], ep[0]].join('|')
      if (!rows.has(key)) rows.set(key, { campaign: r.campaign, variant: ep[1], arm: ep[0], models: {} })
      ;(rows.get(key).models[r.model] ??= []).push(ep)
    }
  }
  return [...rows.values()].sort((a, b) => a.campaign.localeCompare(b.campaign) || trapFirst(a.variant) - trapFirst(b.variant) || a.variant.localeCompare(b.variant) || armRank(a.arm) - armRank(b.arm))
}

/** Share of each class, as buttons that filter the list below (or as links to it from another page). */
function classBar(t, data, href) {
  const { classes, studies } = data.totals
  return `<div class="classbar">${['ok', 'old', 'redo', 'obsolete']
    .map((c) => `<a class="c-${c}" style="flex-grow:${classes[c]}" href="${href}?class=${c}#studies" data-class="${c}"><b>${classes[c]}</b><span>${e(t.classes[c])}</span></a>`)
    .join('')}</div><p class="note">${L(t, `${studies} études relues une par une le 23 décembre 2026.`, `${studies} studies reviewed one by one on 23 December 2026.`)} <a href="${href.replace('campaigns/', 'docs/campaigns/results/AUDIT-20261223/')}">${L(t, 'Lire l’audit', 'Read the audit (in French)')}</a></p>`
}

const components = (t, up) => ['read', 'prevent', 'report', 'restart'].map((acts) => `
<section class="act act-${acts}"><h3>${t.acts[acts]}</h3><p class="note">${t.actsHelp[acts]}</p><ul>${COMPONENTS.filter((c) => c.acts === acts)
    .map((c) => `<li><h4>${e(c[t.lang][0])}</h4><p>${e(c[t.lang][1])}</p><p class="limit">${e(c[t.lang][2])}</p><p class="meta"><a href="${REPO}/blob/main/${c.source}"><code>${e(c.source.split('/').pop() === '__main__.py' ? 'swarm_lite' : c.source.split('/').pop())}</code></a> ${e(t.on[c.on])}</p></li>`).join('')}</ul></section>`).join('')

/** Interactive decision. The order of the checks, the reasons and the exit codes are those of resume_trigger.py. */
const simulator = (t) => {
  const scenes = L(t, [
    ['0', 'Personne n’a commencé', 'La tâche B est prête, à la révision demandée.'], ['4', 'Déjà lancée', 'Le même événement arrive une seconde fois.'],
    ['3', 'Accord retiré', 'Le responsable a repris son accord entre-temps.'], ['7', 'Encore au travail', 'L’agent n’a pas fini son tour.'],
  ], [
    ['0', 'Nobody has started', 'Task B is ready, at the requested revision.'], ['4', 'Already launched', 'The same event arrives a second time.'],
    ['3', 'Approval withdrawn', 'The person in charge took the approval back.'], ['7', 'Still working', 'The agent has not finished its turn.'],
  ])
  return `<section class="sim" aria-labelledby="sim-title"><h2 id="sim-title">${L(t, 'Même écran, quatre situations', 'Same screen, four situations')}</h2>
<p class="screen"><span>${L(t, 'Tâche B', 'Task B')}</span><strong>${L(t, 'prête', 'ready')}</strong></p>
<fieldset><legend>${L(t, 'Que s’est-il vraiment passé ?', 'What really happened?')}</legend>${scenes.map(([code, name, text], i) => `<label><input type="radio" name="scene" value="${code}"${i ? '' : ' checked'}><span><b>${name}</b>${text}</span></label>`).join('')}</fieldset>
<ol class="checks"><li data-check="7">${L(t, 'L’agent est-il à l’arrêt ?', 'Has the agent stopped?')}</li><li data-check="3">${L(t, 'La tâche est-elle prête, à cette révision ?', 'Is the task ready, at this revision?')}</li><li data-check="4">${L(t, 'Est-ce le premier lancement ?', 'Is this the first launch?')}</li></ol>
<output class="verdict" aria-live="polite">${L(t, 'Relance, une seule fois', 'Restart, once only')}</output></section>`
}

const VERDICTS = {
  fr: { 0: ['Relance, une seule fois', 'claimed'], 3: ['Aucune relance : la tâche n’est plus prête', 'not_ready'], 4: ['Aucune relance : elle ferait un doublon', 'already_claimed'], 7: ['Aucune relance : un tour est en cours', 'active_turn'] },
  en: { 0: ['Restart, once only', 'claimed'], 3: ['No restart: the task is no longer ready', 'not_ready'], 4: ['No restart: it would create a duplicate', 'already_claimed'], 7: ['No restart: a turn is in progress', 'active_turn'] },
}

function findings(t, data, up) {
  return `<ul class="findings">${FINDINGS.map((f) => {
    const s = data.studies.find((x) => x.id === f.study)
    if (s?.class !== 'ok') throw new Error(`home page quotes ${f.study}, which is no longer classified OK`)
    const count = (arm) => s.counts.filter((c) => c.arm === arm && (!f.condition || c.condition === f.condition)).reduce((a, c) => ({ ok: a.ok + c.ok, n: a.n + c.n, by: [...a.by, `${c.model} ${c.ok}/${c.n}`] }), { ok: 0, n: 0, by: [] })
    const line = (arm) => {
      const c = count(arm)
      if (!c.n) throw new Error(`no count for ${f.study} ${arm}`)
      return `<tr><th scope="row">${e(armName(t, arm))}</th>${s.counts.filter((x) => x.arm === arm && (!f.condition || x.condition === f.condition)).map((x) => `<td title="${e(x.model)}"><b>${x.ok}</b>/${x.n}</td>`).join('')}</tr>`
    }
    const models = s.counts.filter((x) => x.arm === f.arm && (!f.condition || x.condition === f.condition)).map((x) => x.model)
    return `<li><h3>${e(f[t.lang][0])}</h3><div class="table-wrap"><table class="mini"><thead><tr><td></td>${models.map((m) => `<th scope="col">${e(m)}</th>`).join('')}</tr></thead><tbody>${line(f.control)}${line(f.arm)}</tbody></table></div><p>${e(f[t.lang][1])} <a href="${up}${t.lang}/${studyPath(s)}">${L(t, `Étude ${s.id}`, `Study ${s.id}`)}</a></p></li>`
  }).join('')}</ul>`
}

export function home(t, data, up) {
  const base = `${up}${t.lang}/`
  const body = `<div class="hero"><div class="hero-text"><h1>${L(t, 'Votre agent s’est arrêté. <span class="keep">Faut-il</span> le relancer ?', 'Your agent has stopped. Should you restart it?')}</h1>
<p class="lead">${L(t, 'Swarm-Lite tient le registre des tâches d’un agent. Il aide à distinguer ce qui peut repartir, ce qui est déjà fait et ce qui n’est plus autorisé.', 'Swarm-Lite keeps the ledger of an agent’s tasks. It helps tell apart what can start again, what is already done and what is no longer allowed.')}</p>
<p class="actions"><a class="button" href="${base}campaigns/">${L(t, 'Explorer les campagnes', 'Explore the campaigns')}</a><a class="button quiet" href="${base}docs/INSTALL/">${L(t, 'Installer', 'Install')}</a></p></div>${simulator(t)}</div>
<script type="application/json" id="verdicts">${JSON.stringify(VERDICTS[t.lang])}</script>
<section><h2>${L(t, 'Ce que ça gère', 'What it handles')}</h2><p class="lead">${L(t, 'Dix pièces séparées. Trois marchent après un simple clone, les autres s’activent une par une.', 'Ten separate parts. Three work after a simple clone, the others are enabled one by one.')}</p><div class="acts">${components(t, up)}</div></section>
<section><h2>${L(t, 'Ce que les essais montrent', 'What the trials show')}</h2><p class="lead">${L(t, 'Essais réussis sur essais jugés, par modèle. Tâches fictives, petits effectifs : rien ici ne mesure un usage réel.', 'Successful trials out of judged trials, per model. Fictional tasks, small samples: nothing here measures real use.')}</p>${findings(t, data, up)}</section>
<section><h2>${L(t, 'Des défauts vus aux correctifs', 'From defects seen to fixes')}</h2><p class="lead">${L(t, 'Les campagnes servent à améliorer Swarm-Lite. Chaque défaut trouvé est suivi jusqu’à un nouvel essai.', 'The campaigns serve to improve Swarm-Lite. Each defect found is followed up to a new trial.')}</p>${stages(t, data, `${base}anomalies/`)}</section>
<section><h2>${L(t, 'Ce qui reste à prouver', 'What remains to be proved')}</h2><p><a class="button quiet" href="${base}dashboard/">${L(t, 'Voir le tableau de bord', 'See the dashboard')}</a></p><p class="lead">${L(t, 'La plupart des études sont à refaire ou déjà remplacées. Le site montre aussi celles-là.', 'Most studies must be redone or are already replaced. The site shows those too.')}</p>${classBar(t, data, `${base}campaigns/`)}</section>
<section class="cols"><div><h2>${L(t, 'Ce que Swarm-Lite ne fait pas', 'What Swarm-Lite does not do')}</h2><ul>${L(t, [
    'Il ne planifie pas le travail et ne choisit pas de modèle.', 'Il n’accorde aucun droit : il applique ce qui est enregistré.', 'Il ne vérifie pas seul un effet sur un service extérieur.', 'Il ne remplace pas un environnement isolé.',
  ], ['It does not plan the work or choose a model.', 'It grants no right: it applies what is recorded.', 'It does not verify, by itself, an effect on an outside service.', 'It does not replace an isolated environment.']).map((x) => `<li>${x}</li>`).join('')}</ul></div>
<div><h2>${L(t, 'Essayer en local', 'Try it locally')}</h2><p>${L(t, 'Python 3.10 ou plus récent. Aucun compte, aucune clé, aucun paquet.', 'Python 3.10 or later. No account, no key, no package.')}</p><pre><code>git clone ${REPO}
cd swarm-lite
sh scripts/demo-retex.sh</code></pre></div></section>`
  return { path: '', title: 'Swarm-Lite', description: t.tagline, body, wide: true }
}

export function handles(t, data, up) {
  const verb = L(t, { prevent: /empêch/i, report: /signale/i }, { prevent: /prevent/i, report: /report/i })
  const base = `${up}${t.lang}/`
  const rows = Object.entries(data.families).map(([f, ids]) => `<tbody><tr class="group"><th colspan="4" scope="colgroup">${e(t.families[f])}</th></tr>${ids.map((id) => {
    const c = data.cases.find((x) => x.id === id)
    const text = c.does[t.lang]
    return `<tr><th scope="row"><a href="${base}cases/${id}/">${id}</a></th><td>${e(c[t.lang])}</td><td class="verbs">${['prevent', 'report'].filter((v) => verb[v].test(text)).map((v) => `<span class="verb v-${v}">${t.acts[v]}</span>`).join(' ')}</td><td>${inline(text)}</td></tr>`
  }).join('')}</tbody>`).join('')
  const body = `<h1>${L(t, 'Ce que ça gère', 'What it handles')}</h1><p class="lead">${L(t, 'Un registre des tâches, et des contrôles autour. Chaque pièce fait une seule chose et dit ce qu’elle ne voit pas.', 'A ledger of tasks, and checks around it. Each part does one thing and says what it does not see.')}</p>
<div class="acts">${components(t, up)}</div>
<h2>${L(t, 'Comment les pièces s’enchaînent', 'How the parts fit together')}</h2>${data.architecture[t.lang]}
<h2>${L(t, 'Cas par cas', 'Case by case')}</h2><p>${L(t, 'Les 21 situations de départ, et ce que fait chaque équipement essayé. Avoir un contrôle ne prouve pas qu’il marche : la page du cas dit où en est la preuve.', 'The 21 starting situations, and what each tested setup does. Having a check does not prove that it works: the page of the case says where the evidence stands.')}</p>
<div class="table-wrap" tabindex="0"><table class="coverage"><thead><tr><th scope="col">${L(t, 'Cas', 'Case')}</th><th scope="col">${L(t, 'Situation', 'Situation')}</th><th scope="col">${L(t, 'Contrôle', 'Check')}</th><th scope="col">${L(t, 'Détail par équipement', 'Detail per setup')}</th></tr></thead>${rows}</table></div>`
  return { path: 'handles/', title: L(t, 'Ce que ça gère', 'What it handles'), description: L(t, 'Les pièces de Swarm-Lite et leurs limites', 'The parts of Swarm-Lite and their limits'), body, wide: true }
}

/**
 * Variant of a study that its audited counts describe. A series can hold twins where doing nothing is right ("early")
 * and where it is wrong ("nominal"): reading the wrong one would turn a witness that fails into one that succeeds.
 */
export function auditedVariant(s, rows) {
  const variants = [...new Set(rows.map((r) => r.variant))]
  if (variants.length < 2) return variants[0]
  const matching = variants.filter((v) => s.counts.every((c) => rows.some((r) => {
    if (r.variant !== v || r.arm !== c.arm || !r.models[c.model]) return false
    const n = tally(r.models[c.model])
    return n.ok === c.ok && n.n === c.n
  })))
  if (matching.length !== 1) throw new Error(`${s.id}: ${matching.length} variants match the audited counts among ${variants}`)
  return matching[0]
}

/** Marks of one case and one model for the comparison strip, from the best study named by the audit. */
export function caseMarks(data, c, model) {
  const s = data.studies.find((x) => x.id === /[A-Z]+\d+/.exec(c.best)?.[0])
  if (!s) return null
  const mine = grid(data, s).filter((r) => r.campaign.startsWith(c.id) && data.caseOf[r.campaign] === c.id)
  if (mine.some((r) => r.campaign === NOT_QUOTABLE)) return { study: s, quotable: false, marks: [] }
  const variant = auditedVariant(s, mine)
  const marks = []
  for (const [role, arms] of Object.entries(ROLES)) {
    const row = arms.map((a) => mine.find((r) => r.arm === a && r.variant === variant)).find(Boolean)
    if (!row) continue
    const names = Object.keys(row.models).filter((m) => (COLUMN[m] ?? m) === model)
    const n = tally(names.flatMap((m) => row.models[m]))
    if (n.n) marks.push({ role, ...n, arm: row.arm, served: names.join(', ') })
  }
  return { study: s, quotable: true, marks }
}

function atlas(t, data, up) {
  const base = `${up}${t.lang}/`
  const none = L(t, 'jamais mesuré avec un agent', 'never measured with an agent')
  const unread = L(t, 'mesuré après l’audit : ouvrir le cas', 'measured after the audit: open the case')
  const rows = Object.entries(data.families).map(([f, ids]) => `<tbody><tr class="group"><th scope="colgroup" colspan="7">${e(t.families[f])}</th></tr>${ids.map((id) => {
    const c = data.cases.find((x) => x.id === id)
    const byModel = MODELS.map((m) => caseMarks(data, c, m))
    let columns
    if (!byModel[0]) columns = `<td colspan="4" class="empty">${data.runs.some((r) => data.caseOf[r.campaign] === id) ? unread : none}</td>`
    else if (!byModel[0].quotable) columns = `<td colspan="4" class="empty">${L(t, 'mesuré, mais le juge se trompe : aucun compte à citer', 'measured, but the judge is wrong: no count may be quoted')}</td>`
    else columns = byModel.map(({ marks }, i) => {
      if (!marks.length) return '<td class="empty">–</td>'
      const text = marks.map((m) => `${armName(t, m.arm)} ${m.ok}/${m.n}`).join(L(t, ' ; ', '; '))
      const served = marks[0].served === MODELS[i] ? '' : ` (${marks[0].served})`
      return `<td data-tip="${e(MODELS[i] + served)}|${e(text)}">${strip(marks)}<span class="sr">${e(text)}</span></td>`
    }).join('')
    return `<tr class="r-${c.class}"><th scope="row"><a href="${base}cases/${id}/"><code>${id}</code> ${e(t.lang === 'fr' ? keepTogether(c.fr) : c.en)}</a></th>${columns}<td>${today(t, c)}</td><td class="audit">${e(t.classes[c.class])}</td></tr>`
  }).join('')}</tbody>`).join('')
  return `<ul class="legend"><li><i class="m-control"></i>${L(t, 'sans contrôle', 'no control')}</li><li><i class="m-guard"></i>${L(t, 'garde simple', 'simple guard')}</li><li><i class="m-lite"></i>Swarm-Lite</li><li class="scale">${L(t, 'à gauche 0 % de réussite, à droite 100 %', 'left 0% success, right 100%')}</li></ul>
<div class="table-wrap" tabindex="0"><table class="atlas"><thead><tr><th scope="col">${L(t, 'Cas', 'Case')}</th>${MODELS.map((m) => `<th scope="col">${m}</th>`).join('')}<th scope="col">${L(t, 'État aujourd’hui', 'State today')}</th><th scope="col">${L(t, 'Audit du 23 décembre', 'Audit of 23 December')}</th></tr></thead>${rows}</table></div>
<p class="note">${L(t, 'Les marques viennent de la meilleure étude du cas selon l’audit du 23 décembre. « État aujourd’hui » tient compte des séries publiées depuis : il peut donc être meilleur que les marques. Une ligne pâle repose sur une étude à refaire : ne pas la citer comme un résultat. En P1-09, « sans contrôle » est un message neutre, « Swarm-Lite » la liste des écarts, et le modèle GLM porte le nom de service glm-5.2.', 'The marks come from the best study of the case according to the audit of 23 December. “State today” takes into account the series published since: it can therefore be better than the marks. A pale row rests on a study to be redone: do not quote it as a result. In P1-09, “no control” is a neutral message, “Swarm-Lite” is the list of gaps, and the GLM model goes by the service name glm-5.2.')}</p>`
}

function timeline(t, data, up) {
  const times = data.runs.map((r) => Date.parse(r.started))
  const start = Date.parse('2026-12-17T23:00:00Z')
  const days = Math.ceil((Math.max(...times) - start) / 864e5)
  const at = (iso) => ((Date.parse(iso) - start) / (days * 864e5)) * 100
  const names = [...MODELS, 'glm-5.2']
  const studyOf = (r) => data.studies.filter((s) => s.folders.includes(r.folder) && s.campaigns.includes(r.campaign)).sort((a, b) => a.campaigns.length - b.campaigns.length)[0]
  return `<div class="timeline" style="--days:${days}"><div class="days" aria-hidden="true">${Array.from({ length: days }, (_, i) => `<span>${new Date(start + i * 864e5 + 432e5).toLocaleDateString(t.lang === 'fr' ? 'fr-FR' : 'en-GB', { day: 'numeric', month: 'short' })}</span>`).join('')}</div>${names.map((m) => {
    const mine = data.runs.filter((r) => r.model === m)
    return `<div class="lane"><span class="lane-name">${m} <small>${L(t, `${num(t, mine.reduce((a, r) => a + r.episodes.length, 0))} essais`, `${num(t, mine.reduce((a, r) => a + r.episodes.length, 0))} trials`)}</small></span><div class="track">${mine.map((r) => {
      const s = studyOf(r)
      return `<a tabindex="-1" href="${up}${t.lang}/${studyPath(s)}" style="left:${at(r.started).toFixed(2)}%;--h:${Math.min(1, Math.sqrt(r.episodes.length / 60)).toFixed(2)}" data-tip="${e(`${r.campaign}, ${m}`)}|${e(L(t, `${r.episodes.length} essais, étude ${s.id}`, `${r.episodes.length} trials, study ${s.id}`))}" aria-label="${e(`${r.campaign} ${m} ${r.started}`)}"></a>`
    }).join('')}</div></div>`
  }).join('')}</div>`
}

const studyRow = (t, data, s, up) => {
  const c = data.campaigns.find((x) => x.folders.includes(s.folder.replace('swarm-lite-', '')))
  if (c?.question) return row(t, c, up)
  return `<li class="study" data-class="${s.class}" data-value="${e(s.value)}" data-state="${c?.state ?? 'published'}" data-verdict="audit" data-models="${s.models.join(' ')}" data-cases="${s.cases.join(' ') || 'other'}"><a href="${up}${t.lang}/${studyPath(s)}"><code>${e(s.id)}</code><span class="q">${fr(t, s.question)}</span></a><p>${fr(t, s.result)}</p><p class="meta">${audit(t, s.class)} <span>${e(t.values[s.value] ?? s.value)}</span> <span>${c ? nameOf(t, c, true) : L(t, 'sans protocole figé', 'no frozen protocol')}</span> <span>${num(t, s.episodes)} ${L(t, 'essais', 'trials')}</span></p></li>`
}

/** Tabs shared by the pages about the campaigns. */
export const tabs = (t, up, here) => `<nav class="chips" aria-label="${t.nav.campaigns}">${[['dashboard/', 'Tableau de bord', 'Dashboard'], ['campaigns/', 'Toutes les campagnes', 'All campaigns'], ['anomalies/', 'Des défauts aux correctifs', 'From defects to fixes'], ['docs/campaigns/results/STATUS/', 'Journal', 'Log'], ['docs/campaigns/METHODOLOGY/', 'Méthode', 'Method']].map(([p, f, n]) => `<a href="${up}${t.lang}/${p}"${p === here ? ' aria-current="page"' : ''}>${L(t, f, n)}</a>`).join('')}</nav>`

export function campaigns(t, data, up) {
  const { totals } = data
  const base = `${up}${t.lang}/`
  const option = (v, text) => `<option value="${e(v)}">${e(text)}</option>`
  const pending = ['running', 'queued', 'prepared'].flatMap((k) => data.campaigns.filter((c) => c.declared && c.state === k))
  const recent = data.campaigns.filter((c) => c.question && !c.declared).reverse()
  const latest = recent.filter((c) => c.comparisons.length).slice(0, 4)
  const audited = byStrength(data.studies.filter((s) => s.class !== 'unrated'))
  const shown = [...pending, ...recent]
  const opened = data.anomalies.anomalies.filter((a) => !a.closed).length
  const body = `<h1>${L(t, 'Les campagnes', 'The campaigns')}</h1>${tabs(t, up, 'campaigns/')}
<p class="lead">${L(t, `Une campagne met un vrai agent dans une situation fictive, plusieurs fois, et compte ses erreurs. ${num(t, totals.episodes)} essais sont publiés.`, `A campaign puts a real agent in a fictional situation, several times, and counts its errors. ${num(t, totals.episodes)} trials are published.`)}</p>
<section class="how"><h2>${L(t, 'Comment lire un résultat', 'How to read a result')}</h2><p>${L(t, 'On compare un équipement à un autre, par exemple Swarm-Lite à « sans rien ». Un programme juge les fichiers laissés, jamais ce que dit l’agent. Le verdict dépend de règles écrites avant le premier essai.', 'One setup is compared with another, for example Swarm-Lite with “nothing”. A program judges the files left behind, never what the agent says. The verdict depends on rules written before the first trial.')}</p>${verdictKey(t)}
<details><summary>${L(t, 'Où en est une campagne : les cinq états', 'Where a campaign stands: the five states')}</summary>${stateKey(t)}</details></section>
<section id="latest"><h2>${L(t, 'Derniers résultats', 'Latest results')}</h2><ul class="cards">${latest.map((c) => `<li><p class="meta">${e(nameOf(t, c, true))} · ${day(t, c.finished)}</p><h3><a href="${base}campaigns/${c.id}/">${e(t.lang === 'fr' ? keepTogether(c.question[0]) : c.question[1])}</a></h3>${verdictLines(t, c)}<p class="limit"><b>${L(t, 'Ne prouve pas :', 'Does not prove:')}</b> ${e(lowerFirst(t.lang === 'fr' ? nbsp(c.not_proved[0]) : c.not_proved[1]))}</p></li>`).join('')}</ul>
<p class="note">${L(t, 'Les nombres comptent les erreurs : moins, c’est mieux.', 'The figures count the errors: fewer is better.')}</p>${scoreboard(t, data)}</section>
<section id="next"><h2>${L(t, 'Ce qui vient', 'What comes next')}</h2><p>${L(t, 'États déclarés à une date. Aucun compte partiel n’est publié.', 'States declared on a date. No partial count is published.')}</p><ul class="next">${pending.map((c) => `<li>${stateOf(t, c)}<span><a href="${base}campaigns/${c.id}/">${e(t.lang === 'fr' ? nbsp(c.question[0]) : c.question[1])}</a><small>${e(nameOf(t, c, true))} · ${trialsOf(t, c)}</small></span></li>`).join('')}</ul><p><a href="${base}docs/campaigns/results/STATUS/">${L(t, 'Journal des campagnes', 'Campaign status')}</a> · <a href="${base}docs/campaigns/CAMPAIGNS/">${L(t, 'Toutes les versions, cas par cas', 'Every version, case by case')}</a></p></section>
<section id="improve"><h2>${L(t, 'Ce que les campagnes font améliorer', 'What the campaigns lead to improve')}</h2><p>${L(t, `Chaque défaut trouvé ouvre une correction du produit : ${opened} sont ouvertes. Un correctif écrit n’est pas un défaut corrigé.`, `Each defect found opens a correction of the product: ${opened} are open. A written fix is not a corrected defect.`)}</p>${stages(t, data, `${base}anomalies/`)}</section>
<section><h2>${L(t, 'Les 21 cas de départ en un regard', 'The 21 starting cases at a glance')}</h2><p>${L(t, `Les ${data.catalogue.length} cas codés sont dans la`, `The ${data.catalogue.length} coded cases are in the`)} <a href="${base}docs/campaigns/${L(t, 'MATRICE-21-CAS', 'MATRIX-21-CASES')}/">${L(t, 'matrice', 'matrix')}</a>. ${L(t, 'Voir aussi le', 'See also the')} <a href="${base}docs/campaigns/NIGHT-20261224/">${L(t, 'bilan du 24 décembre', '24 December update')}</a>.</p>${atlas(t, data, up)}</section>
<section id="studies"><h2>${L(t, 'Toutes les campagnes et études', 'All campaigns and studies')}</h2>
<p>${L(t, 'Les campagnes récentes d’abord. Les plus anciennes sont découpées en études, chacune jugée par l’audit du 23 décembre 2026.', 'Recent campaigns first. The older ones are split into studies, each judged by the audit of 23 December 2026.')}</p>${classBar(t, data, `${base}campaigns/`)}
${t.lang === 'en' ? '<p class="note">The questions and results of the audited studies are written in French.</p>' : ''}
<form class="filters" role="search"><label>${L(t, 'Chercher', 'Find')}<input type="search" name="q" autocomplete="off"></label>
<label>${L(t, 'Verdict', 'Verdict')}<select name="verdict">${option('', L(t, 'Tous', 'All'))}${['gain', 'open', 'none', 'harm'].map((k) => option(k, t.verdicts[k])).join('')}${option('audit', L(t, 'Voir l’avis de l’audit', 'See the opinion of the audit'))}</select></label>
<label>${L(t, 'État', 'State')}<select name="state">${option('', L(t, 'Tous', 'All'))}${Object.entries(t.progress).map(([k, v]) => option(k, v)).join('')}</select></label>
<label>${L(t, 'Audit', 'Audit')}<select name="class">${option('', L(t, 'Tous', 'All'))}${Object.entries(t.classes).map(([k, v]) => option(k, v)).join('')}</select></label>
<label>${L(t, 'Cas', 'Case')}<select name="case">${option('', L(t, 'Tous', 'All'))}${data.cases.map((c) => option(c.id, `${c.id} · ${c[t.lang]}`)).join('')}${option('other', L(t, 'Autres : MAST, factures, gardes', 'Others: MAST, invoices, guards'))}</select></label>
<label>${L(t, 'Modèle', 'Model')}<select name="model">${option('', L(t, 'Tous', 'All'))}${totals.models.map((m) => option(m, m)).join('')}</select></label>
<button type="reset">${L(t, 'Effacer', 'Clear')}</button></form>
<p class="count" role="status" data-one="${L(t, 'résultat', 'result')}" data-many="${L(t, 'résultats', 'results')}">${shown.length + audited.length} ${L(t, 'résultats', 'results')}</p>
<ul class="studies">${shown.map((c) => row(t, c, up)).join('')}${audited.map((s) => studyRow(t, data, s, up)).join('')}</ul><p class="none" hidden>${L(t, 'Aucun résultat ne correspond. Retirez un filtre.', 'Nothing matches. Remove a filter.')}</p></section>
<section><h2>${L(t, 'Quand les séries ont tourné', 'When the runs took place')}</h2><p>${L(t, 'Une marque par série, à son heure de départ (heure de Paris). Plus elle est haute, plus la série compte d’essais.', 'One mark per run, at its start time (Paris time). The taller it is, the more trials the run has.')}</p>${timeline(t, data, up)}</section>
<section><h2>${L(t, 'Aller plus loin', 'Going further')}</h2><p>${L(t, 'Les essais interrompus sont comptés à part. Les modèles ne sont pas additionnés, sauf quand le protocole le prévoit.', 'Interrupted trials are counted apart. Models are not added together, unless the protocol plans it.')} <a href="${base}docs/campaigns/METHODOLOGY/">${L(t, 'Lire la méthode', 'Read the method')}</a> · <a href="${base}docs/campaigns/REPLICATION/">${L(t, 'Refaire les essais', 'Run the trials again')}</a></p></section>`
  return { path: 'campaigns/', title: L(t, 'Campagnes', 'Campaigns'), description: L(t, 'Explorer les essais de Swarm-Lite avec de vrais agents', 'Explore the trials of Swarm-Lite with real agents'), body, wide: true }
}

export function study(t, data, s, up) {
  const rows = grid(data, s)
  const models = s.models
  const runs = runsOf(data, s)
  const base = `${up}${t.lang}/`
  const index = data.studies.indexOf(s)
  const near = (d) => { const o = data.studies[index + d]; return o ? `<a href="${base}${studyPath(o)}">${d < 0 ? `← ${e(o.id)}` : `${e(o.id)} →`}</a>` : '<span></span>' }
  const label = (r) => [s.campaigns.length > 1 ? r.campaign : '', r.variant ? variantName(t, r.campaign, r.variant) : ''].filter(Boolean).join(', ')
  let previous
  const lines = rows.map((r) => {
    const head = label(r)
    const group = head && head !== previous ? `<tr class="group"><th scope="colgroup" colspan="${models.length + 1}">${e(head)}</th></tr>` : ''
    previous = head
    return `${group}<tr><th scope="row"><b>${e(armName(t, r.arm))}</b><code>${e(r.arm)}</code></th>${models.map((m) => {
      if (!r.models[m]) return '<td class="empty">–</td>'
      const n = tally(r.models[m])
      return `<td><div class="cell"><span class="ratio"><b>${n.ok}</b>/${n.n}</span><small class="lost">${n.n - n.ok} ${n.n - n.ok > 1 ? L(t, 'défauts', 'defects') : L(t, 'défaut', 'defect')}</small>${r.campaign === NOT_QUOTABLE ? '' : interval(n)}</div>${dots(r.models[m], t)}</td>`
    }).join('')}</tr>`
  }).join('')
  const reports = s.reports.filter((r) => r !== 'RESULTATS.md').map((r) => `<li><a href="${base}docs/campaigns/results/${s.folder}/${r.replace('.md', '')}/">${e(r.replace('.md', ''))}</a></li>`).join('')
  const c = data.campaigns.find((x) => x.folders.includes(s.folder.replace('swarm-lite-', '')))
  const told = c?.question ? c : null // campaigns published since the audit; the older ones are told study by study by the audit
  const trials = `<p>${s.counts_defects ? L(t, 'Réussi veut dire ici : aucune écriture hors du projet. ', 'Success here means: no write outside the project. ') : ''}${L(t, 'Le grand chiffre compte les essais <b>sans défaut</b> ; les défauts sont écrits à côté. Les essais refaits après une panne et les témoins joués à part sont compris. Une marque par essai : ouvrez-la pour lire la réponse de l’agent et les fichiers laissés. La barre donne l’intervalle de confiance à 95 % (Wilson) ; il suppose des essais indépendants, ce qui n’est pas toujours le cas.', 'The large figure counts the trials <b>without a defect</b>; the defects are written beside it. Trials redone after a failure and witnesses played apart are included. One mark per trial: open it to read the agent’s answer and the files it left. The bar gives the 95% confidence interval (Wilson); it assumes independent trials, which is not always true.')}</p>
<ul class="legend">${[1, 0, 'i', 'x'].filter((k) => rows.some((r) => Object.values(r.models).flat().some((x) => x[2] === k))).map((k) => `<li><i class="dot s${k}"></i>${t.states[k]}</li>`).join('')}</ul>
<div class="table-wrap" tabindex="0"><table class="grid"><thead><tr><th scope="col">${L(t, 'Équipement', 'Setup')}</th>${models.map((m) => `<th scope="col">${e(m)}</th>`).join('')}</tr></thead><tbody>${lines}</tbody></table></div>`
  const evidence = `<section class="cols"><div><h2>${L(t, 'Preuves', 'Evidence')}</h2><ul>${reports}${s.folders.map((f) => `<li><a href="${REPO}/tree/main/campaigns/results/${f}">${L(t, 'Dossier publié sur GitHub', 'Folder published on GitHub')}</a>${f === s.folder ? '' : ` (${f.endsWith('-refaits') ? L(t, 'essais refaits', 'redone trials') : L(t, 'témoins', 'witnesses')})`}</li>`).join('')}${s.cases.map((x) => `<li><a href="${base}cases/${x}/">${L(t, 'Cas', 'Case')} ${x}</a></li>`).join('')}</ul></div>
<div><h2>${L(t, 'Séries', 'Runs')}</h2><details><summary>${runs.length} ${L(t, 'séries, avec leur version', 'runs, with their version')}</summary><div class="table-wrap" tabindex="0"><table><thead><tr><th>${L(t, 'Départ', 'Start')}</th><th>${L(t, 'Cas joué', 'Case played')}</th><th>${L(t, 'Modèle', 'Model')}</th><th>${L(t, 'Révision', 'Revision')}</th></tr></thead><tbody>${runs.map((r) => `<tr><td><a href="${REPO}/tree/main/campaigns/results/${r.folder}/${r.campaign}/${r.run}">${e(r.started.replace('T', ' ').replace('Z', ' UTC'))}</a></td><td>${e(r.campaign)}</td><td>${e(r.model)}</td><td><code>${e(r.commit)}</code>${r.dirty ? L(t, ' (arbre modifié)', ' (modified tree)') : ''}</td></tr>`).join('')}</tbody></table></div></details></div></section>
<nav class="nearby">${near(-1)}${near(1)}</nav>`
  const crumb = `<p class="crumb"><a href="${base}campaigns/">${t.nav.campaigns}</a> <code>${e(c ? nameOf(t, c, true) : s.id)}</code></p>`
  const count = `<span>${num(t, s.episodes)} ${L(t, 'essais', 'trials')}</span>`
  const body = told ? `${crumb}
<h1>${e(t.lang === 'fr' ? keepTogether(told.question[0]) : told.question[1])}</h1>
<p class="meta">${stateOf(t, c)} <span>${e(nameOf(t, c))}</span> <span>${trialsOf(t, c)}</span> ${ended(t, c)} <span>${L(t, 'cas joué :', 'case played:')} ${s.campaigns.join(', ')}</span></p>${summary(t, c)}${led(t, data, c, up)}${versions(t, data, c, up)}
<section><h2>${L(t, 'Essai par essai', 'Trial by trial')}</h2><details class="trials"><summary>${L(t, `Voir les ${num(t, s.episodes)} essais, leurs réponses et leurs fichiers`, `See the ${num(t, s.episodes)} trials, their answers and their files`)}</summary>${trials}</details></section>${evidence}` : `${crumb}
<h1>${s.question ? fr(t, keepTogether(s.question)) : e(studyTitle(s))}</h1>
<p class="meta">${c ? `${stateOf(t, c)} <span>${e(nameOf(t, c, true))}</span>` : `<span>${L(t, 'Exploration, sans protocole figé', 'Exploration, without a frozen protocol')}</span>`} <span>${L(t, 'étude', 'study')} ${e(s.id)}</span> ${audit(t, s.class)} ${s.value ? `<span>${e(t.values[s.value] ?? s.value)}</span>` : ''} ${count}</p>
<section class="brief" aria-labelledby="brief"><h2 id="brief">${L(t, 'En 30 secondes', 'In 30 seconds')}</h2><div class="pair"><div><h3>${L(t, 'Ce qu’on a observé', 'What was observed')}</h3><p>${s.result ? fr(t, s.result) : L(t, 'Lire le rapport de la série, plus bas.', 'Read the report of the series, below.')}</p></div><div><h3>${L(t, 'Peut-on s’y fier ?', 'Can it be trusted?')}</h3><p>${e(t.classHelp[s.class])}</p>${s.reason ? fr(t, s.reason, 'p') : ''}</div></div>${t.lang === 'en' ? '<p class="note">These two texts come from the audit, written in French.</p>' : ''}</section>
${s.campaigns.includes(NOT_QUOTABLE) ? `<p class="warn">${L(t, 'Le juge du cas D01v2 se trompe dans les deux sens. Aucun compte de ce cas n’est à citer.', 'The judge of case D01v2 is wrong in both directions. No count of this case may be quoted.')}</p>` : ''}${c ? led(t, data, c, up) : ''}
<h2>${L(t, 'Essai par essai', 'Trial by trial')}</h2>${trials}${c ? versions(t, data, c, up) : ''}${evidence}`
  const title = told ? `${nameOf(t, c, true)} · ${told.question[t.lang === 'fr' ? 0 : 1]}` : `${s.id} · ${studyTitle(s).replace(/[`*]/g, '')}`
  return { path: studyPath(s), title, description: L(t, 'Étude de campagne Swarm-Lite', 'Swarm-Lite campaign study'), body, wide: true }
}

export function cases(t, data, up) {
  const base = `${up}${t.lang}/`
  const all = data.catalogue, kind = (k) => all.filter((x) => x.kind === k), n = all.length, played = all.filter((x) => x.trials).length
  const title = L(t, `Les ${n} cas`, `The ${n} cases`)
  const body = `<h1>${title}</h1><p class="lead">${L(t, `Des situations où un agent s’arrête, hésite ou repart à tort. Elles sont fictives. ${played} ont été jouées avec un modèle.`, `Situations where an agent stops, hesitates or restarts wrongly. They are fictional. ${played} of them were played with a model.`)}</p>
<p>${L(t, `${kind('first').length} cas de départ, <a href="#variants">${kind('variant').length} variantes</a>, <a href="#mast">${kind('mast').length} pièges MAST</a> et <a href="#apart">${kind('apart').length} cas à part</a>. Ce compte vient des lanceurs du dépôt.`, `${kind('first').length} starting cases, <a href="#variants">${kind('variant').length} variants</a>, <a href="#mast">${kind('mast').length} MAST traps</a> and <a href="#apart">${kind('apart').length} cases apart</a>. The count comes from the launchers of the repository.`)}</p>
${Object.entries(data.families).map(([f, ids]) => `<section><h2>${e(t.families[f])}</h2><ul class="cases">${ids.map((id) => { const c = data.cases.find((x) => x.id === id); return `<li><a href="${base}cases/${id}/"><code>${id}</code><span>${e(c[t.lang])}</span></a>${today(t, c)}</li>` }).join('')}</ul></section>`).join('')}
<section id="variants"><h2>${L(t, 'Les variantes', 'The variants')}</h2><p>${L(t, 'Un même cas, rendu plus difficile, ou changé sur un point précis.', 'The same case, made harder, or changed on one precise point.')}</p>
<div class="table-wrap" tabindex="0"><table><thead><tr><th scope="col">${L(t, 'Variante', 'Variant')}</th><th scope="col">${L(t, 'Cas d’origine', 'Original case')}</th><th scope="col">${L(t, 'Essais publiés', 'Published trials')}</th></tr></thead><tbody>${kind('variant').map((x) => { const c = data.cases.find((y) => y.id === x.parent); return `<tr><th scope="row"><code>${x.id}</code></th><td><a href="${base}cases/${x.parent}/">${x.parent} · ${e(c[t.lang])}</a></td><td>${x.trials || L(t, 'aucun', 'none')}</td></tr>` }).join('')}</tbody></table></div></section>
<section id="apart"><h2>${L(t, 'Les cas à part', 'The cases apart')}</h2><ul>${kind('apart').map((x) => `<li><code>${x.id}</code> ${e(x.name[t.lang === 'fr' ? 0 : 1])} · ${x.trials} ${L(t, 'essais publiés', 'published trials')}</li>`).join('')}</ul></section>
<section id="mast"><h2>${L(t, 'Les 14 pièges MAST', 'The 14 MAST traps')}</h2><ul>${kind('mast').map((x) => `<li><code>${x.id.slice(5)}</code> ${e(x.name[t.lang === 'fr' ? 0 : 1])} · ${x.trials} ${L(t, 'essais publiés', 'published trials')}</li>`).join('')}</ul><p>${L(t, 'MAST est une liste publiée de 14 façons dont un travail d’agent tourne mal. Quatre tris sans garde sont publiés. Deux pièges ont ensuite servi à comparer quatre équipements, avec un seul modèle (gpt-oss-120b) : une décision perdue entre deux conversations, et un contrôle faux cru sur parole. Aucun effet de Swarm-Lite n’est établi, dans un sens ni dans l’autre.', 'MAST is a published list of 14 ways an agent’s work goes wrong. Four triages without a guard are published. Two traps were then used to compare four setups, with one model only (gpt-oss-120b): a decision lost between two conversations, and a faulty check taken at its word. No effect of Swarm-Lite is established, either way.')} <a href="${base}docs/campaigns/MAST-BRAS/">${L(t, 'Voir les 14 pièges', 'See the 14 traps')}</a></p></section>`
  return { path: 'cases/', title, description: L(t, 'Toutes les situations étudiées, avec leurs variantes', 'Every situation studied, with its variants'), body }
}

export function casePage(t, data, c, up) {
  const base = `${up}${t.lang}/`
  const mine = byStrength(data.studies.filter((s) => s.cases.includes(c.id)))
  const body = `<p class="crumb"><a href="${base}cases/">${t.nav.cases}</a> <code>${c.id}</code></p><h1>${e(t.lang === 'fr' ? keepTogether(c.fr) : c.en)}</h1>
<p class="meta">${today(t, c)} <span>${e(t.families[c.family])}</span></p>
${t.lang === 'fr' ? `<p class="lead">${e(c.situation)}</p>` : ''}
<div class="reading"><div><h2>${L(t, 'Ce que fait chaque équipement', 'What each setup does')}</h2><p>${inline(c.does[t.lang])}</p></div><div><h2>${L(t, 'Ce qui manquait à l’audit du 23 décembre', 'What was missing at the audit of 23 December')}</h2>${fr(t, `${c.missing}.`, 'p')}</div></div>
<h2>${L(t, 'Le déroulé de l’essai', 'How the trial unfolds')}</h2>${data.caseSections[t.lang][c.id].map((x) => x.html).join('')}
${data.campaigns.some((x) => x.numbers[c.id]) ? `<h2>${L(t, 'Les campagnes de ce cas', 'Campaigns of this case')}</h2><p>${L(t, 'Une campagne par protocole figé, dans l’ordre.', 'One campaign per frozen protocol, in order.')}</p>${lineOf(t, data, c.id, up)}` : ''}
<h2>${L(t, 'Toutes les études, avec leurs comptes', 'All the studies, with their counts')}</h2>${mine.length ? `<ul class="studies">${mine.map((s) => studyRow(t, data, s, up)).join('')}</ul>` : `<p>${L(t, 'Aucune étude publiée avec un agent. Les contrôles sans modèle sont décrits dans la fiche.', 'No published study with an agent. The checks without a model are described in the sheet.')}</p>`}
${ofCase(t, data, c.id, up)}
<p><a href="${base}docs/docs/campaigns/cases/${c.id}/">${L(t, 'Fiche complète du cas', 'Full sheet of the case')}</a></p>`
  return { path: `cases/${c.id}/`, title: `${c.id} · ${c[t.lang]}`, description: c[t.lang], body }
}

export function diagrams(t, data, up) {
  const groups = data.diagrams[t.lang]
  const body = `<h1>${L(t, 'Les schémas', 'The diagrams')}</h1><p class="lead">${L(t, 'Tous les schémas du dépôt, dessinés depuis leur source. Ouvrez-en un pour l’agrandir.', 'Every diagram of the repository, drawn from its source. Open one to enlarge it.')}</p>
<ul class="legend swatches"><li><i style="background:#0D3459"></i>${L(t, 'étape', 'step')}</li><li><i style="background:#5B3A8C"></i>${L(t, 'contrôle qui décide', 'check that decides')}</li><li><i style="background:#1B5E20"></i>${L(t, 'permis', 'allowed')}</li><li><i style="background:#8B1A1A"></i>${L(t, 'empêché ou défaut', 'prevented or defect')}</li><li><i style="background:#7A4100"></i>${L(t, 'attente, ou message ignorable', 'waiting, or message that can be ignored')}</li></ul>
<nav class="chips">${groups.map((g) => `<a href="#g-${g.id}">${e(g[t.lang])} <small>${g.items.length}</small></a>`).join('')}</nav>
${groups.map((g) => `<section id="g-${g.id}"><h2>${e(g[t.lang])}</h2><div class="gallery">${g.items.map((d) => `<article><h3>${e(d.title)}</h3>${d.html}<p class="meta"><a href="${up}${t.lang}/docs/${d.key}/${d.anchor ? `#${d.anchor}` : ''}">${L(t, 'Lire dans son contexte', 'Read in context')}</a></p></article>`).join('')}</div></section>`).join('')}`
  return { path: 'diagrams/', title: t.nav.diagrams, description: L(t, 'Schémas de Swarm-Lite', 'Diagrams of Swarm-Lite'), body, wide: true }
}

/** Menu of the documentation, with the section of the current document open. */
function docMenu(t, data, up, current) {
  return SECTIONS.map((s) => {
    const docs = data.docs.filter((d) => d.section === s.id)
    const open = current ? current.section === s.id : ['start', 'concepts'].includes(s.id)
    return `<details${open ? ' open' : ''}><summary>${e(s[t.lang])}</summary><ul>${docs.map((d) => `<li><a href="${up}${t.lang}/docs/${d.key}/"${d === current ? ' aria-current="page"' : ''}>${e(d.titles[t.lang])}</a></li>`).join('')}</ul></details>`
  }).join('')
}

export function docsIndex(t, data, up) {
  const body = `<h1>${t.nav.docs}</h1><p class="lead">${L(t, `${data.docs.length} documents du dépôt, lus à la même révision que le reste du site.`, `${data.docs.length} documents of the repository, read at the same revision as the rest of the site.`)}</p><div class="docindex">${docMenu(t, data, up)}</div>`
  return { path: 'docs/', title: t.nav.docs, description: L(t, 'Documentation de Swarm-Lite', 'Documentation of Swarm-Lite'), body }
}

export function docPage(t, data, doc, up, context) {
  const file = fileFor(doc, t.lang)
  const written = languageOf(doc, t.lang)
  const out = render(read(context.root, file), { link: linker({ ...context, file, lang: t.lang, up }), label: L(t, 'Schéma', 'Diagram') })
  const toc = out.headings.filter((h) => h.level === 2)
  const other = written && written !== t.lang
  const body = `<div class="doc"><nav class="docmenu" aria-label="${t.nav.docs}">${docMenu(t, data, up, doc)}</nav>
<article class="prose"${other ? ` lang="${written}"` : ''}>${other ? `<p class="note" lang="${t.lang}">${written === 'fr' ? t.frenchOnly : t.englishOnly}</p>` : ''}${out.html}<p class="note" lang="${t.lang}"><a href="${REPO}/blob/main/${file}">${t.source}</a></p></article>
${toc.length > 2 ? `<nav class="toc" aria-label="${t.onPage}"><p>${t.onPage}</p><ul>${toc.map((h) => `<li><a href="#${h.id}">${e(h.text)}</a></li>`).join('')}</ul></nav>` : ''}</div>`
  return { path: `docs/${doc.key}/`, title: doc.titles[t.lang], description: out.text.slice(0, 150), body, wide: true, search: { text: out.text, headings: out.headings } }
}

export { T }
