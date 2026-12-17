"""Tests de la victoire, de la défaite et de la fin de partie (issue #17).

Critère d'acceptation : la partie s'arrête exactement quand 3 tours d'un camp sont détruites.

Lancer :  python -m unittest test_fin_de_partie -v
"""
import unittest

from config import JOUEUR, ADVERSAIRE, NB_TOURS
from partie import Partie, EN_COURS, TERMINEE


def detruire(partie, joueur_id, combien=NB_TOURS):
    """Détruit `combien` tours du camp `joueur_id` (les premières vivantes)."""
    for tour in [t for t in partie.tours_de(joueur_id) if t.vivante][:combien]:
        tour.recevoir_degats(tour.pv_max)


class TestFinExacte(unittest.TestCase):
    def test_une_partie_neuve_n_est_pas_terminee(self):
        p = Partie()
        self.assertFalse(p.terminee)
        self.assertEqual(p.phase, EN_COURS)
        self.assertIsNone(p.gagnant)

    def test_une_ou_deux_tours_detruites_ne_terminent_pas_la_partie(self):
        for cible in (ADVERSAIRE, JOUEUR):
            for nombre in (1, NB_TOURS - 1):
                p = Partie()
                detruire(p, cible, nombre)
                p.mettre_a_jour(0.1)
                self.assertFalse(p.terminee, f"{nombre} tour(s) détruite(s) chez {cible}")
                self.assertIsNone(p.gagnant)

    def test_une_tour_presque_detruite_est_encore_vivante(self):
        p = Partie()
        for tour in p.tours_de(ADVERSAIRE):
            tour.recevoir_degats(tour.pv_max - 1)       # reste 1 PV
        p.mettre_a_jour(0.1)
        self.assertFalse(p.terminee)

    def test_la_partie_s_arrete_a_la_troisieme_tour_adverse(self):
        p = Partie()
        detruire(p, ADVERSAIRE, NB_TOURS - 1)
        p.mettre_a_jour(0.1)
        self.assertFalse(p.terminee)
        detruire(p, ADVERSAIRE, 1)                      # la troisième
        p.mettre_a_jour(0.1)
        self.assertTrue(p.terminee)
        self.assertEqual(p.phase, TERMINEE)

    def test_victoire_si_les_trois_tours_rouges_tombent(self):
        p = Partie()
        detruire(p, ADVERSAIRE)
        p.mettre_a_jour(0.1)
        self.assertEqual(p.gagnant, JOUEUR)

    def test_defaite_si_les_trois_tours_bleues_tombent(self):
        p = Partie()
        detruire(p, JOUEUR)
        p.mettre_a_jour(0.1)
        self.assertEqual(p.gagnant, ADVERSAIRE)

    def test_la_fin_est_detectee_au_pas_de_temps_suivant_meme_nul(self):
        p = Partie()
        detruire(p, ADVERSAIRE)
        p.mettre_a_jour(0)
        self.assertTrue(p.terminee)

    def test_verifier_victoire_appele_directement(self):
        p = Partie()
        detruire(p, JOUEUR)
        p.verifier_victoire()
        self.assertEqual(p.gagnant, ADVERSAIRE)


class TestGagnantMemorise(unittest.TestCase):
    def test_le_gagnant_ne_change_plus_apres_la_fin(self):
        p = Partie()
        detruire(p, ADVERSAIRE)
        p.mettre_a_jour(0.1)
        detruire(p, JOUEUR)                             # les bleues tombent après coup
        p.verifier_victoire()
        p.mettre_a_jour(5)
        self.assertEqual(p.gagnant, JOUEUR)

    def test_la_defaite_ne_devient_pas_une_victoire_apres_coup(self):
        """C'est ce scénario que protège la garde de verifier_victoire."""
        p = Partie()
        detruire(p, JOUEUR)
        p.mettre_a_jour(0.1)
        self.assertEqual(p.gagnant, ADVERSAIRE)
        detruire(p, ADVERSAIRE)                         # les rouges tombent après la défaite
        p.verifier_victoire()
        self.assertEqual(p.gagnant, ADVERSAIRE)

    def test_les_deux_camps_tombent_en_meme_temps_le_joueur_l_emporte(self):
        """Cas limite : règle documentée dans verifier_victoire (impossible à départager sinon)."""
        p = Partie()
        detruire(p, JOUEUR)
        detruire(p, ADVERSAIRE)
        p.mettre_a_jour(0.1)
        self.assertEqual(p.gagnant, JOUEUR)


class TestPlusRienApresLaFin(unittest.TestCase):
    def setUp(self):
        self.p = Partie()
        detruire(self.p, ADVERSAIRE)
        self.p.mettre_a_jour(0.1)
        self.assertTrue(self.p.terminee)

    def test_le_temps_et_l_elixir_sont_figes(self):
        temps, elixir = self.p.temps, self.p.joueurs[JOUEUR].elixir
        for _ in range(100):
            self.p.mettre_a_jour(1)
        self.assertEqual(self.p.temps, temps)
        self.assertEqual(self.p.joueurs[JOUEUR].elixir, elixir)

    def test_poser_une_troupe_est_refuse_sans_rien_changer(self):
        elixir = self.p.joueurs[JOUEUR].elixir
        with self.assertRaises(ValueError):
            self.p.poser_troupe(JOUEUR, "Rapide", 240, 200)
        self.assertEqual(self.p.joueurs[JOUEUR].elixir, elixir)
        self.assertEqual(self.p.troupes, [])

    def test_le_joueur_adverse_non_plus(self):
        with self.assertRaises(ValueError):
            self.p.poser_troupe(ADVERSAIRE, "Rapide", 240, 500)
        self.assertEqual(self.p.troupes, [])

    def test_un_dt_invalide_reste_refuse_meme_apres_la_fin(self):
        with self.assertRaises(ValueError):
            self.p.mettre_a_jour(-1)


class TestPourL_Interface(unittest.TestCase):
    """L'écran de fin (accueil.py / fin.py) lit exactement ces deux attributs."""

    def test_terminee_et_gagnant_sont_lisibles(self):
        p = Partie()
        self.assertIs(p.terminee, False)
        detruire(p, ADVERSAIRE)
        p.mettre_a_jour(0.1)
        self.assertIs(p.terminee, True)
        self.assertTrue(p.gagnant == JOUEUR)        # victoire pour l'écran de fin


if __name__ == "__main__":
    unittest.main()
