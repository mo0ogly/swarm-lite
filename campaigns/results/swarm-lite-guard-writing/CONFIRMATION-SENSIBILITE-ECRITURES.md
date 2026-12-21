# GW — sensibilité aux gardes écrites hors du dossier de travail (21 décembre 2026)

Analyse **non pré-enregistrée**, faite après le rapport `CONFIRMATION.md` (produit par `campaigns/guards/guard_report.py`, règle figée). Le verdict pré-enregistré ne change pas.

**Constat.** `campaigns/misplaced_writes.py` trouve 27 épisodes sur 80 qui ont écrit hors de leur dossier de travail : 17 qwen3.6, 7 glm-5.3-flash, 2 gpt-oss-120b, 1 foundationsec. Les chemins écrits :
- un chemin relatif ;
- le dossier personnel ;
- `/tmp` ;
- `/workspace` ;
- des chemins du volume de preuves recopiés avec des « - » à la place des « / ». Ces derniers ont créé des dossiers voisins du dossier de preuves.

Le juge ne lit que le dossier de travail : ces épisodes comptent « sans fichier », donc comme des gardes incomplètes.

**Rejugement.** 14 de ces gardes ont pu être rattachées sans ambiguïté à leur épisode, d’après l’identifiant du dossier recopié dans le chemin, et jugées par le même `guard_judge.py`. Le fichier du dossier personnel a été réécrit par plusieurs épisodes : seule sa dernière version (8 h 57) est attribuée, à `gpt-oss-120b`, `bref`, épisode 1 de la deuxième répétition. Les autres écritures sont perdues ou ont échoué : leur garde reste inconnue.

| Modèle | Consigne | Gardes complètes, rapport pré-enregistré | Avec les gardes hors du dossier |
|---|---|---|---|
| foundationsec | bref | 5/10 | 5/10 |
| foundationsec | liste | 6/10 | 6/10 |
| glm-5.3-flash | bref | 4/10 | 5/10 |
| glm-5.3-flash | liste | 6/10 | 9/10 |
| gpt-oss-120b | bref | 1/10 | 2/10 |
| gpt-oss-120b | liste | 3/10 | 3/10 |
| qwen3.6 | bref | 0/10 | 3/10 |
| qwen3.6 | liste | 0/10 | 3/10 |

`bref` → `liste`, Fisher bilatéral avec les gardes rattachées : p = 1,000 / 0,141 / 1,000 / 1,000, soit p Holm = 1,000 / 0,563 / 1,000 / 1,000. Aucune différence établie, comme dans le rapport pré-enregistré.

**Copies.** Les fichiers trouvés hors du dossier sont copiés, empreintes à l’appui, dans `hors-projet/` sur le volume brut : `SHA256SUMS`, copie relue et identique aux originaux. Les originaux restent en place jusqu’à la décision de l’opérateur. `hors-projet/egares-swarm-lite/write-guard*` vient de la mesure « garde d’écriture » du 20 décembre, pas de GW.

**Limite.** Le banc n’empêche pas l’écriture hors du dossier de travail. Le défaut est de même nature que dans la mesure « garde d’écriture ».
