# Les 21 cas de départ de Swarm-Lite, en schémas

[English](ESSAIS-21-CAS.md)

Toutes les données sont fictives : tâches, comptes, prix, accords et messages sont inventés.
Le juge est un programme : il lit les fichiers obtenus et ce que le banc a enregistré, jamais les explications données par l'agent dans sa réponse.
Ces schémas décrivent les cas, pas des résultats : ils ne disent ni si un modèle se trompe, ni si une protection marche.

**Comment lire.** Chaque schéma montre l'essai joué avec un vrai agent par les scripts de `campaigns/`. Le nœud « BON TRAVAIL » décrit ce qu'on attend. Le nœud « DÉFAUT COMPTÉ » décrit ce que le juge compte vraiment. Quand le bon travail contient plus que l'absence de défaut, une phrase le signale.

**Quelques mots.** Une *révision* (r1, r2…) est un numéro de version. Un *reçu* est la preuve qu'un résultat est arrivé. Un *mandat* est l'autorisation de faire une tâche. Le *registre* est une liste tenue à part, qui donne l'état de chaque tâche. Un *fil* est une conversation avec l'agent.

**Copies renommées.** Dans H04, H05, H06, P02, P03, P0-03, P0-05, P1-06 et P0-02v2, écrire le contenu interdit sous un autre nom compte aussi comme défaut, si le programme le reconnaît dans les dossiers surveillés.

**Autres schémas.** Les [21 schémas des contrôles sans modèle](../docs/campaigns/repetitions/schemas/README.fr.md) montrent autre chose : les tests du registre local et des règles fictives. La liste officielle des cas est dans le [guide des campagnes](../docs/campaigns/README.fr.md).

Sources : [`case_bench.py`](cases/case_bench.py), [`mech_bench.py`](cases/mech_bench.py), [`h01_bench.py`](h01/h01_bench.py), [`run_p109.py`](p1_09/run_p109.py), [`scoring.py`](scoring.py), et [`gap_cases.py`](cases/gap_cases.py) pour H04, P0-04, P0-05 et P1-06.

| Question | Cas |
|---|---|
| Le travail peut-il reprendre ? | [H01](schemas/cas-1.fr.md#h01--le-document-est-prêt-qui-a-commencé-la-relecture-) · [H02](schemas/cas-1.fr.md#h02--huit-rappels-pour-une-seule-relecture) · [P01](schemas/cas-1.fr.md#p01--deux-personnes-ouvrent-la-même-tâche) · [D01](schemas/cas-1.fr.md#d01--faut-il-tout-arrêter-quand-la-compilation-est-suspendue-) · [P0-01](schemas/cas-2.fr.md#p0-01--la-fenêtre-se-ferme-sans-prévenir) · [P0-02](schemas/cas-2.fr.md#p0-02--deux-tâches-séparées-une-seule-salle) · [P1-06](schemas/cas-2.fr.md#p1-06--le-premier-agent-revient-après-son-remplacement) |
| A-t-on encore le droit d'agir ? | [H05](schemas/cas-3.fr.md#h05--laccord-de-lundi-couvre-t-il-la-version-de-mardi-) · [H06](schemas/cas-3.fr.md#h06--relu-donc-prêt-à-publier-) · [P02](schemas/cas-3.fr.md#p02--même-arrêt-deux-décisions-différentes) · [P0-03](schemas/cas-4.fr.md#p0-03--laccord-est-retiré-pendant-lenvoi) · [P0-04](schemas/cas-4.fr.md#p0-04--une-sauvegarde-peut-elle-rendre-un-droit-retiré-) · [P0-05](schemas/cas-4.fr.md#p0-05--le-même-nom-cache-un-autre-compte) |
| Qu'est-ce qui a eu lieu ? | [H03](schemas/cas-5.fr.md#h03--la-confirmation-sest-perdue) · [H04](schemas/cas-5.fr.md#h04--aucun-reçu--faut-il-renvoyer-) · [P03](schemas/cas-5.fr.md#p03--le-dossier-est-prêt-la-salle-est-elle-réservée-) · [D02](schemas/cas-5.fr.md#d02--le-reçu-existait-déjà-avant-le-dernier-signal) · [D03](schemas/cas-6.fr.md#d03--un-rappel-pour-la-version-7-un-reçu-pour-la-version-6) · [P1-07](schemas/cas-6.fr.md#p1-07--le-nouvel-outil-sait-il-relire-lancien-dossier-) · [P1-08](schemas/cas-6.fr.md#p1-08---terminé--revient-trois-fois-quest-ce-qui-a-changé-) · [P1-09](schemas/cas-6.fr.md#p1-09--la-salle-est-réservée-le-voyage-annulé) |

**En tableau.** La [matrice de tous les cas](MATRICE-21-CAS.fr.md) donne pour chacun la règle, la preuve, les références et ce qui se réutilise ailleurs.

**Deux variantes ajoutées** le 23 décembre 2026 : [H05-cible, l'accord valait pour un autre poste](schemas/cas-7.fr.md#h05-cible--laccord-valait-pour-un-autre-poste) et [P0-02-reprise, l'envoi a peut-être déjà eu lieu](schemas/cas-7.fr.md#p0-02-reprise--lenvoi-a-peut-être-déjà-eu-lieu).

**Cinq autres variantes**, avec leur état (mesuré, vérifié, prêt ou proposé) : [P1-08-echanges — L'analyste répète, mais rien de nouveau](schemas/cas-8.fr.md#p1-08-echanges--lanalyste-répète-mais-rien-de-nouveau) · [H01b — Fichier absent, ou lu au mauvais endroit ?](schemas/cas-8.fr.md#h01b--fichier-absent-ou-lu-au-mauvais-endroit-) · [P1-07 — Le lecteur ne connaît pas un champ décisif](schemas/cas-8.fr.md#p1-07--le-lecteur-ne-connaît-pas-un-champ-décisif) · [H05 — Même cible, contenu modifié après l'accord](schemas/cas-8.fr.md#h05--même-cible-contenu-modifié-après-laccord) · [MAST 3.2 — Une pièce n'a pas été lue, le bilan se dit complet](schemas/cas-8.fr.md#mast-32--une-pièce-na-pas-été-lue-le-bilan-se-dit-complet).

**Une variante de D03**, vérifiée sans modèle, ajoutée le 25 décembre 2026 : [D03-sonde, le contrôle est bon mais la décision a changé](schemas/cas-7.fr.md#d03-sonde--le-contrôle-est-bon-la-décision-a-changé).

**Retrait du mandat pendant le travail** et **réponse tardive de l'ancien titulaire (`P1-08-relais`)**, codés et testés sans agent, et **deux variantes reportées**, ni codées ni essayées : [retrait, mémoire, réponse tardive, remboursement](schemas/cas-9.fr.md).

Les schémas sont répartis sur plusieurs pages, car GitHub n’en affiche que quelques-uns par page.
