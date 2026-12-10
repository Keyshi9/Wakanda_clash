"""Tests de la classe Partie (issue #10) : aucune fenêtre, aucun Pygame.

Lancer :  python -m unittest test_partie -v
"""
import ast
import pathlib
import unittest

from config import (
    JOUEUR, ADVERSAIRE, NB_TOURS, ELIXIR_DEPART, HAUTEUR_ARENE, LARGEUR,
    PORTEE, RAYON_TROUPE, TROUPES,
)
from partie import Partie, EN_COURS, TERMINEE
from troupe import Troupe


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


class TestMouvement(unittest.TestCase):
    def _troupe(self, type, x=100, y=100):
        return Troupe(1, JOUEUR, type, x, y)

    def test_vitesses_des_trois_types(self):
        for type, stats in TROUPES.items():
            with self.subTest(type=type):
                troupe = self._troupe(type)
                troupe.deplacer_vers(self._troupe("Soldat", 300, 100), 1)
                self.assertAlmostEqual(troupe.x, 100 + stats["vitesse"])

    def test_deplacement_horizontal_et_vertical(self):
        horizontale = self._troupe("Soldat")
        horizontale.deplacer_vers(self._troupe("Soldat", 300, 100), 0.5)
        self.assertAlmostEqual(horizontale.x, 120)
        self.assertAlmostEqual(horizontale.y, 100)

        verticale = self._troupe("Soldat")
        verticale.deplacer_vers(self._troupe("Soldat", 100, 300), 0.5)
        self.assertAlmostEqual(verticale.x, 100)
        self.assertAlmostEqual(verticale.y, 120)

    def test_arret_a_portee(self):
        troupe = self._troupe("Soldat")
        cible = self._troupe("Soldat", 130, 100)
        troupe.deplacer_vers(cible, 1)
        self.assertAlmostEqual(cible.x - troupe.x, PORTEE)

    def test_ne_depasse_pas_la_cible(self):
        troupe = self._troupe("Rapide")
        cible = self._troupe("Soldat", 150, 100)
        troupe.deplacer_vers(cible, 2)
        self.assertLess(troupe.x, cible.x)
        self.assertAlmostEqual(cible.x - troupe.x, PORTEE)

    def test_centre_reste_dans_les_limites_de_l_arene(self):
        cases = (
            (1, 100, 10, 100, (RAYON_TROUPE, 100)),
            (RAYON_TROUPE + 1, 100, -100, 100, (RAYON_TROUPE, 100)),
            (LARGEUR - RAYON_TROUPE - 1, 100, LARGEUR + 100, 100,
             (LARGEUR - RAYON_TROUPE, 100)),
            (100, RAYON_TROUPE + 1, 100, -100, (100, RAYON_TROUPE)),
            (100, HAUTEUR_ARENE - RAYON_TROUPE - 1, 100,
             HAUTEUR_ARENE + 100, (100, HAUTEUR_ARENE - RAYON_TROUPE)),
        )
        for x, y, cible_x, cible_y, attendu in cases:
            with self.subTest(position=(x, y)):
                troupe = self._troupe("Rapide", x, y)
                troupe.deplacer_vers(self._troupe("Soldat", cible_x, cible_y), 1)
                self.assertEqual((troupe.x, troupe.y), attendu)

    def test_partie_ne_deplace_que_les_troupes_et_cibles_vivantes(self):
        p = Partie()
        sans_cible = self._troupe("Soldat")
        morte = self._troupe("Soldat", 100, 200)
        morte.cible = self._troupe("Soldat", 300, 200)
        morte.recevoir_degats(morte.pv_max)
        cible_morte = self._troupe("Soldat", 100, 300)
        cible_morte.cible = self._troupe("Soldat", 300, 300)
        cible_morte.cible.recevoir_degats(cible_morte.cible.pv_max)
        p.troupes.extend((sans_cible, morte, cible_morte))
        positions = [(t.x, t.y) for t in p.troupes]

        p._deplacer_troupes(1)

        self.assertEqual([(t.x, t.y) for t in p.troupes], positions)

    def test_dt_negatif_refuse(self):
        troupe = self._troupe("Soldat")
        with self.assertRaises(ValueError):
            troupe.deplacer_vers(self._troupe("Soldat", 200, 100), -1)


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
