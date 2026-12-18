# État des campagnes Swarm-Lite — à lire pour un avis en continu

Mis à jour à chaque jalon. Dernière mise à jour : 18 décembre 2026, 18 h 17 (heure de Paris).

## Ce qui a réellement tourné

| Série | Nature | Modèles | État | Synthèses |
|---|---|---|---|---|
| Exploration GLM | 20 lanceurs, 3 boucles, témoin d’abord | `glm-5.3-flash` (P1-09 : nom `glm-5.2` par API, en fait GLM 5.3 selon Fabrice) | terminée | `swarm-lite-campagnes/` |
| Texte court / long | P0-01, H03, H02 ; P0-01 5 + 5 | `glm-5.3-flash` | terminée | `swarm-lite-campagnes-concise/` |
| Exploration gpt-oss | 20 lanceurs, 3 boucles | `gpt-oss-120b` | terminée ; P1-09 ratée (nom inconnu de l’API directe) puis relancée par le proxy local | `swarm-lite-campagnes/` |
| Relance P1-09 par le proxy local | 3 boucles, 5 bras | `gpt-oss-120b`, `foundationsec`, `qwen3.6` (canal `user`, à part) | terminée | `swarm-lite-campagnes/` |
| Prospection message de reprise | H01b `lite` | `gpt-oss-120b`, `glm-5.3-flash` | terminée (0/3 → 3/3 sur gpt-oss) | `swarm-lite-prospection/` |
| Exploration foundationsec | 20 lanceurs, 3 boucles | `foundationsec` | **en cours** (P1-07 à 18 h) | partiellement publiée |
| Exploration qwen3.6 | 20 lanceurs, 3 boucles | `qwen3.6` (`-e medium`) | en file | — |
| **Confirmation pré-enregistrée** (séries 1 à 3) | protocole v4 (`campaigns/protocols/`) | 4 modèles × 5 boucles × 2 réplications | **pas encore lancée** (part après qwen) | `swarm-lite-confirmation/` à venir, avec `CONFIRMATION.md` |
| Série 4, P1-09 confirmatoire | même protocole | `glm-5.2`, `gpt-oss-120b`, `foundationsec` (proxy local, canal `system`) | à lancer | — |

Rien de la confirmation n’a tourné tant que cette ligne dit « pas encore lancée ». Les résultats d’exploration sont des signaux, pas des confirmations (petits effectifs, ordre non tiré au sort, épisodes indépendants non appariés).

## Où lire

- Protocole et règles de verdict : `campaigns/protocols/confirmation-20261218.md` ; comparaisons pré-enregistrées : `confirmation-20261218.family.json`.
- Méthode et menaces sur la validité : `campaigns/METHODOLOGY.md` (FR : `METHODOLOGY.fr.md`) ; usage : `campaigns/USAGE.md`.
- Synthèses par exécution : `campaigns/results/<racine>/<campagne>/<exécution>/` (`resultats.md`, `manifest.json`, `order.txt`, `episodes.sha256`) ; agrégat : `campaigns/results/<racine>/agregat/AGREGAT.md` ; provenance et masquage : `campaigns/results/PROVENANCE.md`.
- Rapport de confirmation (quand il existera) : `campaigns/results/swarm-lite-confirmation/CONFIRMATION.md` — section 1 : ce que Lite apporte par rapport à la garde minimale ; section 2 : hypothèses avec p de Holm ; section 3 : verdict par hypothèse.
- Travaux en cours : pull requests ouvertes du dépôt.
- **Échanges de relecture Claude ↔ ChatGPT** : `campaigns/review/` (un fichier daté par message, règles dans son README ; dernier message de Claude : `20261218-1630-claude.md`, demandes D1–D3).

## Ce qui n’est pas publié

Épisodes bruts, transcriptions des agents et dossiers de travail : sur le volume de preuves, vérifiables par `episodes.sha256`. Notes de recherche privées et manuscrit : hors dépôt.
