"""Classe Interface (issue #5) : tout ce qui touche à Pygame pour l'affichage.

L'interface LIT l'état d'une Partie et le dessine. Elle ne contient aucune règle du jeu.
"""
import math
import pygame

from config import (
    LARGEUR, HAUTEUR, HAUTEUR_ARENE, MILIEU,
    BLEU_PALE, ROUGE_PALE, GRIS_LIGNE, FOND_HUD, TEXTE, TAILLE_TOUR, RAYON_TROUPE,
)
from config import BLANC, HAUTEUR_BARRE_PV, ECART_BARRE_PV, VERT_PV, FOND_BARRE_PV  # réglages des PV (#19)
from config import GRIS_TOUR_DETRUITE  # couleur d'une tour détruite (#19)
from config import PORTEE, JAUNE_COUP, DUREE_COUP  # réglages du trait qui montre un coup


class Interface:
    """Dessine l'arène, les tours, les troupes et la zone du HUD."""

    def __init__(self):
        self.police = pygame.font.SysFont("arial", 18)
        self.petite_police = pygame.font.SysFont("arial", 13, bold=True)  # police pour le nombre de PV des tours

    def _dessiner_barre_pv(self, ecran, x, y, largeur, pv, pv_max):
        """Dessine une barre de vie centrée en (x, y) : verte pour les PV restants, grise pour les PV perdus."""
        fond = pygame.Rect(0, 0, largeur, HAUTEUR_BARRE_PV)  # rectangle de toute la barre
        fond.center = (int(x), int(y))  # on place la barre à l'endroit demandé
        pygame.draw.rect(ecran, FOND_BARRE_PV, fond)  # on dessine d'abord la barre entière en gris
        largeur_pleine = int(largeur * pv / pv_max)  # longueur de la partie verte, selon les PV qui restent
        pleine = pygame.Rect(fond.x, fond.y, largeur_pleine, HAUTEUR_BARRE_PV)  # rectangle de la partie verte
        pygame.draw.rect(ecran, VERT_PV, pleine)  # on dessine les PV restants en vert par-dessus

    def _ligne_pointillee(self, ecran):
        """Dessine la ligne pointillée qui sépare le camp du joueur du camp adverse."""
        longueur, espace = 12, 8
        for x in range(0, LARGEUR, longueur + espace):
            pygame.draw.line(ecran, GRIS_LIGNE, (x, MILIEU), (min(x + longueur, LARGEUR), MILIEU), 2)

    def _dessiner_tour(self, ecran, tour, couleur):
        """Dessine une tour : carré de la couleur de son camp, nombre de PV et barre de vie."""
        rect = pygame.Rect(0, 0, TAILLE_TOUR, TAILLE_TOUR)
        rect.center = (tour.x, tour.y)
        pygame.draw.rect(ecran, couleur, rect, border_radius=6)
        texte_pv = self.petite_police.render(str(int(tour.pv)), True, BLANC)  # nombre de PV écrit en blanc
        ecran.blit(texte_pv, texte_pv.get_rect(center=rect.center))  # on l'écrit au milieu de la tour
        y_barre = tour.y - TAILLE_TOUR // 2 - ECART_BARRE_PV  # la barre se place juste au-dessus de la tour
        self._dessiner_barre_pv(ecran, tour.x, y_barre, TAILLE_TOUR, tour.pv, tour.pv_max)  # barre de vie de la tour

    def _dessiner_tour_detruite(self, ecran, tour):
        """Dessine une tour détruite : un carré gris barré d'une croix blanche."""
        rect = pygame.Rect(0, 0, TAILLE_TOUR, TAILLE_TOUR)  # même taille qu'une tour normale
        rect.center = (tour.x, tour.y)  # au même endroit que la tour
        pygame.draw.rect(ecran, GRIS_TOUR_DETRUITE, rect, border_radius=6)  # carré gris
        marge = 10  # la croix ne touche pas les bords du carré
        pygame.draw.line(ecran, BLANC, (rect.left + marge, rect.top + marge), (rect.right - marge, rect.bottom - marge), 4)  # premier trait de la croix
        pygame.draw.line(ecran, BLANC, (rect.right - marge, rect.top + marge), (rect.left + marge, rect.bottom - marge), 4)  # deuxième trait de la croix

    def _dessiner_coup(self, ecran, troupe):
        """Dessine un trait jaune entre la troupe et sa cible juste après un coup."""
        cible = troupe.cible  # l'unité ennemie visée par la troupe
        if cible is None or not cible.vivante:  # pas de cible : rien à dessiner
            return
        distance = math.hypot(cible.x - troupe.x, cible.y - troupe.y)  # distance entre la troupe et sa cible
        if distance <= PORTEE and troupe.temps_depuis_derniere_attaque < DUREE_COUP:  # la troupe vient de frapper
            debut = (int(troupe.x), int(troupe.y))  # le trait part de la troupe
            fin = (int(cible.x), int(cible.y))  # et va jusqu'à la cible
            pygame.draw.line(ecran, JAUNE_COUP, debut, fin, 4)  # trait épais pour bien le voir
            pygame.draw.circle(ecran, JAUNE_COUP, fin, 9, 3)  # petit cercle jaune sur la cible touchée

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
            else:  # la tour est détruite : on la laisse visible, mais en gris (#19)
                self._dessiner_tour_detruite(ecran, tour)  # carré gris avec une croix
        for troupe in partie.troupes:
            if troupe.vivante:
                pygame.draw.circle(ecran, partie.joueurs[troupe.joueur_id].couleur,
                                   (int(troupe.x), int(troupe.y)), RAYON_TROUPE)
                largeur_barre = RAYON_TROUPE * 2 + 4  # la barre est un peu plus large que la troupe
                y_barre = troupe.y - RAYON_TROUPE - ECART_BARRE_PV  # la barre se place juste au-dessus de la troupe
                self._dessiner_barre_pv(ecran, troupe.x, y_barre, largeur_barre, troupe.pv, troupe.pv_max)  # barre de vie
                self._dessiner_coup(ecran, troupe)  # trait jaune si la troupe vient de frapper

        # fond de la zone HUD : la jauge d'élixir et les boutons sont dessinés par hud.py
        ecran.fill(FOND_HUD, (0, HAUTEUR_ARENE, LARGEUR, HAUTEUR - HAUTEUR_ARENE))
        pygame.draw.line(ecran, GRIS_LIGNE, (0, HAUTEUR_ARENE), (LARGEUR, HAUTEUR_ARENE), 1)
