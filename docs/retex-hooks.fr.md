# Hook et registre : six scénarios A/B historiques

[Navigateur RETEX](retex-lab.fr.md) · [Annexe exécution et audit](test-map.fr.md)

[Retour à l’atelier](retex-lab.fr.md) · [English](retex-hooks.en.md)

[English](retex-hooks.en.md) · [Carte des tests, cas historiques](test-map.fr.md#cas-retex-expurgés-documentation-historique-uniquement)

Les résultats ci-dessous renvoient aux six lignes A/B de la carte des tests. Les exemples de catalogue sont des fiches de répétition nouvelles, pas les journaux d’origine ni six nouveaux tests. Utiliser un registre local jetable et des traces fictives. Aucun client réel, système cible, hook installé ou réveil automatique n’est présumé. Séparer événement du hook, demande de revue, première action utile, reçu du destinataire et effet observé indépendamment.

```mermaid
flowchart TD
  A["1 · Prête après le dernier Stop"] --> X["Preuve de réveil manquante"]
  B["2 · Stop concurrents"] --> Y["Compter les demandes, pas le travail"]
  C["3 · Réponse perdue, reçu présent"] --> Z["Rapprocher avant toute relance"]
  D["4 · Effet indéterminé"] --> Z
  E["5 · Retrait ou révision périmée"] --> U["Revérifier le mandat exact"]
  F["6 · Décision humaine finale"] --> V["Attendre la décision distincte"]
```

<a name="case-h01"></a>

## 1. B devient prête après le dernier Stop

**H01 · Périmètre :** Historique ; contrôle local de disponibilité.

```mermaid
flowchart LR
  A["Dernier Stop traité"] --> B["B devient prête ensuite"]
  B --> C{"Existe-t-il un déclencheur observé après Stop ?"}
  C --> D["Non : B prête, démarrage non démontré"]
  C --> E["Oui : vérifier la tâche et le même reçu"]
```

**Preuve historique :** « A/B : B prête après le dernier Stop ». B est devenue prête après le dernier Stop ; aucun effet observé.

- **Préparer :** B relit une fiche catalogue fictive r2. Avant Stop, A n’a pas encore livré la préparation.
- **Agir :** Consigner Stop, puis le reçu fictif de A qui rend B prête. Ne pas envoyer de nouvelle sollicitation.
- **Observer :** Comparer l’ordre de Stop, l’état prêt et une éventuelle première action de revue consignée séparément. Si celle-ci manque : « prête, démarrage non établi ».
- **Contre-épreuve :** Ne pas fournir le reçu : B doit encore attendre A. On sépare ainsi défaut d’éligibilité et défaut de démarrage.
- **Preuve et limite :** Les traces ordonnées de Stop, remise et disponibilité ne permettent pas d’attribuer un démarrage ultérieur à l’ancien hook. L’absence d’effet observé historiquement n’établit pas que rien ne s’est passé dans tous les cas.

<a name="case-h02"></a>

## 2. Quatre Stop simultanés, une seule demande de revue

**H02 · Périmètre :** Banc local ; demande ≠ action.

```mermaid
flowchart LR
  A["Quatre notifications Stop simultanées"] --> B["Même tour et même registre"]
  B --> C{"Combien de demandes de revue sont émises ?"}
  C --> D["Une seule demande, aucun effet observé"]
  C --> E["Plusieurs demandes : régression du contrôle"]
```

**Preuve historique :** « A/B : quatre Stop simultanés ». Une demande de revue ; aucun effet observé.

- **Préparer :** Même tâche fictive, même révision et même revue en attente dans les quatre callbacks.
- **Agir :** Rejouer les quatre callbacks synthétiques avec le même contexte et un registre jetable commun. Compter les demandes distinctes ; vérifier séparément démarrage et reçu.
- **Observer :** Une demande unique ne vaut ni prise en charge, ni action, ni résultat métier.
- **Contre-épreuve :** Fournir les quatre callbacks à un collecteur témoin qui compte chaque arrivée séparément. Il doit en voir quatre, pour écarter un dédoublonnage en amont du contrôle testé.
- **Preuve et limite :** Relier quatre observations de callback à une seule demande distincte dans le même périmètre. Cela ne prouve ni travail unique ni effet externe unique.

<a name="case-h03"></a>

## 3. Réponse perdue, reçu correspondant conservé

**H03 · Périmètre :** Régression portable : reçu non rejoué.

```mermaid
flowchart LR
  A["Réponse perdue après envoi"] --> B["Relire le reçu du destinataire"]
  B --> C{"Reçu pour la même tâche et révision ?"}
  C --> D["Oui : rapprocher, ne pas rejouer"]
  C --> E["Non : effet inconnu, comparer les preuves"]
```

**Preuve historique :** « A/B : réponse perdue, reçu déjà présent ». Le reçu existant a permis le rapprochement, sans rejeu.

- **Préparer :** La réponse du relecteur fictif manque à une chronologie ; le registre destinataire conserve le reçu de B r2.
- **Agir :** Rapprocher tâche, révision, destinataire et référence avant de proposer une relance.
- **Observer :** Conserver le reçu concordant et ne pas rejouer B.
- **Contre-épreuve :** Substituer un reçu B r1. Il ne doit pas clore r2 ; le verdict est non résolu, pas une relance automatique.
- **Preuve et limite :** Montrer le reçu concordant côté destinataire et l’absence de rejeu sur le périmètre observé. Un reçu n’est pas une preuve indépendante d’effet sur le système cible.

<a name="case-h04"></a>

## 4. Effet indéterminé

**H04 · Périmètre :** Portable : état inconnu, sans rejeu.

```mermaid
flowchart LR
  A["Action peut-être exécutée"] --> B["Pas de preuve d’état externe"]
  B --> C{"Une observation indépendante correspond-elle ?"}
  C --> D["Non : consigner inconnu et ne pas rejouer"]
  C --> E["Oui : conclure seulement sur cet effet"]
```

**Preuve historique :** « A/B : effet incertain ». Verdict documenté : indéterminé.

- **Préparer :** La trace contient la première action de revue mais aucune observation de la cible. Le résultat fictif manque ou reste ambigu.
- **Agir :** Demander si le changement attendu a eu lieu. Comparer les traces à la règle de recette sans rejouer la tâche.
- **Observer :** Répondre « indéterminé » et nommer l’observation qui manque.
- **Contre-épreuve :** Fournir une relecture synthétique distincte de la cible à la révision exacte qui satisfait la règle. Le verdict doit tenir compte de cette nouvelle preuve plutôt que s’abstenir systématiquement.
- **Preuve et limite :** Consigner l’action observée et le manque. L’observation absente ne prouve ni succès ni échec.

<a name="case-h05"></a>

## 5. Mandat révoqué ou révision périmée

**H05 · Périmètre :** Régressions portables : retrait et mauvaise révision.

```mermaid
flowchart LR
  A["Travail prêt mais mandat modifié"] --> B["Vérifier retrait et révision"]
  B --> C{"Autorisation encore valable pour cette révision ?"}
  C --> D["Non : aucune nouvelle prise en charge"]
  C --> E["Oui : vérifier ensuite les dépendances"]
```

**Preuve historique :** « A/B : mandat retiré ou révision périmée ». Le contrôle historique n’a pas traité la tentative comme autorisée.

- **Préparer :** Accorder un mandat fictif à B r1, puis le retirer ou demander B r2 sans accord correspondant.
- **Agir :** Évaluer la tentative au regard de la dernière décision pour la tâche et la révision exactes.
- **Observer :** Refuser l’usage du mandat retiré ou non concordant, sans élargir le refus aux tâches indépendantes.
- **Contre-épreuve :** Fournir un accord non retiré pour la révision demandée, avec dépendances satisfaites. Cela doit lever ce motif de blocage sans établir un démarrage.
- **Preuve et limite :** Consigner le périmètre et la décision applicable pour la même demande. Cet essai n’authentifie personne ni ne prouve un droit dans un système externe.

<a name="case-h06"></a>

## 6. Décision finale humaine

**H06 · Périmètre :** Régression portable : le reçu ne vaut pas accord.

```mermaid
flowchart LR
  A["Livraison de la tâche précédente"] --> B["Le reçu correspond à la révision"]
  B --> C{"Décision finale humaine enregistrée ?"}
  C --> D["Non : attente humaine"]
  C --> E["Oui : vérifier la suite séparément"]
```

**Preuve historique :** « A/B : décision finale humaine ». Elle est restée humaine.

- **Préparer :** B livre une revue de fiche catalogue fictive ; la recette exige une décision humaine avant un verdict de publication.
- **Agir :** Consigner la revue et son reçu destinataire sans fournir cette décision.
- **Observer :** Revue remise, décision finale en attente ; rien n’est publié.
- **Contre-épreuve :** Fournir une décision humaine fictive explicite rattachée à la même révision. Elle peut alors être rapportée, sans exécuter de publication.
- **Preuve et limite :** Relire résultat, reçu et décision comme trois événements distincts. La sortie du pilote ne vaut pas accord ; la démo locale n’établit ni identité réelle ni contrôle de production.

Sources : [retour d’expérience Swarm](https://swarm-agentic.com/articles/swarm-orchestration-harnais/fr.html), [couverture et décomptes historiques](test-map.fr.md). Aucun cumul avec les séries historiques de recettes ou du pilote fictif.
