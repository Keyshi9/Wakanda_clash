"""Tests du déploiement d'une troupe (issue #12) : validation du coût et de la zone.

Critère d'acceptation : un déploiement refusé ne crée aucune troupe et ne retire aucun élixir.

Lancer :  python -m unittest test_deploiement -v
"""
import unittest

from config import (JOUEUR, ADVERSAIRE, LARGEUR, HAUTEUR, HAUTEUR_ARENE, MILIEU,
                    ELIXIR_DEPART, TROUPES)
from partie import (Partie, DeploiementRefuse, MESSAGES_REFUS,
                    REFUS_PARTIE_TERMINEE, REFUS_AUCUNE_TROUPE, REFUS_HORS_ARENE,
                    REFUS_CAMP_ADVERSE, REFUS_ELIXIR)


class TestPoseAcceptee(unittest.TestCase):
    def test_pose_dans_son_camp(self):
        p = Partie()
        troupe = p.poser_troupe(JOUEUR, "Soldat", 240, 200)
        self.assertIn(troupe, p.troupes)
        self.assertEqual((troupe.x, troupe.y), (240, 200))
        self.assertEqual(p.joueurs[JOUEUR].elixir, ELIXIR_DEPART - TROUPES["Soldat"]["cout"])

    def test_limites_du_camp_du_joueur(self):
        """Le camp du joueur est la moitié haute : y de 0 à MILIEU exclu, x de 0 à LARGEUR."""
        p = Partie()
        for x, y in [(0, 0), (LARGEUR, 0), (0, MILIEU - 1), (LARGEUR, MILIEU - 1)]:
            p.joueurs[JOUEUR].elixir = 10
            p.poser_troupe(JOUEUR, "Rapide", x, y)    # ne doit pas lever d'erreur

    def test_l_adversaire_pose_dans_la_moitie_basse(self):
        p = Partie()
        p.joueurs[ADVERSAIRE].elixir = 10
        p.poser_troupe(ADVERSAIRE, "Soldat", 240, 500)
        with self.assertRaises(DeploiementRefuse) as ctx:
            p.poser_troupe(ADVERSAIRE, "Soldat", 240, 100)
        self.assertEqual(ctx.exception.raison, REFUS_CAMP_ADVERSE)


class TestRefus(unittest.TestCase):
    def assertRefus(self, p, raison, joueur_id, type, x, y):
        """Vérifie la cause du refus ET que rien n'a changé dans la partie."""
        elixir = p.joueurs[joueur_id].elixir
        nb_troupes = len(p.troupes)
        troupes_ids = list(p.joueurs[joueur_id].troupes_ids)
        with self.assertRaises(DeploiementRefuse) as ctx:
            p.poser_troupe(joueur_id, type, x, y)
        self.assertEqual(ctx.exception.raison, raison)
        self.assertEqual(ctx.exception.message, MESSAGES_REFUS[raison])
        self.assertEqual(p.joueurs[joueur_id].elixir, elixir, "l'élixir a changé")
        self.assertEqual(len(p.troupes), nb_troupes, "une troupe a été créée")
        self.assertEqual(p.joueurs[joueur_id].troupes_ids, troupes_ids)

    def test_elixir_insuffisant(self):
        p = Partie()
        p.joueurs[JOUEUR].elixir = 2
        self.assertRefus(p, REFUS_ELIXIR, JOUEUR, "Soldat", 240, 200)    # coût 3

    def test_elixir_exactement_suffisant_est_accepte(self):
        p = Partie()
        p.joueurs[JOUEUR].elixir = 3
        p.poser_troupe(JOUEUR, "Soldat", 240, 200)
        self.assertEqual(p.joueurs[JOUEUR].elixir, 0)

    def test_clic_dans_le_camp_adverse(self):
        p = Partie()
        self.assertRefus(p, REFUS_CAMP_ADVERSE, JOUEUR, "Rapide", 240, MILIEU + 50)

    def test_la_ligne_du_milieu_est_hors_du_camp(self):
        p = Partie()
        self.assertRefus(p, REFUS_CAMP_ADVERSE, JOUEUR, "Rapide", 240, MILIEU)

    def test_clic_dans_le_hud(self):
        """En dessous de l'arène se trouve le HUD : ce n'est pas un endroit de pose."""
        p = Partie()
        self.assertRefus(p, REFUS_HORS_ARENE, JOUEUR, "Rapide", 240, HAUTEUR_ARENE + 20)
        self.assertRefus(p, REFUS_HORS_ARENE, JOUEUR, "Rapide", 240, HAUTEUR - 1)

    def test_clic_hors_de_la_fenetre(self):
        p = Partie()
        self.assertRefus(p, REFUS_HORS_ARENE, JOUEUR, "Rapide", -1, 100)
        self.assertRefus(p, REFUS_HORS_ARENE, JOUEUR, "Rapide", LARGEUR + 1, 100)
        self.assertRefus(p, REFUS_HORS_ARENE, JOUEUR, "Rapide", 100, -1)

    def test_aucune_troupe_choisie(self):
        """Le HUD démarre sans sélection : type None."""
        p = Partie()
        self.assertRefus(p, REFUS_AUCUNE_TROUPE, JOUEUR, None, 240, 200)
        self.assertRefus(p, REFUS_AUCUNE_TROUPE, JOUEUR, "Dragon", 240, 200)

    def test_partie_terminee(self):
        p = Partie()
        for tour in p.tours_de(ADVERSAIRE):
            tour.recevoir_degats(tour.pv_max)
        p.mettre_a_jour(0.1)
        self.assertRefus(p, REFUS_PARTIE_TERMINEE, JOUEUR, "Rapide", 240, 200)

    def test_un_refus_ne_consomme_pas_d_identifiant(self):
        p = Partie()
        prochain = p.nouvel_id()
        with self.assertRaises(DeploiementRefuse):
            p.poser_troupe(JOUEUR, "Soldat", 240, MILIEU + 10)
        self.assertEqual(p.nouvel_id(), prochain + 1)

    def test_ordre_des_controles(self):
        """Clic mal placé ET pas d'élixir : on signale d'abord l'endroit du clic."""
        p = Partie()
        p.joueurs[JOUEUR].elixir = 0
        self.assertRefus(p, REFUS_CAMP_ADVERSE, JOUEUR, "Tank", 240, MILIEU + 10)


class TestMessagesPourLInterface(unittest.TestCase):
    def test_chaque_cause_a_un_message_court(self):
        for raison in (REFUS_PARTIE_TERMINEE, REFUS_AUCUNE_TROUPE, REFUS_HORS_ARENE,
                       REFUS_CAMP_ADVERSE, REFUS_ELIXIR):
            message = DeploiementRefuse(raison).message
            self.assertTrue(0 < len(message) <= 40, f"{raison} : {message!r}")

    def test_une_ValueError_pour_l_ancien_code(self):
        self.assertTrue(issubclass(DeploiementRefuse, ValueError))

    def test_verifier_deploiement_ne_change_rien(self):
        p = Partie()
        p.verifier_deploiement(JOUEUR, "Soldat", 240, 200)
        self.assertEqual(p.joueurs[JOUEUR].elixir, ELIXIR_DEPART)
        self.assertEqual(p.troupes, [])


if __name__ == "__main__":
    unittest.main()
