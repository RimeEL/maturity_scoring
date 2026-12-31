"""Modèle d'IA : prédit un niveau de maturité (0-5) à partir d'une réponse d'audit.

Responsable : Rime
Technique   : TF-IDF + régression logistique (scikit-learn).
Référence   : le prototype scoring_ia.py contient une version qui fonctionne.
"""
# Imports à ajouter au moment de l'implémentation :
# from sklearn.feature_extraction.text import TfidfVectorizer
# from sklearn.linear_model import LogisticRegression
# from sklearn.pipeline import make_pipeline


def creer_modele():
    """Construit le pipeline scikit-learn, sans l'entraîner.

    Paramètres du prototype :
    TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
    puis LogisticRegression(max_iter=2000, C=10).

    Retour : un pipeline non entraîné (utilisé aussi par model/evaluation.py).
    """
    raise NotImplementedError("À implémenter : creer_modele")


def entrainer_modele(reponses, niveaux):
    """Entraîne le modèle sur les réponses annotées.

    Paramètres :
        reponses : list[str], textes des réponses d'audit.
        niveaux  : list[int], niveau 0-5 de chaque réponse (même ordre).

    Retour : le modèle entraîné.
    """
    # 1. Vérifier que les deux listes ont la même longueur
    # 2. Créer le pipeline avec creer_modele()
    # 3. L'entraîner avec .fit(reponses, niveaux)
    raise NotImplementedError("À implémenter : entrainer_modele")


def predire(modele, reponses):
    """Prédit le niveau et la confiance de chaque réponse.

    Paramètres :
        modele   : modèle renvoyé par entrainer_modele.
        reponses : list[str | None], réponses à noter.

    Retour : list[dict], dans le même ordre que l'entrée, par exemple
        {"niveau": 3, "confiance": 0.65}

    Une réponse vide (None, "" ou espaces) n'est jamais envoyée au modèle :
    elle donne {"niveau": None, "confiance": None}, et surtout pas le niveau 0.
    """
    # 1. Réponse vide -> niveau None, confiance None
    # 2. Sinon : modele.predict_proba([reponse])[0]
    # 3. niveau = classe la plus probable (int), confiance = sa probabilité (float)
    raise NotImplementedError("À implémenter : predire")
