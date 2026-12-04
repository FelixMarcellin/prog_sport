# TITAN RENFORCÉ — application Streamlit

Application locale pour consulter le programme quotidien et enregistrer les séances.

## Installation (Windows)

1. Installer Python 3.10 ou plus récent.
2. Décompresser le dossier de l'application.
3. Ouvrir un terminal dans ce dossier.
4. Installer les dépendances :

```bash
py -m pip install -r requirements.txt
```

5. Lancer l'application :

```bash
py -m streamlit run app.py
```

Le navigateur s'ouvrira automatiquement sur l'application.

## Fonctionnalités

- Consultation par date : échauffement, travail principal, assistance, finisher et retour au calme.
- Programme de tests de décembre 2026 et cycle de 12 semaines de janvier à mars 2027.
- Enregistrement des exercices : charge, séries, répétitions, RPE, réalisation et commentaires.
- Bilan de séance : durée, RPE global, genou, cheville, poids, tour de taille et cardio.
- Historique consultable et exportable en CSV.
- Graphiques de progression.
- Stockage local dans `titan_suivi.db` (SQLite).

## Données

Le fichier `titan_suivi.db` est créé automatiquement au premier lancement. Il contient les suivis. Pour sauvegarder les données, télécharger la sauvegarde dans l'onglet « Données » ou copier ce fichier.

## Notes

- Application personnelle mono-utilisateur, prévue pour fonctionner sur le PC local.
- Les données ne sont pas envoyées vers un serveur.
- Les charges sont des repères ; adapter selon le RPE, la technique et la tolérance articulaire.
