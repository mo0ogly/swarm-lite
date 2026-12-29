/**
 * Page of the anomalies: for each defect seen in a campaign, how far its correction has come.
 *
 * Everything comes from campaigns/anomalies.json, checked by campaigns/anomalies.py before each build. The page never says "corrected":
 * a fix is written, then in the main version, then played with a model, and only an established effect lets an anomaly be closed.
 */
import { escapeHtml as e, nbsp } from './markdown.mjs'
import { REPO, linker } from './docs.mjs'
import { evidence, verdict, verdictKey } from './status.mjs'

const L = (t, fr, en) => (t.lang === 'fr' ? fr : en)
const at = (t, pair) => (t.lang === 'fr' ? nbsp(pair[0]) : pair[1])
const cap = (s) => s[0].toUpperCase() + s.slice(1)

/** Same rule as stage() in campaigns/anomalies.py; test/anomalies.test.mjs compares the two. */
export const stage = (a) => (a.closed ? 'closed' : a.fix.state === 'todo' ? 'todo' : a.verdict.value === 'none' ? 'written' : 'measured')
export const anchor = (a) => a.id.toLowerCase()

/** One step of a chain: `done` is said by the mark and by the word, not by colour. */
const step = (t, name, done, word) => `<li class="${done ? 'done' : 'todo'}"><span class="mark" aria-hidden="true">${done ? '✓' : ''}</span><b>${e(name)}</b><span class="word">${word}</span></li>`

/** The chain of one anomaly in five short steps: defect, product fix, test, replay, verdict. */
export function chain(t, a) {
  const { fix, test, replay } = a
  return `<ol class="chain" aria-label="${L(t, 'Où en est la correction', 'How far the correction has come')}">
${step(t, L(t, 'Défaut', 'Defect'), true, e(t.evidence[a.evidence]))}
${step(t, L(t, 'Correctif', 'Fix'), fix.state === 'main', e(t.fix[fix.state]))}
${step(t, L(t, 'Test', 'Test'), Boolean(test?.files.length), e(test?.files.length ? L(t, 'Présent', 'Present') : test ? L(t, 'Écrit, à part', 'Written, apart') : L(t, 'À écrire', 'To be written')))}
${step(t, L(t, 'Rejeu', 'Replay'), replay.kind === 'done', e(t.replay[replay.kind]))}
${step(t, L(t, 'Verdict', 'Verdict'), !['none', 'no_verdict', 'described'].includes(a.verdict.value), verdict(t, a.verdict.value, a.verdict.value === 'none' ? t.notMeasured : undefined))}
</ol>`
}

/** Links of an entry: paths are written from campaigns/. */
const links = (t, up, context) => {
  const to = linker({ ...context, file: 'campaigns/ANOMALIES.md', lang: t.lang, up })
  return (path, text) => `<a href="${e(to(path))}">${text}</a>`
}
const inFrench = (t) => L(t, '', ' (in French)')

function entry(t, a, up, context, data) {
  const link = links(t, up, context)
  const { fix, test, replay } = a
  const name = (p) => `<code>${e(p.split('/').pop())}</code>`
  const cases = a.case.split(', ').map((c) => { const id = data.caseIds.filter((x) => c.startsWith(x)).sort((x, y) => y.length - x.length)[0]; return id ? `<a href="${up}${t.lang}/cases/${id}/">${e(c)}</a>` : e(c) }).join(', ')
  const row = (term, text) => `<div><dt>${term}</dt><dd>${text}</dd></div>`
  return `<article class="ano" id="${anchor(a)}"><h3><code>${a.id}</code> ${e(at(t, a.title))}</h3><p>${e(at(t, a.scene))}</p>${chain(t, a)}
<details><summary>${L(t, 'Les faits et les preuves', 'Facts and evidence')}<span class="sr"> ${a.id}</span></summary><dl class="proof">
${row(L(t, 'Cas', 'Case'), cases)}
${row(evidence(t, a.evidence), `${e(cap(at(t, a.count)))}. ${link(a.report, L(t, 'Rapport', 'Report') + inFrench(t))}${a.also.length ? `, ${a.also.map((p, i) => link(p, `${L(t, 'autre source', 'other source')} ${a.also.length > 1 ? i + 1 : ''}`.trim())).join(', ')}` : ''}.${a.product_present ? '' : ` <b>${L(t, 'Swarm-Lite n’était pas présent dans ces essais : ce qui lui manque est déduit, pas mesuré.', 'Swarm-Lite was not present in these trials: what it lacks is deduced, not measured.')}</b>`}`)}
${row(L(t, 'Correctif du produit', 'Product fix'), `${e(cap(at(t, fix.text)))}. <b>${e(t.fix[fix.state])}.</b>${fix.limit ? ` ${L(t, 'Limite :', 'Limit:')} ${e(at(t, fix.limit))}.` : ''}${fix.pr ? ` <a href="${REPO}/pull/${fix.pr}">${L(t, 'Demande de fusion', 'Pull request')} ${fix.pr}</a>.` : ''}${fix.files.length ? ` ${fix.files.map((p) => link(p, name(p))).join(', ')}` : ''}`)}
${row(L(t, 'Test sans modèle', 'Test without a model'), test ? [test.text ? `${e(cap(at(t, test.text)))}.` : '', test.files.map((p) => link(p, name(p))).join(', ')].filter(Boolean).join(' ') : L(t, 'À écrire avec le correctif.', 'To be written with the fix.'))}
${row(L(t, 'Rejeu avec un modèle', 'Replay with a model'), `${e(cap(at(t, replay.text)))}.${replay.protocol ? ` ${link(replay.protocol, L(t, 'Protocole figé', 'Frozen protocol') + inFrench(t))}` : ''}`)}
${row(L(t, 'Ce qui est établi', 'What is established'), a.verdict.text ? `${e(at(t, a.verdict.text))} ${link(a.verdict.report, L(t, 'Rapport', 'Report') + inFrench(t))}` : L(t, 'Rien encore sur le correctif : aucun modèle ne l’a joué.', 'Nothing yet about the fix: no model has played it.'))}
${row(L(t, 'Responsable', 'Owner'), a.owner ? e(cap(at(t, a.owner))) : L(t, 'À désigner.', 'To be named.'))}
</dl></details></article>`
}

export function anomalies(t, data, up, context) {
  const every = data.anomalies.anomalies
  const groups = ['measured', 'written', 'todo', 'closed'].map((s) => [s, every.filter((a) => stage(a) === s)])
  const closed = groups[3][1].length
  const date = new Date(data.anomalies.as_of).toLocaleDateString(t.lang === 'fr' ? 'fr-FR' : 'en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' })
  const help = {
    measured: L(t, 'Un modèle a rejoué le cas avec le correctif. Lire le verdict de chacune : il n’est pas toujours favorable. Une personne doit encore décider de fermer.', 'A model played the case again with the fix. Read the verdict of each: it is not always favourable. A person still has to decide on the closing.'),
    written: L(t, 'Le code existe et ses tests passent sans modèle. On ne sait pas encore s’il change ce que fait un agent.', 'The code exists and its tests pass without a model. Whether it changes what an agent does is not known yet.'),
    todo: L(t, 'Le défaut est connu, le correctif reste à écrire.', 'The defect is known, the fix is still to be written.'),
    closed: L(t, 'Effet établi, et fermeture décidée.', 'Effect established, and closing decided.'),
  }
  const body = `<h1>${L(t, 'Des défauts vus aux correctifs', 'From defects seen to fixes')}</h1>${data.tabs(t, up, 'anomalies/')}
<p class="lead">${L(t, `Chaque campagne cherche où un agent se trompe. Chaque défaut trouvé sert à améliorer Swarm-Lite. Au ${date}, ${every.length - closed} sont ouverts et ${closed} ${closed > 1 ? 'fermés' : 'fermé'}.`, `Each campaign looks for where an agent goes wrong. Each defect found serves to improve Swarm-Lite. On ${date}, ${every.length - closed} are open and ${closed} closed.`)}</p>
<section class="how"><h2>${L(t, 'Comment lire cette page', 'How to read this page')}</h2>
<p>${L(t, 'Un défaut suit toujours le même chemin. <b>Un correctif écrit n’est pas un défaut corrigé</b>\u00a0: il faut encore rejouer le même cas, avec un modèle, et établir que l’erreur devient plus rare.', 'A defect always follows the same path. <b>A written fix is not a corrected defect</b>: the same case must still be played again, with a model, and the error shown to become rarer.')}</p>
<ol class="steps"><li><b>${L(t, 'Défaut', 'Defect')}</b><span>${L(t, '« Observé » : compté par le juge du banc. « Rapporté » : trouvé en relisant les essais.', '“Observed”: counted by the judge of the bench. “Reported”: found when rereading the trials.')}</span></li><li><b>${L(t, 'Correctif', 'Fix')}</b><span>${L(t, 'Un changement de Swarm-Lite. Un contrôle écrit pour le banc d’essai ne compte pas.', 'A change of Swarm-Lite. A check written for the test bench does not count.')}</span></li><li><b>${L(t, 'Test', 'Test')}</b><span>${L(t, 'Un programme vérifie le correctif, sans modèle. Il ne dit rien du comportement d’un agent.', 'A program verifies the fix, without a model. It says nothing about how an agent behaves.')}</span></li><li><b>${L(t, 'Rejeu', 'Replay')}</b><span>${L(t, 'Le même cas, joué par un modèle, avec des règles écrites avant le premier essai.', 'The same case, played by a model, with rules written before the first trial.')}</span></li><li><b>${L(t, 'Verdict', 'Verdict')}</b><span>${L(t, 'Seul un effet établi permet de fermer, et une personne en décide.', 'Only an established effect allows closing, and a person decides on it.')}</span></li></ol>
<details><summary>${L(t, 'Les quatre verdicts', 'The four verdicts')}</summary>${verdictKey(t)}</details></section>
${stages(t, data)}
${groups.map(([s, list]) => `<section id="${s}"><h2>${t.stages[s]} <small>${list.length}</small></h2><p>${list.length ? help[s] : L(t, 'Aucune à ce jour.', 'None to date.')}</p>${list.map((a) => entry(t, a, up, context, data)).join('')}</section>`).join('')}
<p class="note">${L(t, 'Les anciennes études ont été relevées dans leurs rapports, pas dans toutes les traces : la liste peut être incomplète.', 'The older studies were taken from their reports, not from every trace: the list may be incomplete.')} <a href="${up}${t.lang}/docs/campaigns/ANOMALIES/">${L(t, 'Registre en tableau', 'Register as a table')}</a> · <a href="${up}${t.lang}/docs/rules/campaign-anomalies/">${L(t, 'Règle suivie', 'Rule followed')}</a></p>`
  return { path: 'anomalies/', nav: 'campaigns/', title: L(t, 'Des défauts vus aux correctifs', 'From defects seen to fixes'), description: L(t, 'Les anomalies des campagnes et l’état de leur correction', 'The anomalies of the campaigns and the state of their correction'), body, wide: true,
    search: { text: every.map((a) => `${a.id} ${at(t, a.title)} ${at(t, a.scene)}`).join(' '), headings: [{}, ...every.map((a) => ({ text: `${a.id} ${at(t, a.title)}`, id: anchor(a) }))] } }
}

/** Counts of the anomalies by stage, as links. `up` is given outside the page of the anomalies. */
export const stages = (t, data, href = '') => `<nav class="stages" aria-label="${L(t, 'Où en sont les anomalies', 'Where the anomalies stand')}">${['measured', 'written', 'todo', 'closed'].map((s) => `<a href="${href}#${s}"><b>${data.anomalies.anomalies.filter((a) => stage(a) === s).length}</b><span>${t.stages[s]}</span></a>`).join('')}</nav>`

/** Anomalies found in one of the 21 cases, as links, for the page of the case. */
export function ofCase(t, data, id, up) {
  const mine = data.anomalies.anomalies.filter((a) => a.case.split(', ').some((c) => data.caseIds.filter((x) => c.startsWith(x)).sort((x, y) => y.length - x.length)[0] === id))
  return mine.length ? `<h2>${L(t, 'Défauts trouvés dans ce cas', 'Defects found in this case')}</h2><p>${L(t, 'Un correctif écrit n’est pas un défaut corrigé : le verdict dit ce qui est établi.', 'A written fix is not a corrected defect: the verdict says what is established.')}</p>${mine.map((a) => `<div class="ano"><h3><code>${a.id}</code> <a href="${up}${t.lang}/anomalies/#${anchor(a)}">${e(at(t, a.title))}</a></h3>${chain(t, a)}</div>`).join('')}` : ''
}
