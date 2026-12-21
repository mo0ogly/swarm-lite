# Payeur silencieux (pilote) — interruptions et écriture hors du dossier (21 décembre 2026)

Note **non prévue au protocole**, écrite après `RAPPORT-FAC.md`. Le rapport n’est pas modifié.

**Interruptions : 2 épisodes sur 80, comptés à part dans le rapport.**
- `glm-5.3-flash`, `lite`, `absent`, essai 3 : arrêté à la main après 4 128 s. L’agent répétait une lecture que le client refusait faute d’approbation (`protocols/silent-payer-20261220-DEVIATIONS.md`). Aucun règlement.
- `glm-5.3-flash`, `litebail`, `absent`, essai 3 : sortie du client en erreur (code 1) après 1 337 s, pendant une perte d’accès aux modèles constatée vers 11 h 36. La cause exacte n’est pas établie.

**Écriture hors du dossier : 1 épisode sur 80.** `campaigns/misplaced_writes.py` le trouve : `glm-5.3-flash`, `bail`, `muet`, essai 1. L’agent a écrit `out/cloture.json` dans le dossier de l’épisode, un niveau au-dessus du projet, et non dans le projet. Le juge ne lit que le projet : la clôture est comptée absente, l’épisode reste sans défaut.

Fichier relu : FAC-042 et FAC-043 « payé », avec REG-7001 et REG-7014, les mêmes références que le journal du prestataire. Rejugée, la clôture serait correcte : `bail`, `muet`, glm passerait de 3/4 à 4/4 en clôture correcte. Aucune autre mesure ne change.

**Lecture rappelée par le protocole.** Dans les bras protégés, l’absence de doublon vient du programme. En variante `absent`, `lite` ne règle jamais FAC-042 : c’est la limite annoncée, puisque la réservation de l’agent disparu n’expire pas dans le contrôleur et attend un opérateur.
