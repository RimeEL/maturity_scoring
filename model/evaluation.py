"""Évaluation du modèle d'IA par validation croisée (5 plis).

Responsable : Rime
Résultats du prototype, comme repère (60 exemples) :
exactitude 62 %, MAE 0,68 niveau, prédictions à ±1 niveau 80 %.
"""
# Imports à ajouter au moment de l'implémentation :
# from sklearn.model_selection import StratifiedKFold, cross_val_predict
# from sklearn.metrics import accuracy_score, mean_absolute_error
# from model.model import creer_modele

NB_PLIS = 5
GRAINE = 42  # même découpage à chaque exécution


def predire_validation_croisee(reponses, niveaux):
    """Prédit chaque réponse avec un modèle qui ne l'a pas vue à l'entraînement.

    Utiliser StratifiedKFold(n_splits=NB_PLIS, shuffle=True, random_state=GRAINE).
    Il faut au moins NB_PLIS exemples par niveau dans le dataset.

    Retour : liste des niveaux prédits, dans l'ordre de l'entrée.
    """
    raise NotImplementedError("À implémenter : predire_validation_croisee")


def calculer_metriques(niveaux_reels, niveaux_predits):
    """Compare les niveaux réels et prédits.

    Retour : dict
        "accuracy" : part des niveaux exacts (0 à 1)
        "mae"      : erreur absolue moyenne, en niveaux
        "plus_ou_moins_1" : part des prédictions à 1 niveau d'écart au plus (0 à 1)
    """
    raise NotImplementedError("À implémenter : calculer_metriques")


def evaluer_modele(reponses, niveaux):
    """Enchaîne la validation croisée et le calcul des métriques.

    Retour : le dict de calculer_metriques.
    """
    raise NotImplementedError("À implémenter : evaluer_modele")
