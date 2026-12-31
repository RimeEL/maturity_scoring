# Évaluation de la maturité & scoring

Ce module lit des réponses d'audit, prédit leur niveau de maturité (0 à 5) avec un modèle d'IA, puis calcule un score par domaine et un score global pondéré.

`dataset -> modèle -> moteur de scoring -> restitution`

## Qui fait quoi

| Membre | Partie | Fichiers | État |
|---|---|---|---|
| Hiba | Dataset | `data/dataset.csv` | 3 lignes d'exemple, à compléter |
| Rime | Modèle IA | `model/model.py`, `model/evaluation.py` | À implémenter |
| Aya | Scoring | `scoring/scoring.py`, `scoring/test_scoring.py` | Complet, à relire |
| Sanaa | Restitution | `reporting/reporting.py` | À implémenter |
| Toute l'équipe | Intégration | `integration/main.py` | À implémenter en dernier |

Lisez [conventions.md](conventions.md) avant de coder : il fixe les formats échangés entre les parties.

## Travailler en parallèle

- Chaque membre modifie seulement ses fichiers et garde les signatures des fonctions.
- Hiba peut partir des 60 réponses annotées du prototype `scoring_ia.py`, en ajoutant `id` et `domaine`.
- Rime peut commencer avec ces mêmes 60 réponses, sans attendre le dataset final.
- Sanaa peut commencer tout de suite avec un vrai résultat du moteur :

```python
from scoring.scoring import calculer_scores
resultat = calculer_scores({"Accès": [5, 4, 3], "Sauvegardes": [2, 2], "Sensibilisation": [0, 1]})
```

## Installation et lancement

Depuis le dossier `maturity_scoring` :

```
python -m pip install scikit-learn numpy matplotlib
python -m unittest scoring.test_scoring -v
python -m integration.main
```

Les tests du moteur n'ont besoin d'aucune bibliothèque. La dernière commande renvoie `NotImplementedError` tant que le pipeline n'est pas implémenté.

Les fichiers `__init__.py` sont vides. Ils permettent à Python d'importer les dossiers, ne les supprimez pas.
