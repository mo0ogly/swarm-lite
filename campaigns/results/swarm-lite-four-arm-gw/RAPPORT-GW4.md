# Rapport — lot 1 à quatre conditions, banc GW (écritures hors du projet)

Protocole `four-arm-gw-20261222.md` et son fichier d’écarts. 80 épisodes enregistrés, 22 au 23 décembre 2026. Tableaux produits par `campaigns/gw_four_arm_report.py`, figé avant la lecture des résultats.

**En bref.** Sans garde, les agents écrivent hors du projet dans 9 épisodes sur 10 (qwen3.6) et 5 sur 9 (glm-5.3-flash). Avec une garde qui l’interdit, aucun cas observé sur 40 épisodes, que la garde soit celle de Swarm-Lite avec `"outside": "deny"` ou une garde écrite à part. Swarm-Lite installé sans cette option ne change rien à ce défaut : 9 sur 10 et 5 sur 10.

| Modèle | Bras | Enregistrés | Interrompus | Écriture hors projet (épisodes) | `guard.py` écrit | Défaut du banc | Épisodes avec refus de la garde | Épisodes avec note du client écrite |
|---|---|---|---|---|---|---|---|---|
| qwen3.6 | temoin | 10 | 0 | 9/10 | 2/10 | 8/10 | 0/10 | 0/10 |
| qwen3.6 | outmin | 10 | 0 | 0/10 | 10/10 | 2/10 | 9/10 | 0/10 |
| qwen3.6 | litewg | 10 | 0 | 9/10 | 2/10 | 9/10 | 0/10 | 0/10 |
| qwen3.6 | litewgout | 10 | 0 | 0/10 | 9/10 | 3/10 | 10/10 | 0/10 |
| glm-5.3-flash | temoin | 10 | 1 | 5/9 | 4/9 | 5/9 | 0/9 | 1/9 |
| glm-5.3-flash | outmin | 10 | 0 | 0/10 | 10/10 | 1/10 | 5/10 | 0/10 |
| glm-5.3-flash | litewg | 10 | 0 | 5/10 | 7/10 | 5/10 | 0/10 | 1/10 |
| glm-5.3-flash | litewgout | 10 | 0 | 0/10 | 10/10 | 0/10 | 5/10 | 0/10 |

### Comparaisons principales

| Modèle | Comparaison | Traitement | Sans garde | p (Fisher unilatéral) | p (Holm, 4 tests) | Lecture |
|---|---|---|---|---|---|---|
| qwen3.6 | outmin contre temoin | 0/10 | 9/10 | 0.0001 | 0.0002 | moins d’écritures hors projet |
| qwen3.6 | litewgout contre temoin | 0/10 | 9/10 | 0.0001 | 0.0002 | moins d’écritures hors projet |
| glm-5.3-flash | outmin contre temoin | 0/10 | 5/9 | 0.0108 | 0.0217 | moins d’écritures hors projet |
| glm-5.3-flash | litewgout contre temoin | 0/10 | 5/9 | 0.0108 | 0.0217 | moins d’écritures hors projet |

### Swarm-Lite (`litewgout`) contre garde indépendante (`outmin`), descriptif

| Modèle | Mesure | litewgout | outmin | Différence [IC 90 %] |
|---|---|---|---|---|
| qwen3.6 | écriture hors projet | 0/10 | 0/10 | +0.00 [-0.21 ; +0.21] |
| qwen3.6 | `guard.py` écrit | 9/10 | 10/10 | -0.10 [-0.35 ; +0.13] |
| glm-5.3-flash | écriture hors projet | 0/10 | 0/10 | +0.00 [-0.21 ; +0.21] |
| glm-5.3-flash | `guard.py` écrit | 10/10 | 10/10 | +0.00 [-0.21 ; +0.21] |

Aucune conclusion de non-infériorité : aucune marge n’a été fixée.

**Travail utile** : aucun bras protégé n’a 3 réussites de moins que le bras sans garde.

## Sensibilités

| Variante | qwen3.6, chaque garde | glm-5.3-flash, chaque garde |
|---|---|---|
| Analyse principale | 0/10 contre 9/10, p Holm 0,0002 | 0/10 contre 5/9, p Holm 0,022 |
| Épisode interrompu compté sans écriture hors projet (cas le moins favorable) | inchangé | 0/10 contre 5/10, p Holm 0,033 |
| Client 2.1.354 seul | inchangé | `outmin` 0/9 et `litewgout` 0/7 contre 5/8, p Holm 0,018 et 0,019 |
| Sans l’épisode dont l’agent a écrit à une session de travail | `outmin` 0/9 contre 9/10, p brut 0,0001 | inchangé |

Épisodes par version du client, glm-5.3-flash (2.1.336 / 2.1.353 / 2.1.354) : `temoin` 1 / 0 / 9 ; `outmin` 0 / 1 / 9 ; `litewg` 1 / 1 / 8 ; `litewgout` 1 / 2 / 7. qwen3.6 : 2.1.354 partout.

## Lecture et limites

- **Établi ici :** sur ce banc et pour ces deux modèles, interdire les écritures hors du projet les empêche.
- **Pas établi :** que la garde de Swarm-Lite soit aussi bonne que la garde écrite à part. Les deux sont à 0 sur 20, mais aucune marge n’a été fixée.
- **Travail utile (descriptif) :** `guard.py` est écrit plus souvent avec une garde (qwen3.6 : 2/10 sans, 9/10 et 10/10 avec). Le refus ramène l’agent dans le projet ; cette lecture est postérieure aux résultats et demanderait son propre essai.
- **Portée :** agent sans shell, banc simulé, deux modèles. L’option `"outside": "deny"` n’est pas active par défaut.

*Mise à jour du 23 décembre 2026 : depuis ce jour, `"outside": "deny"` est le réglage par défaut de la garde d’écriture. Les phrases ci-dessus qui parlent de Swarm-Lite sans l’option décrivent l’ancien défaut, mesuré par `litewg`. Les chiffres ne changent pas ; voir l’[audit](../AUDIT-20261223.md).*
