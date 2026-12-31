"""Modèle d'IA : prédit un niveau de maturité (0-5) à partir d'une réponse d'audit.

Responsable : Rime
Technique   : TF-IDF + régression logistique (scikit-learn).
Référence   : le prototype scoring_ia.py (mêmes paramètres).
"""
import sys
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

RACINE = Path(__file__).resolve().parents[1]
CHEMIN_DATASET = RACINE / "data" / "dataset.csv"
# Exemples du prototype (réponse, niveau), en attendant le dataset complet
CHEMIN_EXEMPLES_PROTOTYPE = Path(__file__).resolve().parent / "exemples_prototype.csv"

COLONNES_DATASET = ["id", "domaine", "reponse", "niveau"]
NIVEAU_MIN = 0
NIVEAU_MAX = 5


def est_reponse_vide(reponse):
    """Indique si une réponse est manquante : None, NaN, texte vide ou espaces."""
    if reponse is None:
        return True
    if isinstance(reponse, float) and pd.isna(reponse):
        return True
    return not str(reponse).strip()


def charger_dataset(chemin=CHEMIN_DATASET):
    """Lit le dataset annoté (CSV UTF-8, en-tête id,domaine,reponse,niveau).

    Les lignes sans réponse ou sans niveau sont ignorées : elles ne peuvent
    pas servir à l'entraînement. Un niveau hors de l'échelle 0-5 ou non
    entier lève ValueError (donnée à corriger).

    Retour : DataFrame pandas avec les colonnes id, domaine, reponse, niveau (int).
    """
    df = pd.read_csv(chemin, encoding="utf-8")
    manquantes = [c for c in COLONNES_DATASET if c not in df.columns]
    if manquantes:
        raise ValueError(f"Colonnes manquantes dans {chemin} : {manquantes}")

    df = df[~df["reponse"].apply(est_reponse_vide)]
    df = df.dropna(subset=["niveau"])

    niveaux = pd.to_numeric(df["niveau"], errors="coerce")
    incorrects = df[niveaux.isna() | (niveaux % 1 != 0)
                    | (niveaux < NIVEAU_MIN) | (niveaux > NIVEAU_MAX)]
    if not incorrects.empty:
        raise ValueError(
            f"Niveaux incorrects (entier de 0 à 5 attendu) pour les id : "
            f"{incorrects['id'].tolist()}"
        )
    df = df.assign(niveau=niveaux.astype(int), reponse=df["reponse"].astype(str))
    return df.reset_index(drop=True)


def creer_modele():
    """Construit le pipeline scikit-learn, sans l'entraîner.

    Retour : un pipeline non entraîné (utilisé aussi par model/evaluation.py).
    """
    return make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True),
        LogisticRegression(max_iter=2000, C=10),
    )


def entrainer_modele(reponses, niveaux):
    """Entraîne le modèle sur les réponses annotées.

    Paramètres :
        reponses : list[str], textes des réponses d'audit.
        niveaux  : list[int], niveau 0-5 de chaque réponse (même ordre).

    Retour : le modèle entraîné.
    """
    reponses = list(reponses)
    niveaux = [int(n) for n in niveaux]
    if len(reponses) != len(niveaux):
        raise ValueError(
            f"{len(reponses)} réponses pour {len(niveaux)} niveaux : "
            "les deux listes doivent avoir la même longueur"
        )
    if len(set(niveaux)) < 2:
        raise ValueError("Il faut au moins deux niveaux différents pour entraîner le modèle")
    return creer_modele().fit(reponses, niveaux)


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
    resultats = []
    for reponse in reponses:
        if est_reponse_vide(reponse):
            resultats.append({"niveau": None, "confiance": None})
            continue
        probas = modele.predict_proba([str(reponse)])[0]
        indice = int(probas.argmax())
        resultats.append({
            "niveau": int(modele.classes_[indice]),
            "confiance": float(probas[indice]),
        })
    return resultats


def noter_audit(modele, audit):
    """Note les réponses d'un organisme au format « Notations » de conventions.md.

    Paramètre :
        audit : list[dict] avec les clés "id", "domaine", "reponse".

    Retour : list[dict] avec les clés id, domaine, reponse, niveau, confiance.
    """
    predictions = predire(modele, [ligne.get("reponse") for ligne in audit])
    return [
        {
            "id": ligne["id"],
            "domaine": ligne["domaine"],
            "reponse": "" if est_reponse_vide(ligne.get("reponse")) else ligne["reponse"],
            "niveau": prediction["niveau"],
            "confiance": prediction["confiance"],
        }
        for ligne, prediction in zip(audit, predictions)
    ]


def charger_donnees_entrainement():
    """Charge le dataset, ou les exemples du prototype s'il est trop petit.

    Le dataset doit contenir au moins 5 exemples par niveau (validation
    croisée à 5 plis). Sinon, on se rabat sur les 60 exemples du prototype.

    Retour : (reponses, niveaux, source)
    """
    df = charger_dataset()
    effectifs = df["niveau"].value_counts()
    complet = (len(effectifs) == NIVEAU_MAX - NIVEAU_MIN + 1) and effectifs.min() >= 5
    if not complet:
        df = pd.read_csv(CHEMIN_EXEMPLES_PROTOTYPE, encoding="utf-8")
        return df["reponse"].tolist(), df["niveau"].astype(int).tolist(), "exemples du prototype"
    return df["reponse"].tolist(), df["niveau"].tolist(), "data/dataset.csv"


if __name__ == "__main__":
    import json

    # Accents corrects aussi dans le terminal Windows
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    reponses, niveaux, source = charger_donnees_entrainement()
    print(f"Entraînement sur {len(reponses)} exemples ({source})")
    modele = entrainer_modele(reponses, niveaux)

    audit_exemple = [
        {"id": 1, "domaine": "Accès",
         "reponse": "Une procédure écrite de gestion des comptes est validée et appliquée par toutes les équipes."},
        {"id": 2, "domaine": "Sauvegardes",
         "reponse": "Les copies sont réalisées régulièrement par habitude, mais rien n'est formalisé."},
        {"id": 3, "domaine": "Sensibilisation",
         "reponse": "Un rappel sur le phishing a été envoyé une fois, de façon ponctuelle."},
        {"id": 4, "domaine": "Accès", "reponse": "   "},
    ]
    notations = noter_audit(modele, audit_exemple)
    print(json.dumps(notations, ensure_ascii=False, indent=2))
