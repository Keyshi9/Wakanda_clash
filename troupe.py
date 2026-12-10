"""Classe Troupe (issue #5) : logique pure, sans Pygame.

Une troupe est créée à partir d'un type (Soldat, Tank, Rapide) : ses
statistiques viennent toutes de config.TROUPES. Partie orchestre le ciblage et
les attaques.
"""
from math import hypot

from config import HAUTEUR_ARENE, LARGEUR, PORTEE, RAYON_TROUPE, TROUPES


class Troupe:
    """Point circulaire d'un camp, avec PV, dégâts, vitesse et coût."""

    def __init__(self, id, joueur_id, type, x, y):
        if type not in TROUPES:
            raise ValueError(f"type de troupe inconnu : {type!r}")
        stats = TROUPES[type]
        self.id = id                  # identifiant unique dans la partie
        self.joueur_id = joueur_id    # propriétaire
        self.type = type
        self.x = x                    # position du centre, en pixels
        self.y = y
        self.cout = stats["cout"]
        self.pv_max = stats["pv"]
        self.pv = self.pv_max
        self.degats = stats["degats"]
        self.vitesse = stats["vitesse"]
        self.cible = None
        self.temps_depuis_derniere_attaque = 0.0

    @property
    def vivante(self):
        return self.pv > 0

    def recevoir_degats(self, degats):
        """Retire des PV (jamais sous 0). Renvoie True si ce coup élimine la troupe."""
        if degats < 0:
            raise ValueError("les dégâts ne peuvent pas être négatifs")
        if not self.vivante:
            return False
        self.pv = max(0, self.pv - degats)
        return not self.vivante

    def deplacer_vers(self, cible, dt):
        """Avance vers une cible sans entrer dans sa portée ni sortir de l'arène."""
        if dt < 0:
            raise ValueError("dt ne peut pas être négatif")

        self.x = min(max(self.x, RAYON_TROUPE), LARGEUR - RAYON_TROUPE)
        self.y = min(max(self.y, RAYON_TROUPE), HAUTEUR_ARENE - RAYON_TROUPE)
        dx = cible.x - self.x
        dy = cible.y - self.y
        distance = hypot(dx, dy)
        distance_a_parcourir = distance - PORTEE
        if distance_a_parcourir <= 0:
            return

        distance_a_parcourir = min(self.vitesse * dt, distance_a_parcourir)
        self.x += dx / distance * distance_a_parcourir
        self.y += dy / distance * distance_a_parcourir
        self.x = min(max(self.x, RAYON_TROUPE), LARGEUR - RAYON_TROUPE)
        self.y = min(max(self.y, RAYON_TROUPE), HAUTEUR_ARENE - RAYON_TROUPE)

    def __repr__(self):
        return f"Troupe(id={self.id}, {self.type}, joueur={self.joueur_id}, {self.pv}/{self.pv_max} PV)"
