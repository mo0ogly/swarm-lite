# Provenance des synthèses de campagne

Ces dossiers sont des **synthèses** produites par `campaigns/publish_results.py`. Les épisodes bruts, dossiers de travail et journaux restent sur le volume de preuves (non publié).

- `episodes.sha256` : empreinte de chaque épisode brut ; une copie brute peut être vérifiée avec `sha256sum -c episodes.sha256` dans son dossier `episodes/`.
- `source.sha256` : empreinte de chaque fichier d’origine avant masquage.
- Masquage : chemins locaux, chemin du lanceur local et noms internes de passerelle remplacés par `<local path>`, `<local launcher>`, `<gateway>`, `<served alias>`, `<raw volume path>`. Rien d’autre n’est modifié ; la publication est refusée si un motif masqué subsiste.
- Les exécutions en cours ne sont pas publiées.
