"""Classe Partie (issue #5) : l'état global du jeu, indépendant de Pygame.

Partie possède les joueurs, les tours et les troupes, fait avancer le temps
et détecte la fin de partie. L'interface (interface.py) se contente de la lire.
"""
from config import (
    LARGEUR, HAUTEUR_ARENE, TAILLE_TOUR, MARGE_TOUR, NB_TOURS,
    JOUEUR, ADVERSAIRE, COULEURS_JOUEUR,
)
from joueur import Joueur
from tour import Tour

EN_COURS = "en_cours"
TERMINEE = "terminee"


class Partie:
    """État de la partie : joueurs, tours, troupes, temps, phase et gagnant."""

    def __init__(self):
        self.joueurs = {
            JOUEUR: Joueur(JOUEUR, "Joueur", COULEURS_JOUEUR[JOUEUR]),
            ADVERSAIRE: Joueur(ADVERSAIRE, "Ordinateur", COULEURS_JOUEUR[ADVERSAIRE]),
        }
        self.tours = []        # les six tours
        self.troupes = []      # troupes en jeu
        self.temps = 0.0       # secondes écoulées depuis le début
        self.phase = EN_COURS
        self.gagnant = None    # id du joueur gagnant, None tant que la partie dure
        self._prochain_id = 0  # compteur pour des identifiants uniques
        self._creer_tours()

    def nouvel_id(self):
        """Donne un identifiant unique (tours et troupes partagent le même compteur)."""
        self._prochain_id += 1
        return self._prochain_id - 1

    def _creer_tours(self):
        """Place NB_TOURS tours par camp : joueur en haut, adversaire en bas."""
        colonnes = [LARGEUR * (i + 1) // (NB_TOURS + 1) for i in range(NB_TOURS)]
        y_par_joueur = {
            JOUEUR: MARGE_TOUR + TAILLE_TOUR // 2,
            ADVERSAIRE: HAUTEUR_ARENE - MARGE_TOUR - TAILLE_TOUR // 2,
        }
        for joueur_id, y in y_par_joueur.items():
            for x in colonnes:
                tour = Tour(self.nouvel_id(), joueur_id, x, y)
                self.tours.append(tour)
                self.joueurs[joueur_id].tours_ids.append(tour.id)

    def tours_de(self, joueur_id):
        return [t for t in self.tours if t.joueur_id == joueur_id]

    def mettre_a_jour(self, dt):
        """Fait avancer la partie de `dt` secondes (sans effet une fois la partie terminée)."""
        if self.phase == TERMINEE:
            return
        self.temps += dt
        for joueur in self.joueurs.values():
            joueur.recharger_elixir(dt)
        self.verifier_victoire()

    def verifier_victoire(self):
        """Termine la partie dès que les trois tours d'un camp sont détruites."""
        for joueur_id, adversaire_id in ((JOUEUR, ADVERSAIRE), (ADVERSAIRE, JOUEUR)):
            if not any(t.vivante for t in self.tours_de(adversaire_id)):
                self.phase = TERMINEE
                self.gagnant = joueur_id
                return
