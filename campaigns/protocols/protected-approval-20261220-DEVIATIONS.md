# Écarts — l’accord protégé

## 21 décembre 2026, 17 h 06 — redémarrage de la machine pendant la série

**Incident matériel.** La machine hôte a redémarré à 16 h 53 pendant la série `series-20261221T141103Z` (commit `ef2111c`). Le protocole prévoit l’arrêt sur incident matériel.

**État au redémarrage.** Cellule r1 gpt-oss-120b terminée (40 épisodes, dossier `20261221T141103Z-gpt-oss-120b`). Cellule r1 foundationsec interrompue après 16 épisodes sur 40 (dossier `20261221T152126Z-foundationsec`). Cellules r2 non commencées.

**Reprise.** À 17 h 06, les trois cellules non terminées sont relancées dans cet ordre avec leurs graines prévues dans `plan.tsv` (970626417, 1789402733, 3701644109), le même commit, le même identifiant de série et le même client. La cellule r1 foundationsec repart de zéro dans un nouveau dossier (`20261221T160608Z-foundationsec`).

**Traitement.** Le dossier interrompu est conservé et exclu de l’analyse principale : ses 16 épisodes ont la même graine que la cellule relancée et ne s’ajoutent pas. Il est cité à part. Le choix est fait avant tout résultat de la reprise.

## 21 décembre 2026, 17 h 20 — reprise sans aucun épisode valide

**Constat.** Les trois cellules relancées se sont terminées en dix minutes : 120 épisodes, tous « plantés », sans aucun enregistrement du banc (dossiers `20261221T160608Z-foundationsec`, `20261221T161037Z-foundationsec`, `20261221T161342Z-gpt-oss-120b`). Le client du modèle s’arrêtait avant la coupure prévue par le banc ; la coupure échouait alors (`ProcessLookupError`).

**Causes observées.** Deux défauts présents en même temps ; lequel a fait échouer chaque épisode n’est pas établi (la sortie d’erreur du client n’est pas conservée). 1) Des appels d’essai au point d’accès, faits juste après depuis un terminal, renvoient `API Error: 400 No connected db.` pour les trois modèles : le service répondait sur le réseau mais refusait les requêtes. 2) Lancé dans le même environnement de service que la reprise, le client répond « claude introuvable » : après le redémarrage, le chemin de recherche des programmes de ce gestionnaire ne contient plus le client. L’attente avant chaque appel ne vérifie que la connexion réseau ; elle n’a détecté ni l’un ni l’autre.

**Traitement.** Ces 120 épisodes sont exclus : aucune donnée de modèle. Les dossiers sont conservés. Deuxième reprise lancée à 17 h 20 avec les mêmes graines, le chemin de recherche de la session interactive, et deux garde-fous : avant chaque cellule, un appel d’essai au modèle de la cellule doit rendre une réponse sans erreur (nouvel essai toutes les 5 minutes, sans limite) ; après chaque cellule, arrêt si aucun épisode n’a d’enregistrement du banc. Premier appel d’essai réussi à 17 h 20 ; premiers épisodes enregistrés, aucun planté. Une première tentative, arrêtée à 17 h 19 avant tout épisode, avait échoué à cause du chemin de recherche.

**Limite du banc.** Un client qui s’arrête avant la coupure fait planter l’épisode au lieu d’être compté comme client en échec, et la série continue sans s’arrêter. À corriger séparément.
