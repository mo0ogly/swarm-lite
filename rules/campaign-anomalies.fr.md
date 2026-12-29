# Une anomalie de campagne, un APEX de correction produit

[English](campaign-anomalies.en.md) · [Registre des anomalies](../campaigns/ANOMALIES.fr.md)

Règle de l'opérateur, 29 décembre 2026. Elle vaut pour toute campagne Swarm-Lite, passée ou à venir.

1. **Chaque anomalie constatée ouvre un APEX distinct.** Une anomalie, une entrée du registre. Ne pas en regrouper deux, même proches.
2. **L'APEX corrige le produit :** le code ou les réglages livrés de Swarm-Lite, pas seulement le banc d'essai.
3. **Il porte quatre éléments :** un responsable, un correctif, un test, un rejeu associé.
4. **Une garde propre au banc ne ferme rien.** Elle mesure ce qu'une protection apporterait. L'anomalie reste ouverte tant que le produit ne l'apporte pas.

| Élément | Ce qui est demandé |
|---|---|
| Responsable | une personne ou une session nommée, qui suit l'entrée jusqu'à sa fermeture |
| Correctif | un changement du produit, avec sa pull request |
| Test | il échoue sans le correctif et passe avec lui |
| Rejeu | le même cas, avec un modèle, selon un protocole figé avant le premier essai |

```mermaid
flowchart LR
  A[anomalie dans une trace] --> B[entrée du registre et responsable]
  B --> C[correctif produit]
  C --> D[test de non-régression]
  D --> E{rejeu du même cas}
  E -->|le défaut reste, ou rien n'est établi| C
  E -->|effet établi| F[fermée]
```

**Où.** Modifier [`campaigns/anomalies.json`](../campaigns/anomalies.json), puis lancer `python -B campaigns/anomalies.py` : il écrit les deux registres et refuse une fermeture prématurée. Le site lit le même fichier.

**Quand.** L'entrée est ouverte à la relecture de la série, au plus tard dans la pull request qui publie ses résultats.

**Limites.** Ouvrir un APEX n'autorise ni un départ d'essais, ni une fusion, ni une dépense. Un correctif testé mais non rejoué est « écrit, effet non mesuré », jamais « corrigé ». Un défaut du banc lui-même se corrige aussi, mais ne remplace pas une entrée produit.
