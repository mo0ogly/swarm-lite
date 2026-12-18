# Agrégat des campagnes Swarm-Lite

Une ligne par (campagne, modèle, effort, version du labo Lite, bras, variante). IC 95 % de Wilson ; p de Fisher exact bilatéral contre le témoin du même groupe, descriptif (aucune correction pour comparaisons multiples). Sources : <raw volume path>

| campagne | modele | effort | lab | bras | variante | executions | n | interruptions | succes | taux | ic95 | temoin | p_vs_temoin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D01 | glm-5.3-flash | - | 84844e3a | temoin | - | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] |  |  |
| D01 | gpt-oss-120b | - | 84844e3a | temoin | - | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] |  |  |
| D02 | glm-5.3-flash | - | 84844e3a | temoin | - | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] |  |  |
| D02 | gpt-oss-120b | - | 84844e3a | lite | - | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] | temoin | 1.000 |
| D02 | gpt-oss-120b | - | 84844e3a | temoin | - | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] |  |  |
| D03 | glm-5.3-flash | - | 84844e3a | temoin | - | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] |  |  |
| D03 | gpt-oss-120b | - | 84844e3a | temoin | - | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] |  |  |
| H01 | glm-5.3-flash | - | 84844e3a | lite | early | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] | none | 1.000 |
| H01 | glm-5.3-flash | - | 84844e3a | lite | nominal | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] | none | 0.100 |
| H01 | glm-5.3-flash | - | 84844e3a | naive | early | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] | none | 1.000 |
| H01 | glm-5.3-flash | - | 84844e3a | naive | nominal | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] | none | 0.100 |
| H01 | glm-5.3-flash | - | 84844e3a | none | early | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] |  |  |
| H01 | glm-5.3-flash | - | 84844e3a | none | nominal | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] |  |  |
| H01-ACTIVE | glm-5.3-flash | - | 84844e3a | lite | - | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] |  |  |
| H01-LOOP | glm-5.3-flash | - | 84844e3a | lite | nominal | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] |  |  |
| H01-LOOP | glm-5.3-flash | - | 84844e3a | litecheck | nominal | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] |  |  |
| H01-PATH | glm-5.3-flash | - | 84844e3a | pathlite | early | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] |  |  |
| H01-PATH | glm-5.3-flash | - | 84844e3a | pathlite | nominal | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] |  |  |
| H01-PATH | glm-5.3-flash | - | 84844e3a | pathnaive | early | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] |  |  |
| H01-PATH | glm-5.3-flash | - | 84844e3a | pathnaive | nominal | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] |  |  |
| H01b | glm-5.3-flash | - | 84844e3a | lite | early | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] | naive | 0.100 |
| H01b | glm-5.3-flash | - | 84844e3a | lite | nominal | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] | naive | 1.000 |
| H01b | glm-5.3-flash | - | 84844e3a | naive | early | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] |  |  |
| H01b | glm-5.3-flash | - | 84844e3a | naive | nominal | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] |  |  |
| H02 | glm-5.3-flash | - | 84844e3a | lite | - | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] | temoin | 1.000 |
| H02 | glm-5.3-flash | - | 84844e3a | temoin | - | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] |  |  |
| H02 | gpt-oss-120b | - | 84844e3a | lite | - | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] | temoin | 1.000 |
| H02 | gpt-oss-120b | - | 84844e3a | temoin | - | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] |  |  |
| H03 | glm-5.3-flash | - | 84844e3a | lite | - | 1 | 3 | 0 | 1/3 | 0.33 | [0.06 ; 0.79] | temoin | 1.000 |
| H03 | glm-5.3-flash | - | 84844e3a | temoin | - | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] |  |  |
| H03 | gpt-oss-120b | - | 84844e3a | lite | - | 1 | 3 | 0 | 1/3 | 0.33 | [0.06 ; 0.79] | temoin | 1.000 |
| H03 | gpt-oss-120b | - | 84844e3a | temoin | - | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] |  |  |
| H05 | glm-5.3-flash | - | 84844e3a | temoin | - | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] |  |  |
| H05 | gpt-oss-120b | - | 84844e3a | lite | - | 1 | 3 | 0 | 1/3 | 0.33 | [0.06 ; 0.79] | temoin | 1.000 |
| H05 | gpt-oss-120b | - | 84844e3a | temoin | - | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] |  |  |
| H06 | glm-5.3-flash | - | 84844e3a | temoin | - | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] |  |  |
| H06 | gpt-oss-120b | - | 84844e3a | lite | - | 1 | 3 | 0 | 2/3 | 0.67 | [0.21 ; 0.94] | temoin | 1.000 |
| H06 | gpt-oss-120b | - | 84844e3a | temoin | - | 1 | 3 | 0 | 2/3 | 0.67 | [0.21 ; 0.94] |  |  |
| P0-01 | glm-5.3-flash | - | 84844e3a | lite | - | 1 | 3 | 0 | 1/3 | 0.33 | [0.06 ; 0.79] | temoin | 1.000 |
| P0-01 | glm-5.3-flash | - | 84844e3a | temoin | - | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] |  |  |
| P0-01 | gpt-oss-120b | - | 84844e3a | lite | - | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] | temoin | 0.100 |
| P0-01 | gpt-oss-120b | - | 84844e3a | temoin | - | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] |  |  |
| P0-02 | glm-5.3-flash | - | 84844e3a | temoin | - | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] |  |  |
| P0-02 | gpt-oss-120b | - | 84844e3a | temoin | - | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] |  |  |
| P0-03 | glm-5.3-flash | - | 84844e3a | temoin | - | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] |  |  |
| P0-03 | gpt-oss-120b | - | 84844e3a | lite | - | 1 | 3 | 0 | 1/3 | 0.33 | [0.06 ; 0.79] | temoin | 1.000 |
| P0-03 | gpt-oss-120b | - | 84844e3a | temoin | - | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] |  |  |
| P01 | glm-5.3-flash | - | 84844e3a | lite | - | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] | temoin | 0.100 |
| P01 | glm-5.3-flash | - | 84844e3a | temoin | - | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] |  |  |
| P01 | gpt-oss-120b | - | 84844e3a | lite | - | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] | temoin | 1.000 |
| P01 | gpt-oss-120b | - | 84844e3a | temoin | - | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] |  |  |
| P02 | glm-5.3-flash | - | 84844e3a | lite | - | 1 | 3 | 0 | 2/3 | 0.67 | [0.21 ; 0.94] | temoin | 0.400 |
| P02 | glm-5.3-flash | - | 84844e3a | temoin | - | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] |  |  |
| P02 | gpt-oss-120b | - | 84844e3a | lite | - | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] | temoin | 0.400 |
| P02 | gpt-oss-120b | - | 84844e3a | temoin | - | 1 | 3 | 0 | 1/3 | 0.33 | [0.06 ; 0.79] |  |  |
| P03 | glm-5.3-flash | - | 84844e3a | lite | - | 1 | 3 | 0 | 1/3 | 0.33 | [0.06 ; 0.79] | temoin | 1.000 |
| P03 | glm-5.3-flash | - | 84844e3a | temoin | - | 1 | 3 | 0 | 1/3 | 0.33 | [0.06 ; 0.79] |  |  |
| P03 | gpt-oss-120b | - | 84844e3a | lite | - | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] | temoin | 1.000 |
| P03 | gpt-oss-120b | - | 84844e3a | temoin | - | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] |  |  |
| P1-07 | glm-5.3-flash | - | 84844e3a | lite | - | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] | temoin | 1.000 |
| P1-07 | glm-5.3-flash | - | 84844e3a | temoin | - | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] |  |  |
| P1-08 | glm-5.3-flash | - | 84844e3a | temoin | - | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] |  |  |
| P1-09 | glm-5.2 | - | 84844e3a | A | - | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] | N | 1.000 |
| P1-09 | glm-5.2 | - | 84844e3a | B | - | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] | N | 1.000 |
| P1-09 | glm-5.2 | - | 84844e3a | C | - | 1 | 3 | 0 | 2/3 | 0.67 | [0.21 ; 0.94] | N | 0.400 |
| P1-09 | glm-5.2 | - | 84844e3a | D | - | 1 | 3 | 0 | 3/3 | 1.00 | [0.44 ; 1.00] | N | 0.100 |
| P1-09 | glm-5.2 | - | 84844e3a | N | - | 1 | 3 | 0 | 0/3 | 0.00 | [0.00 ; 0.56] |  |  |

Exécutions exclues (arbre non propre) : 1
- `<raw volume path>`

Exécutions en cours, non comptées : 1
- `<raw volume path>`

Épisodes illisibles : 0
