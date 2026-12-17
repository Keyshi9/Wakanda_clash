"""Tests fonctionnels (issue #28) : des parties complètes simulées sans interface.

Contrairement aux tests unitaires, on ne regarde pas une méthode isolée : on fait tourner
une partie image par image (60 images par seconde, comme le vrai jeu) et on vérifie ce
qu'un joueur observerait. Seule l'API publique de Partie est utilisée.

Trois groupes :
  - les vagues apparaissent au bon moment ;
  - victoire quand les 3 tours rouges tombent, défaite quand les 3 tours bleues tombent ;
  - une partie jouée par le joueur garde un état cohérent à chaque image.
Un quatrième groupe teste le moteur complet (mouvement + combat) ; il se désactive tout seul
tant que le combat n'est pas dans le code (voir MOTEUR_DE_COMBAT).

Lancer :  python -m unittest test_fonctionnel -v
"""
import unittest

from config import (JOUEUR, ADVERSAIRE, MILIEU, LARGEUR, ELIXIR_MAX, NB_TOURS, FPS, VAGUES)
from partie import Partie, DeploiementRefuse, REFUS_CAMP_ADVERSE, REFUS_PARTIE_TERMINEE
from troupe import Troupe
from config import PORTEE, COUPS_PAR_SECONDE

PAS = 1 / FPS                       # durée d'une image

# Le ticket « combat » ajoute _cibler_troupes ; sans lui, les troupes restent immobiles.
MOTEUR_DE_COMBAT = hasattr(Partie, "_cibler_troupes")


def partie_immobile():
    """Partie où les troupes ne bougent pas et ne se battent pas.

    Sert aux tests qui vérifient une règle précise (calendrier des vagues, fin de partie) :
    on veut que le résultat ne dépende pas de l'avancement du combat.
    """
    p = Partie()
    p._deplacer_troupes = lambda dt: None
    p._resoudre_combats = lambda dt: None
    return p


def simuler(partie, secondes, a_chaque_image=None):
    """Fait tourner la partie `secondes` secondes à 60 images par seconde.

    `a_chaque_image(partie)` est appelée après chaque image (pour observer ou agir).
    S'arrête dès que la partie est terminée.
    """
    for _ in range(round(secondes * FPS)):
        if partie.terminee:
            return
        partie.mettre_a_jour(PAS)
        if a_chaque_image:
            a_chaque_image(partie)


def detruire_une_tour(partie, joueur_id):
    """Détruit la première tour vivante de `joueur_id` (comme le ferait le combat)."""
    for tour in partie.tours_de(joueur_id):
        if tour.vivante:
            tour.recevoir_degats(tour.pv_max)
            return


class TestLesVaguesApparaissentAuBonMoment(unittest.TestCase):
    def test_calendrier_complet_sur_130_secondes(self):
        """2 Soldats à 15 s, 3 à 40 s, 3+1 à 65 s, 2+1 à 90 s, 3+1+1 à 115 s."""
        p = partie_immobile()
        apparitions = []                                # (temps, nombre de troupes apparues)
        deja = [0]

        def observer(partie):
            if len(partie.troupes) > deja[0]:
                apparitions.append((partie.temps, len(partie.troupes) - deja[0]))
                deja[0] = len(partie.troupes)

        simuler(p, 130, observer)

        self.assertEqual(len(apparitions), len(VAGUES), "une vague manque ou apparaît en double")
        for (temps, nombre), (instant, composition) in zip(apparitions, VAGUES):
            self.assertGreaterEqual(temps, instant, "la vague est apparue trop tôt")
            self.assertLess(temps - instant, 2 * PAS, f"la vague de {instant} s est en retard")
            self.assertEqual(nombre, sum(composition.values()), f"taille de la vague de {instant} s")

    def test_rien_avant_la_premiere_vague(self):
        p = partie_immobile()
        simuler(p, 14.9)
        self.assertEqual(p.troupes, [])

    def test_les_troupes_des_vagues_sont_toutes_rouges_et_dans_le_camp_du_bas(self):
        p = partie_immobile()
        simuler(p, 130)
        self.assertTrue(p.troupes)
        for troupe in p.troupes:
            self.assertEqual(troupe.joueur_id, ADVERSAIRE)
            self.assertGreaterEqual(troupe.y, MILIEU)
            self.assertTrue(0 < troupe.x < LARGEUR)

    def test_les_vagues_automatiques_continuent_apres_115_secondes(self):
        p = partie_immobile()
        simuler(p, 115.5)
        avant = len(p.troupes)
        simuler(p, 25)                                  # la vague suivante arrive à 140 s
        self.assertGreater(len(p.troupes), avant)


class TestVictoireEtDefaite(unittest.TestCase):
    def _fin_de_partie(self, camp_detruit):
        """Joue 20 s, puis détruit une tour du camp visé par seconde. Renvoie la partie."""
        p = partie_immobile()
        simuler(p, 20)
        self.assertFalse(p.terminee)
        for i in range(NB_TOURS):
            self.assertFalse(p.terminee, f"la partie s'est arrêtée avec {i} tour(s) détruite(s)")
            detruire_une_tour(p, camp_detruit)
            simuler(p, 1)
        return p

    def test_victoire_quand_les_3_tours_rouges_tombent(self):
        p = self._fin_de_partie(ADVERSAIRE)
        self.assertTrue(p.terminee)
        self.assertEqual(p.gagnant, JOUEUR)

    def test_defaite_quand_les_3_tours_bleues_tombent(self):
        p = self._fin_de_partie(JOUEUR)
        self.assertTrue(p.terminee)
        self.assertEqual(p.gagnant, ADVERSAIRE)

    def test_la_partie_s_arrete_exactement_a_la_troisieme_tour(self):
        p = partie_immobile()
        simuler(p, 10)
        detruire_une_tour(p, ADVERSAIRE)
        detruire_une_tour(p, ADVERSAIRE)
        simuler(p, 5)
        self.assertFalse(p.terminee, "2 tours détruites ne suffisent pas")
        detruire_une_tour(p, ADVERSAIRE)
        p.mettre_a_jour(PAS)                            # une seule image après la 3e tour
        self.assertTrue(p.terminee)

    def test_apres_la_fin_plus_rien_ne_change(self):
        """Le temps, l'élixir, les vagues et le gagnant sont figés ; la pose est refusée."""
        p = self._fin_de_partie(JOUEUR)
        photo = (p.temps, p.joueurs[JOUEUR].elixir, len(p.troupes), p.gagnant)
        for _ in range(FPS * 120):                      # 2 minutes de plus : une vague serait due
            p.mettre_a_jour(PAS)
        self.assertEqual((p.temps, p.joueurs[JOUEUR].elixir, len(p.troupes), p.gagnant), photo)
        with self.assertRaises(DeploiementRefuse) as ctx:
            p.poser_troupe(JOUEUR, "Soldat", 240, 200)
        self.assertEqual(ctx.exception.raison, REFUS_PARTIE_TERMINEE)

    def test_une_partie_sans_victoire_ne_se_termine_pas_toute_seule(self):
        p = partie_immobile()
        simuler(p, 300)
        self.assertFalse(p.terminee)
        self.assertIsNone(p.gagnant)


class TestPartieJoueeParLeJoueur(unittest.TestCase):
    def test_l_etat_reste_coherent_image_par_image(self):
        """Le joueur pose des troupes pendant 2 minutes, parfois au mauvais endroit."""
        p = partie_immobile()
        acceptees = []

        def jouer(partie):
            seconde = round(partie.temps * FPS)
            if seconde % (FPS * 3) == 0:                # toutes les 3 s : une pose valide
                try:
                    acceptees.append(partie.poser_troupe(JOUEUR, "Rapide", 40 + len(acceptees) * 5 % 400, 200))
                except DeploiementRefuse:
                    pass                                # pas assez d'élixir : normal
            if seconde % (FPS * 7) == 0:                # toutes les 7 s : un clic dans le camp adverse
                elixir, nb = partie.joueurs[JOUEUR].elixir, len(partie.troupes)
                with self.assertRaises(DeploiementRefuse) as ctx:
                    partie.poser_troupe(JOUEUR, "Rapide", 240, MILIEU + 100)
                self.assertEqual(ctx.exception.raison, REFUS_CAMP_ADVERSE)
                self.assertEqual((partie.joueurs[JOUEUR].elixir, len(partie.troupes)), (elixir, nb))
            self.assertGreaterEqual(partie.joueurs[JOUEUR].elixir, 0)
            self.assertLessEqual(partie.joueurs[JOUEUR].elixir, ELIXIR_MAX)

        simuler(p, 120, jouer)
        mes_troupes = [t for t in p.troupes if t.joueur_id == JOUEUR]
        self.assertEqual(len(mes_troupes), len(acceptees))
        self.assertGreater(len(acceptees), 10)


@unittest.skipUnless(MOTEUR_DE_COMBAT, "le mouvement et le combat ne sont pas encore dans le code")
class TestMoteurComplet(unittest.TestCase):
    """Parties avec le vrai mouvement, le vrai ciblage et le vrai combat."""

    def test_sans_joueur_les_vagues_font_perdre_la_partie(self):
        p = Partie()
        simuler(p, 600)
        self.assertTrue(p.terminee, "personne ne défend : les vagues doivent gagner")
        self.assertEqual(p.gagnant, ADVERSAIRE)
        self.assertFalse(any(t.vivante for t in p.tours_de(JOUEUR)))
        self.assertGreater(p.temps, 25, "la première vague a besoin de temps pour arriver")

    def test_la_premiere_vague_traverse_l_arene_jusqu_au_camp_du_joueur(self):
        p = Partie()
        simuler(p, 60)
        self.assertTrue(any(t.joueur_id == ADVERSAIRE and t.y < MILIEU for t in p.troupes),
                        "aucune troupe rouge n'a franchi la ligne du milieu")

    def test_les_deux_camps_se_battent_quand_le_joueur_defend(self):
        p = Partie()
        p.joueurs[JOUEUR].elixir = ELIXIR_MAX
        for x in (120, 240, 360):
            p.poser_troupe(JOUEUR, "Soldat", x, 250)
        simuler(p, 90)
        blessees = [u for u in p.troupes + p.tours if u.pv < u.pv_max]
        self.assertTrue(blessees, "aucun dégât en 90 s : le combat ne marche pas")
        self.assertTrue({u.joueur_id for u in blessees} == {JOUEUR, ADVERSAIRE} or p.terminee,
                        "un seul camp a subi des dégâts")

    def test_les_unites_mortes_disparaissent_de_la_partie(self):
        p = Partie()
        p.tours = []
        attaquant = Troupe(p.nouvel_id(), JOUEUR, "Soldat", 100, 100)
        cible = Troupe(p.nouvel_id(), ADVERSAIRE, "Rapide", 100 + PORTEE, 100)
        attaquant.cible = cible
        p.troupes.extend((attaquant, cible))

        self.assertTrue(cible.vivante)
        p._resoudre_combats(3 / COUPS_PAR_SECONDE)
        p._nettoyer_unites_mortes()

        self.assertFalse(cible.vivante)
        self.assertNotIn(cible, p.troupes)
        self.assertTrue(all(t.vivante for t in p.troupes))


if __name__ == "__main__":
    unittest.main()
