/**
 * What the pages say about one campaign: its name and version, its result in plain words, what it does not prove, the defects it led to.
 *
 * Texts and verdicts come from campaigns/series.json, whose every verdict quotes a line of its report; counts, versions and dates are
 * computed by export_data.py from the published files. Nothing here decides what is established.
 */
import { escapeHtml as e, nbsp } from './markdown.mjs'
import { ARMS } from './content.mjs'
import { REPO } from './docs.mjs'
import { anchor, chain } from './anomalies.mjs'
import { state, verdict } from './status.mjs'

const L = (t, fr, en) => (t.lang === 'fr' ? fr : en)
const at = (t, pair) => (t.lang === 'fr' ? nbsp(pair[0]) : pair[1])
/** Names of the setups in a comparison: here “Swarm-Lite” alone must say that it has no guard. */
const PLAIN = { lite: ['Swarm-Lite, rappels seuls', 'Swarm-Lite, reminders alone'], temoin: ['sans rien', 'nothing'], controle: ['contrôle du banc', 'check of the bench'], garde: ['garde d’envoi du banc', 'sending guard of the bench'] }
const arm = (t, a) => at(t, PLAIN[a] ?? ARMS[a] ?? [a, a])
export const day = (t, iso) => new Date(iso).toLocaleDateString(t.lang === 'fr' ? 'fr-FR' : 'en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Europe/Paris' })
export const campaignPath = (c) => `campaigns/${c.id}/`
const lines = (c) => Object.entries(c.numbers)

/** "P0-04 · campagne 3", or the list of its numbers when a campaign covers several cases. */
export const nameOf = (t, c, short = false) => lines(c).map(([line, n]) => (short || lines(c).length > 1 ? `${line} C${n}` : `${line} · ${L(t, 'campagne', 'campaign')} ${n}`)).join(', ')
export const stateOf = (t, c) => (c.declared ? state(t, c.state, L(t, `déclaré le ${day(t, c.declared.as_of)}`, `as declared on ${day(t, c.declared.as_of)}`)) : state(t, c.state))
/** When the trials ended, read in the manifests. It is not the date of publication. */
export const ended = (t, c) => (c.finished ? `<span>${L(t, 'essais terminés le', 'trials ended on')} ${day(t, c.finished)}</span>` : '')
/** Trials of a campaign. An interrupted one is counted apart, as in the reports. */
export const trialsOf = (t, c) => (c.declared ? L(t, `${c.trials} essais prévus`, `${c.trials} trials planned`) : `${c.episodes - c.interrupted} ${L(t, 'essais', 'trials')}${c.interrupted ? L(t, `, plus ${c.interrupted} interrompu${c.interrupted > 1 ? 's' : ''}, à part`, `, plus ${c.interrupted} interrupted, apart`) : ''}`)

const pText = (t, p) => (p === null ? '' : p < 0.001 ? L(t, 'p < 0,001', 'p < 0.001') : `p = ${L(t, p.toFixed(3).replace('.', ','), p.toFixed(3))}`)

/** One planned comparison: verdict, who the tested setup belongs to, and the errors of both sides as figures and as bars. */
function comparison(t, k) {
  const bar = (name, [bad, n], cls) => `<div class="bar ${cls}"><span>${e(name)}</span><i aria-hidden="true"><b style="width:${((bad / n) * 100).toFixed(1)}%"></b></i><span class="num">${bad}/${n}</span></div>`
  return `<li>${verdict(t, k.verdict)} <span class="who">${k.subject === 'product' ? L(t, 'Swarm-Lite', 'Swarm-Lite') : L(t, 'Contrôle du banc, pas Swarm-Lite', 'Check of the bench, not Swarm-Lite')}</span>
<p>${L(t, 'Erreur comptée :', 'Error counted:')} ${e(at(t, k.what))}${k.case ? ` (${e(k.case)})` : ''}. ${L(t, 'Moins, c’est mieux.', 'Fewer is better.')}</p>${bar(arm(t, k.treatment), k.treated, 'tested')}${bar(arm(t, k.control), k.controlled, 'control')}${k.p === null ? '' : `<p class="note">${pText(t, k.p)}${L(t, ', corrigé pour le nombre de tests', ', corrected for the number of tests')}</p>`}</li>`
}

/** Defects seen in a campaign, or whose fix it replays. */
const anomaliesOf = (data, c) => data.anomalies.anomalies.filter((a) => a.replay.protocol === `protocols/${c.protocol}` || [a.report, ...a.also].some((r) => c.folders.some((f) => r.startsWith(`results/swarm-lite-${f}/`))))

/** The box a newcomer reads first. The limit has the place and the size of the result. */
export function summary(t, c) {
  const found = c.comparisons.length ? `<ul class="compared">${c.comparisons.map((k) => comparison(t, k)).join('')}</ul>` : c.described ? `<p>${verdict(t, 'described')} ${e(at(t, c.described))}.</p>` : ''
  return `<section class="brief" aria-labelledby="brief"><h2 id="brief">${L(t, 'En 30 secondes', 'In 30 seconds')}</h2>
<div class="pair"><div><h3>${L(t, 'Ce qui en sort', 'What came out')}</h3><p>${e(at(t, c.plain))}</p></div><div><h3>${c.declared ? L(t, 'Ce qu’elle ne prouvera pas', 'What it will not prove') : L(t, 'Ce que cela ne prouve pas', 'What this does not prove')}</h3><p>${e(at(t, c.not_proved))}</p></div></div>
<h3>${c.declared ? L(t, 'Ce qui sera comparé', 'What will be compared') : L(t, 'Ce qui a été comparé', 'What was compared')}</h3><p>${e(at(t, c.compared))}</p>${found}
<p class="note">${c.declared ? `${trialsOf(t, c)}.` : `${trialsOf(t, c)}. ${L(t, `${c.models.length > 1 ? `${c.models.length} modèles` : 'Un seul modèle'} : ${c.models.join(', ')}. Tâches fictives. Les rapports sont relus par l’auteur du banc : la relecture n’est pas indépendante.`, `${c.models.length > 1 ? `${c.models.length} models` : 'One model only'}: ${c.models.join(', ')}. Fictional tasks. The reports are reread by the author of the bench: the rereading is not independent.`)}`}</p></section>`
}

/** Verdicts of a campaign in one line each, for the lists: whose effect, the counts, nothing else. */
export const verdictLines = (t, c) => (c.comparisons.length ? `<ul class="lines">${c.comparisons.map((k) => `<li>${verdict(t, k.verdict)} <span>${e(arm(t, k.treatment))} ${L(t, 'contre', 'against')} ${e(arm(t, k.control))}${L(t, ' :', ':')} <b class="num">${k.treated.join('/')}</b> ${L(t, 'contre', 'against')} <b class="num">${k.controlled.join('/')}</b>${k.subject === 'bench' ? ` <small>${L(t, 'contrôle du banc, pas Swarm-Lite', 'check of the bench, not Swarm-Lite')}</small>` : ''}</span></li>`).join('')}</ul>` : c.described ? `<p>${verdict(t, 'described')} ${e(at(t, c.described))}</p>` : '')

/** Row of the list for a campaign told in plain words, published or not. */
export function row(t, c, up) {
  const verdicts = c.declared ? [] : c.comparisons.length ? [...new Set(c.comparisons.map((k) => (k.verdict === 'no_verdict' ? 'none' : k.verdict)))] : ['none']
  return `<li class="study told" data-class="unrated" data-value="" data-state="${c.state}" data-verdict="${verdicts.join(' ')}" data-models="${c.models.join(' ')}" data-cases="${lines(c).map(([l]) => (['MAST', 'FAC', 'GW'].includes(l) ? 'other' : l)).join(' ')}"><a href="${up}${t.lang}/${campaignPath(c)}"><code>${e(lines(c).length > 2 ? L(t, `${lines(c).length} cas`, `${lines(c).length} cases`) : nameOf(t, c, true))}</code><span class="q">${e(at(t, c.question))}</span></a><div>${c.declared ? '' : `<p>${e(at(t, c.plain))}</p>`}${verdictLines(t, c)}</div><p class="meta">${stateOf(t, c)} <span>${trialsOf(t, c)}</span> ${ended(t, c)}</p></li>`
}

/** What the comparisons since the audit established, zeros included: the harm and the null results count as much as the gains. */
export function scoreboard(t, data) {
  const all = data.campaigns.flatMap((c) => (c.comparisons ?? []))
  const n = (s, v) => all.filter((k) => k.subject === s && k.verdict === v).length
  const row = (v) => `<tr><th scope="row">${verdict(t, v)}</th><td class="num">${n('product', v)}</td><td class="num">${n('bench', v)}</td></tr>` // verdicts in rows: on a phone, none may be off screen
  return `<table class="score"><thead><tr><th scope="col">${L(t, 'Comparaisons prévues, depuis l’audit', 'Planned comparisons, since the audit')}</th><th scope="col">Swarm-Lite</th><th scope="col">${L(t, 'Contrôle écrit pour le banc', 'Check written for the bench')}</th></tr></thead><tbody>${['gain', 'open', 'no_verdict', 'harm'].map(row).join('')}</tbody></table><p class="note">${L(t, 'Ce tableau compte des comparaisons de cas et de modèles différents : elles ne s’additionnent pas. Une garde refuse par construction, son effet n’est donc pas une découverte.', 'This table counts comparisons of different cases and models: they do not add up. A guard refuses by construction, so its effect is not a discovery.')}</p>`
}

/** Scenario, defect, fix, replay, verdict: one chain per defect this campaign brought to light. */
export function led(t, data, c, up) {
  const mine = anomaliesOf(data, c)
  if (!mine.length) return ''
  return `<section><h2>${c.declared ? L(t, 'Le défaut visé', 'The defect in question') : L(t, 'Les défauts concernés, et leur suite', 'The defects concerned, and what followed')}</h2><p>${L(t, 'Chaque défaut sert à améliorer Swarm-Lite. Un correctif écrit n’est pas un défaut corrigé : seul un rejeu peut le montrer.', 'Each defect serves to improve Swarm-Lite. A written fix is not a corrected defect: only a replay can show it.')}</p>${mine.map((a) => `<div class="ano"><h3><code>${a.id}</code> <a href="${up}${t.lang}/anomalies/#${anchor(a)}">${e(at(t, a.title))}</a></h3>${chain(t, a)}</div>`).join('')}</section>`
}

const protocolPage = (t, up, p) => `${up}${t.lang}/docs/campaigns/protocols/${p.replace('.md', '')}/`
/** Page of a campaign; the older ones are told study by study, so their protocol stands for them. */
const pageOf = (t, up, x) => (x.question ? `${up}${t.lang}/${campaignPath(x)}` : protocolPage(t, up, x.protocol))

/** The campaigns of one case line, in order: C1, C2, C3. `current` is marked. */
export const lineOf = (t, data, line, up, current) => `<ol class="versions">${data.campaigns.filter((x) => x.numbers[line]).map((x) => `<li${x === current ? ' aria-current="true"' : ''}><b>C${x.numbers[line]}</b><span>${x === current ? `<strong>${L(t, 'Cette campagne', 'This campaign')}</strong>` : `<a href="${pageOf(t, up, x)}">${x.question ? e(at(t, x.question)) : L(t, `Protocole ${x.protocol.replace('.md', '')}`, `Protocol ${x.protocol.replace('.md', '')}`)}</a>`}${x.finished ? `<small>${ended(t, x)}</small>` : ''}</span>${stateOf(t, x)}</li>`).join('')}</ol>`

/** Every campaign of the same case line, in order, the current one marked; then the four versions measured. */
export function versions(t, data, c, up) {
  const doc = (p) => protocolPage(t, up, p)
  const by = c.superseded_by && data.campaigns.find((x) => x.id === c.superseded_by.by)
  const page = (x) => pageOf(t, up, x)
  const list = lines(c).map(([line]) => `<h3>${e(line)}</h3>${lineOf(t, data, line, up, c)}`).join('')
  const v = c.versions
  const row = (name, text) => `<div><dt>${name}</dt><dd>${text}</dd></div>`
  const codes = (items) => items.map((x) => `<code>${e(x)}</code>`).join(', ') || L(t, 'non enregistré', 'not recorded')
  return `<section id="versions"><h2>${L(t, 'Versions', 'Versions')}</h2><p>${L(t, 'Une campagne suit un protocole figé avant le premier essai. Changer le cas, les équipements, le juge, le modèle ou le plan donne un nouveau numéro. « v2 » dans P0-04v2 désigne le cas, pas la campagne.', 'A campaign follows a protocol frozen before the first trial. Changing the case, the setups, the judge, the model or the plan gives a new number. “v2” in P0-04v2 names the case, not the campaign.')}</p>
${by ? `<p class="warn">${L(t, 'Remplacée par', 'Superseded by')} <a href="${page(by)}">${e(nameOf(t, by, true))}</a>. ${e(at(t, c.superseded_by.reason))}</p>` : ''}${list}
<details><summary>${L(t, 'Ce qui a été mesuré, exactement', 'What was measured, exactly')}</summary><dl class="proof">
${row(L(t, 'Protocole', 'Protocol'), `<a href="${doc(c.protocol)}">${e(c.protocol.replace('.md', ''))}</a>${c.deviations ? ` · <a href="${doc(c.deviations)}">${L(t, 'écarts consignés', 'recorded deviations')}</a>` : ''}`)}
${c.declared ? '' : `${row('Swarm-Lite', `${v.commit.map((x) => `<a href="${REPO}/commit/${x}"><code>${x}</code></a>`).join(', ')}. ${c.changed.length ? `${L(t, 'Fichiers utilisés ici et modifiés depuis :', 'Files used here and changed since:')} ${codes(c.changed)}. ${L(t, 'Le résultat vaut pour la version mesurée.', 'The result holds for the version measured.')}` : L(t, 'Aucun fichier utilisé ici n’a changé depuis.', 'No file used here has changed since.')}`)}
${row(L(t, 'Banc d’essai', 'Test bench'), `${codes(v.bench)} <span class="note">${L(t, 'empreinte des programmes du cas et du juge', 'fingerprint of the programs of the case and of the judge')}</span>`)}
${row('Client', codes(v.client))}`}
</dl></details></section>`
}

/** Page of a campaign that has no published trial: what it asks, what will be compared, and nothing that looks like a result. */
export function pending(t, data, c, up) {
  const body = `<p class="crumb"><a href="${up}${t.lang}/campaigns/">${t.nav.campaigns}</a> <code>${e(nameOf(t, c, true))}</code></p>
<h1>${e(at(t, c.question))}</h1><p class="meta">${stateOf(t, c)} <span>${e(nameOf(t, c))}</span></p><p>${e(t.progressHelp[c.state])}</p>${summary(t, c)}${led(t, data, c, up)}${versions(t, data, c, up)}`
  return { path: campaignPath(c), title: `${nameOf(t, c, true)} · ${at(t, c.question)}`, description: L(t, 'Campagne Swarm-Lite sans résultat à ce jour', 'Swarm-Lite campaign without a result to date'), body, wide: true }
}
