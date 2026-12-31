"""Pipeline complet : dataset -> modèle -> moteur -> restitution.

Responsables : toute l'équipe
Lancer depuis le dossier maturity_scoring :
    python -m integration.main
"""
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
# Permet aussi de lancer directement ce fichier
sys.path.insert(0, str(RACINE))

# Imports à ajouter au moment de l'implémentation :
# from model.model import entrainer_modele, predire
# from model.evaluation import evaluer_modele
# from scoring.scoring import calculer_scores
# from reporting.reporting import afficher_notations, afficher_scores, tracer_graphique

CHEMIN_DATASET = RACINE / "data" / "dataset.csv"


def charger_dataset(chemin):
    """Lit le CSV annoté (UTF-8) et convertit la colonne niveau en int.

    Retour : list[dict] avec les clés "id", "domaine", "reponse", "niveau".
    Les lignes sans réponse ou sans niveau ne servent pas à l'entraînement.
    """
    raise NotImplementedError("À implémenter : charger_dataset")


def regrouper_par_domaine(notations):
    """Transforme les notations en entrée du moteur.

    Retour : dict, ex. {"Accès": [5, 4, None], "Sauvegardes": [2, 2]}
    """
    raise NotImplementedError("À implémenter : regrouper_par_domaine")


def executer_pipeline(audit):
    """Exécute toute la chaîne sur les réponses d'un organisme.

    Paramètre :
        audit : list[dict] avec les clés "id", "domaine", "reponse" (sans niveau).

    Retour : le dict « résultat » du moteur.
    """
    # 1. Dataset      : charger_dataset(CHEMIN_DATASET)
    # 2. Modèle       : evaluer_modele(...), entrainer_modele(...), predire(...)
    # 3. Moteur       : calculer_scores(regrouper_par_domaine(notations))
    # 4. Restitution  : afficher_notations, afficher_scores, tracer_graphique
    raise NotImplementedError("À implémenter : executer_pipeline")


def main():
    """Point d'entrée : prépare l'audit d'exemple et lance le pipeline."""
    raise NotImplementedError("À implémenter : main")


if __name__ == "__main__":
    main()
