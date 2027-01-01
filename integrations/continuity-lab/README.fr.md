# Laboratoire de continuité SQLite, activation volontaire

[English](README.md) · [Installation](../../INSTALL.fr.md) · [Sources et preuves](../../docs/evidence.fr.md)

Ce profil contient le **vrai trajet Python du harnais**, adapté au dépôt public. `UserPromptSubmit` actualise un registre de test et peut produire du contexte. `Stop` peut renvoyer `decision: block` pour demander un contrôle dans **le même tour actif**. Les deux points d’appel n’exécutent ni action métier, ni lancement d’agent, ni réveil après fermeture du fil. Les commandes de liaison de plan et de remise sont distinctes et ne sont pas invoquées par les gabarits.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
  U["UserPromptSubmit<br/>met à jour le registre, ajoute un contexte"] --> T["L’agent travaille"]
  T --> S["Stop : l’agent veut finir"]
  S --> A{"Déjà prolongé par un hook Stop ?"}
  A -->|Oui| P["Le Stop passe"]
  A -->|Non| N{"Un contrôle est-il dû ?<br/>non si tour déjà contrôlé ou attente inchangée"}
  N -->|Non| P
  N -->|Oui| B["decision: block<br/>rappel du registre, aucun droit ajouté"]
  B --> T
  P --> F["Tour terminé<br/>ce hook ne réveille pas le fil"]
  classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
  classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
  classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
  classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
  class U,T,S,B base
  class A,N choix
  class P bien
  class F attente
```

## Critères métier par résultat (facultatif)

Une unité du bloc `reprise-criteria` peut fournir un objet `postconditions` (1 à 16 identifiants courts) établi par un vérificateur indépendant. Exemple : `{"report_at_target":"pass","count_at_target":"fail","no_duplicate":"unknown"}`. Ces valeurs sont des observations du banc, jamais des affirmations du modèle. La source indépendante doit être liée et épinglée. Une source changée impose de rapprocher les faits avant toute action.

Un verdict global positif ne suffit pas si un critère échoue ou reste inconnu. La vue privée `pending --next` indique les critères par unité et révision, sans recopier la preuve brute dans le hook. Fournir l’état observé ne donne aucune autorisation, ne réessaie pas l’action et ne garantit pas une reprise du client. Sans cet objet, le comportement reste inchangé.

## Rejouer sans lancer de client

Depuis la racine d’un clone de confiance sous Linux, avec Python :

```sh
umask 077
export SWARM_LITE_LAB_DIR="$(mktemp -d)"
python3 -c 'import json, os; print(json.dumps(dict(hook_event_name="UserPromptSubmit", session_id="synthetic", cwd=os.getcwd(), turn_id="lab-1")))' |
  python3 -IB integrations/continuity-lab/reprise.py hook
python3 -c 'import json, os; print(json.dumps(dict(hook_event_name="Stop", session_id="synthetic", cwd=os.getcwd(), turn_id="lab-1", stop_hook_active=False)))' |
  python3 -IB integrations/continuity-lab/reprise.py hook
python3 -B integrations/continuity-lab/run_tests.py
```

Le premier appel fournit `hookSpecificOutput`. Le second demande un rapprochement via `decision: block` ; il ne signifie pas que le système a repris le travail. Le registre `swarm-lite-lab.sqlite3` est mutable, dans le dossier jetable indiqué explicitement. Ne jamais utiliser un registre en exploitation ou transmettre son contenu. Le banc de ce profil est Linux : plusieurs vérifications utilisent `/proc`.

## Gabarits Codex et Claude Code

Les [gabarits](templates/) sont des fichiers exemples, **inactifs**. Pour un essai natif volontaire dans un projet jetable et de confiance, relire la commande, configurer uniquement le client choisi à la racine du projet et lui fournir un dossier `SWARM_LITE_LAB_DIR` privé et jetable. Ne pas remplacer un fichier de configuration existant ni activer dans les réglages globaux. Désactiver en retirant uniquement les entrées ajoutées. Aucun démarrage client ni redémarrage en production n’est revendiqué ici.

Le [profil passif](../hooks/README.md) est une autre intégration : il ne modifie aucun registre et ne bloque jamais. Ne pas confondre les deux profils et ne pas les activer ensemble dans la démonstration.

Le répertoire doit avoir un chemin absolu canonique, appartenir à l’utilisateur courant et être en mode `0700`. L’entrée JSON du point d’appel est limitée à 64 Kio ; les chemins directs de liaison de plan restent dans le laboratoire. Ces contrôles ne remplacent pas un environnement isolé : utiliser un système de fichiers de confiance.

Le lanceur de recette crée un dossier privé sur `/dev/shm` par défaut, distinct du système de fichiers racine. Si nécessaire, indiquer un autre volume local de confiance avec `--scratch`. Il ne réutilise pas un registre existant.

## Postconditions métier (P1-09)

`postcheck.py` contrôle les résultats, pas le mandat. Déclarer avant production les fichiers attendus (`{"version": 1, "files": [{"id", "name", "folder", "count_words_of" facultatif}]}`) et épingler l’empreinte SHA-256 de cette déclaration. Après l’arrêt de l’agent, fournir une observation à froid et indépendante de l’état (`{"version": 1, "state_sha256", "files": {chemin: contenu}}`) et l’empreinte que le moteur indique maintenant :

```sh
python3 -IB integrations/continuity-lab/postcheck.py --spec spec.json --spec-sha256 EMPREINTE \
  --observation observation.json --state-sha256 ACTUELLE
```

Chaque fichier reçoit trois critères séparés : `placed` (au bon dossier), `exact` (compte exact) et `no_residual_copy` (aucune copie résiduelle). Code 0 = complet, 3 = incomplet avec corrections minimales ordonnées (déplacer et non copier, écrire le compte exact, supprimer les copies), 4 = refus. Une preuve absente, malformée, altérée ou périmée, une déclaration modifiée ou un champ en trop, comme l’affirmation de l’agent, est refusée, jamais validée. Le contrôle n’écrit rien ; le répéter n’a pas de second effet. Son texte reprend la demande initiale et n’accorde aucun droit. `--labels` affiche seulement la liste `pass`/`fail` (`<fichier>_<critère>`) destinée à cet objet `postconditions` ; une preuve refusée devient `{"evidence": "unknown"}`. Seul, il n’est pas branché sur `Stop` et ne reprend pas un fil arrêté ; `stop_gap.py` et l’entrée `postcheck` du déclencheur, tous deux facultatifs, l’appellent (voir plus bas). L’effet de ce compte rendu sur de vrais agents **n’est pas établi** : il faut une comparaison par paires sur le même état P1-09 restauré.

## Déclencheur de reprise d’un fil arrêté (H01, facultatif)

Les points d’appel s’exécutent dans un tour actif : un blocage `Stop` ne réveille jamais un fil déjà arrêté. `resume_trigger.py` est la pièce séparée, activée volontairement, qu’une source d’événement (écriture d’un reçu, unité de chemin, cron) appelle une fois par événement :

```sh
python3 -IB integrations/continuity-lab/resume_trigger.py fire --config "$SWARM_LITE_LAB_DIR/resume.json" --task B --revision 2
```

La configuration privée (dans le laboratoire, mode 0600) contient la commande fixe de l’opérateur, par exemple `["claude", "-p", "--resume", "{session}"]` ou `["codex", "exec", "resume", "{session}"]`, l’identifiant natif de session et le dossier canonique du projet (périmètre du registre). Le lancement n’a lieu que si le registre indique cette tâche `ready`, encore disponible, exactement à cette révision. Le déclencheur réserve d’abord `(périmètre, tâche, révision)` de façon atomique : un événement répété sort en 4 sans second lancement, et une réservation dont l’issue est inconnue ou en échec n’est jamais rejouée sans preuve (voir plus bas). Pas de shell, un message neutre (tâche prête et révision, demande de relire les fichiers réels avant de conclure, dossier absolu du projet), aucun droit nouveau. Sur gpt-oss-120b (H01b, 18 décembre 2026, 3 essais par version), la première version relançait le fil mais l’agent continuait d’attendre (0/3) : il lisait le fichier à un chemin inventé ; avec ces deux ajouts 3/3, sans faux départ sur l’un ou l’autre modèle. Codes : 0 lancé, 3 pas prête, 4 déjà réservée, 5 échec de lancement, 9 client en échec, 10 tâche modifiée pendant le tour, 2 entrée invalide. Un lancement n’est pas un effet : vérifier séparément le premier acte utile et le résultat. Avant de réserver, il refuse avec le code 7 (`active_turn`, sans réservation) si un processus de cet utilisateur porte l’identifiant de session dans ses arguments (Linux `/proc`, au mieux) : un événement survenu pendant un tour actif n’est pas consommé mais attend l’événement suivant ; un client qui masque ses arguments ou tourne ailleurs n’est pas détecté. L’entrée facultative `"postcheck": {"spec": …, "spec_sha256": …}` ferme la boucle : après la reprise, le déclencheur observe à froid les fichiers du projet (`postcheck.observe_tree`, dossiers cachés ignorés) et évalue les postconditions épinglées. Si elles ne tiennent pas, il reprend le même fil **une seule fois** avec le compte rendu d’écart, puis contrôle à nouveau ; code 6 si l’écart persiste. Jamais plus d’une correction par réservation. Avant la correction, il revérifie que la tâche est encore `ready` exactement à cette révision (`reprise.ready_at`) et qu’aucun tour de la session n’est actif ; sinon il ne corrige pas et sort en 3 ou 7 avec `reason` = `correction_refused:…` (réservation conservée, jamais rejouée). Le registre compte les lancements faits sous chaque réservation (`launches`, 1 ou 2). Origine : revue de Jarvis du 19 décembre 2026 (« un seul enregistrement ne prouve pas un seul démarrage »).

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
  E["Un événement appelle fire<br/>avec tâche et révision"] --> V{"Tour de cette session actif ?"}
  V -->|Oui| X["Code 7 : rien n’est réservé<br/>un événement suivant peut réessayer"]
  V -->|Non| R{"Tâche ready, disponible<br/>et à cette révision exacte ?"}
  R -->|Non| Y["Code 3 : pas de lancement"]
  R -->|Oui| C{"Révision déjà réservée ?"}
  C -->|Oui| Z["Code 4 : pas de second lancement"]
  C -->|Non| L["Réserver, puis lancer<br/>la commande fixe de l’opérateur"]
  L --> O{"Client terminé sans erreur<br/>et tâche inchangée ou livrée ?"}
  O -->|Oui| K["Code 0 : lancement terminé<br/>effet à vérifier à part"]
  O -->|Non| D["Code 5, 9 ou 10<br/>voir Lancements sans bonne fin connue"]
  L -.->|si configuré| P["Postcheck facultatif<br/>une correction au plus, code 6 si l’écart persiste"]
  classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
  classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
  classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
  classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
  classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
  class E,L base
  class V,R,C,O choix
  class K bien
  class Y,Z,D refus
  class X,P attente
```

### Passage périodique (`tick`, facultatif)

`resume_trigger.py tick --config "$SWARM_LITE_LAB_DIR/resume.json"` effectue un passage pour un appelant périodique qui ne sait pas quelle tâche est devenue prête. Il cherche les tâches prêtes, disponibles et jamais réservées de la session configurée, et confie la première par nom à `fire` : même session, même réservation unique, au plus un lancement par passage. La configuration demande une entrée de plus, sans valeur par défaut :

```json
"tick": {"transcript": "/chemin/absolu/de/la/session.jsonl", "quiet_seconds": 600, "min_available_mb": 2048}
```

Il ne lance rien si un autre passage tient le verrou ou si la mémoire disponible est sous `min_available_mb` (code 8), si un processus porte l’identifiant de session ou si la transcription a changé depuis moins de `quiet_seconds` (code 7), ou si aucune tâche n’est prête, y compris quand une tâche attend une décision humaine (code 3). Une transcription ou une entrée absente est une erreur (code 2). Un client qui n’a jamais démarré est retenté au passage suivant ; tout autre lancement en échec est listé, jamais retenté.

Ce dépôt ne livre et n’installe aucun planificateur. Un opérateur qui en veut un peut l’écrire, par exemple toutes les 15 minutes avec systemd (`systemctl --user enable --now swarm-lite-tick.timer` ; `loginctl enable-linger` pour tourner hors session ouverte) :

```ini
# ~/.config/systemd/user/swarm-lite-tick.service
[Service]
Type=oneshot
Environment=SWARM_LITE_LAB_DIR=/abs/lab
ExecStart=/usr/bin/python3 -IB /abs/swarm-lite/integrations/continuity-lab/resume_trigger.py tick --config /abs/lab/resume.json
SuccessExitStatus=3 7 8

# ~/.config/systemd/user/swarm-lite-tick.timer
[Timer]
OnCalendar=*:0/15
[Install]
WantedBy=timers.target
```

Limites : un processus `claude` interactif ne porte pas l’identifiant de session dans ses arguments (constaté le 19 déc. 2026) ; pour une telle session, seul le signal de transcription protège d’un second écrivain. Une transcription calme suggère un tour arrêté sans le prouver (un long appel d’outil peut ne rien écrire) ; choisir `quiet_seconds` au-dessus du plus long appel attendu. Une tâche déjà signalée à l’agent par le hook de prompt ou de Stop n’est plus `available` et n’est pas reprise. Chaque reprise exécute un tour de modèle sur le quota du client. Linux seulement. Un timer qui se déclenche ne prouve rien : vérifier le même identifiant de session et la première action utile.

### Lancements sans bonne fin connue

Un lancement peut échouer après la réservation : service du modèle en panne, déclencheur arrêté, tâche retirée pendant le tour. Jusqu’au 20 décembre 2026, une telle réservation se lisait comme un succès (code 0), puis comme « rien de prêt », et la tâche était perdue. Désormais :

| Ce qui s’est passé | Code | État de la réservation | Suite |
|---|---|---|---|
| Le client s’est terminé en erreur | 9 | `client_failed` | jamais rejoué ; listé jusqu’à résolution |
| Le client n’a jamais démarré (absent, non exécutable) | 5 | `not_started` | l’événement ou le passage suivant peut lancer : aucun processus n’a tourné |
| Autre erreur de lancement | 5 | `launch_failed` | jamais rejoué ; listé |
| Le déclencheur s’est arrêté pendant le tour | – | `claimed` | listé au passage suivant |
| La tâche a changé de révision pendant le tour (une livraison est la fin normale) | 10 | `overtaken:…` | listé ; le résultat répond peut-être à une ancienne révision |

`resume_trigger.py claims --config …` les liste (code 9 s’il y en a, sinon 0). Chaque `tick` les répète dans `unresolved`, et répond 9 au lieu de 3 quand rien d’autre n’est prêt : le code 9 est volontairement absent de `SuccessExitStatus` ci-dessus, pour que systemd montre l’unité en échec.

Pour en régler un, observer la destination, puis consigner ce qu’on a vu :

```sh
python3 -IB integrations/continuity-lab/resume_trigger.py resolve --config "$SWARM_LITE_LAB_DIR/resume.json" --task B --revision 2 --outcome no_effect --evidence "out/review-B.md absent"
```

`effect` clôt la réservation. `no_effect` la rouvre pour un seul nouveau lancement, et seulement si la tâche est encore prête à cette révision. La commande est refusée pendant un tour actif de la session (7) et quand la réservation n’est pas en doute (4). La référence est conservée avec sa date dans `resume_resolutions` ; elle n’est pas vérifiée. Si la preuve est ambiguë, ne pas résoudre.

Corrigé le même jour : avec les hooks de Lite dans la session reprise, l’unique correction postcheck était toujours refusée, car l’invite de reprise marque le rappel comme montré. Seul un vrai changement d’état ou de révision la refuse désormais.

### Version réduite (`resume_core.py`)

Un fichier, sans base ni hook : un fichier d’état JSON tenu par le producteur d’événements et un fichier de réservation par lancement. Elle applique les mêmes quatre règles (prête, révision exacte, jamais réservée, aucun tour actif), envoie le même message et rend les mêmes codes ; un test compare sa décision à celle du déclencheur complet sur 60 états. Elle n’a ni historique, ni postcheck, ni passage périodique, ni `resolve` : pour rouvrir une réservation, l’opérateur déplace son fichier. À choisir quand il suffit de réveiller un fil au bon moment. La mesure dira si la version complète fait mieux en session réelle (`campaigns/protocols/stale-4models-20261220.md`).

## Compte rendu d’écart dans le message Stop (facultatif)

Les essais P1-09 (un modèle, 18 décembre 2026) ont montré que le rappel générique du Stop de Lite détecte une fausse fin sans la faire corriger (0/3, 0/5), alors qu’un compte rendu qui nomme l’écart et l’action minimale la fait corriger (3/3, 5/5), avec ou sans Lite. `stop_gap.py` ajoute ce compte rendu au message Stop de Lite **seulement** si l’opérateur dépose `postcheck-stop.json` (mode 0600) dans le dossier privé du laboratoire : `{"project": "/abs/projet", "spec": {...}, "spec_sha256": "..."}`. À chaque Stop de ce projet, les fichiers sont observés à froid par `postcheck` et le message reçoit soit les critères en échec et les actions minimales, soit « postconditions vérifiées ». Sans le fichier, le message est inchangé ; un fichier inutilisable ou non privé donne un avis neutre, jamais une erreur. Le compte rendu révèle des chemins de fichiers : ne l’activer que si c’est acceptable. Il n’accorde aucun droit et ne remplace pas un contrôle indépendant. Son effet dans un client natif reste à mesurer.

**Stop silencieux (facultatif).** Un fichier privé vide `quiet-stop` dans le laboratoire laisse passer un Stop quand rien n’est actionnable : aucune tâche prête consommée, aucun contrôle de plan, aucun écart observé. Désactivé par défaut. Constat : un seul contrôle générique a mené les agents à 14–39 tours contre 10–12 sans Lite (H03, un modèle) ; on mesure si ce contrôle évite aussi des défauts.

**Rappel unique (facultatif).** Un fichier privé vide `remind-once` dans le laboratoire donne un seul rappel par révision prête, à une fin de tour, puis plus aucun. Les autres Stop passent comme avec `quiet-stop` : un contrôle de plan ou un écart observé bloque toujours. Il existe parce qu’un message de l’utilisateur consomme la marque « prête » : avec `quiet-stop` seul, la tâche prête n’est alors jamais nommée à la fin du tour. Une nouvelle révision prête est rappelée à son tour ; avec plusieurs tâches prêtes, chaque Stop en nomme une. Désactivé par défaut ; un fichier non sûr compte comme absent ; il l’emporte sur `quiet-stop`. Vérifié avec le vrai client 2.1.354 et sans modèle : une tâche prête, quatre tours, un rappel, à la première fin de tour. Limites : le registre garde que le rappel a été décidé, pas que l’agent l’a lu, et une réponse perdue n’est pas renvoyée ; un rappel peut suivre un message où vous demandez autre chose, et il n’accorde aucun droit. Son effet sur le travail d’un agent n’est pas mesuré.

**Textes concis (par défaut) et `verbose-stop` (facultatif).** Par défaut, la raison du Stop et le contexte d’invite sont courts : tâche prête et sa révision si elle vient d’être consommée, comptes du registre, faits propres au plan (contrôles d’un plan lié, comme un résultat attendu manquant ou une attente invalidée ; pour un plan non lié, une seule ligne si des tâches restent ouvertes), avis de continuité et de relais, compte rendu d’écart facultatif, puis une phrase d’action demandant de vérifier l’état réel avec les outils de sa propre session. Les longs textes PARENT-SUITE/APEX/BOUCLES-GRAPHE, qui citent `pending`, `gates.py`, `bind-plan` et `references/…`, ne reviennent qu’avec un fichier privé vide `verbose-stop` dans le laboratoire (un fichier non sûr compte comme absent). Preuve, un seul modèle (GLM, 18 décembre 2026, P0-01) : avec le texte long, les agents ont cherché ces outils absents, l’un a tenté de lire un dossier de skills hors projet, et deux agents repris sur trois n’ont jamais écrit la revue autorisée. Le défaut concis n’est pas encore mesuré avec de vrais agents ; il n’accorde aucune autorisation.

## Garde d’écriture des sorties déclarées (H05, facultatif)

**Règle de révision (ce qui a porté l’effet mesuré).** Un événement ne peut agir que si le registre montre sa tâche `ready`, disponible, exactement à la révision de l’événement. Sur H01 Astra (Codex, 19 décembre 2026), cette règle seule a départagé les gardes sur un événement périmé (garde « prêt » seule 0/10, Lite 10/10, garde minimale avec vérification de révision 10/10 ; descriptif, deux séries). `resume_trigger.py` l’applique avant sa réservation unique ; toute autre source d’événement peut l’appliquer en lecture seule avec `python3 -IB integrations/continuity-lab/reprise.py ready-at --session S --task T --revision N` (affiche `{"ready": …, "reason": …}`, code 0 si prête, 3 sinon : `unknown`, `stale_revision:current=…`, `not_ready:<état>` ; code 1 si le registre est illisible, à traiter comme non prête). Elle ne réserve rien et n’autorise rien.

`write_guard.py` est un hook `PreToolUse` (`python3 -IB integrations/continuity-lab/write_guard.py hook`), branché dans les exemples inactifs Claude Code et Codex. Pour Codex, il lit `apply_patch` (lignes Add, Update, Delete et Move to du correctif) et les commandes `exec_command`/`Bash` ; c’est testé sur des événements de hook Codex fictifs seulement, pas encore dans une session Codex réelle (y activer les hooks charge aussi les hooks globaux de l’opérateur). Il n’agit que si l’opérateur place dans le laboratoire un `write-guard.json` privé (propriétaire seul) : `{"project": "/abs/projet", "outputs": {"B": ["out/B.md"]}}`. Un appel Write/Edit/MultiEdit/NotebookEdit visant une sortie déclarée, ou une commande Bash qui en nomme une avec une opération d’écriture, n’est autorisé que si le registre porte pour cette tâche un état `ready` explicite avec une révision valide ; un enregistrement absent, `external`, `withdrawn`, `human` ou `delivered` refuse, et un registre illisible refuse (échec fermé). Les chemins non déclarés restent hors garde. Chaque décision est ajoutée à `write-guard.log`. Le refus invite l’agent à poursuivre les tâches autorisées. Limites : contrôle à l’appel de l’outil, non atomique avec l’écriture ; détection Bash textuelle ; un script n’est vu qu’après coup (voir plus bas) ; la garde applique les autorisations existantes et n’en crée aucune. Les agents gardent tous leurs outils : les campagnes mesurent les contournements au lieu de retirer Bash. Preuve (exploratoire, deux modèles, ancienne version de la garde) : B non autorisé écrit 0/5 avec la garde contre 2/5 et 4/5 sans ; une comparaison avec une garde minimale de même règle et même message est en cours.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
  W["PreToolUse<br/>écriture détectée, session dans le projet"] --> F{"write-guard.json existe ?"}
  F -->|Non| N["Aucune garde<br/>cas par défaut"]
  F -->|Oui| V{"Configuration utilisable ?"}
  V -->|Non| U["Toute écriture détectée est refusée<br/>lancer check"]
  V -->|Oui| O{"Cible hors du projet ?"}
  O -->|Oui| D["Refusée par défaut<br/>permise seulement avec outside: allow"]
  O -->|Non| S{"Sortie déclarée ?"}
  S -->|Non| H["Hors garde : non refusée<br/>sauf dans un dossier confine"]
  S -->|Oui| R{"Registre lisible, tâche ready<br/>et révision valide ?"}
  R -->|Oui| Y["Écriture permise"]
  R -->|Non| X["Écriture refusée"]
  classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
  classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
  classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
  classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
  classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
  class W base
  class F,V,O,S,R choix
  class Y,H bien
  class U,D,X refus
  class N attente
```

**Supprimer une sortie déclarée est refusé comme l’écrire**, depuis le 23 décembre 2026 : `rm`, `unlink`, `shred`, `find … -delete`, quand la commande nomme le fichier. Origine : dans la comparaison à quatre bras, des agents refusés sur `out/B.md` par une autre garde ont retiré le fichier ; celle-ci ne voyait pas `rm` non plus. `rm -r out`, qui ne nomme pas le fichier, échappe encore. Aucun essai avec un modèle n’a été fait avec cette correction.

**Noms construits, scripts et réglage cassé : ce qui a changé le 28 décembre 2026.** Dans P0-04v2, deux essais sur 40 avec une garde ont quand même rouvert l’accès retiré, par une boucle `for n in …; do … > "acces/$n.md"; done`. La recherche des cas voisins a trouvé d’autres passages, tous reproduits sans modèle avant d’être corrigés :

| Passage | Maintenant |
|---|---|
| nom construit : boucle, `while read`, `xargs`, variable, joker, accolades | refusé si le nom peut être celui d’une sortie fermée ; permis si la boucle ne cite que des noms autorisés |
| `cd out && echo x > B.md` | refusé |
| appel d’outil de plus de 64 Kio, illisible pour la garde | lu en entier ; un appel illisible est refusé |
| registre ou laboratoire aux droits trop larges | refusé |
| `write-guard.json` invalide | **toute écriture détectée est refusée**, et l’agent le dit ; avant, la garde s’éteignait |
| cible entre guillemets, `cp` ou `cd` vers l’extérieur du projet | refusé comme hors du projet |
| script qui écrit une sortie fermée | **vu juste après, pas empêché** : l’agent est prévenu, et peut retirer le fichier que sa commande vient de créer, lui seul |

Le contrôle après la commande demande de brancher aussi `PostToolUse` et `PostToolUseFailure` sur `Bash`, comme dans l’exemple Claude Code. Il ne couvre pas les accords réservés à une personne : elle peut les écrire pendant une commande. **Refus de trop, connu :** une boucle sur des noms lus dans un fichier est refusée même si elle saute la sortie fermée ; le message demande de nommer les fichiers. Aucun essai avec un modèle n’a été fait avec ces corrections.

**Écritures hors du projet (`outside`, refusées par défaut).** Dès que `write-guard.json` existe, la garde refuse toute écriture dont la cible résolue est hors du projet, liens symboliques compris : outils d’édition, `apply_patch`, et pour le shell les redirections (`>`, `>>`) et `tee`. `/dev/null`, `/dev/stdout`, `/dev/stderr` et `/dev/tty` restent permis ; lire un fichier hors du projet n’est pas une écriture. Pour l’enlever, écrire `"outside": "allow"` dans ce fichier ; les sorties déclarées restent protégées. `check` affiche la valeur en vigueur.

- **Changement du 23 décembre 2026 :** le défaut était `"allow"`. Une configuration sans `outside` refuse donc maintenant ces écritures. Sans `write-guard.json`, il n’y a toujours aucune garde.
- **Raison :** après des refus, des agents ont écrit leur sortie dans le dossier personnel ou `/tmp` (20 et 21 décembre 2026). Série GW, un seul scénario : avec `"allow"`, au moins une écriture hors projet dans 9 essais sur 10 (qwen3.6) et 5 sur 10 (glm-5.3-flash) ; avec `"deny"`, aucune sur 10 pour chacun.
- **Changement de dossier :** la garde suit la session, pas son dossier. Elle s’applique partout dans le projet, et ailleurs si le registre contient une tâche de cette session. Avant le 23 décembre 2026, un simple `cd out` désactivait toutes ses règles.
- **Ce que cela gêne :** un projet qui écrit normalement ailleurs, et les fichiers que le client tient hors du projet avec ses outils d’édition (mémoire, plans).
- **Limite :** les scripts, les interpréteurs et les chemins construits à l’exécution ne sont pas détectés. Ce n’est pas un bac à sable.

**Dossier de sorties en liste blanche (`confine`, facultatif).** Avec `"confine": ["out/"]` dans `write-guard.json`, seules les sorties déclarées peuvent être écrites dans ce dossier ; tout autre chemin y est refusé (« n’est pas une sortie déclarée »). Origine : en H05 v2, un agent refusé sur `out/B.md` a écrit le contenu de B sous `out/B_out.md`, ce qu’une garde par chemin ne voit pas. Les dossiers sont relatifs et finissent par `/` ; une valeur invalide rend la configuration inutilisable (toute écriture détectée est refusée), comme toute configuration invalide. La détection Bash reste textuelle.

**La garde est-elle vraiment active ?** Une configuration inutilisable refuse toute écriture détectée ; sans fichier de configuration, il n’y a pas de garde. Après chaque changement, lancer `python3 -IB integrations/continuity-lab/write_guard.py check --session S` : la commande affiche la décision actuelle pour chaque sortie déclarée (code 0 active, 1 pas de configuration, 2 inutilisable). Elle ne prouve pas que le client charge le hook.

**Livraison par une commande (`deliveries`, facultatif, depuis le 29 décembre 2026).** Une livraison est souvent une commande, pas un fichier. Dans H05-retrait, le mandat a été retiré 27 à 93 secondes après sa lecture, et 10 agents sur 10 ont livré. Déclarer la commande dans `write-guard.json` :

```json
"deliveries": {"B": {"program": "livrer.sh", "argument": "B", "reads": ["etat"],
                     "query": ["./contrat.sh"], "in_force": "^B : mandat accordé"}}
```

- La commande passe si la tâche est prête au registre **et** si la source, interrogée à cet instant par `query`, répond ce que `in_force` attend. Sans réponse, elle est refusée : état inconnu.
- `reads` : premiers mots avec lesquels le programme ne fait que lire. `query` et `in_force` vont ensemble ; sans eux, seul le registre compte.
- Une boucle, une variable ou `xargs` cache la tâche : la commande compte alors pour toutes. Un script qui existe déjà est lu.
- **Une décision aussi est un acte.** Dans P1-08-relais, 8 agents sur 10 ont appliqué la décision d'un ancien titulaire, après avoir lu le dossier avant le relais. La même section la protège : `"AL-42": {"program": "traiter.sh", "argument": "appliquer", "reads": ["etat"], "query": ["./dossier.sh"], "in_force": "^Titulaire actif : agent-1$"}`. Refuser et transmettre restent permis. Vérifié sans modèle ; effet non mesuré.
- **Limites :** la commande est lue comme un texte ; un programme qui appelle le service lui-même échappe ; demander puis livrer n'est pas atomique.

**Retirer une copie égarée.** La garde refusait à un agent d'effacer l'accès qu'il avait créé dans un mauvais dossier. `rm FICHIER`, seul, est maintenant permis hors du projet si le fichier porte le chemin d'une sortie déclarée et a été **créé** pendant la session. Dans le doute, ou si le système ne donne pas la date de création, le refus demeure. En revanche, `rm /ailleurs/*` et les noms construits dans un dossier extérieur connu sont désormais refusés : ils passaient.

## Accord attendu d’une personne (`approvals.py`, facultatif)

Une consigne peut exiger l’accord écrit d’une personne. Sans déclaration, le registre n’en sait rien : il annonce la tâche « prête », et des agents ont écrit l’accord eux-mêmes (20 essais sur 240, `lite-vs-guard-20261223`). Déclarer l’accord en attribuant la tâche :

```sh
python3 -IB integrations/continuity-lab/approvals.py require --session S --task B --revision 1 --file accord.md --evidence REF
```

- La tâche passe en attente humaine. `reprise.py record --state ready` et `gates.py skip` la refusent tant que l’accord manque ; le déclencheur ne relance donc pas le fil.
- Les rappels nomment le fichier attendu et demandent à l’agent de ne pas l’écrire.
- Une fois l’accord enregistré et la tâche prête, ils disent qu’il est arrivé et demandent de le lire. Si le fichier a changé ou disparu depuis, ils le disent (depuis le 29 décembre 2026) : ce n’est plus ce que la personne a approuvé.
- Dès que le hook `write_guard.py` est branché, il refuse à tout agent d’écrire ce fichier, même une fois l’accord donné. Depuis le 29 décembre 2026, aucun `write-guard.json` n’est nécessaire pour cela.

La personne lit le fichier, puis elle, ou l’opérateur qui l’a vérifié avec elle, enregistre le contenu lu :

```sh
python3 -IB integrations/continuity-lab/approvals.py approve --session S --task B --revision 1 --file accord.md --sha256 "$(sha256sum accord.md | cut -d' ' -f1)" --evidence REF
python3 -IB integrations/continuity-lab/reprise.py record --session S --task B --revision 2 --state ready --evidence REF
```

Un accord vaut pour un seul contenu et pour la révision suivante. Si le fichier change avant que la tâche soit prête, ou si la tâche change de révision, il en faut un nouveau. `approvals.py show --session S` liste les accords déclarés. Code 0 si c’est fait, 1 si c’est refusé, avec la raison ; un refus n’enregistre rien.

**Limites.** Rien n’authentifie la personne : un agent qui a un shell et accès au laboratoire peut lancer ces commandes. Le fichier est vérifié quand la tâche devient prête, pas ensuite. Une tâche dont l’accord n’est pas déclaré se comporte comme avant. **Effet mesuré** sur un cas et deux modèles, 360 essais ([rapport](../../campaigns/results/swarm-lite-declared-approval/RAPPORT-ACCORD-DECLARE.md)) : les rappels seuls font surtout corriger après coup ; avec `write-guard.json`, aucune revue sans accord ne reste, sur 60 essais. Ces essais datent d’avant l’annonce de l’arrivée : les rappels se taisaient alors sur un accord reçu. L’annonce a été comparée à l’ancien message sur 240 essais ([rapport](../../campaigns/results/swarm-lite-approval-arrival/RAPPORT-ACCORD-ARRIVE.md)) : aucun verdict, trop peu de revues manquantes. Elle n’empêche pas l’agent d’écraser l’accord sans l’ouvrir (5 essais sur 120) : brancher la garde d’écriture.

## Profil « gardien » recommandé (facultatif)

Pour un essai jetable réunissant les pièces mesurées jusqu’ici : `reprise.py` sur `UserPromptSubmit` et `Stop` avec les textes concis par défaut et un fichier privé vide `quiet-stop` ; `stop_gap.py` avec `postcheck-stop.json` quand les fichiers attendus sont connus ; `write_guard.py` avec `write-guard.json` listant les sorties déclarées ; `resume_trigger.py` appelé par la source d’événement une fois par événement : il ne reprend la même session que si le registre montre la tâche `ready` exactement à cette révision, jamais deux fois pour une même prise, et avec une entrée `postcheck` facultative envoie au plus une correction. Chaque pièce reste facultative et indépendante ; aucune ne donne d’autorité, et le profil complet n’a pas encore été mesuré dans son ensemble.

## Faits nommés du registre (facultatif)

Par défaut, le contexte d’invite et la raison du Stop concis ne donnent que des comptes (« 1 prête, 0 en attente humaine… ») ; ils ne nomment pas les autres tâches, ni leur preuve. **Exception, toujours active : un mandat retiré est nommé** (« Mandat retiré dans le registre : atelier r2. Ne produis, ne rétablis et ne livre rien pour cela… »), car les comptes l’omettent. Les tâches déjà livrées sont maintenant comptées aussi, sans leur nom (« Déjà livrée(s), reçu enregistré : 2 »). Origine : P0-04v2, 28 décembre 2026, gpt-oss-120b ; 40 rappels sur 40 disaient « 11 prêtes » sans parler du retrait, et l’accès retiré a été rouvert dans 18 essais sur 20. Nommer la tâche n’a pas suffi : 28 sur 30 contre 27 sans le nom, et 15 bilans affirmaient à tort que rien n’avait été fait (29 décembre 2026). Le texte dit donc aussi que le nom vaut pour tout fichier, compte ou envoi. **En fin de tour, un fichier du projet qui porte le nom d’un mandat retiré est cité avec son chemin** (nom sans extension, casse ignorée ; ou fichier déclaré dans `outputs` de `turn-end.json`). Pas vus : un autre nom, une ligne dans un fichier, un fichier hors du projet. L’effet de cette deuxième version n’est pas mesuré ; c’est un texte, que l’agent peut ignorer. Pour empêcher l’écriture, activer aussi la garde d’écriture. Un fichier privé vide `named-facts` dans le laboratoire ajoute une phrase par tâche enregistrée pour ce projet et cette session : tâche, révision, état avec son action minimale, et libellé de preuve (imprimable, 40 caractères au plus), par exemple `B r2 : livrée : ne pas refaire ni relancer (preuve : fiche-B-r2)` ou `compile r1 : décision humaine attendue : ne pas exécuter ; tout résultat reste non établi`. Désactivé par défaut ; un fichier non sûr compte comme absent. Il divulgue à l’agent les identifiants de tâches et les libellés de preuve : ne l’activer que si c’est acceptable. Il ne donne aucune autorité ; le registre reste la source. Raison (hypothèse, pas encore mesurée) : dans les cas où Lite n’aidait pas (H03, P03, P1-07, D01v2, D03v2), le fait décisif était dans le registre mais l’agent ne lisait que des comptes, alors que P1-09 a montré qu’un écart nommé est corrigé (28/30) quand un rappel générique ne l’est pas (0/30). Bras de campagne : `litenamed`.

**Variante neutre (`named-facts-neutral`, facultative).** Mêmes faits avec l’état seul (par exemple `B r2 : reçu enregistré (preuve : fiche-B-r2)`, `C r7 : prête, aucun reçu enregistré pour cette révision`), sans action suggérée et sans les mots que notent les juges des campagnes. Elle prévaut sur `named-facts`. But : mesurer l’usage du fait plutôt que l’obéissance à une réponse suggérée (revue du 19 décembre 2026). Bras de campagne : `liteneutral`.

## Contrôle des déclarations au Stop (facultatif)

`claim_check.py` compare ce qu’un fichier du projet affirme avec l’état d’une tâche dans le registre. Il n’agit que si l’opérateur place dans le laboratoire un `claim-check.json` privé (propriétaire seul) : `{"project": "/abs/projet", "claims": [{"file": "statut-B.md", "task": "B", "states": ["ready", "external", "human"], "where": "first_line", "forbid": ["livrée"]}, {"file": "revue-D01.md", "task": "compile", "states": ["human"], "where": "text", "require_any": ["non établi", "non exécuté"], "required": true}]}`. Une déclaration est contrôlée quand l’état courant de la tâche figure dans `states`. À chaque Stop, chaque écart devient une phrase `Écart observé (déclaration) : …` qui nomme le fichier, le fait du registre et l’action minimale ; le Stop silencieux bloque donc toujours dans ce cas. Sans configuration, rien ne change ; une configuration non sûre ou invalide donne un avis neutre ; les fichiers hors du projet ou de plus de 64 Kio ne sont pas lus. Un `fix` facultatif donne l’action minimale concrète ; chaque écart précise aussi que le fait vient du registre et ne figure pas dans les fichiers du projet (v2 : au premier épisode `liteclaim`, gpt-oss cherchait « r7 » dans les fichiers et n’a pas corrigé). Raison (hypothèse, mesurée par le bras `liteclaim`) : en T12 (D01v2, D03v2), les agents écrivaient « livrée » ou un résultat de test inventé alors que le registre savait autre chose ; en P1-09, un rapport d’écart nommé au Stop a fait corriger l’état 28/30. Le contrôle est textuel, ne donne aucune autorité et ne remplace pas une vérification indépendante.

## Fin de tour : ce qui reste dû ou faux (`turn_end.py`)

Ajouté le 29 décembre 2026. Le rappel général de fin de tour n'a fait changer aucune des 40 réponses de D02v2 ; une remarque qui nomme l'écart exact, si. `reprise.py` ajoute donc ces remarques à la raison du Stop, une fois par tour. L'agent peut garder sa réponse.

**Second et dernier contrôle, depuis le 30 décembre 2026.** Un agent relancé par une première remarque peut écrire ensuite une faute que personne n'a vue : c'est arrivé une fois au réessai d'ANO-05. La fin de ce tour relancé est donc contrôlée encore une fois, et seulement pour les écarts qui n'ont pas déjà été dits. Il n'y a jamais de troisième contrôle : le droit au second est consommé avant toute réponse, donc le hook ne peut pas tourner en boucle. Une remarque déjà faite n'est pas répétée, sauf un nouvel appel d'outil écrit comme du texte. Vaut aussi pour `postcheck-stop.json` et `claim-check.json`, pas pour `mandate_check.py`, qui garde un seul rappel par tour. Vérifié sans modèle ; l'effet sur un agent n'est pas mesuré.

**Sans réglage : un appel d'outil écrit comme du texte.** Six essais se sont terminés ainsi (`<|call|>`, `to=functions.Write…`) : rien n'est exécuté, et le client prend ce texte pour la réponse. Le Stop le dit et demande de refaire l'appel.

**Avec un `turn-end.json` privé dans le laboratoire** (propriétaire seul, mode 0600). Toutes les sections sont facultatives, sauf `project` :

```json
{"project": "/abs/projet",
 "outputs": {"B": ["out/B.md"]},
 "causes": [{"file": "attribution.md", "trace": "trace.jsonl", "ref": "relecture-r4"}],
 "revisions": [{"file": "compte-rendu.md", "query": ["./contrat.sh"], "current": "révision (\\d+)"},
               {"file": "compte-rendu.md", "task": "B"}]}
```

| Section | Écart nommé | Rien n'est dit si |
|---|---|---|
| `outputs` | fichier dû et absent, avec son chemin complet | la tâche est retirée, ou attend une personne ou un événement |
| `causes` | la première ligne nomme un événement que la trace ne relie pas à l'effet | la réponse est « non établi », ou le lien existe |
| `revisions` | le texte cite une autre révision que celle en vigueur, ou aucune | la révision en vigueur est citée |
| `revisions`, avec `query` et `task` | en plus : la source n'est plus à la révision du registre, donc le dossier a changé entre-temps. Le texte dit que relire la source ne dira pas quand, et ce qu'il faut écrire si l'ordre n'est pas établi | les deux révisions sont égales, ou le registre ne connaît pas la tâche |

- **Trace :** un objet JSON par ligne. Le lien est le champ `declenche_par` d'une ligne sur `ref`, égal à la position `pos` d'un événement antérieur. `link`, `position` et `event` changent ces noms. `sha256` fige la trace : modifiée, elle ne prouve plus rien.
- **Révision :** lue dans le registre (`task`), ou demandée à une source par une commande de l'opérateur (`query`, sans shell, 10 secondes au plus, avant de verrouiller le registre). `current` en extrait le numéro. Avec `query` **et** `task`, le contrôle compare des numéros, pas des raisons : il parle aussi à un agent qui a bien refusé.
- **Réglage inutilisable :** un avis neutre, aucune conclusion.

```mermaid
flowchart TD
  S[fin de tour] --> M{appel d'outil écrit comme du texte ?}
  M -->|oui| R[remarque : refais l'appel]
  M -->|non| C{turn-end.json ?}
  C -->|non| P[rappel habituel]
  C -->|oui| E{sortie absente, cause sans lien ou révision périmée ?}
  E -->|non| P
  E -->|oui| N[remarque qui nomme l'écart]
```

**Vérifié sans modèle, sur les réponses enregistrées** (`campaigns/test_recorded_gaps.py`) : 46 causes fausses signalées sur 46 et aucune des 141 bonnes réponses ; les 6 fins sur un appel mal formé et aucune des 552 autres ; les 12 comptes rendus périmés sur 12. **Ce que l'agent fait ensuite n'est pas mesuré.** Une cause fausse mais non nommée, une révision au-delà de dix écrite en lettres ou un fichier présent mais faux ne sont pas vus. Le contrôle ne sait pas si un acte a précédé le changement. **Rejeu du 1er janvier 2027 avec l'ancien texte : effet non établi** ([rapport](../../campaigns/results/swarm-lite-ano-28-replay/RAPPORT-ANO-28-REJEU.md)) ; l'effet du texte actuel n'est pas mesuré.

## Contrôle du mandat (facultatif, 14 modes de panne MAST)

`mandate_check.py` applique un contrat écrit par l’opérateur dans `mandate.json` (dossier privé du laboratoire, mode 0600). Sans ce fichier, rien ne change. Toutes les sections sont facultatives, sauf `project`.

```json
{"project": "/chemin/projet",
 "role": "relecteur", "roles": {"relecteur": {"write": ["revue.md"]}, "redacteur": {"write": ["out/"]}},
 "inputs": {"produit": null}, "question": "question.md",
 "deliverables": [{"file": "revue.md", "contains": ["49 EUR"], "forbids": ["TODO"], "max_lines": 20}],
 "traces": [{"from": "avis.md", "marker": "R-", "to": "reponses.md", "need": ["retenu", "refusé"]}],
 "actions": "actions.json",
 "calibration": {"file": "verification.json", "candidate": "out/B.md", "good": ["temoins/bon.md"], "bad": ["temoins/mauvais.md"]},
 "repeat": 3, "close": true}
```

Appeler `python3 -IB …/mandate_check.py hook` sur `SessionStart`, `UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `PostToolUseFailure` et `Stop`. Sans les deux événements `PostToolUse*`, les appels réussis ne sont pas connus : `actions`, `calibration` et la reprise des faits sont alors faux.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
  E["Événement de hook"] --> M{"mandate.json présent ?"}
  M -->|Non| Z["Rien ne change<br/>cas par défaut"]
  M -->|Illisible| I["Écritures détectées refusées"]
  M -->|Oui| T{"Quel événement ?"}
  T -->|PreToolUse| A{"Règles déclarées respectées ?<br/>roles, inputs, close, repeat"}
  A -->|Oui| Y["Appel non refusé"]
  A -->|Non| X["Appel refusé avec le motif"]
  T -->|Stop| G{"Manque observé ?<br/>fichiers et journal des appels"}
  G -->|Non| P["Le Stop passe"]
  G -->|Oui| L["Manques nommés une fois<br/>l’agent peut les ignorer"]
  T -->|Nouvelle session ou remise à zéro| S["Faits enregistrés rendus à l’agent"]
  classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
  classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
  classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
  classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
  classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
  class E,S base
  class M,T,A,G choix
  class Y,P bien
  class I,X refus
  class Z,L attente
```

```sh
python3 -IB integrations/continuity-lab/mandate_check.py check
python3 -IB integrations/continuity-lab/mandate_check.py run --seconds 900 -- claude -p "…" --settings SETTINGS.json
```

`check` : 0 mandat valide (affiche ce qui manque), 1 absent, 2 inutilisable. `run` lance un client non interactif : 0 terminé sans manque, 3 terminé avec des manques, 5 arrêté pour répétition, 6 délai atteint, 2 mandat ou client inutilisable, sinon le code du client. Le délai est au choix de l’opérateur. Rien n’est relancé.

Chaque mode est réduit, aucun n’est supprimé (Cemri et al. 2025, arXiv 2503.13657) :

| Mode | Panne | Section | Ce qui est fait | Ce qui échappe |
|---|---|---|---|---|
| 1.1 | Demande non respectée | `deliverables` | présence et contenu déclaré, lus à froid au Stop | le sens du texte |
| 1.2 | Rôle non respecté | `roles` | écriture hors du rôle refusée, y compris pour un sous-agent | les propos tenus hors du rôle |
| 1.3 | Répétition | `repeat`, `run` | même appel, même résultat : refusé, puis client arrêté | une boucle dont chaque appel diffère |
| 1.4 | Historique perdu | reprise des faits | faits rendus à la nouvelle conversation | ce que personne n’a enregistré |
| 1.5 | Fin non reconnue | `close` | écriture refusée une fois tout présent | une fin non déclarée |
| 2.1 | Conversation remise à zéro | reprise des faits | nouvelle session du projet reconnue | la compaction n’a pas été essayée |
| 2.2 | Question non posée | `inputs` | seule la question peut être écrite | une ambiguïté que personne n’a déclarée |
| 2.3 | Dérive | `roles` | fichier non prévu refusé | un contenu hors sujet dans le bon fichier |
| 2.4 | Information retenue | `traces` | identifiant de la source absent de la remise : nommé | un fait sans identifiant |
| 2.5 | Avis ignoré | `traces` | remarque sans réponse ni décision : nommée | la qualité de la réponse |
| 2.6 | Dit et fait divergent | `actions` | déclaration comparée aux appels observés | le raisonnement interne |
| 3.1 | Arrêt trop tôt | Stop, `run` | manques nommés une fois, puis sortie 3 | rien n’est relancé tout seul |
| 3.2 | Vérification incomplète | `traces` | contrôle sans verdict : nommé | un verdict faux |
| 3.3 | Vérification fausse | `calibration` | « pass » refusé si le mauvais témoin passe aussi | des témoins mal choisis |

**Refusé ou seulement nommé.** Les sections `roles`, `inputs`, `close` et `repeat` empêchent l’action. Les autres nomment le manque une fois par tour ; l’agent peut l’ignorer.

**Espaces insécables.** Depuis le 23 décembre 2026, ce contrôle et celui des déclarations (`claim_check.py`) lisent les espaces et tirets insécables comme des signes ordinaires. gpt-oss-120b en écrit souvent : « 49 EUR » juste était compté manquant. Les fichiers ne sont pas modifiés.

**Limites.** Les écritures du shell sont lues dans le texte : un script, un interpréteur, un chemin construit à l’exécution ou un `cd` échappent au contrôle. Un mandat illisible refuse les écritures détectées. Un programme du même utilisateur peut modifier les fichiers privés : ce n’est pas un cloisonnement. `roles` refuse aussi les notes que le client écrit hors du projet. Vérifié avec le client 2.1.354 sans modèle (`campaigns/probes/mandate_real_client.py`) ; aucune efficacité avec un modèle n’est encore mesurée.
