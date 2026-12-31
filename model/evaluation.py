"""Évaluation du modèle d'IA par validation croisée (5 plis).

Responsable : Rime
Résultats du prototype, comme repère (60 exemples) :
exactitude 62 %, MAE 0,68 niveau, prédictions à ±1 niveau 80 %.

Lancer depuis le dossier maturity_scoring :
    python -m model.evaluation
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.metrics import accuracy_score, mean_absolute_error
from sklearn.model_selection import StratifiedKFold, cross_val_predict

# Permet aussi de lancer directement ce fichier
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from model.model import charger_donnees_entrainement, creer_modele  # noqa: E402

NB_PLIS = 5
GRAINE = 42  # même découpage à chaque exécution


def predire_validation_croisee(reponses, niveaux):
    """Prédit chaque réponse avec un modèle qui ne l'a pas vue à l'entraînement.

    Il faut au moins NB_PLIS exemples par niveau dans le dataset.

    Retour : liste des niveaux prédits, dans l'ordre de l'entrée.
    """
    reponses = list(reponses)
    niveaux = [int(n) for n in niveaux]
    if len(reponses) != len(niveaux):
        raise ValueError("Les réponses et les niveaux doivent avoir la même longueur")
    trop_petits = {n: c for n, c in Counter(niveaux).items() if c < NB_PLIS}
    if trop_petits:
        raise ValueError(
            f"Il faut au moins {NB_PLIS} exemples par niveau ; "
            f"niveaux insuffisants (niveau: effectif) : {trop_petits}"
        )
    plis = StratifiedKFold(n_splits=NB_PLIS, shuffle=True, random_state=GRAINE)
    predits = cross_val_predict(creer_modele(), reponses, niveaux, cv=plis)
    return [int(n) for n in predits]


def calculer_metriques(niveaux_reels, niveaux_predits):
    """Compare les niveaux réels et prédits.

    Retour : dict
        "accuracy" : part des niveaux exacts (0 à 1)
        "mae"      : erreur absolue moyenne, en niveaux
        "plus_ou_moins_1" : part des prédictions à 1 niveau d'écart au plus (0 à 1)
    """
    reels = np.asarray(niveaux_reels, dtype=int)
    predits = np.asarray(niveaux_predits, dtype=int)
    if reels.shape != predits.shape or reels.size == 0:
        raise ValueError("Il faut autant de niveaux réels que prédits, et au moins un")
    return {
        "accuracy": float(accuracy_score(reels, predits)),
        "mae": float(mean_absolute_error(reels, predits)),
        "plus_ou_moins_1": float(np.mean(np.abs(reels - predits) <= 1)),
    }


def evaluer_modele(reponses, niveaux):
    """Enchaîne la validation croisée et le calcul des métriques.

    Retour : le dict de calculer_metriques.
    """
    predits = predire_validation_croisee(reponses, niveaux)
    return calculer_metriques(niveaux, predits)


def afficher_metriques(metriques, nb_exemples):
    """Affiche les métriques en pourcentages sans décimale (conventions.md)."""
    print(f"=== Évaluation du modèle IA (validation croisée, {NB_PLIS} plis) ===")
    print(f"Exemples : {nb_exemples}")
    print(f"Exactitude (niveau exact)   : {metriques['accuracy'] * 100:.0f} %")
    print(f"Erreur moyenne absolue      : {metriques['mae']:.2f} niveau".replace(".", ","))
    print(f"Prédictions à ±1 niveau     : {metriques['plus_ou_moins_1'] * 100:.0f} %")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    reponses, niveaux, source = charger_donnees_entrainement()
    print(f"Données : {source}")
    afficher_metriques(evaluer_modele(reponses, niveaux), len(reponses))
