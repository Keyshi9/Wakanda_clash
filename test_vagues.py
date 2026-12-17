"""Tests du générateur de vagues ennemies (issue #16).

Les valeurs attendues sont celles du ticket : 2 Soldats à 15 s, 3 Soldats à 40 s,
3 Soldats + 1 Rapide à 65 s, 2 Soldats + 1 Tank à 90 s, 3 Soldats + 1 Rapide + 1 Tank à 115 s,
puis une vague un peu plus grosse toutes les 25 s.

Lancer :  python -m unittest test_vagues -v
"""
import ast
import pathlib
import unittest

from config import (ADVERSAIRE, JOUEUR, LARGEUR, MILIEU, HAUTEUR_ARENE, TAILLE_TOUR,
                    MARGE_TOUR, RAYON_TROUPE)
from partie import Partie
from vagues import Vagues, placement

VAGUES_DU_TICKET = [
    (15, {"Soldat": 2}),
    (40, {"Soldat": 3}),
    (65, {"Soldat": 3, "Rapide": 1}),
    (90, {"Soldat": 2, "Tank": 1}),
    (115, {"Soldat": 3, "Rapide": 1, "Tank": 1}),
]


def compter(partie, joueur_id=ADVERSAIRE):
    """{type: nombre} des troupes d'un joueur."""
    resultat = {}
    for t in partie.troupes:
        if t.joueur_id == joueur_id:
            resultat[t.type] = resultat.get(t.type, 0) + 1
    return resultat


class TestCalendrier(unittest.TestCase):
    def test_les_cinq_premieres_vagues_sont_celles_du_ticket(self):
        v = Vagues()
        for numero, (instant, composition) in enumerate(VAGUES_DU_TICKET):
            self.assertEqual(v.vague(numero), (instant, composition), f"vague {numero}")

    def test_vagues_suivantes_toutes_les_25_secondes_et_plus_grosses(self):
        v = Vagues()
        self.assertEqual(v.vague(5), (140, {"Soldat": 4, "Rapide": 1, "Tank": 1}))
        self.assertEqual(v.vague(6), (165, {"Soldat": 5, "Rapide": 1, "Tank": 1}))
        self.assertEqual(v.vague(7), (190, {"Soldat": 6, "Rapide": 1, "Tank": 1}))

    def test_chaque_vague_generee_est_plus_grosse_que_la_precedente(self):
        v = Vagues()
        tailles = [sum(v.vague(n)[1].values()) for n in range(4, 20)]
        self.assertEqual(tailles, sorted(tailles))
        self.assertEqual(len(set(tailles)), len(tailles))

    def test_modifier_une_vague_ne_change_pas_le_calendrier(self):
        v = Vagues()
        v.vague(0)[1]["Soldat"] = 99
        v.vague(7)[1]["Soldat"] = 99
        self.assertEqual(v.vague(0)[1], {"Soldat": 2})
        self.assertEqual(v.vague(7)[1]["Soldat"], 6)

    def test_parametres_invalides(self):
        with self.assertRaises(ValueError):
            Vagues(vagues=[])
        with self.assertRaises(ValueError):
            Vagues(intervalle=0)
        with self.assertRaises(ValueError):
            Vagues().vague(-1)


class TestVaguesDues(unittest.TestCase):
    def test_rien_avant_15_secondes(self):
        self.assertEqual(Vagues().vagues_dues(14.99), [])

    def test_la_vague_arrive_a_l_heure_et_une_seule_fois(self):
        v = Vagues()
        self.assertEqual(v.vagues_dues(15), [{"Soldat": 2}])
        self.assertEqual(v.vagues_dues(15), [])
        self.assertEqual(v.vagues_dues(39.9), [])
        self.assertEqual(v.vagues_dues(40), [{"Soldat": 3}])

    def test_un_gros_pas_de_temps_rend_toutes_les_vagues_en_retard(self):
        v = Vagues()
        dues = v.vagues_dues(70)
        self.assertEqual(dues, [c for _, c in VAGUES_DU_TICKET[:3]])
        self.assertEqual(v.prochaine()[0], 90)


class TestDansLaPartie(unittest.TestCase):
    def test_pas_de_troupe_ennemie_au_debut(self):
        p = Partie()
        p.mettre_a_jour(14.9)
        self.assertEqual(p.troupes, [])

    def test_premiere_vague_a_15_secondes(self):
        p = Partie()
        p.mettre_a_jour(15)
        self.assertEqual(compter(p), {"Soldat": 2})
        self.assertEqual(compter(p, JOUEUR), {})

    def test_les_troupes_naissent_dans_le_camp_du_bas_et_appartiennent_a_l_adversaire(self):
        p = Partie()
        p.temps = 115
        p._lancer_vagues(p.temps)
        self.assertTrue(p.troupes)
        for t in p.troupes:
            self.assertEqual(t.joueur_id, ADVERSAIRE)
            self.assertGreater(t.y, MILIEU, "doit être dans le camp du bas")
            self.assertLess(t.y, HAUTEUR_ARENE)
            self.assertTrue(0 < t.x < LARGEUR)
            self.assertIn(t.id, p.joueurs[ADVERSAIRE].troupes_ids)

    def test_les_vagues_ne_coutent_pas_d_elixir_a_l_adversaire(self):
        p = Partie()
        avant = p.joueurs[ADVERSAIRE].elixir
        p.mettre_a_jour(15)
        self.assertGreaterEqual(p.joueurs[ADVERSAIRE].elixir, avant)

    def test_simulation_a_60_images_par_seconde(self):
        """Les vagues arrivent aux bons moments quand le temps avance image par image."""
        p = Partie()
        apparitions = {}
        for image in range(60 * 130):
            avant = len(p.troupes)
            p.mettre_a_jour(1 / 60)
            if len(p.troupes) > avant:
                apparitions[round(p.temps)] = len(p.troupes) - avant
        # Les vagues fixes sont dues avant 130 s ; le combat peut faire avancer
        # ou terminer la partie selon les troupes vivantes.
        self.assertGreaterEqual(sum(apparitions.get(t, 0) for t in (15, 40, 65)), 9)
        self.assertEqual(apparitions[15], 2)
        self.assertEqual(apparitions[40], 3)
        self.assertEqual(apparitions[65], 4)

    def test_vagues_automatiques_apres_la_derniere_vague_fixe(self):
        p = Partie()
        p.temps = 140
        p._lancer_vagues(p.temps)
        self.assertEqual(sum(compter(p).values()), 17 + 6)      # + {Soldat 4, Rapide 1, Tank 1}
        p.temps = 165
        p._lancer_vagues(p.temps)
        self.assertEqual(sum(compter(p).values()), 17 + 6 + 7)

    def test_plus_de_vague_apres_la_fin_de_la_partie(self):
        p = Partie()
        for tour in p.tours_de(JOUEUR):
            tour.recevoir_degats(tour.pv_max)
        p.mettre_a_jour(1)
        self.assertTrue(p.terminee)
        p.mettre_a_jour(200)
        self.assertEqual(p.troupes, [])

    def test_ids_uniques(self):
        p = Partie()
        p.mettre_a_jour(200)
        ids = [t.id for t in p.troupes] + [t.id for t in p.tours]
        self.assertEqual(len(ids), len(set(ids)))


class TestPlacement(unittest.TestCase):
    def test_ordre_soldat_tank_rapide(self):
        types = [type for type, _, _ in placement({"Rapide": 1, "Tank": 1, "Soldat": 2})]
        self.assertEqual(types, ["Soldat", "Soldat", "Tank", "Rapide"])

    def test_aucune_troupe_ne_chevauche_une_autre_ni_une_tour(self):
        y_haut_tour = HAUTEUR_ARENE - MARGE_TOUR - TAILLE_TOUR     # bord haut des tours rouges
        for n in (1, 2, 5, 10, 15):
            positions = placement({"Soldat": n})
            xs = [x for _, x, _ in positions]
            self.assertEqual(len(xs), n)
            self.assertEqual(xs, sorted(xs))
            for a, b in zip(xs, xs[1:]):
                self.assertGreaterEqual(b - a, 2 * RAYON_TROUPE, f"vague de {n} : troupes collées")
            for _, x, y in positions:
                self.assertTrue(0 < x < LARGEUR)
                self.assertLess(y + RAYON_TROUPE, y_haut_tour + TAILLE_TOUR // 2)

    def test_vague_vide(self):
        self.assertEqual(placement({}), [])


class TestSansPygame(unittest.TestCase):
    def test_vagues_n_importe_pas_pygame(self):
        source = (pathlib.Path(__file__).parent / "vagues.py").read_text(encoding="utf-8")
        for noeud in ast.walk(ast.parse(source)):
            if isinstance(noeud, ast.Import):
                modules = [a.name for a in noeud.names]
            elif isinstance(noeud, ast.ImportFrom):
                modules = [noeud.module or ""]
            else:
                continue
            for module in modules:
                self.assertNotEqual(module.split(".")[0], "pygame")


if __name__ == "__main__":
    unittest.main()
