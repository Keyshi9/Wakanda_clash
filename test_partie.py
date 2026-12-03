"""Tests de la classe Partie (issue #10) : aucune fenêtre, aucun Pygame.

Lancer :  python -m unittest test_partie -v
"""
import ast
import pathlib
import unittest

from config import JOUEUR, ADVERSAIRE, NB_TOURS, ELIXIR_DEPART
from partie import Partie, EN_COURS, TERMINEE


class TestEtatInitial(unittest.TestCase):
    def test_etat_de_depart(self):
        p = Partie()
        self.assertEqual(p.phase, EN_COURS)
        self.assertIsNone(p.gagnant)
        self.assertEqual(p.temps, 0.0)
        self.assertEqual(p.troupes, [])
        self.assertEqual(len(p.joueurs), 2)
        self.assertEqual(p.joueurs[JOUEUR].elixir, ELIXIR_DEPART)

    def test_trois_tours_par_camp_aux_ids_uniques(self):
        p = Partie()
        self.assertEqual(len(p.tours_de(JOUEUR)), NB_TOURS)
        self.assertEqual(len(p.tours_de(ADVERSAIRE)), NB_TOURS)
        ids = [t.id for t in p.tours]
        self.assertEqual(len(ids), len(set(ids)))


class TestMettreAJour(unittest.TestCase):
    def test_le_temps_avance(self):
        p = Partie()
        p.mettre_a_jour(0.5)
        p.mettre_a_jour(0.25)
        self.assertAlmostEqual(p.temps, 0.75)

    def test_dt_negatif_refuse(self):
        with self.assertRaises(ValueError):
            Partie().mettre_a_jour(-1)

    def test_appelle_les_etapes_dans_l_ordre(self):
        p = Partie()
        appels = []
        p._recharger_elixir = lambda dt: appels.append("elixir")
        p._lancer_vagues = lambda dt: appels.append("vagues")
        p._deplacer_troupes = lambda dt: appels.append("mouvement")
        p._resoudre_combats = lambda dt: appels.append("combat")
        p.verifier_victoire = lambda: appels.append("victoire")
        p.mettre_a_jour(0.1)
        self.assertEqual(appels, ["elixir", "vagues", "mouvement", "combat", "victoire"])

    def test_l_elixir_se_recharge(self):
        p = Partie()
        p.mettre_a_jour(2)   # +1 élixir toutes les 2 secondes
        self.assertAlmostEqual(p.joueurs[JOUEUR].elixir, ELIXIR_DEPART + 1)


class TestVictoire(unittest.TestCase):
    def _detruire(self, partie, joueur_id):
        for tour in partie.tours_de(joueur_id):
            tour.recevoir_degats(tour.pv_max)

    def test_pas_de_gagnant_tant_qu_une_tour_survit(self):
        p = Partie()
        tours = p.tours_de(ADVERSAIRE)
        for tour in tours[:-1]:
            tour.recevoir_degats(tour.pv_max)
        p.mettre_a_jour(0.1)
        self.assertEqual(p.phase, EN_COURS)
        self.assertIsNone(p.gagnant)

    def test_le_joueur_gagne_si_les_tours_adverses_tombent(self):
        p = Partie()
        self._detruire(p, ADVERSAIRE)
        p.mettre_a_jour(0.1)
        self.assertEqual(p.phase, TERMINEE)
        self.assertEqual(p.gagnant, JOUEUR)

    def test_l_adversaire_gagne_si_les_tours_du_joueur_tombent(self):
        p = Partie()
        self._detruire(p, JOUEUR)
        p.mettre_a_jour(0.1)
        self.assertEqual(p.gagnant, ADVERSAIRE)

    def test_partie_terminee_ne_bouge_plus(self):
        p = Partie()
        self._detruire(p, ADVERSAIRE)
        p.mettre_a_jour(0.1)
        temps, elixir = p.temps, p.joueurs[JOUEUR].elixir
        p.mettre_a_jour(10)
        self.assertEqual(p.temps, temps)
        self.assertEqual(p.joueurs[JOUEUR].elixir, elixir)
        self.assertEqual(p.gagnant, JOUEUR)


class TestSansPygame(unittest.TestCase):
    def test_simulation_sans_fenetre(self):
        """Critère d'acceptation : une partie se simule dans un script, sans fenêtre."""
        p = Partie()
        for _ in range(60 * 30):          # 30 secondes à 60 images/seconde
            p.mettre_a_jour(1 / 60)
        self.assertAlmostEqual(p.temps, 30.0, places=3)
        self.assertEqual(p.phase, EN_COURS)

    def test_aucun_import_de_pygame_dans_la_logique(self):
        dossier = pathlib.Path(__file__).parent
        for nom in ("partie.py", "joueur.py", "troupe.py", "tour.py", "config.py"):
            arbre = ast.parse((dossier / nom).read_text(encoding="utf-8"))
            for noeud in ast.walk(arbre):
                if isinstance(noeud, ast.Import):
                    modules = [a.name for a in noeud.names]
                elif isinstance(noeud, ast.ImportFrom):
                    modules = [noeud.module or ""]
                else:
                    continue
                for module in modules:
                    self.assertNotEqual(module.split(".")[0], "pygame", f"{nom} importe pygame")


if __name__ == "__main__":
    unittest.main()
