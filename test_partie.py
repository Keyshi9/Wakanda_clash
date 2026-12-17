"""Tests de Partie et des tickets #10, #13, #14 et #15, sans Pygame.

Lancer :  python -m unittest test_partie -v
"""
import ast
import pathlib
import unittest

from config import (
    JOUEUR, ADVERSAIRE, NB_TOURS, ELIXIR_DEPART, HAUTEUR_ARENE, LARGEUR,
    PORTEE, RAYON_TROUPE, TROUPES, COUPS_PAR_SECONDE,
)
from partie import Partie, EN_COURS, TERMINEE
from troupe import Troupe


class TestEtatInitial(unittest.TestCase):
    def test_stats_exactes_des_trois_types(self):
        self.assertEqual(
            TROUPES,
            {
                "Soldat": {"cout": 3, "pv": 100, "degats": 20, "vitesse": 60},
                "Tank": {"cout": 5, "pv": 300, "degats": 30, "vitesse": 30},
                "Rapide": {"cout": 2, "pv": 60, "degats": 10, "vitesse": 100},
            },
        )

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
        p._cibler_troupes = lambda: appels.append("ciblage")
        p._deplacer_troupes = lambda dt: appels.append("mouvement")
        p._resoudre_combats = lambda dt: appels.append("combat")
        p._nettoyer_unites_mortes = lambda: appels.append("nettoyage")
        p.verifier_victoire = lambda: appels.append("victoire")
        p.mettre_a_jour(0.1)
        self.assertEqual(
            appels,
            ["elixir", "vagues", "ciblage", "mouvement", "combat", "nettoyage", "victoire"],
        )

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
        self.assertAlmostEqual(horizontale.x, 130)       # Soldat : 60 px/s pendant 0,5 s
        self.assertAlmostEqual(horizontale.y, 100)

        verticale = self._troupe("Soldat")
        verticale.deplacer_vers(self._troupe("Soldat", 100, 300), 0.5)
        self.assertAlmostEqual(verticale.x, 100)
        self.assertAlmostEqual(verticale.y, 130)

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


class TestCiblage(unittest.TestCase):
    def _ajouter_troupe(self, partie, joueur_id, x, y, type="Soldat"):
        troupe = Troupe(len(partie.troupes), joueur_id, type, x, y)
        partie.troupes.append(troupe)
        partie.joueurs[joueur_id].troupes_ids.append(troupe.id)
        return troupe

    def test_selectionne_la_troupe_ennemie_la_plus_proche(self):
        p = Partie()
        p.tours = []
        troupe = self._ajouter_troupe(p, JOUEUR, 100, 100)
        proche = self._ajouter_troupe(p, ADVERSAIRE, 120, 100)
        self._ajouter_troupe(p, ADVERSAIRE, 160, 100)

        p._cibler_troupes()

        self.assertIs(troupe.cible, proche)

    def test_selectionne_une_tour_ennemie_si_elle_est_plus_proche(self):
        p = Partie()
        troupe = self._ajouter_troupe(p, JOUEUR, 100, 100)
        tour = p.tours_de(ADVERSAIRE)[0]
        tour.x, tour.y = 120, 100
        self._ajouter_troupe(p, ADVERSAIRE, 300, 100)

        p._cibler_troupes()

        self.assertIs(troupe.cible, tour)

    def test_ignore_les_ennemis_morts_et_ne_cible_jamais_une_alliee(self):
        p = Partie()
        p.tours = []
        troupe = self._ajouter_troupe(p, JOUEUR, 100, 100)
        alliee_proche = self._ajouter_troupe(p, JOUEUR, 101, 100)
        ennemi_mort = self._ajouter_troupe(p, ADVERSAIRE, 100, 100)
        ennemi_mort.recevoir_degats(ennemi_mort.pv_max)
        ennemi_vivant = self._ajouter_troupe(p, ADVERSAIRE, 200, 100)

        p._cibler_troupes()

        self.assertIsNot(troupe.cible, alliee_proche)
        self.assertIsNot(troupe.cible, ennemi_mort)
        self.assertIs(troupe.cible, ennemi_vivant)

    def test_aucune_cible_ennemie_vivante(self):
        p = Partie()
        troupe = self._ajouter_troupe(p, JOUEUR, 100, 100)
        for tour in p.tours_de(ADVERSAIRE):
            tour.recevoir_degats(tour.pv_max)

        p._cibler_troupes()

        self.assertIsNone(troupe.cible)

    def test_une_troupe_morte_ne_selectionne_pas_de_cible(self):
        p = Partie()
        troupe = self._ajouter_troupe(p, JOUEUR, 100, 100)
        troupe.recevoir_degats(troupe.pv_max)
        self._ajouter_troupe(p, ADVERSAIRE, 110, 100)

        p._cibler_troupes()

        self.assertIsNone(troupe.cible)

    def test_reselectionne_apres_la_mort_de_la_cible(self):
        p = Partie()
        p.tours = []
        troupe = self._ajouter_troupe(p, JOUEUR, 100, 100)
        ancienne_cible = self._ajouter_troupe(p, ADVERSAIRE, 110, 100)
        nouvelle_cible = self._ajouter_troupe(p, ADVERSAIRE, 150, 100)
        p._cibler_troupes()
        self.assertIs(troupe.cible, ancienne_cible)

        ancienne_cible.recevoir_degats(ancienne_cible.pv_max)
        p._nettoyer_unites_mortes()
        p._cibler_troupes()

        self.assertNotIn(ancienne_cible, p.troupes)
        self.assertIsNot(troupe.cible, ancienne_cible)
        self.assertIs(troupe.cible, nouvelle_cible)

    def test_troupe_morte_nettoyee_n_est_plus_ciblee(self):
        p = Partie()
        p.tours = []
        troupe_vivante = self._ajouter_troupe(p, JOUEUR, 100, 100)
        ancienne_cible = self._ajouter_troupe(p, ADVERSAIRE, 110, 100)
        nouvelle_cible = self._ajouter_troupe(p, ADVERSAIRE, 170, 100)

        p._cibler_troupes()
        self.assertIs(troupe_vivante.cible, ancienne_cible)

        ancienne_cible.recevoir_degats(ancienne_cible.pv_max)
        p._nettoyer_unites_mortes()
        p._cibler_troupes()

        self.assertNotIn(ancienne_cible, p.troupes)
        self.assertIs(troupe_vivante.cible, nouvelle_cible)
        self.assertTrue(troupe_vivante.vivante)
        self.assertTrue(nouvelle_cible.vivante)

    def test_reselectionne_si_la_cible_disparait(self):
        p = Partie()
        p.tours = []
        troupe = self._ajouter_troupe(p, JOUEUR, 100, 100)
        ancienne_cible = self._ajouter_troupe(p, ADVERSAIRE, 110, 100)
        nouvelle_cible = self._ajouter_troupe(p, ADVERSAIRE, 150, 100)
        p._cibler_troupes()
        self.assertIs(troupe.cible, ancienne_cible)

        p.troupes.remove(ancienne_cible)
        p._cibler_troupes()

        self.assertIs(troupe.cible, nouvelle_cible)


class TestCombat(unittest.TestCase):
    def _combattants(self, type="Soldat", distance=PORTEE):
        p = Partie()
        p.tours = []
        attaquant = Troupe(1, JOUEUR, type, 100, 100)
        cible = Troupe(2, ADVERSAIRE, "Soldat", 100 + distance, 100)
        attaquant.cible = cible
        p.troupes.extend((attaquant, cible))
        p.joueurs[JOUEUR].troupes_ids.append(attaquant.id)
        p.joueurs[ADVERSAIRE].troupes_ids.append(cible.id)
        return p, attaquant, cible

    def test_attaque_quand_la_cible_est_a_portee(self):
        p, attaquant, cible = self._combattants()

        p._resoudre_combats(1 / COUPS_PAR_SECONDE)

        self.assertEqual(cible.pv, cible.pv_max - attaquant.degats)

    def test_aucune_attaque_hors_de_portee(self):
        p, _, cible = self._combattants(distance=PORTEE + 1)

        p._resoudre_combats(3 / COUPS_PAR_SECONDE)

        self.assertEqual(cible.pv, cible.pv_max)

    def test_degats_correspondent_au_type_de_troupe(self):
        for type, stats in TROUPES.items():
            with self.subTest(type=type):
                p, _, cible = self._combattants(type)
                p._resoudre_combats(1 / COUPS_PAR_SECONDE)
                self.assertEqual(cible.pv, cible.pv_max - stats["degats"])

    def test_duel_soldat_contre_rapide_laisse_70_pv(self):
        p = Partie()
        p.tours = []
        soldat = Troupe(1, JOUEUR, "Soldat", 100, 100)
        rapide = Troupe(2, ADVERSAIRE, "Rapide", 100 + PORTEE, 100)
        soldat.cible = rapide
        rapide.cible = soldat
        p.troupes.extend((soldat, rapide))
        p.joueurs[JOUEUR].troupes_ids.append(soldat.id)
        p.joueurs[ADVERSAIRE].troupes_ids.append(rapide.id)

        for _ in range(3):
            p._resoudre_combats(1 / COUPS_PAR_SECONDE)

        p._nettoyer_unites_mortes()
        self.assertTrue(soldat.vivante)
        self.assertFalse(rapide.vivante)
        self.assertEqual(soldat.pv, 70)
        self.assertNotIn(rapide, p.troupes)

    def test_cadence_et_temps_ecoule_dt(self):
        p, attaquant, cible = self._combattants()
        intervalle = 1 / COUPS_PAR_SECONDE

        p._resoudre_combats(intervalle / 2)
        self.assertEqual(cible.pv, cible.pv_max)
        p._resoudre_combats(intervalle / 2)
        self.assertEqual(cible.pv, cible.pv_max - attaquant.degats)
        p._resoudre_combats(intervalle / 2)
        self.assertEqual(cible.pv, cible.pv_max - attaquant.degats)

    def test_un_dt_de_deux_secondes_permet_deux_attaques(self):
        p, attaquant, cible = self._combattants()

        p._resoudre_combats(2 / COUPS_PAR_SECONDE)

        self.assertEqual(cible.pv, cible.pv_max - 2 * attaquant.degats)

    def test_troupe_morte_est_retiree_et_ne_peut_plus_attaquer(self):
        p, attaquant, cible = self._combattants("Tank")
        cible.pv = attaquant.degats

        p._resoudre_combats(1 / COUPS_PAR_SECONDE)
        p._nettoyer_unites_mortes()

        self.assertFalse(cible.vivante)
        self.assertNotIn(cible, p.troupes)
        self.assertEqual(p.joueurs[ADVERSAIRE].troupes_ids, [])
        self.assertIsNone(attaquant.cible)

    def test_attaquant_mort_ne_frappe_pas(self):
        p, attaquant, cible = self._combattants()
        attaquant.recevoir_degats(attaquant.pv_max)

        p._resoudre_combats(2 / COUPS_PAR_SECONDE)

        self.assertEqual(cible.pv, cible.pv_max)

    def test_cible_morte_ne_recoit_pas_de_degats(self):
        p, attaquant, cible = self._combattants()
        cible.recevoir_degats(cible.pv_max)

        p._resoudre_combats(2 / COUPS_PAR_SECONDE)

        self.assertEqual(cible.pv, 0)
        self.assertEqual(attaquant.temps_depuis_derniere_attaque, 0)

    def test_tour_detruite_ne_peut_plus_etre_attaquee(self):
        p = Partie()
        attaquant = Troupe(1, JOUEUR, "Soldat", 100, 100)
        tour = p.tours_de(ADVERSAIRE)[0]
        tour.x, tour.y = 100 + PORTEE, 100
        tour.pv = attaquant.degats
        attaquant.cible = tour
        p.troupes.append(attaquant)

        p._resoudre_combats(1 / COUPS_PAR_SECONDE)
        p._nettoyer_unites_mortes()
        p._resoudre_combats(2 / COUPS_PAR_SECONDE)

        self.assertFalse(tour.vivante)
        self.assertIn(tour, p.tours)
        self.assertEqual(tour.pv, 0)
        self.assertIsNone(attaquant.cible)

    def test_ciblage_mouvement_et_combat_sont_integres(self):
        p = Partie()
        attaquant = Troupe(1, JOUEUR, "Soldat", 100, 100)
        tour = p.tours_de(ADVERSAIRE)[0]
        tour.x, tour.y = 134, 100
        p.troupes.append(attaquant)

        p.mettre_a_jour(0.25)
        self.assertIs(attaquant.cible, tour)
        self.assertAlmostEqual(attaquant.x, 110)
        self.assertEqual(tour.pv, tour.pv_max)

        p.mettre_a_jour(0.75)

        # 1 seconde à portée : la troupe a frappé COUPS_PAR_SECONDE fois
        self.assertEqual(tour.pv, tour.pv_max - COUPS_PAR_SECONDE * attaquant.degats)


    def test_une_troupe_arretee_juste_a_portee_frappe_aussi(self):
        """Deux Rouges contre un Bleu : le 2e Rouge s'arrête à 24.000000000000004 px et doit frapper."""
        p = Partie()
        p.vagues.vagues = [(9999, {"Soldat": 1})]        # pas de vague pendant le test
        bleu = p.ajouter_troupe(JOUEUR, "Soldat", 240, 300)
        p.ajouter_troupe(ADVERSAIRE, "Soldat", 250, 340)
        p.ajouter_troupe(ADVERSAIRE, "Soldat", 215, 365)
        for image in range(90):                            # 1,5 seconde
            p.mettre_a_jour(1 / 60)
        # 2 coups du 1er Rouge + au moins 1 coup du 2e Rouge
        self.assertLessEqual(bleu.pv, bleu.pv_max - 3 * TROUPES["Soldat"]["degats"])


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
