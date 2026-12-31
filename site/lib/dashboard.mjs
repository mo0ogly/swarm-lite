/**
 * Dashboard: what is done, what waits, what must be played again and what is kept as an archive, on one page.
 *
 * Every figure is counted at build time from the launchers, the published trials, campaigns/series.json and campaigns/anomalies.json.
 * A state that the repository cannot prove (prepared, queued, running) carries the date of its declaration, as everywhere on the site.
 */
import { escapeHtml as e, nbsp } from './markdown.mjs'
import { anchor, stage } from './anomalies.mjs'
import { ARMS } from './content.mjs'
import { campaignPath, day, nameOf, stateOf, trialsOf, verdictLines } from './campaign.mjs'

const L = (t, fr, en) => (t.lang === 'fr' ? fr : en)
const at = (t, pair) => (t.lang === 'fr' ? nbsp(pair[0]) : pair[1])
const num = (t, n) => n.toLocaleString(t.lang === 'fr' ? 'fr-FR' : 'en-GB')

/** Where each coded case stands: `waiting` (no trial), `alone` (played, never with Swarm-Lite) or `with` (played with Swarm-Lite). */
export function progress(data) {
  // P1-09 plays the reminders of Swarm-Lite under letters. MAST is one launcher for fourteen traps: the trap is in the name of the trial.
  const lite = (r, arm) => /Lite/.test(ARMS[arm]?.[0] ?? '') || /^lite/.test(arm) || (r.campaign === 'P1-09' && 'ABCD'.includes(arm))
  const withLite = new Set(data.runs.flatMap((r) => r.episodes.filter((x) => lite(r, x[0])).map((x) => (r.campaign === 'MAST' ? `MAST ${/-(\d\.\d)-/.exec(x[5])?.[1]}` : r.campaign))))
  return data.catalogue.map((c) => ({ ...c, step: !c.trials ? 'waiting' : withLite.has(c.id) ? 'with' : 'alone' }))
}

/** Defects whose fix has not been judged with a model: `ready` when the trials are written, `todo` when something must be prepared first. */
export const replays = (data) => {
  const open = data.anomalies.anomalies.filter((a) => !a.closed && a.replay.kind !== 'done')
  return { ready: open.filter((a) => a.replay.kind !== 'none'), todo: open.filter((a) => a.replay.kind === 'none') }
}

export function dashboard(t, data, up) {
  const base = `${up}${t.lang}/`
  const doc = (p) => `${base}docs/campaigns/${p}/`
  const cases = progress(data)
  const count = (s) => cases.filter((c) => c.step === s).length
  const declared = ['running', 'queued', 'prepared'].flatMap((k) => data.campaigns.filter((c) => c.state === k))
  const planned = declared.reduce((n, c) => n + c.trials, 0)
  const published = data.campaigns.filter((c) => c.state === 'published' && c.question).sort((a, b) => b.finished.localeCompare(a.finished))
  const replaced = data.campaigns.filter((c) => c.state === 'superseded')
  const past = data.studies.filter((s) => ['old', 'redo', 'obsolete'].includes(s.class))
  const archived = past.length + replaced.filter((c) => !past.some((s) => s.folders.some((f) => c.folders.includes(f.replace('swarm-lite-', ''))))).length // a study of a superseded campaign counts once
  const { ready, todo } = replays(data)
  const report = (c) => {
    const s = data.studies.find((x) => x.folders.some((f) => c.folders.includes(f.replace('swarm-lite-', ''))))
    const r = s?.reports.find((x) => x.startsWith('RAPPORT')) ?? s?.reports.find((x) => x !== 'RESULTATS.md')
    return r ? `<a href="${doc(`results/${s.folder}/${r.replace('.md', '')}`)}">${L(t, 'Analyse', 'Analysis')}<span class="sr"> ${e(nameOf(t, c, true))}</span></a>` : ''
  }
  const label = (id) => {
    const v = Object.values(data.matrix).flatMap((x) => x.variants).find((x) => x.name.startsWith(`${id} : `))
    return v ? v.name.split(' / ')[t.lang === 'fr' ? 0 : 1].replace(/^\S+ ?: /, '') : ''
  }
  const waiting = cases.filter((c) => c.step === 'waiting')
  const parents = [...new Set(waiting.map((c) => c.parent ?? c.id))].sort((a, b) => data.caseIds.indexOf(a) - data.caseIds.indexOf(b))
  const tile = (n, text, id) => `<a href="#${id}"><b>${num(t, n)}</b><span>${text}</span></a>`
  const campaign = (c) => `<li>${stateOf(t, c)}<span><a href="${base}${campaignPath(c)}">${e(at(t, c.question))}</a><small>${e(Object.keys(c.numbers).length > 3 ? L(t, `${Object.keys(c.numbers).length} cas de départ`, `${Object.keys(c.numbers).length} starting cases`) : nameOf(t, c, true))} · ${trialsOf(t, c)}</small></span></li>`
  const defect = (a) => {
    const c = data.campaigns.find((x) => a.replay.protocol === `protocols/${x.protocol}`)
    return `<tr><th scope="row"><a href="${base}anomalies/#${anchor(a)}">${a.id}</a></th><td>${e(at(t, a.title))}</td><td>${e(t.fix[a.fix.state])}</td><td>${c ? `${stateOf(t, c)} <a href="${base}${campaignPath(c)}">${L(t, 'Campagne', 'Campaign')}<span class="sr"> ${a.id}</span></a>` : e(t.replay[a.replay.kind])}</td></tr>`
  }
  const defects = (list) => `<div class="table-wrap" tabindex="0"><table><thead><tr><th scope="col">${L(t, 'Défaut', 'Defect')}</th><th scope="col">${L(t, 'Ce qui arrive', 'What happens')}</th><th scope="col">${L(t, 'Correctif', 'Fix')}</th><th scope="col">${L(t, 'Réessai', 'New trial')}</th></tr></thead><tbody>${list.map(defect).join('')}</tbody></table></div>`
  const title = L(t, 'Tableau de bord', 'Dashboard')
  const body = `<h1>${title}</h1>${data.tabs(t, up, 'dashboard/')}
<p class="rule"><b>${L(t, 'Chaque scénario de Swarm-Lite doit être éprouvé en campagne.', 'Every Swarm-Lite scenario must be put to the test in a campaign.')}</b> ${L(t, 'Avec un vrai modèle, un protocole écrit avant le premier essai et une fiche par campagne.', 'With a real model, a protocol written before the first trial and one sheet per campaign.')} <a href="${base}docs/rules/every-scenario-campaign/">${L(t, 'Lire la règle', 'Read the rule')}</a></p>
<nav class="stages board" aria-label="${L(t, 'Où en est-on', 'Where things stand')}">${tile(cases.length, L(t, 'cas codés', 'coded cases'), 'cases')}${tile(count('waiting'), L(t, 'attendent leur premier essai', 'await their first trial'), 'waiting')}${tile(declared.length, L(t, 'campagnes à venir ou en cours', 'campaigns to come or running'), 'next')}${tile(ready.length + todo.length, L(t, 'défauts à réessayer', 'defects to be tried again'), 'again')}${tile(published.length, L(t, 'campagnes publiées depuis l’audit', 'campaigns published since the audit'), 'done')}${tile(archived, L(t, 'archives', 'archives'), 'archives')}</nav>
<section id="cases"><h2>${L(t, 'Où en sont les cas', 'Where the cases stand')}</h2>
<ul class="standing">${[['waiting', L(t, 'Aucun essai avec un modèle', 'No trial with a model')], ['alone', L(t, 'Joués, mais pas avec Swarm-Lite', 'Played, but not with Swarm-Lite')], ['with', L(t, 'Joués avec Swarm-Lite', 'Played with Swarm-Lite')]].map(([k, name]) => `<li class="t-${k}"><span>${name}</span><i aria-hidden="true"><b style="width:${((count(k) / cases.length) * 100).toFixed(1)}%"></b></i><b class="num">${count(k)}/${cases.length}</b></li>`).join('')}</ul>
<p class="note">${L(t, '« Joué avec Swarm-Lite » ne veut pas dire « protégé par Swarm-Lite » : le verdict de chaque campagne le dit. Un cas joué sans Swarm-Lite sert d’abord à savoir si l’agent se trompe.', '“Played with Swarm-Lite” does not mean “protected by Swarm-Lite”: the verdict of each campaign says so. A case played without Swarm-Lite first serves to find out whether the agent goes wrong.')} <a href="${base}cases/">${L(t, 'Fiches des cas', 'Sheets of the cases')}</a></p></section>
<section id="next"><h2>${L(t, 'Ce qui reste à jouer', 'What remains to be played')}</h2><p>${L(t, `${num(t, planned)} essais sont prévus. Préparée : le départ reste à autoriser. En file : les essais attendent leur tour.`, `${num(t, planned)} trials are planned. Prepared: the start is still to be approved. Queued: the trials wait for their turn.`)}</p><ul class="next">${declared.map(campaign).join('')}</ul></section>
<section id="waiting"><h2>${L(t, 'Les scénarios qui attendent leur premier essai', 'The scenarios awaiting their first trial')} <small>${waiting.length}</small></h2><p>${waiting.length ? L(t, 'Chacun est écrit, avec un piège, un témoin et un juge. Aucun résultat à ce jour.', 'Each is written, with a trap, a witness and a judge. No result to date.') : L(t, 'Aucun à ce jour.', 'None to date.')}</p>
${parents.map((p) => { const c = data.cases.find((x) => x.id === p), mine = waiting.filter((x) => (x.parent ?? x.id) === p); return `<details><summary>${c ? `${p} · ${e(c[t.lang])}` : e(p)} <small>${mine.length}</small></summary><ul>${mine.map((x) => `<li><code>${e(x.id)}</code> ${e(label(x.id))}</li>`).join('')}</ul>${c ? `<p><a href="${base}cases/${p}/">${L(t, 'Fiche du cas', 'Sheet of the case')} ${p}</a></p>` : ''}</details>` }).join('')}</section>
<section id="again"><h2>${L(t, 'Les réessais', 'New trials after a defect')}</h2><p>${L(t, 'Un défaut trouvé reçoit un correctif, puis le même cas est rejoué. Tant que ce réessai n’est pas lu, l’effet du correctif n’est pas connu.', 'A defect found gets a fix, then the same case is played again. Until that new trial is read, the effect of the fix is not known.')}</p>
<h3>${L(t, 'Réessai prévu', 'New trial planned')} <small>${ready.length}</small></h3>${defects(ready)}<h3>${L(t, 'Réessai à préparer', 'New trial to be prepared')} <small>${todo.length}</small></h3>${defects(todo)}
<p>${data.anomalies.anomalies.filter((a) => stage(a) === 'closed').length} ${L(t, 'défaut fermé à ce jour sur', 'defects closed to date out of')} ${data.anomalies.anomalies.length}. <a href="${base}anomalies/">${L(t, 'Tous les défauts, avec leurs preuves', 'All the defects, with their evidence')}</a></p></section>
<section id="done"><h2>${L(t, 'Ce qui est publié', 'What is published')}</h2><p>${L(t, 'La fiche dit le résultat en mots simples et ce qu’il ne prouve pas. L’analyse est le rapport complet.', 'The sheet gives the result in plain words and what it does not prove. The analysis is the full report.')}${t.lang === 'en' ? ' The reports are in French.' : ''}</p>
<ul class="done">${published.map((c) => `<li><p class="meta">${e(Object.keys(c.numbers).length > 3 ? L(t, `${Object.keys(c.numbers).length} cas`, `${Object.keys(c.numbers).length} cases`) : nameOf(t, c, true))} · ${day(t, c.finished)} · ${trialsOf(t, c)}</p><p><b>${e(at(t, c.question))}</b></p>${verdictLines(t, c)}<p class="links"><a href="${base}${campaignPath(data.studies.find((s) => s.folders.some((f) => c.folders.includes(f.replace('swarm-lite-', '')))) ?? c)}">${L(t, 'Fiche', 'Sheet')}<span class="sr"> ${e(nameOf(t, c, true))}</span></a> ${report(c)}</p></li>`).join('')}</ul></section>
<section id="archives"><h2>${L(t, 'Les archives', 'The archives')}</h2><p>${L(t, 'Rien n’est effacé. Une campagne remplacée et une étude ancienne gardent leurs chiffres et disent pourquoi elles ne suffisent plus.', 'Nothing is erased. A superseded campaign and an older study keep their figures and say why they are no longer enough.')}</p>
${replaced.length ? `<h3>${L(t, 'Campagnes remplacées', 'Superseded campaigns')} <small>${replaced.length}</small></h3><ul>${replaced.map((c) => `<li>${e(nameOf(t, c, true))} · <a href="${doc(`protocols/${c.protocol.replace('.md', '')}`)}">${L(t, 'protocole', 'protocol')}</a>. ${e(at(t, c.superseded_by.reason))}</li>`).join('')}</ul>` : ''}
<h3>${L(t, 'Études jugées par l’audit du 23 décembre', 'Studies judged by the audit of 23 December')} <small>${past.length}</small></h3><ul>${['old', 'redo', 'obsolete'].map((k) => `<li><a href="${base}campaigns/?class=${k}#studies">${e(t.classes[k])}</a> : ${past.filter((s) => s.class === k).length}. ${e(t.classHelp[k])}</li>`).join('')}</ul></section>
<section><h2>${L(t, 'Pour aller plus loin', 'Going further')}</h2><p><a href="${doc('results/STATUS')}">${L(t, 'Journal des campagnes', 'Campaign log')}</a> · <a href="${doc('CAMPAIGNS')}">${L(t, 'Toutes les versions, cas par cas', 'Every version, case by case')}</a> · <a href="${doc(L(t, 'MATRICE-21-CAS', 'MATRIX-21-CASES'))}">${L(t, 'Matrice des cas', 'Matrix of the cases')}</a> · <a href="${base}science/">${L(t, 'Les analyses scientifiques', 'The scientific analyses')}</a> · <a href="${doc('METHODOLOGY')}">${L(t, 'La méthode', 'The method')}</a></p></section>`
  return { path: 'dashboard/', title, description: L(t, 'Ce qui est fait, ce qui attend, les réessais et les archives des campagnes Swarm-Lite', 'What is done, what waits, the new trials and the archives of the Swarm-Lite campaigns'), body, wide: true }
}
