"""Restitution : affichage des niveaux, des scores et du graphique.

Responsable : Sanaa
C'est le seul endroit du projet où l'on arrondit (voir conventions.md).
"""
# Imports à ajouter au moment de l'implémentation :
# import matplotlib.pyplot as plt
# from scoring.scoring import NOMS_NIVEAUX


def afficher_notations(notations):
    """Affiche le niveau et la confiance de chaque réponse.

    Paramètre :
        notations : list[dict] avec les clés "id", "domaine", "reponse",
                    "niveau" et "confiance" (format dans conventions.md).

    Exemple : [Accès] niveau 3 (65 %) <- Une procédure écrite...
    Si niveau est None : [Accès] sans réponse (exclue du calcul)
    """
    raise NotImplementedError("À implémenter : afficher_notations")


def afficher_scores(resultat):
    """Affiche les scores par domaine, les domaines exclus et le score global.

    Paramètre :
        resultat : dict renvoyé par scoring.scoring.calculer_scores.

    Scores à 2 décimales. Afficher le poids effectif, et signaler les domaines
    exclus en précisant que les poids ont été renormalisés.
    Exemple : Score global : 2,35 / 5 -> niveau 2 « Répétable »
    """
    raise NotImplementedError("À implémenter : afficher_scores")


def tracer_graphique(resultat, chemin_sortie):
    """Enregistre un graphique des scores par domaine (axe fixe de 0 à 5).

    Paramètres :
        resultat      : dict renvoyé par scoring.scoring.calculer_scores.
        chemin_sortie : chemin de l'image PNG à créer.

    Un domaine exclu est noté « non évalué », jamais dessiné comme un score 0.
    """
    raise NotImplementedError("À implémenter : tracer_graphique")
