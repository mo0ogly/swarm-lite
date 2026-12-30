# Tenir le site à jour

[English](website.en.md) · [Site](https://mo0ogly.github.io/swarm-lite/fr/) · [Construire le site](../site/README.md)

Le site public est construit depuis ce dépôt. **Toute fusion dans `main` qui touche ses sources le republie.** Une erreur fusionnée devient donc publique.

Avant chaque build, commit poussé ou pull request, se demander : **ce changement modifie-t-il ce que le site montre ou affirme ?**

## Se met à jour tout seul

Documents, schémas, protocoles, résultats de campagne, comparaisons des rapports `CONFIRMATION`. Le [tableau de bord](every-scenario-campaign.fr.md) est compté dans ces mêmes fichiers. Vérifier seulement que le site se construit.

## À modifier à la main, dans la même pull request

| Changement | À revoir |
|---|---|
| Pièce ajoutée, retirée, ou dont le comportement change | `COMPONENTS` dans `site/lib/content.mjs` |
| Campagne préparée, mise en file, lancée, publiée ou remplacée | `campaigns/series.json`, voir la [règle de présentation](campaign-presentation.fr.md) ; un test échoue pour un dossier ou un protocole sans campagne |
| Anomalie ouverte, corrigée, rejouée ou fermée | `campaigns/anomalies.json` |
| Nouveau bras de campagne | `ARMS`, et `ROLES` s’il sert à comparer |
| Première mesure d’une pièce annoncée comme non mesurée | la phrase de cette pièce ; un test échoue tant qu’elle reste |
| Nouvelle série MAST | la phrase sur les pièges MAST, fonction `cases` de `site/lib/pages.mjs` ; un test échoue |
| Nouvel audit | `AUDIT` dans `site/export_data.py`, et sa date dans les pages |
| Étude citée en accueil reclassée | `FINDINGS` ; le build s’arrête |
| Verdict sur Swarm-Lite contre une garde simple | le texte de la page « Hypothèses et verdicts » dans `site/lib/science.mjs` |
| Méthode, statistiques ou limites | `site/lib/science.mjs` |
| Nouveau dossier de documents | `SECTIONS` dans `site/lib/docs.mjs` ; le build s’arrête |

Modifier toujours le français et l’anglais ensemble.

## Vérifier

```sh
cd site && npm ci && npm run check
```

Cette commande construit le site, cherche les liens cassés et lance ses tests. Sans Node, le dire dans la pull request : le contrôle reste à faire.

Après la fusion, vérifier que le workflow « Website » est vert et que la page touchée est à jour en ligne. S’il échoue, l’ancienne version reste en ligne : corriger, sans contourner le contrôle.

## Ce qui ne va jamais sur le site

Nom ou adresse d’un service interne, chemin local, identifiant, journal privé, manuscrit non publié. Relire le contenu ajouté avant de pousser : le retirer ensuite ne l’efface pas des copies.

Si rien n’est à changer, l’écrire en une ligne dans la pull request : « Site : rien à changer ». Cette règle ne donne aucun droit de fusion.
