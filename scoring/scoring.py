"""Moteur de scoring : des niveaux par domaine au score global pondéré.

Responsable : Aya
Règles (voir conventions.md) :
- score d'un domaine = moyenne de ses niveaux valides ;
- une réponse vide est exclue, elle ne vaut jamais 0 ;
- un domaine sans réponse valide est exclu et les poids restants sont
  renormalisés pour refaire 100 % ;
- aucun arrondi ici : on arrondit uniquement à l'affichage.
"""
import math
from numbers import Real

NIVEAU_MIN = 0
NIVEAU_MAX = 5
NOMS_NIVEAUX = ["Inexistant", "Initial", "Répétable", "Défini", "Maîtrisé", "Optimisé"]
POIDS = {"Accès": 0.40, "Sauvegardes": 0.30, "Sensibilisation": 0.30}

# Tolérance pour les imprécisions des nombres décimaux (ce n'est pas un arrondi)
TOLERANCE = 1e-9


def est_vide(niveau):
    """Indique si un niveau est manquant : None, texte vide ou NaN."""
    if niveau is None:
        return True
    if isinstance(niveau, str):
        return not niveau.strip()
    return isinstance(niveau, Real) and math.isnan(niveau)


def filtrer_niveaux(niveaux):
    """Retire les niveaux vides et vérifie que les autres sont des entiers de 0 à 5.

    Une valeur vide est exclue. Une valeur présente mais incorrecte (7, 2.5, "3")
    lève ValueError : c'est une erreur de données à corriger, pas une absence.
    """
    valides = []
    for n in niveaux:
        if est_vide(n):
            continue
        if (isinstance(n, bool) or not isinstance(n, Real)
                or n != math.floor(n) or not NIVEAU_MIN <= n <= NIVEAU_MAX):
            raise ValueError(f"Niveau invalide : {n!r} (entier de 0 à 5 attendu)")
        valides.append(int(n))
    return valides


def score_domaine(niveaux):
    """Renvoie la moyenne des niveaux valides, ou None s'il n'y en a aucun."""
    valides = filtrer_niveaux(niveaux)
    return sum(valides) / len(valides) if valides else None


def verifier_poids(poids):
    """Lève ValueError si un poids n'est pas positif ou si la somme ne fait pas 100 %."""
    if any(p <= 0 for p in poids.values()):
        raise ValueError("Chaque poids doit être strictement positif")
    total = sum(poids.values())
    if abs(total - 1) > TOLERANCE:
        raise ValueError(f"Les poids doivent faire 100 % (somme actuelle : {total:.2%})")


def renormaliser_poids(poids, domaines_retenus):
    """Répartit 100 % entre les domaines retenus, en gardant leurs proportions.

    Exemple : Accès 40 % et Sauvegardes 30 %, Sensibilisation exclue
    -> 40/70 = 57,14 % et 30/70 = 42,86 %.
    """
    if not domaines_retenus:
        raise ValueError("Aucun domaine avec une réponse valide : score impossible")
    total = sum(poids[d] for d in domaines_retenus)
    nouveaux = {d: poids[d] / total for d in domaines_retenus}
    verifier_poids(nouveaux)  # la somme doit refaire 100 %
    return nouveaux


def score_vers_niveau(score):
    """Convertit un score en niveau : int(score), donc toujours vers le bas (2,99 -> 2).

    La tolérance évite qu'un 3 calculé comme 2.9999999999999996 tombe au niveau 2.
    """
    return int(score + TOLERANCE)


def nom_niveau(niveau):
    """Renvoie le nom d'un niveau, par exemple 2 -> « Répétable »."""
    if not NIVEAU_MIN <= niveau <= NIVEAU_MAX:
        raise ValueError(f"Niveau hors échelle : {niveau}")
    return NOMS_NIVEAUX[niveau]


def calculer_scores(niveaux_par_domaine, poids=None):
    """Calcule les scores par domaine et le score global pondéré.

    Paramètres :
        niveaux_par_domaine : dict, ex. {"Accès": [5, 4, None], "Sauvegardes": []}
        poids : dict des poids initiaux (POIDS par défaut), de somme 1.

    Un domaine absent de l'entrée est traité comme un domaine vide.
    Retour : le dict « résultat » décrit dans conventions.md.
    Lève ValueError si aucun domaine n'a de réponse valide.
    """
    poids = POIDS if poids is None else poids
    verifier_poids(poids)
    inconnus = set(niveaux_par_domaine) - set(poids)
    if inconnus:
        raise ValueError(f"Domaines sans poids défini : {sorted(inconnus)}")

    # 1. Score de chaque domaine (None si aucune réponse valide)
    scores = {d: score_domaine(niveaux_par_domaine.get(d, [])) for d in poids}
    retenus = [d for d in poids if scores[d] is not None]

    # 2. Poids effectifs après exclusion des domaines vides
    poids_effectifs = renormaliser_poids(poids, retenus)

    # 3. Score global pondéré
    score_global = sum(poids_effectifs[d] * scores[d] for d in retenus)
    niveau_global = score_vers_niveau(score_global)

    domaines = {}
    for d in retenus:
        niveau = score_vers_niveau(scores[d])
        domaines[d] = {
            "score": scores[d],
            "niveau": niveau,
            "nom_niveau": nom_niveau(niveau),
            "poids_initial": poids[d],
            "poids_effectif": poids_effectifs[d],
        }
    return {
        "domaines": domaines,
        "domaines_exclus": [d for d in poids if scores[d] is None],
        "score_global": score_global,
        "niveau_global": niveau_global,
        "nom_niveau_global": nom_niveau(niveau_global),
    }
