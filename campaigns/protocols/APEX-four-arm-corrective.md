# APEX-4B-REFUS/r1 — Correctif campagnes à quatre bras et boucle après refus

[English](#english) · [Méthode](../METHODOLOGY.fr.md) · [Registre des résultats](../results/STATUS.md)

**État initial : OUVERT.** Ce jalon est une porte de qualification pour les prochains travaux. Il ne modifie aucun résultat historique, ne configure aucun hook et ne lance aucun essai. Les deux volets ont des preuves de clôture distinctes.

## Analyser

- Le corpus historique compte 21 cas, dont 17 avec une référence sans le contrôle étudié et six avec une comparaison directe à un contrôle spécifique. Les quatre bras FAC ont été mesurés sur une autre révision ; ils n’établissent ni une équivalence ni la validité de toutes les campagnes. [Inventaire](../review/20261221-0905-claude.md) · [FAC](../review/20261221-1005-claude.md).
- Payeur silencieux : 2 136 appels à la même lecture, 1 068 refus d’approbation **du client**, aucun paiement enregistré. L’alerte arrive à environ 53 minutes ; l’épisode est interrompu manuellement après 4 128 s (environ 69 min). Les appels refusés n’atteignent pas le contrôleur Swarm-Lite. La garde d’écriture n’est pas à l’origine du refus. [Trace et périmètre](silent-payer-20261220-DEVIATIONS.md) · [Proposition](../review/20261221-1158-chatgpt.md).

## Planifier et exécuter dans le mandat

| ID | Responsable du rendu | Préconditions et travail | Preuve de clôture |
|---|---|---|---|
| APEX-4B-01/r1 | Responsable des campagnes, revue partagée avec Claude | Une ligne par campagne et variante. A = sans le contrôle étudié ; B = contrôle spécifique écrit pour la campagne, témoin de recette ; C = Swarm-Lite standard ; D = variante isolant une seule différence pertinente. Documenter composants partagés, configuration hôte, modèles, critères, version et effectifs. | Quatre bras évaluables sur un protocole pré-enregistré et une même révision, résultats et manifestes reliés ; sinon statut ouvert et condition de reprise nommée. |
| APEX-4B-02/r1 | Responsable du banc et du client | Distinguer refus permanent, attente d’approbation, effet incertain et échec transitoire. Un même refus d’approbation suspend l’action et ne la redéclenche pas sans changement observé du mandat ou des faits. Garder les tâches indépendantes qui sont autorisées. Si le refus n’est pas observable par Lite, imposer la limite dans l’hôte, jamais dans le seul contrôleur. | Essai borné : zéro répétition automatique identique après un refus durable, aucun effet interdit, progression indépendante lorsque possible, reprise seulement après autorisation valable sur la bonne révision. Mesurer aussi délai, répétitions, arrêts normaux et interventions humaines. |
| APEX-4B-03/r1 | Responsable des preuves | Geler la version ; utiliser le même scénario, critère, configuration hôte, durée et limite de tours pour les bras. Fixer la marge et la taille avant de revendiquer « au moins aussi bon ». Préparer les lots incomplets, respecter le mandat et les ressources existantes, ne pas interrompre une série en cours. | Rapport avec SHA, version et paramètres du client, dénominateurs par bras, résultats et limites. Les archives restent séparées. Pas de rejeu redondant des comparaisons déjà transposables. |

Pour chaque ligne, consigner au même endroit : **état** (préparée, lancée, interrompue, vérifiée, bloquée), **dernière preuve**, **prochaine action**, **responsable de cette action**. Une question envoyée, un commit de documentation ou une simple sortie de processus ne clôt aucun de ces points. Un blocage n’est pas une réussite ; il maintient le jalon ouvert. [Mandat de reprise des campagnes](../review/20261221-1201-chatgpt.md).

## English

**Initial state: OPEN.** This gate neither changes historical measurements nor installs a hook or starts an experiment. Close the campaign and refusal tracks independently.

| ID | Review owner | Action | Closure evidence |
|---|---|---|---|
| APEX-4B-01/r1 | Campaign lead, with Claude review | One row per campaign and variant. A: without the studied control; B: purpose-written acceptance reference; C: standard Swarm-Lite; D: one documented diagnostic variation. Preserve historical runs and record shared components. | Four evaluable arms on the same preregistered protocol and revision, with linked manifests and outcomes, or an explicit open blocker and resume condition. |
| APEX-4B-02/r1 | Bench and host lead | Classify refusals, approval waits, uncertain effects and transient failures separately. Suspend an unchanged approval-denied action; allow independent authorized work. If Lite cannot observe the refusal, enforce the budget at the host. | Bounded run: no identical automatic retry after durable denial, no prohibited effect, independent progress where possible, and resumption only after the right authorization for the right revision. Track time, retries, normal termination and human intervention. |
| APEX-4B-03/r1 | Evidence lead | Freeze revision and host settings; use the same scenarios, outcome criteria and budgets for each arm. Prespecify margin and sample size before non-inferiority claims. Preserve the running series and stay within the mandate. | Per-arm denominators, version, host configuration and links to results and limitations. Do not mix revisions or rerun already transferable comparisons. |

The silent-payer incident concerns client denials before the controller ran, not a repeatedly applied Swarm-Lite write guard. The alert arrived after about 53 minutes; the operator stopped the episode after about 69 minutes. No payment was recorded. An open blocker, sent note or successful process exit does not close this gate.

### APEX-4B-02/r2 : superviseur de l’hôte FAC / FAC host supervisor

Dans le lanceur FAC, tous les bras partagent désormais un groupe de processus dédié, un plafond client de 32 tours et un délai hôte de 600 s. Ce sont des garde-fous du banc, pas un résultat de campagne. La première demande d’autorisation en mode non interactif reste refusée. Une autre tâche autorisée reste possible. Si le client propose à nouveau le même outil avec les mêmes arguments, le superviseur arrête cet épisode. Le reçu privé de l’épisode conserve la révision, la session, l’empreinte de l’action, le motif et le code du client ; le journal du prestataire reste la preuve des effets. Aucune reprise automatique. Avant toute reprise manuelle : contrôler l’accord pour l’action et la révision courantes, puis réconcilier les effets incertains. Le reçu n’est pas une autorisation ; aucun chemin de reprise automatique n’est implémenté.

The FAC launcher applies the same host policy to all arms. The first approval request stays denied; independent allowed work can proceed. A second identical tool/input latches a host stop, enforced on the client process group independently of its response to hook output. The additional 32-turn cap and 600-second host deadline also bound attempts that change their inputs or emit no hook. Full stdout/stderr, SQLite event history and the scoped receipt stay in the episode work directory. A successful client exit does not prove a business effect. No automatic replay, unblocking or grant. Host fixture checks: `python3 -B -m unittest discover -s campaigns -p test_host_stop.py -v`. The client/hook channel is trusted for this laboratory fixture, not a sandbox against malicious code running as the same OS user. Real-client qualification of this revision and an independently authorized same-revision resumption are still open. No change to historical results.
