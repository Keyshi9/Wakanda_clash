"""Classe Partie (issues #5, #10, #13, #14 et #15), indépendante de Pygame.

Partie possède les joueurs, les tours et les troupes, fait avancer le temps
et détecte la fin de partie. L'interface (interface.py) se contente de la lire.
"""
from math import hypot

from config import (
    LARGEUR, HAUTEUR_ARENE, TAILLE_TOUR, MARGE_TOUR, NB_TOURS,
    JOUEUR, ADVERSAIRE, COULEURS_JOUEUR, PORTEE, COUPS_PAR_SECONDE,
)
from joueur import Joueur
from tour import Tour
from troupe import Troupe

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

        Ordre d'un pas de temps : élixir, vagues, ciblage, mouvement, combat,
        nettoyage des unités mortes, victoire.
        """
        if dt < 0:
            raise ValueError("dt ne peut pas être négatif")
        if self.terminee:
            return
        self.temps += dt
        self._recharger_elixir(dt)
        self._lancer_vagues(dt)
        self._cibler_troupes()
        self._deplacer_troupes(dt)
        self._resoudre_combats(dt)
        self._nettoyer_unites_mortes()
        self.verifier_victoire()

    def _recharger_elixir(self, dt):
        for joueur in self.joueurs.values():
            joueur.recharger_elixir(dt)

    def _lancer_vagues(self, dt):
        """Fera apparaître les vagues ennemies selon config.VAGUES (ticket vagues)."""

    def _cibler_troupes(self):
        """Attribue à chaque troupe vivante l'unité ennemie vivante la plus proche."""
        unites_vivantes = [
            unite for unite in self.troupes + self.tours if unite.vivante
        ]
        for troupe in self.troupes:
            if not troupe.vivante:
                troupe.cible = None
                continue
            ennemis = [
                unite for unite in unites_vivantes
                if unite.joueur_id != troupe.joueur_id
            ]
            troupe.cible = min(
                ennemis,
                key=lambda unite: hypot(unite.x - troupe.x, unite.y - troupe.y),
                default=None,
            )

    def _cible_ennemie_valide(self, troupe, cible):
        """Indique si la cible est une unité présente, vivante et adverse."""
        return (
            cible is not None
            and cible.vivante
            and cible.joueur_id != troupe.joueur_id
            and (cible in self.troupes or cible in self.tours)
        )

    def _deplacer_troupes(self, dt):
        """Déplace les troupes vivantes vers leur cible vivante."""
        for troupe in self.troupes:
            if self._cible_ennemie_valide(troupe, troupe.cible):
                troupe.deplacer_vers(troupe.cible, dt)

    def _resoudre_combats(self, dt):
        """Fait attaquer à cadence fixe les troupes à portée de leur cible."""
        intervalle_attaque = 1 / COUPS_PAR_SECONDE
        for troupe in self.troupes:
            cible = troupe.cible
            if not troupe.vivante or not self._cible_ennemie_valide(troupe, cible):
                continue
            if hypot(cible.x - troupe.x, cible.y - troupe.y) > PORTEE:
                continue

            troupe.temps_depuis_derniere_attaque += dt
            while troupe.temps_depuis_derniere_attaque + 1e-12 >= intervalle_attaque:
                troupe.temps_depuis_derniere_attaque = max(
                    0.0, troupe.temps_depuis_derniere_attaque - intervalle_attaque
                )
                cible.recevoir_degats(troupe.degats)
                if not cible.vivante:
                    troupe.temps_depuis_derniere_attaque = 0.0
                    break

    def _nettoyer_unites_mortes(self):
        """Retire les troupes mortes et efface les cibles devenues invalides."""
        troupes_mortes = [troupe for troupe in self.troupes if not troupe.vivante]
        ids_morts = {troupe.id for troupe in troupes_mortes}
        self.troupes = [troupe for troupe in self.troupes if troupe.vivante]
        for joueur in self.joueurs.values():
            joueur.troupes_ids = [
                troupe_id for troupe_id in joueur.troupes_ids
                if troupe_id not in ids_morts
            ]
        for troupe in self.troupes:
            if not self._cible_ennemie_valide(troupe, troupe.cible):
                troupe.cible = None

    def verifier_victoire(self):
        """Termine la partie dès que les trois tours d'un camp sont détruites."""
        for joueur_id, adversaire_id in ((JOUEUR, ADVERSAIRE), (ADVERSAIRE, JOUEUR)):
            if not any(t.vivante for t in self.tours_de(adversaire_id)):
                self.phase = TERMINEE
                self.gagnant = joueur_id
                return
