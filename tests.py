"""Vérifie le moteur avec des exemples du cours. Lancer : python tests.py"""
import unittest

from moteur import Moteur, analyser, cosinus, lire_corpus


class Tests(unittest.TestCase):
    def test_analyse(self):
        self.assertEqual(analyser("The planets and the Sun!"), ["planet", "sun"])

    def test_fichier_inverse(self):
        moteur = Moteur({"D1": "crayon rouge maison rouge", "D2": "policier velo rouge"})
        self.assertEqual(moteur.fichier_inverse["roug"], {"D1": 2, "D2": 1})
        self.assertAlmostEqual(moteur.idf("crayon"), 0.301, 3)
        self.assertEqual(moteur.idf("roug"), 0)  # présent partout

    def test_cosinus_du_cours(self):
        self.assertAlmostEqual(cosinus({"t1": 0.5, "t2": 0.5}, {"t1": 1, "t2": 0.5}), 0.9487, 4)
        self.assertAlmostEqual(cosinus({"t1": 0.25, "t2": 1}, {"t1": 1, "t2": 0.5}), 0.6508, 4)

    def test_recherche(self):
        moteur = Moteur(lire_corpus("corpus"))
        self.assertEqual([doc for doc, _ in moteur.rechercher("mercury planet")][:2], ["D01", "D02"])
        self.assertEqual(moteur.rechercher("the of"), [])
        self.assertEqual(moteur.rechercher("xyzzy"), [])

    def test_sens(self):
        moteur = Moteur(lire_corpus("corpus"))
        documents = [doc for doc, _ in moteur.rechercher("mercury")]
        self.assertEqual(moteur.trouver_sens("mercuri", documents),
                         [["D02", "D01"], ["D04", "D03"], ["D05", "D06"]])
        self.assertEqual(moteur.nommer(["D04", "D03"], "mercuri"), "metal")


if __name__ == "__main__":
    unittest.main()
