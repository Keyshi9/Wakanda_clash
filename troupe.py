"""Classe Troupe : caractéristiques et état de santé, sans Pygame."""
from config import TROUPES


class Troupe:
    """Unité d'un joueur, avec ses caractéristiques et ses points de vie."""

    def __init__(self, id, type, joueur_id, x, y):
        if type not in TROUPES:
            raise ValueError(f"type de troupe inconnu : {type!r}")

        caracteristiques = TROUPES[type]
        self.id = id
        self.type = type
        self.joueur_id = joueur_id
        self.x = x
        self.y = y
        self.cout = caracteristiques["cout"]
        self.pv_max = caracteristiques["pv"]
        self.pv = self.pv_max
        self.degats = caracteristiques["degats"]
        self.vitesse = caracteristiques["vitesse"]

    @property
    def vivante(self):
        """True tant que la troupe a des points de vie."""
        return self.pv > 0

    def recevoir_degats(self, degats):
        """Retire des PV et renvoie True si ce coup détruit la troupe."""
        if degats < 0:
            raise ValueError("les dégâts ne peuvent pas être négatifs")
        if not self.vivante:
            return False
        self.pv = max(0, self.pv - degats)
        return not self.vivante

    def __repr__(self):
        etat = f"{self.pv}/{self.pv_max} PV" if self.vivante else "détruite"
        return (
            f"Troupe(id={self.id}, type={self.type!r}, joueur={self.joueur_id}, "
            f"({self.x}, {self.y}), {etat})"
        )
