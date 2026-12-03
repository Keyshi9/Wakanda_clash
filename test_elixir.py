"""Tests de l'élixir (issue #11) : jauge, recharge, plafond et paiement.

Lancer :  python -m unittest test_elixir -v
"""
import unittest

from config import JOUEUR, ELIXIR_MAX, ELIXIR_DEPART, ELIXIR_PAR_SECONDE, TROUPES
from joueur import Joueur
from partie import Partie


def nouveau_joueur():
    return Joueur(JOUEUR, "Test", (0, 0, 0))


class TestRecharge(unittest.TestCase):
    def test_depart_a_5(self):
        self.assertEqual(nouveau_joueur().elixir, 5)
        self.assertEqual(ELIXIR_DEPART, 5)

    def test_un_elixir_toutes_les_2_secondes(self):
        j = nouveau_joueur()
        j.recharger_elixir(2)
        self.assertAlmostEqual(j.elixir, 6)
        j.recharger_elixir(4)
        self.assertAlmostEqual(j.elixir, 8)

    def test_recharge_reguliere_par_petits_pas(self):
        """60 images/seconde pendant 2 s donnent le même résultat qu'un seul pas de 2 s."""
        j = nouveau_joueur()
        for _ in range(120):
            j.recharger_elixir(1 / 60)
        self.assertAlmostEqual(j.elixir, ELIXIR_DEPART + ELIXIR_PAR_SECONDE * 2)

    def test_plafond_a_10(self):
        j = nouveau_joueur()
        j.recharger_elixir(1000)
        self.assertEqual(j.elixir, ELIXIR_MAX)
        self.assertEqual(ELIXIR_MAX, 10)

    def test_duree_negative_refusee(self):
        j = nouveau_joueur()
        with self.assertRaises(ValueError):
            j.recharger_elixir(-1)
        self.assertEqual(j.elixir, ELIXIR_DEPART)


class TestPaiement(unittest.TestCase):
    def test_depenser_retire_le_cout(self):
        j = nouveau_joueur()
        j.depenser(3)
        self.assertEqual(j.elixir, 2)

    def test_jamais_negatif(self):
        j = nouveau_joueur()
        with self.assertRaises(ValueError):
            j.depenser(6)
        self.assertEqual(j.elixir, ELIXIR_DEPART)   # rien n'a été retiré

    def test_cout_exact_possible(self):
        j = nouveau_joueur()
        j.depenser(5)
        self.assertEqual(j.elixir, 0)

    def test_cout_negatif_refuse(self):
        """Un coût négatif ferait gagner de l'élixir (et dépasser 10) : interdit."""
        j = nouveau_joueur()
        with self.assertRaises(ValueError):
            j.depenser(-3)
        self.assertEqual(j.elixir, ELIXIR_DEPART)


class TestDebitUniqueALaPose(unittest.TestCase):
    def test_le_cout_n_est_retire_qu_une_fois(self):
        p = Partie()
        p.poser_troupe(JOUEUR, "Soldat", 100, 200)
        self.assertEqual(p.joueurs[JOUEUR].elixir, ELIXIR_DEPART - TROUPES["Soldat"]["cout"])
        self.assertEqual(len(p.troupes), 1)
        # le temps qui passe ne débite plus rien : l'élixir ne fait que remonter
        avant = p.joueurs[JOUEUR].elixir
        p.mettre_a_jour(2)
        self.assertAlmostEqual(p.joueurs[JOUEUR].elixir, avant + 1)

    def test_pose_refusee_si_elixir_insuffisant(self):
        p = Partie()
        p.poser_troupe(JOUEUR, "Tank", 100, 200)        # coût 5 : il reste 0
        with self.assertRaises(ValueError):
            p.poser_troupe(JOUEUR, "Soldat", 100, 200)  # coût 3 : refusé
        self.assertEqual(p.joueurs[JOUEUR].elixir, 0)   # pas de débit
        self.assertEqual(len(p.troupes), 1)             # pas de troupe créée

    def test_type_inconnu_ne_debite_rien(self):
        p = Partie()
        with self.assertRaises(ValueError):
            p.poser_troupe(JOUEUR, "Dragon", 100, 200)
        self.assertEqual(p.joueurs[JOUEUR].elixir, ELIXIR_DEPART)
        self.assertEqual(p.troupes, [])

    def test_pose_refusee_apres_la_fin_de_partie(self):
        p = Partie()
        for tour in p.tours:
            tour.recevoir_degats(tour.pv_max)
        p.mettre_a_jour(0.1)
        elixir = p.joueurs[JOUEUR].elixir
        with self.assertRaises(ValueError):
            p.poser_troupe(JOUEUR, "Rapide", 100, 200)
        self.assertEqual(p.joueurs[JOUEUR].elixir, elixir)

    def test_enchainement_complet(self):
        """Poser, attendre, reposer : l'élixir reste toujours entre 0 et 10."""
        p = Partie()
        for _ in range(40):
            p.mettre_a_jour(1.5)
            try:
                p.poser_troupe(JOUEUR, "Soldat", 100, 200)
            except ValueError:
                pass
            self.assertGreaterEqual(p.joueurs[JOUEUR].elixir, 0)
            self.assertLessEqual(p.joueurs[JOUEUR].elixir, ELIXIR_MAX)


if __name__ == "__main__":
    unittest.main()
