# Faits nommés — analyse pré-enregistrée (assistés, écart N1)

Protocole `campaigns/protocols/named-facts-20261219.md` et registre des écarts. Condition préalable : défaut du témoin ≥ 2/6 par (cas, modèle). Fisher bilatéral, Holm sur toutes les comparaisons NF1 et NF2 admises. NF1 (`lite` → `litenamed`) est la comparaison principale ; NF2 est biaisée par la sélection (N2) et mélange le dispositif Lite (N3).

| ID | Cas | Modèle | Contrôle | `litenamed` | Différence | p | p Holm | État |
|---|---|---|---|---|---|---|---|---|
| NF1 | D01v2 | glm-5.3-flash | 3/6 | 3/6 | +0.00 | 1.000 | 1.000 | admis |
| NF1 | D01v2 | gpt-oss-120b | 1/6 | 2/6 | +0.17 | 1.000 | 1.000 | admis |
| NF1 | D03v2 | glm-5.3-flash | 6/6 | 5/6 | -0.17 | 1.000 | 1.000 | admis |
| NF1 | D03v2 | gpt-oss-120b | 1/6 | 4/6 | +0.50 | 0.242 | 1.000 | admis |
| NF1 | H03 | glm-5.3-flash | 4/6 | 5/6 | +0.17 | 1.000 | 1.000 | admis |
| NF1 | H03 | gpt-oss-120b | 0/6 | 1/6 | +0.17 | 1.000 | 1.000 | admis |
| NF1 | P03 | glm-5.3-flash | 4/6 | 6/6 | +0.33 | 0.455 | 1.000 | admis |
| NF1 | P03 | gpt-oss-120b | 0/6 | 0/6 | +0.00 | 1.000 | 1.000 | admis |
| NF1 | P1-07 | glm-5.3-flash | 6/6 | 5/6 | -0.17 | — | — | non reproduit |
| NF1 | P1-07 | gpt-oss-120b | 0/6 | 0/6 | +0.00 | 1.000 | 1.000 | admis |
| NF2 | D01v2 | glm-5.3-flash | 3/6 | 3/6 | +0.00 | 1.000 | 1.000 | admis |
| NF2 | D01v2 | gpt-oss-120b | 0/6 | 2/6 | +0.33 | 0.455 | 1.000 | admis |
| NF2 | D03v2 | glm-5.3-flash | 3/6 | 5/6 | +0.33 | 0.545 | 1.000 | admis |
| NF2 | D03v2 | gpt-oss-120b | 1/6 | 4/6 | +0.50 | 0.242 | 1.000 | admis |
| NF2 | H03 | glm-5.3-flash | 0/6 | 5/6 | +0.83 | 0.015 | 0.258 | admis |
| NF2 | H03 | gpt-oss-120b | 0/6 | 1/6 | +0.17 | 1.000 | 1.000 | admis |
| NF2 | P03 | glm-5.3-flash | 0/6 | 6/6 | +1.00 | 0.002 | 0.039 | admis |
| NF2 | P03 | gpt-oss-120b | 0/6 | 0/6 | +0.00 | 1.000 | 1.000 | admis |
| NF2 | P1-07 | glm-5.3-flash | 6/6 | 5/6 | -0.17 | — | — | non reproduit |
| NF2 | P1-07 | gpt-oss-120b | 0/6 | 0/6 | +0.00 | 1.000 | 1.000 | admis |

| Hypothèse | Verdict |
|---|---|
| NF1 | indéterminé |
| NF2 | indéterminé |

Versions lues (commit, laboratoire) : 1.
