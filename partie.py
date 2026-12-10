"""Classe Partie (issues #5 et #10) : l'état global du jeu, indépendant de Pygame.

Partie possède les joueurs, les tours et les troupes, fait avancer le temps
et détecte la fin de partie. L'interface (interface.py) se contente de la lire.
"""
from config import (
    LARGEUR, HAUTEUR_ARENE, TAILLE_TOUR, MARGE_TOUR, NB_TOURS,
    JOUEUR, ADVERSAIRE, COULEURS_JOUEUR,
)
from joueur import Joueur
from tour import Tour
from troupe import Troupe
from vagues import Vagues, placement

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
        self.vagues = Vagues() # calendrier des vagues ennemies
        self._creer_tours()

    def nouvel_id(self):
        """Donne un identifiant unique (tours et troupes partagent le même compteur)."""
        self._prochain_id += 1
        return self._prochain_id - 1

    def ajouter_troupe(self, joueur_id, type, x, y):
        """Ajoute une troupe SANS payer (vagues ennemies : l'adversaire n'a pas d'élixir).

        Pour le joueur, utiliser poser_troupe(), qui valide la zone et débite l'élixir.
        """
        troupe = Troupe(self.nouvel_id(), joueur_id, type, x, y)
        self.troupes.append(troupe)
        self.joueurs[joueur_id].troupes_ids.append(troupe.id)
        return troupe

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

    def poser_troupe(self, joueur_id, type, x, y):
        """Pose une troupe et débite son coût d'élixir, une seule fois, après validation.

        Tout est vérifié AVANT de payer : si quelque chose est refusé (ValueError),
        aucun élixir n'est retiré et aucune troupe n'est créée.
        La vérification de la zone de pose viendra avec le ticket de pose des troupes.
        """
        if self.terminee:
            raise ValueError("la partie est terminée")
        joueur = self.joueurs[joueur_id]
        troupe = Troupe(self.nouvel_id(), joueur_id, type, x, y)   # refuse un type inconnu
        joueur.depenser(troupe.cout)                               # refuse si élixir insuffisant
        self.troupes.append(troupe)
        joueur.troupes_ids.append(troupe.id)
        return troupe

    @property
    def terminee(self):
        return self.phase == TERMINEE

    def mettre_a_jour(self, dt):
        """Fait avancer la partie de `dt` secondes (sans effet une fois la partie terminée).

        Ordre d'un pas de temps : élixir, vagues, mouvement, combat, victoire.
        """
        if dt < 0:
            raise ValueError("dt ne peut pas être négatif")
        if self.terminee:
            return
        self.temps += dt
        self._recharger_elixir(dt)
        self._lancer_vagues(dt)
        self._deplacer_troupes(dt)
        self._resoudre_combats(dt)
        self.verifier_victoire()

    def _recharger_elixir(self, dt):
        for joueur in self.joueurs.values():
            joueur.recharger_elixir(dt)

    # Les trois étapes suivantes sont volontairement vides : elles seront remplies
    # par les tickets vagues, mouvement/ciblage et combat. Elles sont déjà appelées
    # dans le bon ordre par mettre_a_jour(), donc ces tickets n'auront qu'à les remplir.
    def _lancer_vagues(self, dt):
        """Fait apparaître chaque vague ennemie dont l'heure est arrivée (issue #16)."""
        for composition in self.vagues.vagues_dues(self.temps):
            for type, x, y in placement(composition):
                self.ajouter_troupe(ADVERSAIRE, type, x, y)

    def _deplacer_troupes(self, dt):
        """Fera avancer et cibler les troupes (ticket mouvement)."""

    def _resoudre_combats(self, dt):
        """Fera frapper les troupes et retirera les unités détruites (ticket combat)."""

    def verifier_victoire(self):
        """Termine la partie dès que les trois tours d'un camp sont détruites."""
        for joueur_id, adversaire_id in ((JOUEUR, ADVERSAIRE), (ADVERSAIRE, JOUEUR)):
            if not any(t.vivante for t in self.tours_de(adversaire_id)):
                self.phase = TERMINEE
                self.gagnant = joueur_id
                return
