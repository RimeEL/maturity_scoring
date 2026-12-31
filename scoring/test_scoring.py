"""Tests unitaires du moteur de scoring.

Responsable : Aya
Lancer depuis le dossier maturity_scoring :
    python -m unittest scoring.test_scoring -v
"""
import sys
import unittest
from pathlib import Path

# Permet aussi de lancer directement ce fichier
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scoring.scoring import (  # noqa: E402
    POIDS, calculer_scores, nom_niveau, renormaliser_poids,
    score_domaine, score_vers_niveau,
)


class TestScoreGlobal(unittest.TestCase):
    def test_exemple_du_prototype(self):
        """Même résultat que scoring_ia.py : 2,35 -> niveau 2 « Répétable »."""
        r = calculer_scores({"Accès": [5, 4, 3], "Sauvegardes": [2, 2],
                             "Sensibilisation": [0, 1]})
        self.assertAlmostEqual(r["domaines"]["Accès"]["score"], 4.0)
        self.assertAlmostEqual(r["domaines"]["Sauvegardes"]["score"], 2.0)
        self.assertAlmostEqual(r["domaines"]["Sensibilisation"]["score"], 0.5)
        self.assertAlmostEqual(r["score_global"], 2.35)
        self.assertEqual(r["niveau_global"], 2)
        self.assertEqual(r["nom_niveau_global"], "Répétable")
        self.assertEqual(r["domaines_exclus"], [])

    def test_bornes(self):
        for n in (0, 5):
            r = calculer_scores({d: [n, n] for d in POIDS})
            self.assertAlmostEqual(r["score_global"], n)
            self.assertEqual(r["niveau_global"], n)


class TestRenormalisation(unittest.TestCase):
    def test_domaine_vide(self):
        """Sensibilisation vide : 40/30 devient 57,14 % / 42,86 %, somme 100 %."""
        r = calculer_scores({"Accès": [4], "Sauvegardes": [2], "Sensibilisation": []})
        effectifs = {d: v["poids_effectif"] for d, v in r["domaines"].items()}
        self.assertAlmostEqual(effectifs["Accès"], 0.5714, places=4)
        self.assertAlmostEqual(effectifs["Sauvegardes"], 0.4286, places=4)
        self.assertAlmostEqual(sum(effectifs.values()), 1.0)
        self.assertEqual(r["domaines_exclus"], ["Sensibilisation"])
        # (40 x 4 + 30 x 2) / 70 = 3,142... et non 2,2 sans renormalisation
        self.assertAlmostEqual(r["score_global"], 220 / 70)

    def test_domaine_absent_ou_reponses_toutes_vides(self):
        attendu = calculer_scores({"Accès": [4], "Sauvegardes": [2], "Sensibilisation": []})
        self.assertEqual(calculer_scores({"Accès": [4], "Sauvegardes": [2]}), attendu)
        self.assertEqual(calculer_scores({"Accès": [4], "Sauvegardes": [2],
                                          "Sensibilisation": [None, ""]}), attendu)

    def test_un_seul_domaine_restant(self):
        self.assertEqual(renormaliser_poids(POIDS, ["Sauvegardes"]), {"Sauvegardes": 1.0})

    def test_score_identique_partout_quel_que_soit_le_domaine_exclu(self):
        """Des domaines tous à n donnent un niveau global n, même après renormalisation."""
        for exclu in POIDS:
            for n in range(6):
                r = calculer_scores({d: [n] for d in POIDS if d != exclu})
                self.assertEqual(r["niveau_global"], n)

    def test_aucune_reponse_valide(self):
        with self.assertRaises(ValueError):
            calculer_scores({"Accès": [], "Sauvegardes": [None]})


class TestReponses(unittest.TestCase):
    def test_reponse_vide_exclue_et_non_comptee_zero(self):
        self.assertEqual(score_domaine([4, None, "", float("nan")]), 4)

    def test_niveau_zero_est_une_vraie_reponse(self):
        self.assertEqual(score_domaine([0, 0]), 0)

    def test_niveaux_invalides(self):
        for mauvais in (-1, 6, 2.5, "3", True):
            with self.subTest(mauvais=mauvais), self.assertRaises(ValueError):
                score_domaine([mauvais])


class TestPoidsEtNiveaux(unittest.TestCase):
    def test_poids_initiaux_incorrects(self):
        with self.assertRaises(ValueError):
            calculer_scores({"A": [3]}, {"A": 0.8})

    def test_domaine_inconnu(self):
        with self.assertRaises(ValueError):
            calculer_scores({"Acces": [3]})

    def test_conversion_vers_le_bas(self):
        self.assertEqual(score_vers_niveau(2.99), 2)
        self.assertEqual(score_vers_niveau(2.9999999999999996), 3)
        self.assertEqual(score_vers_niveau(5.0), 5)

    def test_noms(self):
        self.assertEqual(nom_niveau(0), "Inexistant")
        self.assertEqual(nom_niveau(5), "Optimisé")


if __name__ == "__main__":
    unittest.main()
