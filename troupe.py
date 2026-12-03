"""Classe Troupe (issue #5) : logique pure, sans Pygame.

Une troupe est créée à partir d'un type (Soldat, Tank, Rapide) : ses
statistiques viennent toutes de config.TROUPES. Le déplacement, le ciblage et
l'attaque viendront dans les tickets suivants.
"""
from config import TROUPES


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

    @property
    def vivante(self):
        """True tant que la troupe a des points de vie."""
        return self.pv > 0

    def recevoir_degats(self, degats):
        """Retire des PV (jamais sous 0). Renvoie True si ce coup élimine la troupe."""
        if degats < 0:
            raise ValueError("les dégâts ne peuvent pas être négatifs")
        if not self.vivante:
            return False
        self.pv = max(0, self.pv - degats)
        return not self.vivante

    def __repr__(self):
        etat = f"{self.pv}/{self.pv_max} PV" if self.vivante else "détruite"
        return f"Troupe(id={self.id}, {self.type}, joueur={self.joueur_id}, ({self.x}, {self.y}), {etat})"
