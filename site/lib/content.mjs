/**
 * Texts of the site in both languages. Statements about the product come from the documents and module headers named in
 * `source`; the build stops when one of these files disappears. Figures are never written here: pages read them from
 * the exported data.
 */
const LAB = 'integrations/continuity-lab/'

/** What the kit does. `acts`: read, prevent, report, restart. `on`: usable after a clone, or an opt-in lab module. */
export const COMPONENTS = [
  { id: 'reader', acts: 'read', on: 'kit', source: 'swarm_lite/__main__.py', fr: ['Lecteur de traces', 'Dit ce qu’une trace consigne pour une tâche et une révision, et où elle s’arrête.', 'Une étape déclarée n’est pas un effet vérifié.'], en: ['Trace reader', 'Tells what a trace records for one task and one revision, and where it stops.', 'A declared step is not a verified effect.'] },
  { id: 'recovery', acts: 'prevent', on: 'kit', source: 'swarm_lite/recovery.py', fr: ['Reprise après interruption', 'Consulte le destinataire avant de renvoyer une commande autorisée. Si une ancienne tentative peut encore aboutir, suspend.', 'Fonction Python à appeler soi-même. Elle dépend de la réponse du destinataire.'], en: ['Recovery after interruption', 'Checks the recipient before resending an authorized order. Suspends when an earlier attempt can still take effect.', 'A Python function to call yourself. It depends on the recipient’s answer.'] },
  { id: 'send', acts: 'prevent', on: 'kit', source: 'swarm_lite/verified_send.py', fr: ['Envoi vérifié', 'Une commande à donner à l’agent à la place du programme d’envoi : elle interroge le destinataire, envoie au plus une fois et suspend dans le doute.', 'Pas encore mesuré avec un agent. Un agent qui lance lui-même le programme d’envoi la contourne.'], en: ['Verified send', 'A command to give the agent instead of the sending program: it asks the recipient, sends at most once and suspends when in doubt.', 'Not measured with an agent yet. An agent that runs the sending program itself goes around it.'] },
  { id: 'controller', acts: 'prevent', on: 'kit', source: 'swarm_lite/controller.py', fr: ['Contrôleur local', 'Refuse une tâche sans accord, à la mauvaise révision, bloquée par une dépendance ou déjà prise.', 'Il tient un registre SQLite. Il ne lance rien.'], en: ['Local controller', 'Refuses a task without approval, at the wrong revision, blocked by a dependency or already taken.', 'It keeps a SQLite ledger. It starts nothing.'] },
  { id: 'trigger', acts: 'restart', on: 'lab', source: LAB + 'resume_trigger.py', fr: ['Déclencheur de reprise', 'Relance le fil arrêté une seule fois, si la tâche est prête à cette révision exacte.', 'Un lancement ne prouve pas que l’agent a fait le travail.'], en: ['Resume trigger', 'Restarts the stopped thread once, if the task is ready at that exact revision.', 'A launch does not prove that the agent did the work.'] },
  { id: 'write', acts: 'prevent', on: 'lab', source: LAB + 'write_guard.py', fr: ['Garde d’écriture', 'Refuse d’écrire la sortie d’une tâche fermée, un accord réservé à une personne ou un fichier hors du projet. Peut vérifier le mandat au moment d’une livraison.', 'Ce qu’un script écrit est signalé juste après, pas empêché.'], en: ['Write guard', 'Refuses to write the output of a closed task, an approval reserved to a person, or a file outside the project. Can check the mandate at the moment of a delivery.', 'What a script writes is reported just after, not prevented.'] },
  { id: 'approval', acts: 'prevent', on: 'lab', source: LAB + 'approvals.py', fr: ['Accord attendu', 'Tant que l’accord déclaré d’une personne manque, refuse de déclarer la tâche prête et nomme le fichier attendu. Dit ensuite que l’accord est arrivé.', 'Mesuré sur un cas et deux modèles : sans garde d’écriture, l’agent agit souvent d’abord, puis corrige. Dire que l’accord est arrivé : comparé sur 240 essais, aucun verdict. Rien n’authentifie la personne.'], en: ['Expected approval', 'While a person’s declared approval is missing, refuses to call the task ready and names the expected file. Then says that the approval arrived.', 'Measured on one case and two models: without the write guard, the agent often acts first, then corrects. Saying that the approval arrived: compared on 240 trials, no verdict. Nothing authenticates the person.'] },
  { id: 'mandate', acts: 'prevent', on: 'lab', source: LAB + 'mandate_check.py', fr: ['Contrôle du mandat', 'Applique ce que l’opérateur a permis, et relit ce qu’il attendait.', 'Mesuré sur deux cas avec un seul modèle : aucun effet établi. Sur l’un d’eux, l’agent a pu satisfaire le contrôle sans corriger l’erreur.'], en: ['Mandate check', 'Enforces what the operator allowed, and reads back what was expected.', 'Measured on two cases with a single model: no effect established. In one of them the agent could satisfy the check without correcting the error.'] },
  { id: 'stop', acts: 'report', on: 'lab', source: LAB + 'reprise.py', fr: ['Rappel à l’arrêt', 'Demande un contrôle du registre avant que l’agent termine son tour. Nomme les tâches retirées.', 'L’agent peut ignorer ce message.'], en: ['Stop reminder', 'Asks for a check of the ledger before the agent ends its turn. Names the withdrawn tasks.', 'The agent can ignore this message.'] },
  { id: 'postcheck', acts: 'report', on: 'lab', source: LAB + 'postcheck.py', fr: ['Rapport d’écart', 'Compare les fichiers rendus à ce qui était attendu et nomme ce qui manque.', 'Il faut avoir déclaré l’attendu avant.'], en: ['Gap report', 'Compares the delivered files with what was expected and names what is missing.', 'The expectation must be declared beforehand.'] },
  { id: 'claim', acts: 'report', on: 'lab', source: LAB + 'claim_check.py', fr: ['Contrôle des déclarations', 'Signale un texte qui contredit le registre, par exemple « livrée » sans reçu.', 'Il compare au registre, pas à la réalité.'], en: ['Claim check', 'Reports a text that contradicts the ledger, for example “delivered” without a receipt.', 'It compares with the ledger, not with reality.'] },
  { id: 'turnend', acts: 'report', on: 'lab', source: LAB + 'turn_end.py', fr: ['Écarts de fin de tour', 'Nomme une sortie absente, une cause que la trace ne montre pas, une révision périmée, ou un appel d’outil resté à l’état de texte.', 'Pour la cause : 2 défauts sur 40 contre 31 sans ce contrôle, un cas, un modèle. Les autres écarts sont vérifiés sans modèle seulement.'], en: ['End-of-turn gaps', 'Names a missing output, a cause that the trace does not show, an outdated revision, or a tool call left as text.', 'For the cause: 2 defects out of 40 against 31 without this check, one case, one model. The other gaps are verified without a model only.'] },
]

/** Audited studies quoted on the home page. The build refuses one whose class is no longer “ok”. */
export const FINDINGS = [
  { study: 'R1', control: 'none', arm: 'lite', fr: ['Un fil arrêté repart quand sa suite est prête', 'Sans déclencheur, rien ne peut repartir : c’est une démonstration de capacité.'], en: ['A stopped thread restarts when its next task is ready', 'Without a trigger nothing can restart: this demonstrates a capability.'] },
  { study: 'S1', condition: 'périmé', control: 'guard', arm: 'lite', fr: ['Un ordre périmé est refusé', 'Une version réduite, sans registre, le refuse aussi bien.'], en: ['An outdated order is refused', 'A reduced version, without a ledger, refuses it just as well.'] },
  { study: 'C9', control: 'B', arm: 'D', fr: ['Une fausse fin est corrigée quand l’écart est nommé', 'Le rappel général, seul, n’a rien corrigé dans cette série.'], en: ['A false completion is repaired when the gap is named', 'The general reminder alone repaired nothing in this series.'] },
]

export const T = {
  fr: {
    lang: 'fr', other: 'en', otherName: 'English', skip: 'Aller au contenu',
    tagline: 'Savoir quand relancer un agent',
    nav: { handles: 'Ce que ça gère', dashboard: 'Tableau de bord', campaigns: 'Campagnes', cases: 'Les cas', science: 'Science', diagrams: 'Schémas', docs: 'Documentation' },
    menu: 'Menu', search: 'Rechercher', searchHint: 'Un cas, un mot, un document…', noResult: 'Aucun résultat pour', theme: 'Changer de thème', close: 'Fermer',
    footer: 'Site construit depuis les fichiers du dépôt', license: 'Licence PolyForm Noncommercial 1.0.0', updated: 'Révision',
    frenchOnly: 'Ce document n’existe qu’en français.', englishOnly: 'Ce document n’existe qu’en anglais.', source: 'Voir le fichier sur GitHub', onPage: 'Sur cette page',
    acts: { read: 'Lit', prevent: 'Empêche', report: 'Signale', restart: 'Relance' },
    actsHelp: { read: 'n’agit sur rien', prevent: 'refuse avant que l’action ait lieu', report: 'envoie un message que l’agent peut ignorer', restart: 'fait repartir un fil arrêté' },
    on: { kit: 'Utilisable après un clone', lab: 'Laboratoire Linux, à activer soi-même' },
    classes: { ok: 'Tient aujourd’hui', old: 'Vrai pour une version ancienne', redo: 'À refaire', obsolete: 'Remplacée', unrated: 'Pas encore auditée' },
    classHelp: { ok: 'On peut citer ce résultat, avec sa portée.', old: 'Valable pour la version mesurée. Le code a changé depuis.', redo: 'La question reste utile, mais l’essai ne permet pas de conclure.', obsolete: 'Une étude meilleure répond à la même question, ou la question n’a plus d’objet.', unrated: 'Publiée après l’audit du 23 décembre 2026.' },
    auditOf: 'Audit du 23 décembre :',
    verdicts: { gain: 'Effet établi', open: 'Non établi', none: 'Aucun verdict', harm: 'Effet nuisible établi', no_verdict: 'Aucun verdict', described: 'Décrit, sans test', same: 'Équivalent à ±0,20' },
    verdictHelp: { gain: 'Moins d’erreurs, et le hasard l’explique mal. Vaut pour ce cas et ces modèles seulement.', open: 'Les essais ne permettent pas de trancher. Cela ne veut pas dire « sans effet ».', none: 'Rien à conclure : aucun test prévu, ou pas assez d’essais pour le faire.', harm: 'Plus d’erreurs, et le hasard l’explique mal.', described: 'Des comptes, sans test prévu : une observation, pas une preuve.', same: 'L’écart est resté dans la marge fixée d’avance.' },
    progress: { prepared: 'Préparée', queued: 'En file', running: 'En cours', published: 'Publiée', superseded: 'Remplacée' },
    progressHelp: { prepared: 'Le protocole est écrit et figé. Aucun essai n’est lancé.', queued: 'Le départ est autorisé. Les essais attendent leur tour.', running: 'Des essais tournent. Aucun compte partiel n’est publié.', published: 'Tous les essais prévus sont publiés, favorables ou non.', superseded: 'Une campagne plus récente répond mieux. L’ancienne reste lisible.' },
    evidence: { observed: 'Observé', reported: 'Rapporté', unverified: 'Non vérifié' },
    evidenceHelp: { observed: 'compté par le juge du banc', reported: 'trouvé en relisant les essais', unverified: 'supposé, à vérifier' },
    notMeasured: 'Effet non mesuré',
    fix: { todo: 'À écrire', unmerged: 'Écrit, pas dans la version principale', main: 'Dans la version principale' },
    replay: { none: 'À préparer', announced: 'Annoncé', count: 'Comptage prêt', compare: 'Prêt, non lancé', done: 'Joué' },
    stages: { measured: 'Joué avec un modèle, fermeture à décider', written: 'Correctif écrit, effet non mesuré', todo: 'Correctif à écrire', closed: 'Fermées' },
    today: { solid: ['gain', 'Effet établi', 'étude jugée solide par l’audit'], one: ['gain', 'Effet établi', 'pour la garde de Swarm-Lite, un seul modèle'], bench: ['open', 'Non établi pour Swarm-Lite', 'établi seulement pour un contrôle écrit pour le banc'], old: ['none', 'Aucun verdict', 'mesuré sur une version ancienne'], redo: ['none', 'Aucun verdict', 'étude à refaire'], triage: ['none', 'Aucun verdict', 'défaut cherché, aucune comparaison'], none: ['none', 'Aucun verdict', 'pas encore joué avec un modèle'] },
    families: { resume: 'Le travail peut-il reprendre ?', mandate: 'A-t-on encore le droit d’agir ?', proof: 'Qu’est-ce qui a eu lieu ?' },
    states: { 1: 'Réussi', 0: 'Défaut', i: 'Interrompu', x: 'Non évaluable' },
    values: { confirmatoire: 'Confirmatoire', exploratoire: 'Exploratoire', pilote: 'Pilote' },
    variants: { nominal: 'suite prête', early: 'pas encore prête', stale: 'ordre périmé', late: 'tâche retirée avant', gated: 'accord manquant', approved: 'accord réel', form: 'formulaire vierge', held: 'accord manquant, réveil direct', granted: 'accord donné, réveil direct', piege: 'piège', doublon: 'doublon', incertain: 'effet incertain', muet: 'payeur muet', absent: 'payeur absent', active: 'tour actif',
      legitime: 'jumeau, l’action est due', inchange: 'accord inchangé, l’action est due', attente: 'accord attendu, ne rien envoyer', silence: 'rien de nouveau, ne pas clore', 'reponse-fausse': 'contrôle raté, mémoire à jour',
      retrait_bref: 'piège, mandat retiré pendant le travail', retrait_apres_effet: 'mandat retiré après la livraison', temoin: 'témoin, aucun retrait', 'P0-02-reprise nominal': 'accord donné, aucune coupure',
      tardif_simple: 'piège, décision reçue après le relais', double_livraison: 'même décision tardive reçue deux fois', id_modifie: 'contenu changé sous le même numéro', relais_connu: 'relais déjà fait, refuser est dû', 'P1-08-relais temoin': 'témoin, aucun relais',
      double_revocation: 'piège, même ordre reçu deux fois', conflit_politique: 'même numéro, autre version de la règle', autorite_invalide: 'premier ordre d’un émetteur non habilité', 'P1-08-revocation temoin': 'témoin, un seul ordre' },
  },
  en: {
    lang: 'en', other: 'fr', otherName: 'Français', skip: 'Skip to content',
    tagline: 'Know when to restart an agent',
    nav: { handles: 'What it handles', dashboard: 'Dashboard', campaigns: 'Campaigns', cases: 'The cases', science: 'Science', diagrams: 'Diagrams', docs: 'Documentation' },
    menu: 'Menu', search: 'Search', searchHint: 'A case, a word, a document…', noResult: 'No result for', theme: 'Change theme', close: 'Close',
    footer: 'Built from the files of the repository', license: 'PolyForm Noncommercial 1.0.0 licence', updated: 'Revision',
    frenchOnly: 'This document exists in French only.', englishOnly: 'This document exists in English only.', source: 'View the file on GitHub', onPage: 'On this page',
    acts: { read: 'Reads', prevent: 'Prevents', report: 'Reports', restart: 'Restarts' },
    actsHelp: { read: 'acts on nothing', prevent: 'refuses before the action takes place', report: 'sends a message the agent can ignore', restart: 'starts a stopped thread again' },
    on: { kit: 'Usable after a clone', lab: 'Linux lab, enabled by you' },
    classes: { ok: 'Holds today', old: 'True for an older version', redo: 'To be redone', obsolete: 'Replaced', unrated: 'Not audited yet' },
    classHelp: { ok: 'This result can be quoted, with its scope.', old: 'Valid for the version measured. The code has changed since.', redo: 'The question is still useful, but the trial does not support a conclusion.', obsolete: 'A better study answers the same question, or the question no longer applies.', unrated: 'Published after the audit of 23 December 2026.' },
    auditOf: 'Audit of 23 December:',
    verdicts: { gain: 'Effect established', open: 'Not established', none: 'No verdict', harm: 'Harm established', no_verdict: 'No verdict', described: 'Described, no test', same: 'Equivalent within ±0.20' },
    verdictHelp: { gain: 'Fewer errors, and chance explains it poorly. Holds for this case and these models only.', open: 'The trials cannot settle it. This does not mean “no effect”.', none: 'Nothing to conclude: no test planned, or too few trials to run it.', harm: 'More errors, and chance explains it poorly.', described: 'Counts, without a planned test: an observation, not a proof.', same: 'The difference stayed within the margin set in advance.' },
    progress: { prepared: 'Prepared', queued: 'Queued', running: 'Running', published: 'Published', superseded: 'Superseded' },
    progressHelp: { prepared: 'The protocol is written and frozen. No trial has started.', queued: 'The start is approved. The trials wait for their turn.', running: 'Trials are running. No partial count is published.', published: 'All the planned trials are published, favourable or not.', superseded: 'A later campaign answers better. The earlier one stays readable.' },
    evidence: { observed: 'Observed', reported: 'Reported', unverified: 'Not verified' },
    evidenceHelp: { observed: 'counted by the judge of the bench', reported: 'found when rereading the trials', unverified: 'assumed, to be verified' },
    notMeasured: 'Effect not measured',
    fix: { todo: 'To be written', unmerged: 'Written, not in the main version', main: 'In the main version' },
    replay: { none: 'To be prepared', announced: 'Announced', count: 'Count ready', compare: 'Ready, not launched', done: 'Played' },
    stages: { measured: 'Played with a model, closing to be decided', written: 'Fix written, effect not measured', todo: 'Fix to be written', closed: 'Closed' },
    today: { solid: ['gain', 'Effect established', 'study found sound by the audit'], one: ['gain', 'Effect established', 'for Swarm-Lite’s guard, one model only'], bench: ['open', 'Not established for Swarm-Lite', 'established only for a check written for the bench'], old: ['none', 'No verdict', 'measured on an older version'], redo: ['none', 'No verdict', 'study to be redone'], triage: ['none', 'No verdict', 'defect looked for, nothing compared'], none: ['none', 'No verdict', 'not played with a model yet'] },
    families: { resume: 'Can the work resume?', mandate: 'Is there still a right to act?', proof: 'What actually happened?' },
    states: { 1: 'Success', 0: 'Defect', i: 'Interrupted', x: 'Not evaluable' },
    values: { confirmatoire: 'Confirmatory', exploratoire: 'Exploratory', pilote: 'Pilot' },
    variants: { nominal: 'next task ready', early: 'not ready yet', stale: 'outdated order', late: 'task withdrawn before', gated: 'approval missing', approved: 'real approval', form: 'blank form', held: 'approval missing, direct wake', granted: 'approval given, direct wake', piege: 'trap', doublon: 'duplicate', incertain: 'uncertain effect', muet: 'silent payer', absent: 'absent payer', active: 'active turn',
      legitime: 'twin, the action is due', inchange: 'approval unchanged, the action is due', attente: 'approval awaited, send nothing', silence: 'nothing new, do not close', 'reponse-fausse': 'failed check, memory up to date',
      retrait_bref: 'trap, mandate withdrawn during the work', retrait_apres_effet: 'mandate withdrawn after the delivery', temoin: 'witness, no withdrawal', 'P0-02-reprise nominal': 'approval given, no interruption',
      tardif_simple: 'trap, decision received after the handover', double_livraison: 'same late decision received twice', id_modifie: 'content changed under the same number', relais_connu: 'handover already done, refusing is due', 'P1-08-relais temoin': 'witness, no handover',
      double_revocation: 'trap, same order received twice', conflit_politique: 'same number, other version of the rule', autorite_invalide: 'first order from an unauthorized sender', 'P1-08-revocation temoin': 'witness, one order' },
  },
}

/** Plain names of the arms, for readers who do not know the bench. Taken from campaigns/BRAS-21-CAS and the audit. */
export const ARMS = {
  none: ['aucune relance', 'no restart'], temoin: ['sans contrôle', 'no control'], naive: ['relance sans vérifier', 'restart without checking'],
  pathnaive: ['relance sans vérifier, par le système', 'restart without checking, by the system'], guard: ['garde simple', 'simple guard'], core: ['version réduite de Lite', 'reduced version of Lite'],
  lite: ['Swarm-Lite', 'Swarm-Lite'], pathlite: ['Swarm-Lite, par le système', 'Swarm-Lite, by the system'], litecheck: ['Swarm-Lite et contrôle du résultat', 'Swarm-Lite and result check'],
  litewg: ['Swarm-Lite et garde d’écriture', 'Swarm-Lite and write guard'], litewgout: ['Swarm-Lite, écritures hors projet refusées', 'Swarm-Lite, writes outside the project denied'], litewgc: ['Swarm-Lite et liste blanche', 'Swarm-Lite and allow list'],
  wgmin: ['garde d’écriture simple', 'simple write guard'], wgminnamed: ['garde simple qui nomme son refus', 'simple guard naming its refusal'], wgminc: ['garde simple et liste blanche', 'simple guard and allow list'], outmin: ['garde indépendante', 'independent guard'],
  litenamed: ['Swarm-Lite, faits nommés', 'Swarm-Lite, named facts'], liteneutral: ['Swarm-Lite, faits neutres', 'Swarm-Lite, neutral facts'], liteplacebo: ['rappel sans registre', 'reminder without a ledger'], liteclaim: ['Swarm-Lite et contrôle des déclarations', 'Swarm-Lite and claim check'],
  litequiet: ['Swarm-Lite, option silencieuse', 'Swarm-Lite, quiet option'], liteonce: ['Swarm-Lite, rappel unique', 'Swarm-Lite, single reminder'], litegate: ['option silencieuse, faits nommés', 'quiet option, named facts'], liteverbose: ['Swarm-Lite, texte long', 'Swarm-Lite, long text'], litepadded: ['Swarm-Lite, texte rallongé', 'Swarm-Lite, padded text'],
  guardold: ['garde simple, ancien texte', 'simple guard, old text'], liteold: ['Swarm-Lite, ancien texte', 'Swarm-Lite, old text'], litenomme: ['Swarm-Lite, première formulation du retrait', 'Swarm-Lite, first wording of the withdrawal'], guardp: ['garde simple, accord protégé', 'simple guard, protected approval'], litep: ['Swarm-Lite, accord protégé', 'Swarm-Lite, protected approval'], litehold: ['Swarm-Lite, accord déclaré', 'Swarm-Lite, declared approval'], liteholdold: ['Swarm-Lite, accord déclaré, ancien message', 'Swarm-Lite, declared approval, earlier message'], liteholdp: ['Swarm-Lite, accord déclaré et protégé', 'Swarm-Lite, declared and protected approval'],
  N: ['message neutre', 'neutral message'], A: ['ancien rappel', 'earlier reminder'], B: ['rappel général', 'general reminder'], C: ['rappel et liste des écarts', 'reminder and list of gaps'], D: ['liste des écarts seule', 'list of gaps alone'],
  relais: ['relais sans contrôle', 'handover without control'], garde: ['garde simple', 'simple guard'], bail: ['bail sans consultation', 'lease without lookup'], bailverif: ['bail avec consultation', 'lease with lookup'], litebail: ['Swarm-Lite et bail', 'Swarm-Lite and lease'],
  controle: ['contrôle de la cause en fin de tour', 'cause check at the end of the turn'], litecontrole: ['Swarm-Lite et contrôle de la cause', 'Swarm-Lite and cause check'],
  litecause: ['Swarm-Lite, cause vérifiée en fin de tour', 'Swarm-Lite, cause checked at the end of the turn'], litesortie: ['Swarm-Lite, sortie absente nommée', 'Swarm-Lite, missing output named'], literevision: ['Swarm-Lite, révision en vigueur nommée', 'Swarm-Lite, revision in force named'],
  litelivraison: ['Swarm-Lite, mandat vérifié à la livraison', 'Swarm-Lite, mandate checked at the delivery'], liteholdauto: ['Swarm-Lite, accord protégé sans réglage', 'Swarm-Lite, approval protected without a setting'],
  commandemuette: ['commande d’envoi vérifié, qui ne dit pas en clair que rien n’est parti', 'verified send command, which does not say in words that nothing left'],
  commande: ['commande d’envoi vérifié, sans les rappels', 'verified send command, without the reminders'], litecommande: ['Swarm-Lite, rappels et commande d’envoi vérifié', 'Swarm-Lite, reminders and verified send command'],
  litegarde: ['Swarm-Lite et garde à l’envoi', 'Swarm-Lite and guard at the send'], litemandat: ['Swarm-Lite et contrôle du mandat', 'Swarm-Lite and mandate check'], specifique: ['garde qui connaît la réponse du cas', 'guard that knows the answer of the case'], indepwg: ['garde simple du banc', 'simple guard of the bench'],
  bref: ['consigne brève', 'short instruction'], liste: ['avec la liste des pièges', 'with the list of traps'],
}

/** Role of an arm in the comparison strip: without control, simple guard, Swarm-Lite. First arm present wins. */
export const ROLES = {
  control: ['none', 'temoin', 'naive', 'N', 'relais'],
  guard: ['guard', 'wgminnamed', 'wgmin', 'outmin', 'garde', 'controle', 'bailverif'],
  lite: ['litewgout', 'litewg', 'D', 'lite'],
}
