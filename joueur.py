"""Classe Joueur (issue #5) : identité, élixir, et références à ses tours et troupes."""
from config import ELIXIR_MAX, ELIXIR_DEPART, ELIXIR_PAR_SECONDE


class Joueur:
    """Un camp : le joueur humain ou l'adversaire (qui n'utilise pas d'élixir dans le MVP)."""

    def __init__(self, id, nom, couleur):
        self.id = id
        self.nom = nom
        self.couleur = couleur
        self.elixir = float(ELIXIR_DEPART)   # entre 0 et ELIXIR_MAX
        self.tours_ids = []                  # identifiants de ses tours
        self.troupes_ids = []                # identifiants de ses troupes

    def recharger_elixir(self, secondes):
        """Ajoute l'élixir produit en `secondes` ; ce qui dépasse le maximum est perdu."""
        if secondes < 0:
            raise ValueError("la durée ne peut pas être négative")
        self.elixir = min(ELIXIR_MAX, self.elixir + ELIXIR_PAR_SECONDE * secondes)

    def peut_payer(self, cout):
        """True si le joueur a au moins `cout` d'élixir."""
        return self.elixir >= cout

    def depenser(self, cout):
        """Retire `cout` d'élixir. Refuse (ValueError) si insuffisant : rien n'est retiré."""
        if cout < 0:
            raise ValueError("le coût ne peut pas être négatif")
        if not self.peut_payer(cout):
            raise ValueError("élixir insuffisant")
        self.elixir -= cout

    def __repr__(self):
        return f"Joueur(id={self.id}, {self.nom}, élixir={self.elixir:.1f})"
