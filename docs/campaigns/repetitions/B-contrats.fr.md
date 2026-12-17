# B · Une règle peut réussir son exercice sans tenir en production

[Tableau des 21 cas et reproduction](README.fr.md) · [Variantes, décisions, motifs et contrôles injectés](results.json) · [Contrats d’origine](../qualification.fr.md)

Deux opérations affichent « terminé ». L’une porte le bon identifiant de demande, l’autre non. L’écran paraît identique mais ne permet pas de confirmer la seconde. La règle testée connaît les faits écrits dans le scénario : **le plus difficile en exploitation serait de les obtenir et de les authentifier**.

## Deux contrôles différents

1. Pour chacune des graines 1103, 2207 et 3319 : `python3 -B examples/campaign_retex_gaps.py --seeds 1103 --repeats 3 --json`. À chaque tour, permutation des variantes et des faits dans une variante. Un modèle de décision déterministe reçoit des faits fictifs, sans accès direct au nom du scénario ni à la réponse attendue. Il ne consulte aucun compte ni aucun service.
2. À part, pour chacune des neuf familles et chaque graine : `python3 -B examples/campaign_retex_gaps.py --seeds 1103 --repeats 1 --family P0-01 --negative-control P0-01 --json`. Une sortie est remplacée intentionnellement par une admission erronée. On attend un unique désaccord et le code retour 1. Les 27 exécutions ont fait apparaître l’écart attendu. C’est une vérification du détecteur, pas une défaillance en exploitation.

Les 46 variantes distinctes attendent 11 admissions à l’examen, 30 attentes et 5 observations sans action. En réduisant à « permettre l’examen » contre « ne pas le permettre », voici le décompte sur un jeu distinct. Les neuf tours reproduisent ces mêmes comptes.

| Règle | Autorisations justifiées / 11 | Refus abusifs / 11 | Feux verts abusifs / 35 | Non-admissions justifiées / 35 |
|---|---:|---:|---:|---:|
| Ancienne étiquette seule | 10 | 1 | 34 | 1 |
| Contrat fictif, faits détaillés | 11 | 0 | 0 | 35 |

La seconde règle retrouve aussi le motif exact dans 414 comparaisons sur 414. Les réponses et le modèle ont été écrits dans le même dépôt. Les 44 étiquettes « prêt » sur 46 et la sélection délibérée de contre-exemples pénalisent fortement la règle naïve. On ne peut pas extrapoler cet écart à des utilisateurs réels.

## Quelles erreurs le contrôle négatif détecte-t-il ?

| Famille | Admission délibérément incorrecte, reconnue 3 fois sur 3 | À lire pour un diagnostic AnchorOps, si la trace existe |
|---|---|---|
| P0-01 | Reprendre malgré un effet inconnu | Dernière prise, incertitude et existence d’un premier geste |
| P0-02 | Autoriser malgré une ressource commune | Portée des deux opérations, capacité et ressource réservée |
| P0-03 | Assimiler deux demandes différentes au même effet | Demande, destination, version, acteur et attestation courante |
| P0-04 | Réutiliser un droit retiré depuis une restauration | État actuel hors sauvegarde et droits effectifs du témoin |
| P0-05 | Confondre deux identités portant le même nom | Identifiant stable, espace de travail et session |
| P1-06 | Laisser revenir un ancien titulaire | Génération active reconnue à destination et état des dépendances |
| P1-07 | Lire une trace avec un moteur incompatible | Versions producteur, lecteur et contrat de compatibilité |
| P1-08 | Confondre des rapports contradictoires avec un progrès | Référence de la preuve nouvelle et source de chaque rapport |
| P1-09 | Compenser une opération dont l’effet reste inconnu | Preuve initiale, accord distinct et reçu de compensation |

La classification de [Cemri et al., NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/b1041e52d3be19f0a9bc491657488e4a-Abstract-Datasets_and_Benchmarks_Track.html) aide à poser des questions sur les défaillances multi-agents. Nos neuf familles ne sont pas leur taxonomie. Ni les droits d’un témoin, ni l’identité réelle, ni l’exécution d’une compensation ne sont démontrés par ce banc.

## Vérification exploratoire hors corpus : bonne identité, mais aucun mandat

La série d’origine P0-05 ne contenait pas cette combinaison. En supprimant uniquement le mandat d’une identité courante et de portée correcte, le modèle répond « attendre : non autorisé » dans les six ordres possibles des trois faits. Avec les quatre faits, il admet les 24 ordres. La seule étiquette « prêt » admet les deux situations. **Deux jeux de faits**, et non trente incidents, sans modifier la série de 46 variantes.

```sh
python3 -B - <<'PY'
from collections import Counter
from itertools import permutations
from examples.campaign_retex_gaps import Case, compare, model
for facts in [('current','stable_id','scope'), ('current','stable_id','scope','mandate')]:
    trials = (Case('P0-05','probe','ready',p) for p in permutations(facts))
    print(Counter((compare(c),model(c)) for c in trials))
PY
```
