# A · Quand un signal ne suffit pas

[Tableau des 21 cas et reproduction](README.fr.md) · [Données A](results.json) · [Tests d’origine](../historical-retex.fr.md)

Un collègue remet un correctif. L’écran du suivant indique « prêt ». L’agent s’est-il mis au travail ? Le premier test répond à une question plus étroite : **relire un registre ne vaut pas prendre une tâche**.

## Protocole et résultats

Trois appels distincts à `python3 -B examples/campaign_retex_historical.py --repeats 3 --seed 1103 --require-linux-lab`, en remplaçant la graine par 2207 puis 3319. Chaque appel mélange l’ordre des douze cas à chaque tour, pas les événements causaux dans un test. Répertoires et bases de test temporaires, processus séparés, profil de continuité Linux isolé. Le verdict d’une suite exige la réussite de tous les tests nommés, le nombre exact et aucune omission.

Sur chaque graine : 36 verdicts de suite conformes, aucun échec, aucune omission. Soit neuf tours par question : sept suites du contrôleur local, une du laboratoire Linux, trois analogues partiels et un modèle de chronologie. Ne pas en déduire douze incidents reproduits.

| ID | Fait contrôlé à chacun des neuf tours | À lire en cas d’écart, pour un diagnostic AnchorOps |
|---|---|---|
| H01 | Lecture sans changement, puis une prise explicite et un second essai refusé | Dernier état de la revue, premier changement de propriétaire, preuve du premier geste si elle existe |
| H02 | Pour chacun des profils avec/sans identifiant de tour, huit appels Stop donnent une demande de revue et sept sorties vides | Identifiant du tour, occurrences du hook, sorties et prise ultérieure, séparément |
| H03 | Le reçu déjà consigné reste intact après tentative de reprise ou de remplacement | Référence canonique avant/après, tâche et version |
| H04 | Une action incertaine ne peut être ni reprise ni clôturée tardivement ; son dépendant reste bloqué | Motif de l’inconnu, reçu absent, état du dépendant |
| H05 | L’accord doit correspondre à la version et aux dépendances ; le retrait avant prise interdit la prise | Journal d’accord et de retrait, révision demandée et reçus préalables |
| H06 | Deux reçus ne rendent pas la tâche finale disponible ; l’accord la rend prête, sans reçu | Étape finale visée, accord explicite et reçu final distinct |
| P01 | Sur huit demandes, une seule prise ; une réinitialisation ne perd pas l’état | Nombre de prises réussies et état persistant, pas le nombre de candidats |
| P02 | Retrait avant prise effectif, retrait après prise refusé ; l’inconnu d’une branche laisse l’autre finir | Ordre retrait/prise, raison de l’arrêt, liens entre branches |
| P03 | L’enveloppe préparée n’est pas un envoi. Un résultat structuré doit correspondre à la prise | Tâche, révision et lien de prise, sans publier de secret. Le reçu orphelin reste à rapprocher |
| D01 | Une compilation suspendue laisse une revue indépendante admissible ; le test Rust lui-même n’est pas exécuté | Tâche suspendue, portée de la suspension et preuve d’exécution distincte |
| D02 | Cinq chronologies : un Stop exclu, une causalité inconnue, trois ordres non établis | Numéros de séquence comparables et révision commune, pas la seule heure murale |
| D03 | Un reçu d’une autre tâche ou révision ne clôt pas la bonne ; lecture filtrée par révision | Révision du rappel, de la tâche et du reçu. Le consommateur réel n’est pas testé |

## Sept demandes, deux façons de choisir

À chaque tour le pilote joue aussi `python3 -B examples/retex_campaign.py --json`. Le témoin lit uniquement le statut capturé ; seul le contrôleur consulte le registre et tente une prise. Le témoin n’agit jamais. Même résultat à chacun des neuf tours :

| Situation | L’étiquette dirait | Registre |
|---|---|---|
| Tâche admissible | Prendre | Prise |
| Accord absent | Attendre | Refus |
| Reçu préalable absent | Attendre | Refus |
| Version demandée différente | Prendre | Refus |
| Accord retiré | Prendre | Refus |
| Tentative antérieure d’effet inconnu | Prendre | Refus |
| Reçu déjà enregistré | Prendre | Refus |

Le témoin accepterait à tort quatre des six demandes non admissibles, et n’écarterait pas la seule admissible. Le contrôleur respecte ici les sept décisions attendues. Ce comparatif ne mesure ni un agent sans assistance ni une solution concurrente ; le témoin reçoit moins d’information. [C](C-registres.fr.md) isole mieux la contribution de la version et de la prise exclusive.

**Anomalie historique conservée.** Le [premier collecteur](../historical-retex.fr.md#résultat-et-suites) avait signalé trois échecs D01 dus au format multiligne du résultat. La révision testée contient déjà la correction ; aucune des neuf suites D01 de cette série n’a été écartée. D02 ne désigne jamais un auteur : l’ordre causal au sens de [Lamport, 1978](https://lamport.org/pubs/time-clocks.pdf) peut exclure une explication sans en établir une autre.
