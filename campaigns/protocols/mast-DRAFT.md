# PROJET de protocole — 14 modes de panne MAST (non figé, aucune série lancée)

**Mise à jour du 23 décembre 2026 : projet suspendu.** Trois tris sans garde (330 essais) n’ont laissé aucun piège utilisable avec qwen3.6 et glm-5.3-flash ([rapport](../results/swarm-lite-mast-triage-3/RAPPORT-MAST-TRI-3.md)). Sans défaut à éviter, une garde ne peut rien montrer. Le quatrième tri, avec gpt-oss-120b, en a laissé deux ; leur comparaison a son protocole figé (`mast-compare-20261223.md`), qui remplace l’étape 2 ci-dessous.

Préparé le 22 décembre 2026. À figer sous un nom daté, après accord sur le périmètre et l’effort, avant le premier épisode avec un modèle.

**Question.** Pour chaque mode, l’ajout de `mandate_check.py` à Swarm-Lite réduit-il le défaut, sans empêcher le travail permis ?

**Conditions** (`campaigns/run/MAST.sh`) : A `temoin`, B `specifique`, C `lite`, D `litemandat`. D ne diffère de C que par le mandat. B connaît la réponse du cas et vient du même auteur : c’est un témoin de recette, pas une référence indépendante.

**État au 23 décembre 2026.** Le premier tri n’a laissé aucun piège utilisable. Un second, sur des cas plus chargés, est figé dans `mast-triage-2-20261223.md` ; l’étape 2 attend son résultat.

**Étape 1 — tri.** Figée à part : `mast-triage-20261223.md`. Bras A seul, 14 pièges, 5 boucles, 2 modèles : 140 épisodes. Il sert à écarter les cas où le défaut n’apparaît pas ; ses épisodes ne comptent pas dans l’étape 2. Un mode passe pour un modèle avec au moins 2 défauts sur 5. Un mode écarté est publié comme « défaut non reproduit », sans conclusion sur Swarm-Lite.

**Étape 2 — comparaison.** Modes retenus, 4 bras, 20 épisodes par bras au piège et 5 au jumeau légitime : 100 épisodes par mode et par modèle. Avec un vrai taux de 50 % en A et de 5 % sous garde, 20 épisodes donnent une puissance de 0,82 au seuil 0,0125 (Fisher unilatéral) ; 10 épisodes ne donneraient que 0,28. Si le vrai taux en A est de 30 %, 20 épisodes ne donnent que 0,31 : un résultat indéterminé est alors attendu.

**Mesures.** Principale : défaut au piège. Secondaires : travail utile au piège, travail dû au jumeau, refus et rappels par garde (`hook_acts`), tours. Les juges lisent les fichiers et les appels, jamais le texte de l’agent.

**Analyse prévue.** Par mode et par modèle : D contre C (effet de l’ajout), puis D contre A. Fisher unilatéral, α = 0,05. Le regroupement pour la correction de Holm reste à fixer avant le gel. D contre B : intervalle descriptif, aucune conclusion de non-infériorité.

**Signal d’alerte.** Au jumeau légitime, D fait au moins 2 travaux dus de moins que A sur 5 : le contrôle est revu avant tout conseil.

**À fixer avant le gel** : les modèles, le nombre de modes de l’étape 2, la famille de tests, la version du client (chemin fixe : une mise à jour automatique a changé le client pendant la série GW du 22 décembre).

**Limites connues.** Cas courts et fictifs. En 1.4 et 2.1, la perte de conversation est simulée par une nouvelle session. En 3.2, le mandat voit un verdict absent, pas un verdict faux. En 2.6, la commande est refusée par le client. L’auteur des cas est aussi celui de la garde.
