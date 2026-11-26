"""Classe Interface (issue #5) : tout ce qui touche à Pygame pour l'affichage.

L'interface LIT l'état d'une Partie et le dessine. Elle ne contient aucune règle du jeu.
"""
import pygame

from config import (
    LARGEUR, HAUTEUR, HAUTEUR_ARENE, MILIEU,
    BLEU_PALE, ROUGE_PALE, GRIS_LIGNE, FOND_HUD, TEXTE, TAILLE_TOUR, RAYON_TROUPE,
)


class Interface:
    """Dessine l'arène, les tours, les troupes et la zone du HUD."""

    def __init__(self):
        self.police = pygame.font.SysFont("arial", 18)

    def _ligne_pointillee(self, ecran):
        longueur, espace = 12, 8
        for x in range(0, LARGEUR, longueur + espace):
            pygame.draw.line(ecran, GRIS_LIGNE, (x, MILIEU), (min(x + longueur, LARGEUR), MILIEU), 2)

    def _dessiner_tour(self, ecran, tour, couleur):
        rect = pygame.Rect(0, 0, TAILLE_TOUR, TAILLE_TOUR)
        rect.center = (tour.x, tour.y)
        pygame.draw.rect(ecran, couleur, rect, border_radius=6)

    def draw(self, ecran, partie):
        """Dessine l'état actuel de `partie`."""
        ecran.fill(BLEU_PALE, (0, 0, LARGEUR, MILIEU))
        ecran.fill(ROUGE_PALE, (0, MILIEU, LARGEUR, HAUTEUR_ARENE - MILIEU))
        self._ligne_pointillee(ecran)
        label = self.police.render("Arène", True, TEXTE)
        ecran.blit(label, label.get_rect(midbottom=(LARGEUR // 2, MILIEU - 4)))

        for tour in partie.tours:
            if tour.vivante:
                self._dessiner_tour(ecran, tour, partie.joueurs[tour.joueur_id].couleur)
        for troupe in partie.troupes:
            if troupe.vivante:
                pygame.draw.circle(ecran, partie.joueurs[troupe.joueur_id].couleur,
                                   (int(troupe.x), int(troupe.y)), RAYON_TROUPE)

        # zone HUD vide (élixir et boutons viendront plus tard)
        ecran.fill(FOND_HUD, (0, HAUTEUR_ARENE, LARGEUR, HAUTEUR - HAUTEUR_ARENE))
        pygame.draw.line(ecran, GRIS_LIGNE, (0, HAUTEUR_ARENE), (LARGEUR, HAUTEUR_ARENE), 1)
