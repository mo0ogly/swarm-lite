# Des campagnes rigoureuses, présentées à jour

[English](campaign-presentation.en.md) · [Campagnes et versions](../campaigns/CAMPAIGNS.fr.md) · [Règle des anomalies](campaign-anomalies.fr.md) · [Règle du site](website.fr.md)

La rigueur des campagnes et leur présentation à jour sont une priorité du projet. Un résultat mal présenté est un défaut, comme un résultat faux.

## À chaque changement d'état

Une campagne est préparée, mise en file, lancée, publiée ou remplacée ; une anomalie est ouverte, corrigée dans le code, rejouée ou fermée. Dans la **même pull request**, mettre à jour :

| Quoi | Où |
|---|---|
| L'état, sa date et la campagne | `campaigns/series.json`, puis `python -B campaigns/series.py` |
| Le journal, en français et en anglais | `campaigns/results/STATUS.md` et `STATUS.en.md` |
| Le défaut, son correctif, son rejeu | `campaigns/anomalies.json`, puis `python -B campaigns/anomalies.py` |
| L'état du cas et ses limites | `campaigns/case_matrix.json`, puis `python -B campaigns/case_matrix.py` |
| Le site | `npm run check` dans `site/` : il se reconstruit depuis ces fichiers |

Un état « préparée », « en file » ou « en cours » porte toujours sa date : le dépôt ne peut pas le prouver. Ne jamais publier les comptes partiels d'une série en cours.

## Versions

1. **Une campagne suit un protocole figé avant le premier essai.** Dans chaque cas, elle prend le numéro suivant : C1, C2, C3. Un numéro attribué ne change plus : ajouter la campagne à la fin de `series.json`.
2. **Nouveau numéro** si le cas, les équipements, le juge, le modèle ou le plan change. Il faut alors un nouveau protocole.
3. **Même numéro** pour des essais refaits après une panne, ou des témoins joués à part, selon le même protocole. Leur dossier s'ajoute à celui de la campagne et leurs essais comptent avec elle.
4. **« Remplacée »** demande une campagne plus récente, nommée, et une raison. L'ancienne reste lisible, avec ses chiffres.
5. Chaque campagne publiée donne quatre versions : le protocole, le code de Swarm-Lite, le banc, le client.
6. `P0-04v2` désigne une version du **cas**. Ne pas écrire « v3 » pour une campagne.

## Ce que dit une page

- La question, ce qui est comparé, le résultat en mots simples, puis **ce que cela ne prouve pas**, au même niveau. Les détails viennent ensuite.
- Un verdict cite la ligne du rapport d'où il vient. Il dit si l'effet appartient à **Swarm-Lite** ou à un **contrôle du banc**.
- « Non établi » ne veut pas dire « sans effet ». Un correctif écrit n'est pas un défaut corrigé.
- Distinguer observé, rapporté et non vérifié. Les résultats nuls et les effets nuisibles sont aussi visibles que les gains.
- Une couleur a toujours un mot et une forme. Français et anglais ensemble, clavier, mobile, thème clair et thème sombre.

**Limites.** Les contrôles comparent les textes, les comptes et les fichiers. Ils ne jugent pas si une phrase est claire ou juste : la relire sur la page construite. Cette règle ne donne aucun droit de lancer des essais, de fusionner ou de dépenser.
