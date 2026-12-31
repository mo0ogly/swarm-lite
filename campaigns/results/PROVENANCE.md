# Provenance des synthèses de campagne

Ces dossiers sont des **synthèses** produites par `campaigns/publish_results.py`, avec les **enregistrements d’épisodes masqués** (décision de l’opérateur, 19 décembre 2026). Les originaux non masqués, les transcriptions du client, les dossiers de travail et les journaux restent sur le volume de preuves (non publié).

- `episodes/*.json` : ce que le banc a enregistré et que les juges lisent. Les analyses se refont sur ce dossier, sans modèle : voir `campaigns/USAGE.fr.md`, « Refaire les analyses depuis les données publiées ».
- `episodes.sha256` : empreinte de chaque épisode **avant** masquage. Elle ne correspond donc pas aux fichiers publiés ; elle sert à vérifier une copie brute. Un « : » dans un nom de fichier d’essai devient « - » (interdit sous Windows) ; `episodes.sha256` garde le nom d’origine.
- `source.sha256` : empreinte de chaque fichier d’origine avant masquage.
- Masquage : chemins locaux, chemin du lanceur local et noms internes de passerelle remplacés par `<local path>`, `<local launcher>`, `<gateway>`, `<served alias>`, `<raw volume path>` ; dans les épisodes, aussi `<encoded local path>` et `<local name>`. Rien d’autre n’est modifié ; la publication est refusée si un motif masqué subsiste.
- Les exécutions en cours ne sont pas publiées.
