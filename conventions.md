# Conventions du projet

Ce document fixe ce que les quatre parties du projet partagent. Toute modification se décide à quatre, car elle touche le code des autres.

## 1. Échelle de maturité

| Niveau | Nom | Signification |
|---|---|---|
| 0 | Inexistant | Rien n'est en place |
| 1 | Initial | Actions ponctuelles, au cas par cas |
| 2 | Répétable | Pratique régulière, mais non documentée |
| 3 | Défini | Procédure écrite, validée et appliquée |
| 4 | Maîtrisé | Processus mesuré par des indicateurs |
| 5 | Optimisé | Amélioration continue |

Le niveau d'une réponse est toujours un entier de 0 à 5. Un score est un nombre décimal de 0 à 5.

## 2. Domaines et poids

| Domaine (orthographe exacte) | Poids |
|---|---|
| `Accès` | 40 % |
| `Sauvegardes` | 30 % |
| `Sensibilisation` | 30 % |

Les noms s'écrivent avec leurs accents et leur majuscule. Dans le code, les poids sont des fractions (`0.40`) et sont définis une seule fois, dans `scoring/scoring.py`.

## 3. Formats d'échange

### Dataset : `data/dataset.csv`

Encodage UTF-8, séparateur virgule, en-tête `id,domaine,reponse,niveau`.

| Colonne | Type | Règle |
|---|---|---|
| `id` | entier | unique |
| `domaine` | texte | un des trois domaines ci-dessus |
| `reponse` | texte | entre guillemets si elle contient une virgule |
| `niveau` | entier | de 0 à 5 |

Il faut au moins 5 exemples par niveau pour la validation croisée à 5 plis. Le prototype en utilise 10 par niveau.

### Notations : sortie du modèle, après ajout de l'id, du domaine et de la réponse

```json
[
  {"id": 1, "domaine": "Accès", "reponse": "Une procédure écrite...", "niveau": 3, "confiance": 0.65},
  {"id": 2, "domaine": "Accès", "reponse": "", "niveau": null, "confiance": null}
]
```

### Entrée du moteur

```json
{"Accès": [4, null], "Sauvegardes": [2], "Sensibilisation": []}
```

### Résultat : sortie du moteur

Voici le résultat pour l'entrée ci-dessus :

```json
{
  "domaines": {
    "Accès": {
      "score": 4.0,
      "niveau": 4,
      "nom_niveau": "Maîtrisé",
      "poids_initial": 0.4,
      "poids_effectif": 0.5714285714285715
    },
    "Sauvegardes": {
      "score": 2.0,
      "niveau": 2,
      "nom_niveau": "Répétable",
      "poids_initial": 0.3,
      "poids_effectif": 0.4285714285714286
    }
  },
  "domaines_exclus": [
    "Sensibilisation"
  ],
  "score_global": 3.1428571428571432,
  "niveau_global": 3,
  "nom_niveau_global": "Défini"
}
```

En Python, `null` correspond à `None`.

## 4. Règles de calcul

1. **Score d'un domaine** : moyenne de ses niveaux valides.
2. **Exclusion** : un domaine sans aucune réponse valide est exclu.
3. **Renormalisation** : poids effectif = poids initial / somme des poids des domaines retenus.
4. **Vérification** : la somme des poids doit faire 100 % avant et après la renormalisation, sinon le calcul s'arrête avec une erreur.
5. **Score global** : somme des (poids effectif × score du domaine).
6. **Niveau** : `int(score)`, donc toujours vers le bas. Un score de 2,99 donne le niveau 2. Une tolérance de 10⁻⁹ corrige seulement l'imprécision des nombres décimaux (2,9999999999999996 vaut 3).
7. **Arrondi** : aucun arrondi pendant le calcul.

Exemple avec Sensibilisation exclue, Accès à 4 et Sauvegardes à 2 :

| Domaine | Poids initial | Poids effectif | Score |
|---|---|---|---|
| Accès | 40 % | 40 / 70 = 57,14 % | 4 |
| Sauvegardes | 30 % | 30 / 70 = 42,86 % | 2 |
| Total | 70 % | 100 % | 3,14, niveau 3 « Défini » |

## 5. Données manquantes

| Cas | Traitement |
|---|---|
| Réponse vide (`None`, `""`, espaces) | Le modèle renvoie le niveau `None`, et le moteur l'exclut |
| Domaine sans réponse valide, ou absent | Exclu, poids renormalisés, signalé à l'affichage |
| Aucun domaine valide | Erreur `ValueError`, pas de score |
| Niveau hors échelle ou non entier | Erreur `ValueError`, donnée à corriger |
| Domaine inconnu ou mal orthographié | Erreur `ValueError` |

Une réponse vide n'est jamais classée niveau 0. Le niveau 0 signifie que l'organisme a répondu et que rien n'est en place.

## 6. Affichage

- Scores : 2 décimales, sur 5 (`2,35 / 5`).
- Poids : 2 décimales s'ils ont été renormalisés (`57,14 %`), sinon sans décimale (`40 %`).
- Confiance du modèle : pourcentage sans décimale (`65 %`).
- Niveau : numéro et nom (`niveau 2 « Répétable »`).
- Un domaine exclu s'affiche « non évalué », jamais avec un score de 0.
- Graphique : axe fixe de 0 à 5.
