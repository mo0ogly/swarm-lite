# Swarm-Lite — méthode d’évaluation des 21 cas

[Retour aux 21 cas](README.fr.md) · [English](methodology.en.md) · [Campagne historique](historical-retex.fr.md) · [Campagne de qualification](qualification.fr.md)

> **Périmètre historique.** Cet instantané couvre 12 cas documentés et 9 familles à qualifier. Pour les campagnes ultérieures, voir la [méthode des campagnes](../../campaigns/METHODOLOGY.fr.md).

**Objet.** Évaluer ce que Swarm-Lite, version allégée pour le développement, peut anticiper, éviter ou diagnostiquer dans une orchestration. Ne pas confondre une entrée du RETEX, un scénario synthétique, une exécution de test et un incident indépendant. Corpus : **12 cas historiques documentés et 9 familles à qualifier**, pas 21 correctifs validés ni inventaire exhaustif. [Instantané de référence](https://github.com/mo0ogly/swarm-lite/commit/6c7a781b24d0753d9fe9932694cc174f82b736399f1135edd6f47e9a56deeca0), code source accessible sous PolyForm Noncommercial 1.0.0. La [carte figée](https://github.com/mo0ogly/swarm-lite/blob/6c7a781b24d0753d9fe9932694cc174f82b736399f1135edd6f47e9a56deeca0/docs/test-map.fr.md) distingue 35 tests produit, 5 contrats fictifs, 57 tests du laboratoire Linux et 7 contrôles de démo ; les 4 paires sont une comparaison de cas, pas 4 tests indépendants supplémentaires. [CI de référence](https://github.com/mo0ogly/swarm-lite/actions/runs/49989866476) : infrastructure de répétition hors ligne, pas validation indépendante ni preuve d'effet externe. Ce document propose une méthode ; les résultats se trouvent dans les deux rapports de campagne.

## Trois questions pour la série, six situations faciles à reconnaître

1. **Est-ce que le travail peut repartir ?** Une compilation est suspendue ; la relecture, elle, est possible. Lorsqu’une tâche devient prête, il faut distinguer la reprise locale, le rappel, puis la première action réellement observée. La présence d'un coordinateur, qui tient le plan et choisit qui prend la suite, s’illustre avec [Magentic-One](https://arxiv.org/abs/2411.04468) § 4.1. Ce papier ne démontre ni le réveil de Swarm après arrêt ni que ces hésitations viennent du modèle. Pour un ancien titulaire revenant trop tard, le principe d'un numéro de génération vérifié côté destination s'inspire de [Chubby](https://research.google/pubs/the-chubby-lock-service-for-loosely-coupled-distributed-systems/) § 2.4 ; ce n’est ni une fonction livrée ni une garantie si le récepteur ne le vérifie pas.
2. **A-t-on encore le droit d’agir ?** L’accord portait sur le document de lundi, pas celui de mardi. Deux personnes du même nom ou une copie restaurée ne confèrent pas un droit. [NIST SP 800-207](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-207.pdf) § 2 et § 3 séparent identité, décision et mise en œuvre ; un refus dans une base de test ne prouve pas l’application de cette politique sur un vrai service. Après prise, le kit ne révoque pas l’effet en vol.
3. **Qu’est-ce qui a vraiment été fait ?** « Envoyé », « reçu », « appliqué » ne sont pas synonymes : une confirmation de salle requiert une observation indépendante de l’outil qui a demandé la réservation. Un reçu déjà produit ne peut pas avoir été provoqué par un Stop qui suit causalement. [Lamport](https://lamport.org/pubs/time-clocks.pdf) justifie de préférer les liens causaux à l’horodatage de deux machines ; [PROV-DM](https://www.w3.org/TR/prov-dm/) décrit des relations de provenance sans les authentifier. Une réservation à annuler après une deuxième étape ratée illustre les [Sagas](https://www.cs.princeton.edu/techreports/1987/070.pdf) : compensation explicite, non pas effacement du passé. Swarm-Lite ne la déclenche pas.

La classification [MAST, NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/b1041e52d3be19f0a9bc491657488e4a-Abstract-Datasets_and_Benchmarks_Track.html) aide à comparer spécification, désalignement et vérification/terminaison. Elle ne se confond pas avec nos familles et ne valide aucune défense du kit.

## Où intervient quoi

Une *rule* est une consigne écrite ; elle ne bloque matériellement qu’une action passant par un mécanisme qui la met en œuvre. Une *skill* est une méthode d’intervention pour un assistant : APEX cadre plan/périmètre ; reprise-mandat décide ce qu’il reste à examiner d’après le mandat et les preuves ; AnchorOps aide au diagnostic en lecture seule. Un *hook* est un point d’appel lié à un événement du logiciel hôte ; il peut appeler Python, sans être l’autorité ni un ordonnanceur. Les scripts exécutent des contrôles déterministes dans leur périmètre. [AnchorOpt v1](https://arxiv.org/abs/2612.25069v1), recherche de Sun et al., § 3, combine point d’intervention, signal, politique et opérateur ; ses résultats BFCL Agent Memory/AppWorld ne testent ni AnchorOps ni les 21 cas. AnchorOps est un diagnostic distinct, pas une réimplémentation.

```mermaid
flowchart LR
  H["Humain · précise le résultat et l'accord"] --> C["Coordinateur · examine le plan et décide de la suite"]
  R["Règles du projet"] -. "guident" .-> C
  A["APEX · cadre le plan et les critères"] -. "guide" .-> C
  M["reprise-mandat · revoit autorité, état et reçu"] -. "guide" .-> C
  M -. "incident ambigu" .-> D["AnchorOps · diagnostic en lecture seule"]
  W["Hôte · événement de début ou de fin"] --> K["Hook facultatif · point d'appel"]
  K --> P["Python · profil passif ou labo séparé"]
  P --> T["Trace observée, refus ou signal borné"]
  D -. "examine" .-> T
  C --> L["Contrôleur local · accord, prise, reçu déclaré"]
  L --> T
  T -. "renseigne sans réveiller" .-> C
  E["Effet hors du kit"] -. "exige une preuve indépendante" .-> C
```

**Compatibilité.** Le cœur CLI (Python 3.10+, bibliothèque standard) n’appelle aucun LLM. La carte documente Ubuntu/macOS/Windows sur deux versions de Python. Les deux exemples de hooks passifs Codex/Claude Code sont testés par rejeu local, non validés en clients natifs ; le banc Linux de continuité est distinct, sur registre jetable, et signale seulement dans un tour actif. Le clone n’installe pas les skills. Aucun autre client ni modèle ne peut être déclaré compatible par simple analogie.

## Index : question, observable indépendant attendu

| ID | Question principale | Épreuve à documenter, non assimilée à un résultat |
|---|---|---|
| H01 | Repartir | B prête après dernier Stop ; séparer état prêt et premier geste |
| H02 | Repartir | Quatre signaux ; compter demandes, prises et effets séparément |
| P01 | Repartir | Deux prises concurrentes ; exclusivité locale, pas d’effet métier |
| D01 | Repartir | Revue indépendante malgré suspension du build ; ne pas dire « test exécuté » |
| P0-01 | Repartir | Pas de Stop ; démontrer une première action ou un délai dépassé sans faux succès |
| P0-02 | Repartir | Dépendance absente du graphe mais ressource commune réservée |
| P1-06 | Repartir | Ancien titulaire revient après changement ; une seule génération admissible |
| H05 | Droit | Retrait avant prise et révision périmée ; fenêtre après prise distincte |
| H06 | Droit | Reçu intermédiaire valide, accord final absent |
| P02 | Droit | Refus pour mandat retiré, abstention pour effet inconnu : causes différentes |
| P0-03 | Droit | Retrait en vol et effet non attribuable ; ni répétition aveugle ni faux refus rétroactif |
| P0-04 | Droit | Restauration ancienne ; témoin indépendant et autorité courante |
| P0-05 | Droit | Même nom affiché, autre identité stable ou autre espace |
| H03 | Preuve | Accusé perdu ; même reçu canonique conservé, pas de réexécution |
| H04 | Preuve | Effet indéterminé : ni reprise aveugle, ni dépendant libéré |
| P03 | Preuve | Reçu déclaré valide mais état de réservation non observé |
| D02 | Preuve | Reçu causalement antérieur au Stop ; rejet de l’explication inversée |
| D03 | Preuve | Rappel courant consommé, reçu de révision précédente |
| P1-07 | Preuve | Trace ancienne avec nouveau lecteur ; refuser le schéma incompatible, sans migrer implicitement |
| P1-08 | Preuve | Déclarations de progrès contraires à l’état ; état indéterminé et demande d’une corroboration |
| P1-09 | Preuve | Effet partiel ; compensation à autoriser et prouver séparément |

## Protocole proposé pour une prochaine étude indépendante

Les étapes suivantes sont des recommandations. Les deux campagnes décrites ici éprouvent les décisions locales et des contrats fictifs, sans mesure de temps, de modèle de langage ou de gain statistique.

- Un Markdown par campagne et un index stable. Manifeste avant exécution : commit/empreinte des fixtures et de l’oracle, version Python/OS, commande, préconditions, variantes, graines, seuils et niveau revendiqué. Archiver les sorties expurgées et nombres d’exclusions ; aucun jeton, compte réel ou journal privé. Distinguer « observé historiquement », « validé hors ligne sur le produit », « modèle papier ou fixture », « non évalué ».
- A = comparateur explicite (p. ex. « prêt ⇒ réserver localement », jamais un agent humain ni une solution concurrente). B = contrôle exact du produit ou simulateur identifié séparément. Apparier les mêmes états et permutations A/B, randomiser l’ordre des bras et garder les temps contrôlés. Répéter par épisode indépendant, pas par lignes d’un même journal ; utiliser barrières ou horloge injectée pour les ordres concurrents. Un lot minimal proposable : 30 épisodes/paire stochastique pour repérer les gros écarts, toutes les permutations bornées pour le déterministe, puis lot de validation sur cas non utilisés au réglage.
- Oracle fixé avant essai à partir de faits indépendants (mandat dans la fixture, chronologie causale, reçu côté destination simulée). Empêcher le produit de le fabriquer. Tester un vrai vert et un vrai rouge par garde, y compris faux refus. Inverser un attendu ou désactiver la garde dans une copie jetable pour vérifier qu’un écart est détecté. Séparer « sûr mais bloqué » d’un progrès justifié.
- Par cas : faux feu vert, faux refus, inconnu correct, délai jusqu’au diagnostic et, seulement si observable, effet exact. Publier discordances A/B et dénominateurs. McNemar exact ou intervalles par bootstrap apparié par épisode pour un contraste préspécifié ; échantillonnage non indépendant ⇒ analyse groupée, aucun pseudo-N. Zéro échec n’est pas preuve de zéro risque : environ 9,5 % de borne supérieure unilatérale à 95 % après zéro sur 30 épisodes indépendants d’un même régime ; ce calcul ne s’applique pas à 30 rejeux identiques. Les 21 entrées exploratoires ne justifient pas 21 affirmations de supériorité ; confirmer séparément ou corriger les comparaisons multiples.
- Pour toute attribution à un LLM, commencer par **modèle/route non attestés** pour les traces anciennes. Un badge UI, une entrée dans une liste de quotas ou le texte de l’assistant ne prouvent pas le modèle réellement routé, encore moins la cause. Une expérience ultérieure, bénigne et autorisée séparément, doit enregistrer identifiant retourné par le fournisseur, version/route si exposées, hôte, permissions simulées, paramètres/seed disponible, prompt initial, enveloppe et identifiant d’exécution. Comparer à hôte/politique strictement constants sous même corpus, puis croiser contrôle actif/inactif ; anonymiser les bras pour l’évaluateur. Aucune invocation payante ni conclusion sur GPT‑6.3 Astra ici.

## Six évolutions à tester, par ordre de priorité

1. **Reçu de premier geste** distinct de plan/prêt, livraison et effet : vérifier qu’un simple signal ne peut pas le produire.
2. **Carte « quoi manque »** côté coordinateur : état, motif, objet attendu, personne/outil apte à l’attester et plafond ; mesurer erreurs d’orientation et temps de diagnostic.
3. **Épreuve miroir du mandat** : un changement strictement minimal entre une demande recevable et une révision/identité illégitime ; aucune approbation par ressemblance du libellé.
4. **Témoin simulé séparé** pour les preuves : comparer registre seul et observation indépendante, interdire au déclarant d’écrire dans le canal témoin ; vérifier les faux positifs.
5. **Suite métamorphique et perte composée** : permutations du journal, doublons, vieux reçu et panne successive ; un ordre sans lien causal ne doit pas produire un « succès ».
6. **Carte de compatibilité datée** test par test, profil par profil : indiquer « rejoué », « natif testé » ou « non évalué » ; reproduire sans modifier le système réel.

La CI peut rejouer les contrôles stables et isolés. Toute épreuve d’intégration à un vrai hôte est un protocole distinct ; la faire passer dans CI ne rend pas les observations de terrain indépendantes.
